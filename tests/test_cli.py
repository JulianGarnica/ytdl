import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from youtube_downloader.cli import build_parser, make_options


def arguments(directory: Path, **overrides) -> Namespace:
    values = {
        "url": "https://www.youtube.com/watch?v=example",
        "format": "mp4",
        "output": directory,
        "quality": None,
        "audio_quality": "0",
        "playlist": False,
        "subtitles": False,
    }
    values.update(overrides)
    return Namespace(**values)


class OptionsTests(unittest.TestCase):
    def test_url_is_optional_for_guided_mode(self):
        args = build_parser().parse_args([])
        self.assertIsNone(args.url)

    def test_mp3_uses_audio_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            options = make_options(arguments(Path(directory), format="mp3", audio_quality="2"))
        self.assertEqual(options["format"], "bestaudio/best")
        self.assertEqual(options["postprocessors"][0]["preferredcodec"], "mp3")
        self.assertEqual(options["postprocessors"][0]["preferredquality"], "2")

    def test_video_quality_limits_height(self):
        with tempfile.TemporaryDirectory() as directory:
            options = make_options(arguments(Path(directory), format="webm", quality=720))
        self.assertIn("height<=720", options["format"])
        self.assertEqual(options["merge_output_format"], "webm")

    def test_playlist_gets_numbered_subdirectory(self):
        with tempfile.TemporaryDirectory() as directory:
            options = make_options(arguments(Path(directory), playlist=True))
        self.assertFalse(options["noplaylist"])
        self.assertIn("%(playlist_title)s", options["outtmpl"])
        self.assertIn("%(playlist_index)03d", options["outtmpl"])


if __name__ == "__main__":
    unittest.main()

