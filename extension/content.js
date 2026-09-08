const BRIDGE_URL = "http://127.0.0.1:8974/track";

function checkTrack() {
  const isPlaying = navigator.mediaSession?.playbackState === "playing";

  // YouTube Music player bar DOM selectors
  const titleEl = document.querySelector("ytmusic-player-bar .title") || 
                  document.querySelector(".ytmusic-player-bar.title");

  const artistEl = document.querySelector("ytmusic-player-bar .byline a") || 
                   document.querySelector("ytmusic-player-bar .subtitle a");

  const title = titleEl ? titleEl.textContent.trim() : (navigator.mediaSession?.metadata?.title || "");
  const artist = artistEl ? artistEl.textContent.trim() : (navigator.mediaSession?.metadata?.artist || "");

  const status = (isPlaying && title) ? "playing" : "stopped";

  fetch(BRIDGE_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status, title, artist })
  }).catch(() => {});
}

// Release LCD immediately when the tab is closed
window.addEventListener("beforeunload", () => {
  navigator.sendBeacon(BRIDGE_URL, JSON.stringify({ status: "stopped" }));
});

// Periodic track polling
setInterval(checkTrack, 1000);