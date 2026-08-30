# Smart Asset Organizer Pro

[![GitHub Release](https://img.shields.io/github/v/release/hellohukam/Smart-Asset-Organizer?color=3498db&logo=github)](https://github.com/hellohukam/Smart-Asset-Organizer/releases)
[![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue.svg)](https://github.com/hellohukam/Smart-Asset-Organizer/releases)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A lightning-fast, intelligent bulk media organizer for Windows that classifies, sorts, and structures scattered image and video assets into clean, dedicated directories based on rich metadata and visual properties.

---

## Key Features

- **Sort by File Extension**: Organizes assets into clean categorical folders (e.g., `JPG/`, `PNG/`, `MP4/`, `SVG/`, `WEBP/`).
- **Sort by Resolution Category**: Automatically detects dimensions and sorts files into `4K_and_Above`, `1080p_FHD`, `720p_HD`, or `Low_Res`.
- **Sort by Aspect Ratio**: Identifies image orientations and arranges files into `Landscape`, `Portrait`, or `Square` directories.
- **Sort by Color Profile & Mode**: Segregates assets by color space and transparency (`sRGB`, `Display_P3`, `CMYK`, `Grayscale`, or `RGBA_Transparent`).
- **Duplicate & Collision Protection**: Non-destructive operation that automatically renames conflicting filenames to prevent data overwrites.
- **Modern Thread-Safe GUI**: Built with responsive Tkinter interface, real-time progress bar, live event logging, and emergency cancel support.
- **Zero-Dependency Portable Binary**: Pre-compiled standalone executable ready for instant deployment.

---

## Quick Start (Pre-built Binary)

1. Download the latest `SmartAssetOrganizer.exe` from the [Releases](https://github.com/hellohukam/Smart-Asset-Organizer/releases) page.
2. Launch `SmartAssetOrganizer.exe`.
3. Select your **Target Directory** containing media assets.
4. Choose your preferred **Sort Criteria** from the dropdown menu.
5. Click **ORGANIZE** to begin instant processing.

---

## Running from Source

### Prerequisites
- Python 3.10+
- Pillow (PIL)

### Installation

```bash
# Clone the repository
git clone https://github.com/hellohukam/Smart-Asset-Organizer.git
cd Smart-Asset-Organizer

# Install requirements
pip install pillow pyinstaller
```

### Run Application
```bash
python src/main.py
```

---

## Compiling Standalone Executable

To build the standalone Windows executable locally:

```bash
pyinstaller SmartAssetOrganizer.spec
```

The compiled binary will be placed in the `dist/` directory.

---

## Technical Architecture

- **GUI Framework**: Tkinter / TTK
- **Metadata Analysis**: Pillow (PIL)
- **File System Operations**: Python standard library (`pathlib`, `shutil`)
- **Compilation**: PyInstaller

---

## License & Author

Developed and maintained by [hellohukam](https://github.com/hellohukam). Released under the MIT License.
