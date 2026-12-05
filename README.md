# YouTube Music to Logitech G510 LCD

A lightweight Chrome extension and standalone background bridge that displays your currently playing YouTube Music track information directly on your **Logitech G510** monochrome GamePanel LCD (160x43) screen.

---

## Key Features

* **Real-Time Track Display:** Shows track title and artist name on the LCD screen with horizontal text scrolling for long titles.
* **Smart Applet Priority:** When playback stops or the tab closes, the bridge releases the display SDK so that other GamePanel applets (like MSI Afterburner hardware monitor or AIDA64) take over immediately.
* **No Media Collisions:** Bound strictly to `music.youtube.com`. Videos playing on other tabs (such as X/Twitter, standard YouTube, or Reddit) will not overwrite or disrupt your music display.
* **Zero Configuration:** The companion background executable automatically creates a Windows Startup shortcut on its first run and runs silently in the background.

---

## Requirements

1. **Logitech G510** (or compatible Logitech GamePanel monochrome LCD keyboard).
2. **Logitech Gaming Software (LGS)** installed on Windows (`C:\\Program Files\\Logitech Gaming Software\\SDK\\LCD\\x64\\LogitechLcd.dll`).
3. Google Chrome browser.
4. **Apps on device** must be enabled for YouTube Music in Chrome.

---

## Installation & Setup

### 1. Download & Set Up the Companion Bridge
1. Go to the [Releases](https://github.com/ghostarrow/ytm-logitech-g510-lcd/releases/latest) page.
2. Download `g510_bridge.exe`.
3. **Important:** Move `g510_bridge.exe` to a permanent folder where you won't delete it (for example: `C:\Program Files\G510_Bridge` or inside your `Documents` folder). **Do not delete this file after running**, as the background service runs directly from this location.
4. Run `g510_bridge.exe` once. It will automatically create a startup shortcut in your Windows Startup folder (`shell:startup`) and start listening locally on `127.0.0.1:8974`.

### 2. Install the Chrome Extension
* **From Chrome Web Store:** [Get YouTube Music to Logitech G510 LCD on Chrome Web Store](https://chromewebstore.google.com/detail/youtube-music-to-logitech/befkbejjciipkbfakngmahbpmdffbfa)
* **Manual / Developer Mode:**
  1. Clone or download this repository.
  2. Open Chrome and navigate to `chrome://extensions/`.
  3. Enable **Developer mode** in the top-right corner.
  4. Click **Load unpacked** and select the `extension` folder from this repo.

### 3. Verify Logitech Gaming Software Settings
1. Open **Logitech Gaming Software**.
2. Click the gear icon (**Settings**) and navigate to the **GamePanel** tab.
3. Ensure **"When a new display appears, switch to it automatically"** is checked.

---

### Required Permission: "Apps on device"
For the extension to communicate with the local companion app and send track info to your Logitech G510 LCD screen, **Apps on device** must be enabled for YouTube Music.

#### How to enable "Apps on device" in Chrome:
1. Open **music.youtube.com** and make sure a track is loaded or playing.
2. Click the **Tune / Site settings icon** (sliders icon) on the left side of the address bar.
3. Toggle **Apps on device** **ON** (blue).
4. If Chrome asks to apply the changes, reload the `music.youtube.com` tab (**F5** or **Ctrl+R**).

> **Tip:** If the companion app still does not receive updates, click **Reset permissions** in the same menu, toggle **Apps on device** back **ON**, refresh the page, and verify that the local companion app is running.

---

## How It Works

* **Extension (`content.js`):** Runs on `music.youtube.com`, polling the player bar metadata and sending HTTP POST requests to `http://127.0.0.1:8974/track`.
* **Bridge (`g510_bridge.exe`):** A Flask server utilizing Python `ctypes` to interface directly with Logitech's 64-bit C++ LCD SDK (`LogitechLcd.dll`). It manages scrolling animation loops and unloads gracefully when playback ceases.

---

## Running from Source (Optional)

If you prefer running the Python bridge directly instead of using the precompiled `.exe`:

```bash
pip install flask flask-cors
python g510_bridge.py
```

To compile your own executable:

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --clean g510_bridge.py
```

---

## Support the Project

This project is completely free and open source. If you find it useful and would like to support its ongoing maintenance and development:

- ☕ **Buy Me a Coffee:** Support the project on [Buy Me a Coffee](https://buymeacoffee.com/ghostarrow).
- 🔴 **Subscribe on YouTube:** Check out and subscribe to the [GhostArrow YouTube Channel](https://www.youtube.com/@GhostArrowCom).
- ⭐ **Join or Super Thanks:** Become a channel member or drop a **Super Thanks** on any video.
- ⭐ **Star the Repo:** If this tool helped you, giving this repository a star on GitHub is greatly appreciated!

---

## Changelog

* **v1.0.2:** Fixed permission denied errors on root/system drives by moving log files to `%APPDATA%`, and added dynamic startup shortcut overwriting.
* **v1.0.1:** Added an initial 2-second hold pause and reduced horizontal scrolling speed for better readability.
* **v1.0.0:** Initial release (YouTube Music player metadata bridge for Logitech G510 monochrome GamePanel LCD).

---

## License

This project is licensed under the MIT License - feel free to modify and distribute.
