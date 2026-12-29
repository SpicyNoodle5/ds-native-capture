# DS Native Framerate Capture
A tool for recording a Loopy capture card modded DS at the DS's native framerate (59.82609828808082) via cc3dsfs and FFmpeg.

## How It Works
1. Uses a modified fork of [**cc3dsfs**](https://github.com/SpicyNoodle5/cc3dsfs) to stream raw frame data (``256 x 192 x 2`` pixels in 16-bit RGB565 format) to a Windows named pipe (`\\.\pipe\cc3dsfs_pipe`).
2. `pipe.py` reads the frames from the named pipe, converts the frame data to RGB24, then pipes them directly into **FFmpeg** for video encoding.

## Prerequisites
Install **FFmpeg** via Windows Package Manager (`winget`):

```powershell
winget install --id=Gyan.FFmpeg -e
```

Install **Python dependencies** (`pip`):

```powershell
pip install -r requirements.txt
```

Build the forked **cc3dsfs**:

```powershell
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

## Usage
Ensure your Loopy DS capture card is plugged in, then run with:

```powershell
python main.py
```
