"""Make the three synthetic HLS renditions using FFmpeg with libx264."""
import subprocess
import sys
from pathlib import Path

LADDER = [("low", 160, 90, "20k", 1, 30), ("mid", 240, 136, "45k", 2, 20), ("high", 320, 180, "90k", 3, 20)]

def make(out):
    out = Path(out)
    out.mkdir()
    master = ["#EXTM3U", "#EXT-X-VERSION:6"]
    for name, w, h, rate, marks, gop in LADDER:
        d = out / name
        d.mkdir(parents=True)
        boxes = "".join(f",drawbox=x={6 + 12 * i}:y=6:w=8:h=8:color=white:t=fill" for i in range(marks))
        graph = (f"color=c=0x205080:s={w}x{h}:r=10:d=12[bg];color=c=0xf0c040:s={w // 5}x{h // 3}:r=10:d=12[box];"
                 f"[bg][box]overlay=x='mod(t*{w // 4},{w})':y={h // 3}{boxes},noise=alls=20:allf=t:enable='between(t,6,8)',format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", graph, "-c:v", "libx264", "-preset", "veryslow",
                        "-b:v", rate, "-maxrate", rate, "-bufsize", rate, "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0",
                        "-bf", "0", "-threads", "1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-f", "hls", "-hls_time", "2",
                        "-hls_playlist_type", "vod", "-hls_flags", "split_by_time" if gop == 30 else "independent_segments",
                        "-hls_segment_filename", str(d / "seg%d.ts"), str(d / "index.m3u8")], check=True)
        lines = (d / "index.m3u8").read_text().split("\n")
        durations = [float(x[8:-1]) for x in lines if x.startswith("#EXTINF:")]
        lines[1] = "#EXT-X-VERSION:6"
        if "#EXT-X-INDEPENDENT-SEGMENTS" not in lines:
            lines.insert(lines.index("#EXT-X-PLAYLIST-TYPE:VOD") + 1, "#EXT-X-INDEPENDENT-SEGMENTS")
        (d / "index.m3u8").write_text("\n".join(lines))
        sizes = [(d / f"seg{i}.ts").stat().st_size for i in range(len(durations))]
        peak = max(round(s * 8 / t) for s, t in zip(sizes, durations))
        average = round(sum(sizes) * 8 / sum(durations))
        data = (d / "seg0.ts").read_bytes()
        at = data.find(b"\x00\x00\x01\x67") + 4
        codec = "avc1." + data[at:at + 3].hex()
        declared = average if name == "high" else peak                       # fault 1
        master += [f"#EXT-X-STREAM-INF:BANDWIDTH={declared},AVERAGE-BANDWIDTH={average},RESOLUTION={w}x{h},CODECS=\"{codec}\"",
                   f"{name}/index.m3u8"]
    # Leave the missing piece announced in the middle playlist.
    (out / "mid" / "seg4.ts").unlink()
    (out / "master.m3u8").write_text("\n".join(master) + "\n")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 make.py NEW_FOLDER")
    make(sys.argv[1])
