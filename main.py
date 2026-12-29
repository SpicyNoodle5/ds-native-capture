from ffmpeg import Ffmpeg
from pipe import Pipe
import msvcrt
import os
import subprocess
import threading
import time

# Set these before running
CC3DSFS_EXE = "C:\\...\\cc3dsfs.exe" # Path to cc3dsfs.exe
OUTPUT_FOLDER = "C:\\..." # Path to video output folder
AUDIO_DEVICE = None # Audio input device name (or None to record without audio)

def main():
    if not os.path.exists(CC3DSFS_EXE):
        print(f"Error: Could not find {CC3DSFS_EXE}.")
        return
    if not os.path.exists(OUTPUT_FOLDER):
        print(f"Error: Could not find {OUTPUT_FOLDER}.")
        return

    lock = threading.Lock()
    ffmpeg = Ffmpeg(OUTPUT_FOLDER, AUDIO_DEVICE)
    pipe = Pipe(ffmpeg, lock)
    cc3dsfs = subprocess.Popen([CC3DSFS_EXE])
    print("=== DS Native 59.8260... FPS Recorder ===")
    print("Controls:")
    print("- [R] Start / Stop Recording")
    print("- [Q] Quit")

    try:
        while cc3dsfs.poll() is None:
            if msvcrt.kbhit():
                key = msvcrt.getch().decode("utf-8", errors="ignore").lower()
                if key == "r":
                    with lock:
                        if not ffmpeg.is_recording():
                            ffmpeg.start()
                        else:
                            ffmpeg.stop()
                elif key == "q":
                    break
            time.sleep(0.02)
    except KeyboardInterrupt:
        pass
    finally:
        print("Quitting...")
        with lock:
            ffmpeg.stop()
        pipe.close()
        if cc3dsfs.poll() is None:
            cc3dsfs.terminate()
            try:
                cc3dsfs.wait(timeout=3)
            except subprocess.TimeoutExpired:
                cc3dsfs.kill()
        print("Exited.")

if __name__ == "__main__":
    main()
