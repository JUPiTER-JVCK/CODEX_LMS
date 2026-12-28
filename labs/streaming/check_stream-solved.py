"""Solution to the local HLS project. Give this script the master playlist URL."""
import json
import re
import sys
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import urlopen


def first_video(data):
    """The flags byte of the first transport packet that starts a video PES unit, or 0."""
    if len(data) % 188:
        raise ValueError("not a whole number of transport packets")
    for at in range(0, len(data), 188):
        packet = data[at:at + 188]
        assert packet[0] == 0x47, "not a transport stream"
        starts, has_field = packet[1] & 0x40, packet[3] & 0x20
        payload = packet[4 + (1 + packet[4] if has_field else 0):]
        if starts and len(payload) >= 4 and payload[:3] == b"\x00\x00\x01" and 0xE0 <= payload[3] <= 0xEF:
            return packet[5] if has_field and packet[4] else 0
    return 0


def fetch(url):
    try:
        with urlopen(url, timeout=5) as response:
            return response.status, response.read()
    except HTTPError as error:
        return error.code, b""


def playlist(url):
    status, data = fetch(url)
    if status != 200:
        raise ValueError(f"{url}: HTTP {status}")
    return [line.strip() for line in data.decode().splitlines() if line.strip()]


def inspect_stream(master):
    lines = playlist(master)
    report = []
    for index, line in enumerate(lines):
        if not line.startswith("#EXT-X-STREAM-INF:"):
            continue
        attributes = dict(re.findall(r'([A-Z-]+)=("[^"]*"|[^,]*)', line.split(":", 1)[1]))
        variant = urljoin(master, lines[index + 1])
        media = playlist(variant)
        pieces = []
        for n, entry in enumerate(media):
            if not entry.startswith("#EXTINF:"):
                continue
            seconds = float(entry.split(":", 1)[1].split(",", 1)[0])
            resource = media[n + 1]
            status, payload = fetch(urljoin(variant, resource))
            measured = {"file": resource, "seconds": seconds, "status": status}
            if status == 200:
                measured.update(size=len(payload), rate=round(len(payload) * 8 / seconds),
                                key=bool(first_video(payload) & 0x40))
            pieces.append(measured)
        received = [item for item in pieces if item["status"] == 200]
        report.append({
            "name": lines[index + 1].split("/")[0],
            "declared_peak": int(attributes["BANDWIDTH"]),
            "declared_average": int(attributes["AVERAGE-BANDWIDTH"]),
            "peak": max((item["rate"] for item in received), default=None),
            "average": round(8 * sum(item["size"] for item in received) /
                             sum(item["seconds"] for item in received)) if received else None,
            "segments": pieces,
        })
    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 check_stream-solved.py MASTER_URL")
    print(json.dumps(inspect_stream(sys.argv[1]), indent=2))
