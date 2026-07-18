from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


AUDIO_FORMATS = ("mp3", "m4a", "wav", "flac", "opus")
VIDEO_FORMATS = ("mp4", "webm")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ytdl",
        description="Download a YouTube video or extract its audio.",
        epilog="Only download content you have permission to use.",
    )
    parser.add_argument("url", nargs="?", help="YouTube video URL (omit it to open guided mode)")
    parser.add_argument(
        "-f",
        "--format",
        choices=("best", *VIDEO_FORMATS, *AUDIO_FORMATS),
        default="mp4",
        help="output format (default: mp4)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path.cwd(),
        metavar="DIR",
        help="download directory (default: current directory)",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        choices=(360, 480, 720, 1080, 1440, 2160),
        help="maximum video height; ignored for audio formats",
    )
    parser.add_argument(
        "--audio-quality",
        choices=("0", "2", "5", "7", "9"),
        default="0",
        help="FFmpeg VBR quality for lossy audio: 0 is best, 9 is smallest (default: 0)",
    )
    parser.add_argument(
        "--playlist",
        action="store_true",
        help="download the whole playlist instead of only the referenced video",
    )
    parser.add_argument(
        "--subtitles",
        action="store_true",
        help="download available subtitles and automatic captions",
    )
    return parser


def _video_selector(container: str, height: int | None) -> str:
    height_filter = f"[height<={height}]" if height else ""
    audio_extension = "m4a" if container == "mp4" else "webm"
    # Prefer separate high-quality streams, with a combined stream as fallback.
    return (
        f"bestvideo{height_filter}[ext={container}]+bestaudio[ext={audio_extension}]/"
        f"bestvideo{height_filter}+bestaudio/best{height_filter}/best"
    )


def make_options(args: argparse.Namespace) -> dict:
    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)

    if args.playlist:
        template = str(output / "%(playlist_title)s" / "%(playlist_index)03d - %(title)s.%(ext)s")
    else:
        template = str(output / "%(title)s.%(ext)s")

    options: dict = {
        "outtmpl": template,
        "noplaylist": not args.playlist,
        "windowsfilenames": False,
        "restrictfilenames": False,
        "continuedl": True,
        "overwrites": False,
    }

    if args.subtitles:
        options.update({"writesubtitles": True, "writeautomaticsub": True, "subtitleslangs": ["all"]})

    if args.format in AUDIO_FORMATS:
        options["format"] = "bestaudio/best"
        options["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": args.format,
                "preferredquality": args.audio_quality,
            }
        ]
    elif args.format in VIDEO_FORMATS:
        options["format"] = _video_selector(args.format, args.quality)
        options["merge_output_format"] = args.format
    else:
        options["format"] = _video_selector("mp4", args.quality)

    return options


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.url is None:
        from youtube_downloader.ui import guided_arguments

        args = guided_arguments(args, AUDIO_FORMATS, VIDEO_FORMATS)

    if args.format in (*AUDIO_FORMATS, *VIDEO_FORMATS) and shutil.which("ffmpeg") is None:
        parser.error("FFmpeg is required for conversion and merging. Install it with: sudo apt install ffmpeg")

    try:
        from yt_dlp import YoutubeDL
        from yt_dlp.utils import DownloadError
    except ImportError:
        print("error: yt-dlp is not installed; reinstall this program with pipx", file=sys.stderr)
        return 2

    try:
        with YoutubeDL(make_options(args)) as downloader:
            result = downloader.download([args.url])
    except (DownloadError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    success = result == 0
    if success:
        try:
            from youtube_downloader.ui import print_success
            print_success(args.output)
        except ImportError:
            pass
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())

