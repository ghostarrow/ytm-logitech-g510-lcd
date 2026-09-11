import sys
import os
import time
import ctypes
import threading
import subprocess
from flask import Flask, request, jsonify
from flask_cors import CORS

# Detect base working directory (supports both compiled EXE and standalone .py)
if getattr(sys, 'frozen', False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Configure a safe writable directory for logging in %APPDATA%
appdata_dir = os.path.join(os.environ.get("APPDATA", base_dir), "G510_YTM_Bridge")
os.makedirs(appdata_dir, exist_ok=True)
log_file = os.path.join(appdata_dir, "bridge_error.log")

try:
    sys.stdout = open(log_file, "a", buffering=1, encoding="utf-8")
    sys.stderr = sys.stdout
except Exception:
    pass

def add_to_startup():
    """Creates or updates the shortcut in Windows Startup to always point to the current EXE."""
    if getattr(sys, 'frozen', False):
        exe_path = sys.executable
        startup_dir = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup")
        shortcut_path = os.path.join(startup_dir, "G510_YTM_Bridge.lnk")

        try:
            # Overwrite shortcut so it always points to the newly launched location
            ps_command = (
                f"$ws = New-Object -ComObject WScript.Shell; "
                f"$s = $ws.CreateShortcut('{shortcut_path}'); "
                f"$s.TargetPath = '{exe_path}'; "
                f"$s.WorkingDirectory = '{base_dir}'; "
                f"$s.Description = 'G510 YouTube Music Bridge'; "
                f"$s.Save()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_command],
                creationflags=subprocess.CREATE_NO_WINDOW,
                check=True
            )
            print("[Startup] Shortcut successfully updated to current location.")
        except Exception as e:
            print(f"[Error] Failed to update startup shortcut: {e}")

# Load Logitech LCD SDK
LCD_DLL_PATH = r"C:\Program Files\Logitech Gaming Software\SDK\LCD\x64\LogitechLcd.dll"
if not os.path.exists(LCD_DLL_PATH):
    LCD_DLL_PATH = r"C:\Program Files\Logitech Gaming Software\SDK\LCD\x86\LogitechLcd.dll"

lcd = ctypes.cdll.LoadLibrary(LCD_DLL_PATH)
LOGI_LCD_TYPE_MONO = 1

lcd.LogiLcdInit.argtypes = [ctypes.c_wchar_p, ctypes.c_int]
lcd.LogiLcdInit.restype = ctypes.c_bool
lcd.LogiLcdIsConnected.argtypes = [ctypes.c_int]
lcd.LogiLcdIsConnected.restype = ctypes.c_bool
lcd.LogiLcdMonoSetText.argtypes = [ctypes.c_int, ctypes.c_wchar_p]
lcd.LogiLcdMonoSetText.restype = ctypes.c_bool
lcd.LogiLcdUpdate.argtypes = []
lcd.LogiLcdUpdate.restype = None
lcd.LogiLcdShutdown.argtypes = []
lcd.LogiLcdShutdown.restype = None

state = {
    "active": False,
    "title": "",
    "artist": "",
    "last_update": 0
}
state_lock = threading.Lock()

def scroll_text(text, width=24, offset=0):
    if len(text) <= width:
        return text
    padded = text + "    ***    "
    idx = offset % len(padded)
    return (padded + padded)[idx:idx + width]

def lcd_loop():
    offset = 0
    is_initialized = False
    current_track_id = ""
    pause_counter = 0

    while True:
        with state_lock:
            is_active = state["active"]
            title = state["title"]
            artist = state["artist"]
            last_seen = state["last_update"]

        # Release LCD if no heartbeat is received for more than 4 seconds
        if is_active and (time.time() - last_seen > 4):
            is_active = False

        if is_active:
            if not is_initialized:
                is_initialized = lcd.LogiLcdInit("YT Music", LOGI_LCD_TYPE_MONO)
                time.sleep(0.1)

            # Reset offset and pause scrolling on track change
            track_identifier = f"{title}_{artist}"
            if track_identifier != current_track_id:
                current_track_id = track_identifier
                offset = 0
                pause_counter = 8  # 8 iterations * 0.28s ~= 2.2 seconds initial pause

            if is_initialized and lcd.LogiLcdIsConnected(LOGI_LCD_TYPE_MONO):
                lcd.LogiLcdMonoSetText(0, "YouTube Music")
                lcd.LogiLcdMonoSetText(1, scroll_text(title, 24, offset))
                lcd.LogiLcdMonoSetText(2, scroll_text(artist, 24, offset))
                lcd.LogiLcdMonoSetText(3, "")
                lcd.LogiLcdUpdate()

                # Decrement initial hold before starting horizontal scroll
                if pause_counter > 0:
                    pause_counter -= 1
                else:
                    offset += 1

            # Scrolling delay interval for readable animation speed
            time.sleep(0.28)
        else:
            if is_initialized:
                # Release LCD to yield priority back to other apps (e.g., MSI Afterburner)
                lcd.LogiLcdShutdown()
                is_initialized = False
                offset = 0
                current_track_id = ""

            time.sleep(0.35)

threading.Thread(target=lcd_loop, daemon=True).start()

app = Flask(__name__)
CORS(app)

@app.route("/track", methods=["POST", "OPTIONS"])
def update_track():
    if request.method == "OPTIONS":
        return jsonify({"status": "ok"})

    data = request.json or {}
    status = data.get("status", "stopped")

    with state_lock:
        if status == "playing":
            state["active"] = True
            state["title"] = data.get("title", "Unknown Title")
            state["artist"] = data.get("artist", "")
            state["last_update"] = time.time()
            print(f"[LCD] Playing: {state['title']} - {state['artist']}")
        else:
            if state["active"]:
                print("[LCD] Playback stopped / Display released.")
            state["active"] = False

    return jsonify({"status": "ok"})

if __name__ == "__main__":
    add_to_startup()
    app.run(host="127.0.0.1", port=8974, debug=False)