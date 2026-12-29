from constants import DS_HEIGHT, DS_WIDTH
from ctypes import wintypes
import ctypes
import numpy as np
import threading

class Pipe:
    _PIPE_NAME = r"\\.\pipe\cc3dsfs_pipe"
    _PIPE_ACCESS_INBOUND = 0x00000001
    _PIPE_TYPE_BYTE = 0x00000000
    _PIPE_WAIT = 0x00000000
    _MAX_INSTANCES = 1
    _OUT_BUFFER_SIZE = 0
    _DEFAULT_TIMEOUT = 0
    _INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
    _FRAME_BYTES = DS_WIDTH * DS_HEIGHT * 2 # 2 Bytes per pixel
    _BUFFER_FRAMES = 60
    _KERNEL_32 = ctypes.windll.kernel32

    def __init__(self, ffmpeg, lock):
        self._KERNEL_32.CreateNamedPipeW.restype = wintypes.HANDLE
        self._ffmpeg = ffmpeg
        self._lock = lock
        self._buffer = ctypes.create_string_buffer(self._FRAME_BYTES)
        self._handle = self._KERNEL_32.CreateNamedPipeW(
                self._PIPE_NAME,
                self._PIPE_ACCESS_INBOUND,
                self._PIPE_TYPE_BYTE | self._PIPE_WAIT,
                self._MAX_INSTANCES,
                self._OUT_BUFFER_SIZE,
                self._FRAME_BYTES * self._BUFFER_FRAMES,
                self._DEFAULT_TIMEOUT,
                None
            )
        if self._handle == self._INVALID_HANDLE_VALUE:
            raise OSError("Failed to create named pipe")
        self._thread = threading.Thread(target=self._drain_and_record, daemon=True)
        self._thread.start()

    def close(self):
        self._KERNEL_32.CloseHandle(self._handle)

    def _drain_and_record(self):
        self._KERNEL_32.ConnectNamedPipe(self._handle, None)
        while True:
            raw = self._read()
            # now = time.perf_counter()
            if raw is None:
                break
            with self._lock:
                if self._ffmpeg.is_recording():
                    rgb_frame = self._rgb565_to_rgb24(raw)
                    try:
                        self._ffmpeg.write_frame(rgb_frame)
                    except (BrokenPipeError, OSError):
                        pass

    def _read(self):
        total_read = 0
        bytes_read = wintypes.DWORD(0)
        while total_read < self._FRAME_BYTES:
            ok = self._KERNEL_32.ReadFile(
                self._handle,
                ctypes.byref(self._buffer, total_read),
                self._FRAME_BYTES - total_read,
                ctypes.byref(bytes_read),
                None
            )
            if not ok or bytes_read.value == 0:
                return None
            total_read += bytes_read.value
        return self._buffer.raw

    def _rgb565_to_rgb24(self, raw_bytes):
        u16 = np.frombuffer(raw_bytes, dtype=np.uint16).reshape((DS_HEIGHT, DS_WIDTH))
        r = ((u16 >> 11) & 0x1F) * 255 // 31
        g = ((u16 >> 5)  & 0x3F) * 255 // 63
        b = (u16         & 0x1F) * 255 // 31
        return np.stack([r, g, b], axis=-1).astype(np.uint8).tobytes()
