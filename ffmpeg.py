from constants import DS_HEIGHT, DS_WIDTH
from fractions import Fraction
import subprocess
import time

class Ffmpeg:
    _DS_FPS = "16756991/280095" # 59.82609828808082
    _DS_FRAME_SEC = 1 / float(Fraction(_DS_FPS))
    _AUDIO_OFFSET_FRAMES = 16

    def __init__(self, output_folder, audio_device):
        self._output_folder = output_folder
        self._audio_device = audio_device
        self._process = None
        self._is_recording = False
        self._frame_count = 0

    def start(self):
        self._frame_count = 0
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        file_name = f"{self._output_folder}\\ds_native_{timestamp}.mp4"
        self._process = subprocess.Popen(self._build_command(file_name), stdin=subprocess.PIPE, bufsize=0)
        self._is_recording = True
        print(f"\n[RECORDING STARTED] -> {file_name}")

    def is_recording(self):
        return self._is_recording and self._process is not None

    def write_frame(self, frame):
        if self._process is not None:
            self._process.stdin.write(frame)
            self._frame_count += 1

    def stop(self):
        if self.is_recording():
            self._is_recording = False
            process = self._process
            self._process = None
            process.stdin.close()
            print("\n[FINALIZING] Waiting for FFmpeg to finish encoding...")
            process.wait()
            print(f"[RECORDING STOPPED] Saved {self._frame_count} frames ({self._frame_count * self._DS_FRAME_SEC:.3f} seconds)")

    def _build_command(self, file_name):
        # Base command - sets video input and DS width, height and FPS
        cmd = [
            "ffmpeg", "-y", "-loglevel", "warning",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{DS_WIDTH}x{DS_HEIGHT}",
            "-r", self._DS_FPS,
            "-i", "-"
        ]
        # Audio input
        if self._audio_device:
            audio_offset_sec = f"{self._AUDIO_OFFSET_FRAMES * self._DS_FRAME_SEC:.6f}"
            cmd.extend([
                "-itsoffset", audio_offset_sec,
                "-audio_buffer_size", "20",
                "-f", "dshow", "-i", f"audio={self._audio_device}",
            ])
        # Video encoding
        cmd.extend([
            "-c:v", "libx264", "-crf", "12", "-preset", "fast",
            "-pix_fmt", "yuv420p",
        ])
        # Audio encoding
        if self._audio_device:
            cmd.extend([
                "-c:a", "aac", "-b:a", "192k",
                "-shortest",
            ])
        # Output file
        cmd.append(file_name)
        return cmd
