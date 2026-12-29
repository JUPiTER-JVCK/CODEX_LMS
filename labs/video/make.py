"""Make the synthetic clips. Requires FFmpeg with libx264.

Another FFmpeg version may arrange the bytes inside a file differently, so the file hashes can differ from clips.zip.
"""
import io
import math
from pathlib import Path
import struct
import subprocess
import wave
import zipfile

W, H, FPS, SECONDS, RATE = 160, 120, 24, 3, 8000


def picture(n):
    pixels = bytearray()
    left = (n * 2) % (W - 24)
    lit = n >= FPS and n % FPS < 3                       # the square: three frames from 1 s and from 2 s
    for y in range(H):
        for x in range(W):
            t = ((x // 2 * 37 + y // 2 * 91) ^ (x // 2 * (y // 2))) % 48
            colour = (40 + x // 2 + t, 60 + y // 2 + t, 90 + t)
            if 70 <= y < 94 and left <= x < left + 24:
                colour = (230, 190, 40) if (x - left + y) // 4 % 2 else (60, 40, 20)
            if 8 <= x < 40 and 8 <= y < 40:
                colour = (255, 255, 255) if lit else (20, 20, 20)
            pixels += bytes(colour)
    return bytes(pixels)


def beeps():
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        values = []
        for i in range(SECONDS * RATE):
            second, k = divmod(i, RATE)
            values.append(round(8000 * math.sin(2 * math.pi * 1000 * k / RATE)) if second >= 1 and k < RATE // 10 else 0)
        w.writeframes(struct.pack(f"<{len(values)}h", *values))
    return buffer.getvalue()


def make(folder):
    """Write the six synthetic clips into folder, and clips.zip beside it."""
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    raw, sound = folder / "frames.rgb", folder / "beep.wav"
    raw.write_bytes(b"".join(picture(n) for n in range(FPS * SECONDS)))
    sound.write_bytes(beeps())

    def ffmpeg(*args):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)

    def clip(name, crf="26", key="24", late=None, drop=False):
        ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{W}x{H}", "-framerate", FPS, "-i", raw,
               *(["-itsoffset", late] if late else []), "-i", sound,
               *(["-vf", "select='not(eq(mod(n\\,8)\\,5))'", "-fps_mode", "passthrough"] if drop else []),
               "-c:v", "libx264", "-preset", "veryslow", "-crf", crf, "-pix_fmt", "yuv420p", "-g", key, "-keyint_min", key,
               "-sc_threshold", "0", "-bf", "0", "-threads", "1", "-x264-params", "no-info=1", "-c:a", "pcm_s16le",
               "-fflags", "+bitexact", "-flags:v", "+bitexact", "-map_metadata", "-1", folder / name)

    clip("original.mov")
    # Remove frames without closing the resulting gaps on the timeline.
    clip("a.mov", drop=True)
    # Keep only the opening key frame.
    clip("b.mov", key="600")
    # Move the sound half a second later.
    clip("c.mov", late="0.5")
    # Raise the quantisation and move the index separately in copy E.
    clip("d.mov", crf="45")
    ffmpeg("-i", folder / "original.mov", "-c", "copy", "-movflags", "+faststart", "-fflags", "+bitexact",
           "-map_metadata", "-1", folder / "e.mov")
    raw.unlink()
    sound.unlink()
    with zipfile.ZipFile(folder.parent / "clips.zip", "w") as archive:
        for name in ("original", "a", "b", "c", "d", "e"):
            entry = zipfile.ZipInfo(f"clips/{name}.mov", date_time=(2026, 1, 1, 0, 0, 0))     # fixed, so a rerun is identical
            entry.compress_type, entry.create_system, entry.external_attr = zipfile.ZIP_DEFLATED, 3, 0o100644 << 16
            archive.writestr(entry, (folder / f"{name}.mov").read_bytes(), compresslevel=9)


if __name__ == "__main__":
    make(Path("clips"))
