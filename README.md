# JB DOWNLOAD MANAGER — initial development build

Windows desktop download manager with a local browser bridge and extensions for Chromium browsers (Chrome/Edge) and Firefox-based browsers (Firefox/Tor Browser).

## Build the Windows installer
1. Push this folder to a GitHub repository.
2. Open **Actions → Build JB Download Manager for Windows → Run workflow**.
3. Download the `JB-Download-Manager-Windows-Installer` artifact.

The workflow builds the EXE and wraps it with Inno Setup.

## Run from source
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Install browser extensions
- Chrome / Edge: open `chrome://extensions` or `edge://extensions`, enable Developer mode, choose **Load unpacked**, and select `extensions/chromium`.
- Firefox: open `about:debugging#/runtime/this-firefox`, choose **Load Temporary Add-on**, and select `extensions/firefox/manifest.json`.
- Tor Browser: use the Firefox extension package via `about:debugging`; Tor may require temporary add-on loading and the extension may need to be reloaded after restarting Tor Browser.

Keep JB Download Manager running for browser integration. The local bridge listens only on `127.0.0.1:8765`.

## Important limitations in this first build
- The floating button is shown on pages where a standard HTML video element is detected. Some sites use protected playback, DRM, or custom players and may not expose a downloadable stream.
- YouTube and other sites can change their delivery systems; keep yt-dlp updated. Only download content you own or are authorized to download, and respect site terms and copyright.
- MP3 conversion requires FFmpeg. The build bundles imageio-ffmpeg support; validate conversion on the target Windows machine.
- The current pause/resume controls use yt-dlp's partial-file continuation. A pause request is cooperative and may take a moment to take effect.
- Browser extension packages are unpacked development builds, not store-signed releases. Firefox/Tor temporary installation is not persistent across all configurations.
