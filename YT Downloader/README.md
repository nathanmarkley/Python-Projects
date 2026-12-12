# YouTube Video Downloader

A simple desktop app for downloading YouTube videos, built with Python, Tkinter and [yt-dlp](https://github.com/yt-dlp/yt-dlp). Paste a link, pick a quality and a folder, and click **DOWNLOAD**.

Works on **macOS** and **Windows**.

## Features

- Quality options:
  - **Best quality (MP4, merged)**: highest-resolution H.264 video plus the best audio, merged into one MP4 (usually up to 1080p)
  - **Single file, no merging**: one file with video and audio together (up to about 720p, no ffmpeg needed)
  - **Audio only (M4A)**
  - **Video only, no sound (MP4)**
- Live progress bar and color-coded status messages
- The window stays responsive while downloading
- Press **Enter** in the link box to start a download
- Playlist links download just the one video, not the whole playlist

## Requirements

| Tool | Why it's needed |
|---|---|
| Python 3.10 or newer (from [python.org](https://www.python.org/downloads/)) | Runs the app; includes Tkinter |
| yt-dlp | Does the downloading |
| Deno | JavaScript runtime that yt-dlp now needs for YouTube |
| ffmpeg | Merges video and audio (only for "Best quality") |
| certifi | Fixes SSL certificate errors on macOS |

## Download the app

1. **Choose a folder on your computer to keep the app in**, for example your `Documents` folder. Avoid `Downloads` or the Desktop if you tidy those often, because the app needs to stay in one place.
2. Get the files, either way:
   - **Download ZIP:** on this repository's GitHub page, click the green **Code** button, then **Download ZIP**. Unzip it and move the downloader folder into the folder you chose.
   - **Git:** open Terminal (Mac) or Command Prompt (Windows), go to the folder you chose, and run `git clone` with this repository's URL.
3. Remember where the downloader folder is (the one containing `youtubedownloader.py` and this README). You'll go there each time you run the app.

## Setup on macOS

1. Install **Python** from [python.org](https://www.python.org/downloads/).

2. Install **Homebrew** if you don't have it (see [brew.sh](https://brew.sh)):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
   On Apple Silicon Macs, run the "Next steps" lines the installer shows at the end, then open a new Terminal window.

3. Install **Deno** and **ffmpeg**:
   ```bash
   brew install deno ffmpeg
   ```

4. Install the **Python packages**:
   ```bash
   python3 -m pip install -U "yt-dlp[default]" certifi
   ```

5. **Run the app.** First go to the downloader folder, then start it:
   ```bash
   cd ~/Documents/YouTube-Downloader
   python3 youtubedownloader.py
   ```
   Replace `~/Documents/YouTube-Downloader` with where you put the folder.
   **Shortcut:** type `cd ` (with a space), drag the downloader folder from Finder into the Terminal window, and press Return. Terminal fills in the path for you.

## Setup on Windows

1. Install **Python** from [python.org](https://www.python.org/downloads/). During setup, check **"Add python.exe to PATH"**.

2. Open **Command Prompt** or **PowerShell** and install **Deno** and **ffmpeg** with winget:
   ```powershell
   winget install DenoLand.Deno
   winget install Gyan.FFmpeg
   ```
   Close and reopen the terminal afterwards so Windows picks up the new tools.

3. Install the **Python packages**:
   ```powershell
   py -m pip install -U "yt-dlp[default]" certifi
   ```

4. **Run the app.** First go to the downloader folder, then start it:
   ```powershell
   cd "$HOME\Documents\YouTube-Downloader"
   py youtubedownloader.py
   ```
   Replace the path with where you put the folder.
   **Shortcut:** open the downloader folder in File Explorer, click the address bar, type `cmd` and press Enter. A Command Prompt opens already in that folder, so you can just run `py youtubedownloader.py`.

## How to use

1. Paste a YouTube link into the white box.
2. Choose a **Quality** from the dropdown.
3. Click **Select** and choose the folder on your computer where the downloaded video should be saved (for example `Downloads`, `Movies` or `Videos`). The folder you pick is shown in the app; it stays selected until you close the app.
4. Click **DOWNLOAD** (or press Enter).
5. Watch the progress bar. For "Best quality" it fills twice (video, then audio) and then merges.
6. When the status turns green, your file is in the folder you picked.

## Troubleshooting

| Problem | Fix |
|---|---|
| `can't open file ... youtubedownloader.py` / `No such file or directory` | You're not in the downloader folder. `cd` into it first (see "Run the app"). |
| `No module named 'yt_dlp'` | Run the pip install step again, using the same Python you start the app with. |
| `CERTIFICATE_VERIFY_FAILED` (macOS) | Run `python3 -m pip install certifi`, or open `/Applications/Python 3.x/Install Certificates.command`. |
| "Best quality needs ffmpeg" | Install ffmpeg (step 3 on macOS, step 2 on Windows), or choose "Single file, no merging". |
| Downloads suddenly stop working | YouTube changes often. Update yt-dlp: `python3 -m pip install -U "yt-dlp[default]"` (Windows: `py -m pip ...`). |
| Warning about "No supported JavaScript runtime" | Deno isn't installed or isn't on PATH. Install it and reopen your terminal. |
| `brew: command not found` (macOS) | Homebrew isn't installed, or the "Next steps" PATH lines weren't run. |

## Note

Only download videos you own or have permission to use, and follow YouTube's Terms of Service.