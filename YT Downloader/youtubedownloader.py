import os
import sys
import shutil
import threading
from tkinter import *
from tkinter import filedialog, ttk

# macOS only: make sure Homebrew tools (ffmpeg, deno) can be found even if
# the app isn't launched from a Terminal that has them on PATH
if sys.platform == "darwin":
    for folder in ("/opt/homebrew/bin", "/usr/local/bin"):
        if folder not in os.environ.get("PATH", "").split(os.pathsep):
            os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + folder

# Fix for macOS "CERTIFICATE_VERIFY_FAILED"
try:
    import certifi
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())
except ImportError:
    pass

import yt_dlp


# Colors
BG = "#1e2230"          # window background
TEXT = "#f2f4f8"        # main text
MUTED = "#c3cad9"       # status text
ACCENT = "#3b82f6"      # buttons + progress bar
ACCENT_HOVER = "#2563eb"
ENTRY_BG = "#ffffff"    # link box
ENTRY_TEXT = "#111111"
SUCCESS = "#4ade80"
ERROR = "#f87171"

# Quality choices -> yt-dlp format settings
# "needs_ffmpeg" = yt-dlp has to merge separate video + audio
QUALITY_OPTIONS = {
    "Best quality (MP4, merged)": {
        "format": "bv*+ba/b",
        # Prefer H.264 video + AAC audio so it plays in QuickTime / edits easily
        "format_sort": ["vcodec:h264", "res", "acodec:m4a"],
        "merge_output_format": "mp4",
        "needs_ffmpeg": True,
    },
    "Single file, no merging (720p max)": {
        "format": "b[ext=mp4]/b",
        "needs_ffmpeg": False,
    },
    "Audio only (M4A)": {
        "format": "ba[ext=m4a]/ba",
        "needs_ffmpeg": False,
    },
    "Video only, no sound (MP4)": {
        "format": "bv*[ext=mp4]/bv*",
        "format_sort": ["vcodec:h264", "res"],
        "needs_ffmpeg": False,
    },
}

# Holds the chosen folder
save_path = ""


# Functions
# Allows user to select a path from the explorer
def select_path():
    global save_path
    path = filedialog.askdirectory()
    if path:
        save_path = path
        path_label.config(text=path)


# Thread-safe UI helpers — Tkinter must only be touched from the main thread
def set_status(text, color=MUTED):
    screen.after(0, lambda: status_label.config(text=text, fg=color))


def set_progress(percent):
    def apply():
        progress_bar['value'] = percent
        progress_label.config(text=f"{percent:.0f}%")
    screen.after(0, apply)


def set_busy(busy):
    def apply():
        state = DISABLED if busy else NORMAL
        download_btn.config(state=state)
        select_btn.config(state=state)
        quality_menu.config(state=DISABLED if busy else "readonly")
    screen.after(0, apply)


# Called by yt-dlp as the download runs (on the worker thread)
def on_progress(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            set_progress(d.get("downloaded_bytes", 0) / total * 100)
    elif d["status"] == "finished":
        set_progress(100)


# Called when yt-dlp starts merging / converting
def on_postprocess(d):
    if d["status"] == "started" and d.get("postprocessor") == "Merger":
        set_status("Merging video and audio...")


# Downloads the video from the link the user gave and saves it
def Download():
    youtubeURL = ytLinkField.get().strip()

    if not youtubeURL:
        status_label.config(text="Please paste a YouTube link first", fg=ERROR)
        return
    if not save_path:
        status_label.config(text="Please select a save folder first", fg=ERROR)
        return

    choice = QUALITY_OPTIONS[quality_var.get()]
    if choice["needs_ffmpeg"] and not shutil.which("ffmpeg"):
        status_label.config(text="Best quality needs ffmpeg. Run: brew install ffmpeg "
                                 "(or pick 'Single file, no merging').", fg=ERROR)
        return

    options = {
        "format": choice["format"],
        "outtmpl": os.path.join(save_path, "%(title)s.%(ext)s"),
        "noplaylist": True,          # a link with &list= only grabs that one video
        "progress_hooks": [on_progress],
        "postprocessor_hooks": [on_postprocess],
        "quiet": True,
        "no_warnings": False,        # warnings still print in Terminal
    }
    if "format_sort" in choice:
        options["format_sort"] = choice["format_sort"]
    if "merge_output_format" in choice:
        options["merge_output_format"] = choice["merge_output_format"]

    def run():
        set_busy(True)
        set_progress(0)
        try:
            set_status("Fetching video info...")
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(youtubeURL, download=False)
                set_status(f"Downloading: {info.get('title', 'video')}")
                ydl.download([youtubeURL])
            set_progress(100)
            set_status("Download complete! Paste another link to keep going.", SUCCESS)
        except Exception as e:
            message = str(e).replace("ERROR: ", "")
            set_status(f"Download failed: {message}", ERROR)
            print(e)
        finally:
            set_busy(False)

    # Run on a background thread so the window stays responsive
    threading.Thread(target=run, daemon=True).start()


# GUI
screen = Tk()
screen.title("YouTube Video Downloader")
screen.configure(bg=BG)

# ttk "clam" theme lets us color buttons, the dropdown and the progress bar on macOS
style = ttk.Style()
style.theme_use("clam")
style.configure("Accent.TButton", font=("Arial", 15, "bold"), foreground="white",
                background=ACCENT, borderwidth=0, padding=(18, 8))
style.map("Accent.TButton",
          background=[("disabled", "#4b5563"), ("active", ACCENT_HOVER)],
          foreground=[("disabled", "#9ca3af")])
style.configure("Small.TButton", font=("Arial", 13), foreground="white",
                background="#374151", borderwidth=0, padding=(14, 5))
style.map("Small.TButton",
          background=[("disabled", "#4b5563"), ("active", "#4b5563")])
style.configure("Accent.Horizontal.TProgressbar", troughcolor="#374151",
                background=ACCENT, bordercolor=BG, lightcolor=ACCENT, darkcolor=ACCENT)
style.configure("Quality.TCombobox", fieldbackground=ENTRY_BG, background=ENTRY_BG,
                foreground=ENTRY_TEXT, arrowcolor=ENTRY_TEXT, padding=4)
style.map("Quality.TCombobox", fieldbackground=[("readonly", ENTRY_BG)],
          foreground=[("readonly", ENTRY_TEXT)])

canvas = Canvas(screen, width=500, height=640, bg=BG, highlightthickness=0)
canvas.pack()

title_label = Label(screen, text="YouTube Video Downloader", font='arial 18 bold',
                    bg=BG, fg=TEXT)

# YT URL field — white box with dark text and a blue focus ring
ytLinkLabel = Label(screen, text="Paste YouTube link here: ", font='arial 15 bold',
                    bg=BG, fg=TEXT)
ytLinkField = Entry(screen, width=40, font='arial 14', bg=ENTRY_BG, fg=ENTRY_TEXT,
                    insertbackground=ENTRY_TEXT, relief=FLAT,
                    highlightthickness=2, highlightbackground="#6b7280",
                    highlightcolor=ACCENT)

# Quality dropdown
quality_label = Label(screen, text="Quality:", font='arial 13 bold', bg=BG, fg=TEXT)
quality_var = StringVar(value=list(QUALITY_OPTIONS)[0])
quality_menu = ttk.Combobox(screen, textvariable=quality_var, values=list(QUALITY_OPTIONS),
                            state="readonly", width=32, font=("Arial", 13),
                            style="Quality.TCombobox")

# Select Path for saving video file (wraplength keeps long paths on-screen)
path_label = Label(screen, text="Select path to save video to",
                   font='arial 15 bold', wraplength=460, bg=BG, fg=TEXT)
select_btn = ttk.Button(screen, text="Select", style="Small.TButton", command=select_path)

# Download btn
download_btn = ttk.Button(screen, text="DOWNLOAD", style="Accent.TButton", command=Download)

# Progress bar + percent label + status line
progress_bar = ttk.Progressbar(screen, length=300, mode='determinate', maximum=100,
                               style="Accent.Horizontal.TProgressbar")
progress_label = Label(screen, text="0%", font='arial 12 bold', bg=BG, fg=TEXT)
status_label = Label(screen, text="", font='arial 12', wraplength=460, bg=BG, fg=MUTED)

# Pressing Enter in the link box starts the download
ytLinkField.bind("<Return>", lambda e: Download())

# Add widgets to window
canvas.create_window(250, 70, window=title_label)
canvas.create_window(250, 150, window=ytLinkLabel)
canvas.create_window(250, 195, window=ytLinkField)
canvas.create_window(250, 250, window=quality_label)
canvas.create_window(250, 282, window=quality_menu)
canvas.create_window(250, 340, window=path_label)
canvas.create_window(250, 385, window=select_btn)
canvas.create_window(250, 450, window=download_btn)
canvas.create_window(250, 510, window=progress_bar)
canvas.create_window(250, 540, window=progress_label)
canvas.create_window(250, 590, window=status_label)

screen.mainloop()