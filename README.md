# Simple YouTube Downloader

A small Linux terminal program built on `yt-dlp`. It downloads video as MP4 or
WebM, or extracts audio as MP3, M4A, WAV, FLAC, or Opus.

Only download videos you own or have permission to download. You are responsible
for following YouTube's terms and applicable copyright law.

## Install on Linux

Install Python, FFmpeg, and pipx on Ubuntu/Debian:

```bash
sudo apt update
sudo apt install python3 pipx ffmpeg
pipx ensurepath
```

Open a new terminal, enter this project directory, and install the command:

```bash
pipx install .
```

If it was already installed from this folder, update it with:

```bash
pipx install --force .
```

## Quick start

From the project directory, install and launch the program:

```bash
pipx install --force .
ytdl
```

Then follow the prompts:

1. Paste a YouTube video URL.
2. Choose a format number, such as `1` for MP4 or `2` for MP3.
3. For video, choose the maximum quality.
4. Press Enter to use the suggested `~/Videos` or `~/Music` folder.
5. Choose whether to download a playlist or subtitles.
6. Confirm with `y` to start.

For example, to download audio without opening the menu:

```bash
ytdl -f mp3 -o ~/Music "https://www.youtube.com/watch?v=VIDEO_ID"
```

The completed file will be saved in `~/Music` using the video title as its
filename.

## More examples

The one-line command mode is useful for scripts and repeated downloads:

```bash
# MP4 video (the default)
ytdl "https://www.youtube.com/watch?v=VIDEO_ID"

# MP3 audio
ytdl -f mp3 "https://www.youtube.com/watch?v=VIDEO_ID"

# WebM video, no higher than 720p, saved in ~/Videos
ytdl -f webm -q 720 -o ~/Videos "URL"

# Entire playlist as numbered MP3 files
ytdl --playlist -f mp3 -o ~/Music "PLAYLIST_URL"

# Show every option
ytdl --help
```

Supported formats are `best`, `mp4`, `webm`, `mp3`, `m4a`, `wav`, `flac`, and
`opus`. Downloads resume when possible and existing completed files are not
overwritten.

YouTube changes frequently. Keep the extractor current with:

```bash
pipx upgrade simple-youtube-downloader
```

## Development

Run the dependency-free unit tests from the project directory:

```bash
python3 -m unittest discover -v
```
