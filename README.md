# Media Metadata Cleaner

[![Tests](https://github.com/krishiv8190/media-metadata-cleaner/actions/workflows/tests.yml/badge.svg)](https://github.com/krishiv8190/media-metadata-cleaner/actions/workflows/tests.yml)
[![Latest Release](https://img.shields.io/github/v/release/krishiv8190/media-metadata-cleaner)](https://github.com/krishiv8190/media-metadata-cleaner/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A lightweight Python CLI tool for removing common metadata from photos and videos using **ExifTool** and **FFmpeg**.

The original files are never modified. Cleaned files are written to a separate output directory while preserving the original folder structure.

> 🔒 Built with privacy in mind. Useful for preparing photos and videos for sharing, publishing, or archiving.

## How It Works

```text
                 INPUT
                   │
                   ▼
        ┌─────────────────────┐
        │  Media Metadata     │
        │      Cleaner        │
        │                     │
        │  ExifTool + FFmpeg  │
        └──────────┬──────────┘
                   │
                   ▼
                 OUTPUT

        Original files untouched
        Folder structure preserved
```

## Features

- 📸 Supports common photo formats
- 🎥 Supports common video formats
- 🔒 Original files are never modified
- 📁 Recursively processes nested directories
- 🗂️ Preserves the input directory structure
- 🧹 Removes common photo metadata using ExifTool
- 🎬 Removes video container metadata and chapters using FFmpeg
- ⚡ Videos are processed without re-encoding
- 🔍 Dry-run mode to preview files before processing
- 📷 Process photos only
- 🎥 Process videos only
- ⏭️ Skips files that already exist in the output directory
- 🛡️ Prevents the output directory from being placed inside the input directory
- 🤖 Automated tests with GitHub Actions

## Supported Formats

### Photos

- JPG / JPEG
- PNG
- WebP
- TIFF
- HEIC / HEIF
- AVIF
- DNG
- RAW
- CR2
- NEF
- ARW

### Videos

- MP4
- MOV
- M4V
- MKV
- AVI
- WebM
- MTS
- M2TS
- 3GP
- WMV

## Requirements

- Python 3.9+
- ExifTool
- FFmpeg

ExifTool and FFmpeg must either be available on your system `PATH` or provided explicitly using the `--exiftool` and `--ffmpeg` options.

No additional Python packages are required to run the cleaner.

---

## Installation

Clone the repository:

```bash
git clone https://github.com/krishiv8190/media-metadata-cleaner.git
cd media-metadata-cleaner
```

Install ExifTool and FFmpeg for your operating system.

You can either:

1. Add both executables to your system `PATH`, or
2. Provide their full executable paths when running the script.

---

## Usage

The basic syntax is:

```bash
python remove_metadata.py INPUT OUTPUT
```

For example:

```bash
python remove_metadata.py ./media ./output
```

The tool will recursively scan the `./media` directory and write cleaned files to `./output`.

The original files inside `./media` are never modified.

---

## Windows Setup

### Option 1: Add ExifTool and FFmpeg to PATH

This is the recommended setup.

Add the folders containing the executables to your Windows `PATH`.

For example:

```text
C:\Users\avinp\Downloads\exiftool-13.59_64
C:\Users\avinp\Downloads\ffmpeg-master-latest-win64-gpl\bin
```

After adding them to `PATH`, open a **new Command Prompt** and verify:

```cmd
exiftool -ver
```

and:

```cmd
ffmpeg -version
```

If both commands work, you can simply run:

```cmd
python remove_metadata.py ./media ./output
```

### Option 2: Provide executable paths manually

You can also provide the exact paths to ExifTool and FFmpeg.

For example, if your files are located at:

```text
C:\Users\avinp\Downloads\exiftool-13.59_64\exiftool.exe

C:\Users\avinp\Downloads\ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe
```

run:

```cmd
python remove_metadata.py ./media ./output --exiftool "C:\Users\avinp\Downloads\exiftool-13.59_64\exiftool.exe" --ffmpeg "C:\Users\avinp\Downloads\ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe"
```

> **Note:** The `avinp` paths above are only examples. Replace them with the actual location of ExifTool and FFmpeg on your computer.

For example:

```cmd
--exiftool "C:\path\to\exiftool.exe"
```

and:

```cmd
--ffmpeg "C:\path\to\ffmpeg.exe"
```

---

## Dry Run

Preview which files would be processed without creating any output files:

```bash
python remove_metadata.py ./media ./output --dry-run
```

Example output:

```text
ExifTool : exiftool
FFmpeg   : ffmpeg

Found 3 media file(s).

[PHOTO] vacation/beach.jpg
[PHOTO] vacation/sunset.jpg
[VIDEO] vacation/video.mp4

Dry run complete. 3 file(s) would be processed.
```

This is useful for checking what the tool is going to process before actually creating cleaned files.

---

## Photos Only

Process only supported photo files:

```bash
python remove_metadata.py ./media ./output --photos-only
```

## Videos Only

Process only supported video files:

```bash
python remove_metadata.py ./media ./output --videos-only
```

## Custom ExifTool and FFmpeg Paths

If the tools are not available on your `PATH`, you can specify their locations manually:

```bash
python remove_metadata.py ./media ./output \
  --exiftool "/path/to/exiftool" \
  --ffmpeg "/path/to/ffmpeg"
```

On Windows:

```cmd
python remove_metadata.py ./media ./output --exiftool "C:\path\to\exiftool.exe" --ffmpeg "C:\path\to\ffmpeg.exe"
```

---

## Example

Suppose your input directory looks like this:

```text
media/
├── vacation/
│   ├── beach.jpg
│   ├── sunset.jpg
│   └── video.mp4
└── family/
    └── photo.jpg
```

Run:

```bash
python remove_metadata.py ./media ./output
```

The resulting directory will look like:

```text
output/
├── vacation/
│   ├── beach.jpg
│   ├── sunset.jpg
│   └── video.mp4
└── family/
    └── photo.jpg
```

The original `media/` directory remains untouched.

---

## Safety Features

The tool is designed to avoid accidentally modifying or destroying the original media.

### Original files are never modified

All cleaned files are written to the specified output directory.

### Output cannot be inside input

The tool prevents commands such as:

```bash
python remove_metadata.py ./media ./media/output
```

This avoids accidentally processing files that the tool itself has already generated.

### Existing output files are skipped

If a cleaned file already exists in the output directory, it is skipped instead of being overwritten.

### Failed files are cleaned up

If ExifTool or FFmpeg fails while processing a file, the script attempts to remove any partially-created output file.

---

## How It Works

### Photos

ExifTool is used to remove common metadata from photos while preserving the ICC color profile.

The cleaned photo is written to the output directory instead of modifying the source file.

### Videos

FFmpeg is used to:

- Remove container metadata
- Remove chapters
- Preserve all streams
- Copy streams without re-encoding

Because the video streams are copied rather than re-encoded, the tool avoids unnecessary quality loss and processing time.

---

## Privacy Note

This tool removes **common metadata** from supported media files.

It should not be treated as a guarantee that every possible form of identifying information has been removed from every media format.

Media files can contain information beyond standard metadata, and different formats may behave differently.

For privacy-sensitive use cases, always verify the cleaned files before sharing or publishing them.

---

## Testing

The project uses Python's built-in `unittest` framework.

Run the test suite with:

```bash
python -m unittest discover -s tests -v
```

The tests cover core application behavior without requiring ExifTool or FFmpeg to be installed for the test suite.

GitHub Actions also runs the tests automatically across multiple Python versions.

---

## Project Structure

```text
media-metadata-cleaner/
├── .github/
│   └── workflows/
│       └── tests.yml
├── tests/
│   └── test_metadata_cleaner.py
├── .gitignore
├── LICENSE
├── README.md
└── remove_metadata.py
```

---

## Command Reference

| Option            | Description                            |
| ----------------- | -------------------------------------- |
| `INPUT`           | Input directory containing media files |
| `OUTPUT`          | Output directory for cleaned files     |
| `--dry-run`       | Preview files without creating output  |
| `--photos-only`   | Process only photos                    |
| `--videos-only`   | Process only videos                    |
| `--exiftool PATH` | Specify the ExifTool executable        |
| `--ffmpeg PATH`   | Specify the FFmpeg executable          |

### Basic command

```bash
python remove_metadata.py INPUT OUTPUT
```

### Dry run

```bash
python remove_metadata.py INPUT OUTPUT --dry-run
```

### Photos only

```bash
python remove_metadata.py INPUT OUTPUT --photos-only
```

### Videos only

```bash
python remove_metadata.py INPUT OUTPUT --videos-only
```

### Custom executable paths

```bash
python remove_metadata.py INPUT OUTPUT --exiftool PATH_TO_EXIFTOOL --ffmpeg PATH_TO_FFMPEG
```

---

## Contributing

Contributions, bug reports, feature requests, and improvements are welcome.

If you find a bug or have an idea for improving the tool:

1. Open an issue describing the problem or idea.
2. For code changes, create a branch.
3. Add or update tests where appropriate.
4. Make sure the test suite passes.
5. Submit a pull request.

---

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.
