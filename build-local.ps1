$ErrorActionPreference = 'Stop'
py -3.11 -m pip install -r requirements.txt
py -3.11 -m PyInstaller --noconfirm --clean --onefile --windowed --name JBDownloadManager --collect-all yt_dlp --collect-all imageio_ffmpeg app.py
if (-not (Get-Command ISCC.exe -ErrorAction SilentlyContinue)) {
  $iscc = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
} else { $iscc = 'ISCC.exe' }
& $iscc 'installer\JBDownloadManager.iss'
Write-Host 'Installer created under installer\Output'
