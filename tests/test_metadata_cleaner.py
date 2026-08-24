import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import remove_metadata


class TestMediaType(unittest.TestCase):
    def test_photo_extensions(self):
        for extension in remove_metadata.PHOTO_EXTENSIONS:
            with self.subTest(extension=extension):
                self.assertEqual(
                    remove_metadata.media_type(Path(f"test{extension}")),
                    "photo",
                )

    def test_video_extensions(self):
        for extension in remove_metadata.VIDEO_EXTENSIONS:
            with self.subTest(extension=extension):
                self.assertEqual(
                    remove_metadata.media_type(Path(f"test{extension}")),
                    "video",
                )

    def test_case_insensitive_extensions(self):
        self.assertEqual(
            remove_metadata.media_type(Path("photo.JPG")),
            "photo",
        )
        self.assertEqual(
            remove_metadata.media_type(Path("video.MP4")),
            "video",
        )

    def test_unsupported_extension(self):
        self.assertIsNone(
            remove_metadata.media_type(Path("document.pdf"))
        )


class TestCleanPhoto(unittest.TestCase):
    @patch("remove_metadata.subprocess.run")
    def test_clean_photo_command(self, mock_run):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)

            source = temp / "photo.jpg"
            output = temp / "cleaned" / "photo.jpg"
            exiftool = Path("/usr/bin/exiftool")

            source.touch()

            remove_metadata.clean_photo(
                source,
                output,
                exiftool,
            )

            mock_run.assert_called_once()

            command = mock_run.call_args.args[0]

            self.assertIn("-all=", command)
            self.assertIn("-ICC_Profile", command)
            self.assertIn("-o", command)
            self.assertIn(str(source), command)
            self.assertIn(str(output), command)

            self.assertTrue(output.parent.exists())


class TestCleanVideo(unittest.TestCase):
    @patch("remove_metadata.subprocess.run")
    def test_clean_video_command(self, mock_run):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)

            source = temp / "video.mp4"
            output = temp / "cleaned" / "video.mp4"
            ffmpeg = Path("/usr/bin/ffmpeg")

            source.touch()

            remove_metadata.clean_video(
                source,
                output,
                ffmpeg,
            )

            mock_run.assert_called_once()

            command = mock_run.call_args.args[0]

            self.assertIn("-map", command)
            self.assertIn("0", command)
            self.assertIn("-map_metadata", command)
            self.assertIn("-1", command)
            self.assertIn("-map_chapters", command)
            self.assertIn("-1", command)
            self.assertIn("-c", command)
            self.assertIn("copy", command)
            self.assertIn("-n", command)

            self.assertTrue(output.parent.exists())


class TestArgumentParser(unittest.TestCase):
    def test_required_arguments(self):
        parser = remove_metadata.build_parser()

        args = parser.parse_args(
            ["input", "output"]
        )

        self.assertEqual(args.input, Path("input"))
        self.assertEqual(args.output, Path("output"))
        self.assertFalse(args.dry_run)
        self.assertFalse(args.photos_only)
        self.assertFalse(args.videos_only)

    def test_optional_arguments(self):
        parser = remove_metadata.build_parser()

        args = parser.parse_args(
            [
                "input",
                "output",
                "--dry-run",
                "--photos-only",
                "--exiftool",
                "/custom/exiftool",
                "--ffmpeg",
                "/custom/ffmpeg",
            ]
        )

        self.assertTrue(args.dry_run)
        self.assertTrue(args.photos_only)
        self.assertFalse(args.videos_only)
        self.assertEqual(
            args.exiftool,
            Path("/custom/exiftool"),
        )
        self.assertEqual(
            args.ffmpeg,
            Path("/custom/ffmpeg"),
        )


class TestMainValidation(unittest.TestCase):
    @patch("remove_metadata.check_tools")
    def test_input_directory_must_exist(self, mock_check_tools):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)

            missing_input = temp / "does-not-exist"
            output = temp / "output"

            with patch(
                "sys.argv",
                [
                    "remove_metadata.py",
                    str(missing_input),
                    str(output),
                ],
            ):
                result = remove_metadata.main()

            self.assertEqual(result, 1)
            mock_check_tools.assert_not_called()

    @patch("remove_metadata.check_tools")
    def test_output_cannot_be_inside_input(self, mock_check_tools):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)

            input_dir = temp / "input"
            output_dir = input_dir / "cleaned"

            input_dir.mkdir()

            with patch(
                "sys.argv",
                [
                    "remove_metadata.py",
                    str(input_dir),
                    str(output_dir),
                ],
            ):
                result = remove_metadata.main()

            self.assertEqual(result, 1)
            mock_check_tools.assert_not_called()

    def test_photos_only_and_videos_only_cannot_be_combined(self):
        with patch(
            "sys.argv",
            [
                "remove_metadata.py",
                "input",
                "output",
                "--photos-only",
                "--videos-only",
            ]
        ):
            with self.assertRaises(SystemExit):
                remove_metadata.main()


if __name__ == "__main__":
    unittest.main()