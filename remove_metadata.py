#!/usr/bin/env python3

"""
Media Metadata Cleaner

Recursively removes common metadata from supported photos and videos
using ExifTool and FFmpeg.

Original files are never modified. Cleaned files are written to a
separate output directory while preserving the input directory structure.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional


# ============================================================
# Supported formats
# ============================================================

PHOTO_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".tif",
    ".tiff",
    ".heic",
    ".heif",
    ".avif",
    ".dng",
    ".raw",
    ".cr2",
    ".nef",
    ".arw",
}

VIDEO_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".m4v",
    ".mkv",
    ".avi",
    ".webm",
    ".mts",
    ".m2ts",
    ".3gp",
    ".wmv",
}


# ============================================================
# Tool discovery
# ============================================================

def find_executable(
    name: str,
    explicit_path: Optional[Path] = None,
) -> Path:
    """
    Find an external executable.

    Priority:
    1. Explicit path supplied by the user.
    2. Executable available on PATH.
    """

    if explicit_path is not None:
        path = explicit_path.expanduser().resolve()

        if path.is_file():
            return path

        raise FileNotFoundError(
            f"{name} was not found at:\n{path}"
        )

    executable = shutil.which(name)

    if executable:
        return Path(executable).resolve()

    raise FileNotFoundError(
        f"{name} was not found.\n\n"
        f"Install {name} and make sure it is available on PATH, "
        f"or provide its location using --{name.lower()}."
    )


def check_tools(
    exiftool_path: Optional[Path],
    ffmpeg_path: Optional[Path],
) -> tuple[Path, Path]:

    exiftool_names = ["exiftool"]

    if sys.platform == "win32":
        exiftool_names.insert(0, "exiftool.exe")

    exiftool = None

    if exiftool_path:
        exiftool = find_executable(
            "ExifTool",
            exiftool_path,
        )
    else:
        for name in exiftool_names:
            try:
                exiftool = find_executable(name)
                break
            except FileNotFoundError:
                continue

        if exiftool is None:
            raise FileNotFoundError(
                "ExifTool was not found.\n\n"
                "Install ExifTool and add it to PATH, or use:\n"
                "  --exiftool PATH"
            )

    ffmpeg = find_executable(
        "FFmpeg",
        ffmpeg_path,
    )

    return exiftool, ffmpeg


# ============================================================
# Media type
# ============================================================

def media_type(path: Path) -> Optional[str]:
    """
    Return 'photo', 'video', or None.
    """

    extension = path.suffix.lower()

    if extension in PHOTO_EXTENSIONS:
        return "photo"

    if extension in VIDEO_EXTENSIONS:
        return "video"

    return None


# ============================================================
# Photo cleaning
# ============================================================

def clean_photo(
    src: Path,
    dst: Path,
    exiftool: Path,
) -> None:
    """
    Remove metadata from a photo while preserving the ICC profile.

    The source file is never modified.
    """

    dst.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [
        str(exiftool),

        # Remove metadata.
        "-all=",

        # Preserve the ICC color profile.
        "-tagsFromFile",
        str(src),
        "-ICC_Profile",

        # Write to a new file.
        "-o",
        str(dst),

        str(src),
    ]

    subprocess.run(
        command,
        check=True,
    )


# ============================================================
# Video cleaning
# ============================================================

def clean_video(
    src: Path,
    dst: Path,
    ffmpeg: Path,
) -> None:
    """
    Remove container metadata and chapters from a video.

    Streams are copied without re-encoding.
    """

    dst.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [
        str(ffmpeg),

        "-hide_banner",
        "-loglevel",
        "error",

        "-i",
        str(src),

        # Keep all streams.
        "-map",
        "0",

        # Remove container metadata.
        "-map_metadata",
        "-1",

        # Remove chapters.
        "-map_chapters",
        "-1",

        # Do not re-encode.
        "-c",
        "copy",

        # Do not overwrite an existing output.
        "-n",

        str(dst),
    ]

    subprocess.run(
        command,
        check=True,
    )


# ============================================================
# Processing
# ============================================================

def process_file(
    src: Path,
    dst: Path,
    kind: str,
    exiftool: Path,
    ffmpeg: Path,
) -> None:

    if kind == "photo":
        clean_photo(
            src,
            dst,
            exiftool,
        )

    elif kind == "video":
        clean_video(
            src,
            dst,
            ffmpeg,
        )

    else:
        raise ValueError(
            f"Unsupported media type: {kind}"
        )


# ============================================================
# CLI
# ============================================================

def build_parser() -> argparse.ArgumentParser:

    parser = argparse.ArgumentParser(
        description=(
            "Recursively remove common metadata from photos "
            "and videos without modifying the originals."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Input folder containing media files.",
    )

    parser.add_argument(
        "output",
        type=Path,
        help="Output folder for cleaned media.",
    )

    parser.add_argument(
        "--exiftool",
        type=Path,
        default=None,
        help="Path to the ExifTool executable.",
    )

    parser.add_argument(
        "--ffmpeg",
        type=Path,
        default=None,
        help="Path to the FFmpeg executable.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be processed without creating files.",
    )

    parser.add_argument(
        "--photos-only",
        action="store_true",
        help="Process photos only.",
    )

    parser.add_argument(
        "--videos-only",
        action="store_true",
        help="Process videos only.",
    )

    return parser


# ============================================================
# Main
# ============================================================

def main() -> int:

    parser = build_parser()
    args = parser.parse_args()

    if args.photos_only and args.videos_only:
        parser.error(
            "--photos-only and --videos-only cannot be used together."
        )

    input_dir = args.input.expanduser().resolve()
    output_dir = args.output.expanduser().resolve()

    if not input_dir.is_dir():
        print(
            f"Error: input directory does not exist:\n{input_dir}",
            file=sys.stderr,
        )
        return 1

    # Prevent accidentally placing output inside input.
    try:
        output_dir.relative_to(input_dir)
        output_inside_input = True
    except ValueError:
        output_inside_input = False

    if output_inside_input:
        print(
            "Error: output directory must not be inside "
            "the input directory.",
            file=sys.stderr,
        )
        return 1

    # Tool discovery is unnecessary for dry-run.
    if args.dry_run:
        exiftool = Path("exiftool")
        ffmpeg = Path("ffmpeg")
    else:
        try:
            exiftool, ffmpeg = check_tools(
                args.exiftool,
                args.ffmpeg,
            )
        except FileNotFoundError as error:
            print(
                f"Error: {error}",
                file=sys.stderr,
            )
            return 1

        print(f"ExifTool : {exiftool}")
        print(f"FFmpeg   : {ffmpeg}")
        print()

    files = []

    for src in input_dir.rglob("*"):

        if not src.is_file():
            continue

        kind = media_type(src)

        if kind is None:
            continue

        if args.photos_only and kind != "photo":
            continue

        if args.videos_only and kind != "video":
            continue

        relative = src.relative_to(input_dir)
        dst = output_dir / relative

        files.append(
            (src, dst, kind, relative)
        )

    if not files:
        print("No supported media files found.")
        return 0

    print(f"Found {len(files)} media file(s).")
    print()

    if args.dry_run:

        for _, _, kind, relative in files:
            label = "PHOTO" if kind == "photo" else "VIDEO"
            print(f"[{label}] {relative}")

        print()
        print(
            f"Dry run complete. "
            f"{len(files)} file(s) would be processed."
        )

        return 0

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    processed = 0
    failed = 0
    skipped = 0

    for src, dst, kind, relative in files:

        label = "PHOTO" if kind == "photo" else "VIDEO"

        # Never overwrite an existing output.
        if dst.exists():
            skipped += 1

            print(
                f"[SKIP]  {relative} "
                f"(output already exists)"
            )

            continue

        print(f"[{label}] {relative}")

        try:
            process_file(
                src,
                dst,
                kind,
                exiftool,
                ffmpeg,
            )

            processed += 1

        except subprocess.CalledProcessError as error:

            failed += 1

            print(
                f"[ERROR] {relative} "
                f"(exit code {error.returncode})",
                file=sys.stderr,
            )

            # Remove a partially-created file if one exists.
            if dst.exists():
                try:
                    dst.unlink()
                except OSError:
                    pass

        except OSError as error:

            failed += 1

            print(
                f"[ERROR] {relative}: {error}",
                file=sys.stderr,
            )

            if dst.exists():
                try:
                    dst.unlink()
                except OSError:
                    pass

    print()
    print("=" * 60)
    print("Finished")
    print("=" * 60)
    print(f"Found     : {len(files)}")
    print(f"Processed : {processed}")
    print(f"Skipped   : {skipped}")
    print(f"Failed    : {failed}")
    print(f"Output    : {output_dir}")
    print("=" * 60)

    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())