"""Starter for the local HLS project. Complete inspect_stream."""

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


def inspect_stream(master):
    # TODO: read the declared rates and fetch each media playlist.
    # TODO: measure each piece, record HTTP errors, and inspect its first video packet.
    raise NotImplementedError("Complete this function to measure the stream")


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 check_stream.py MASTER_URL")
    print(json.dumps(inspect_stream(sys.argv[1]), indent=2))
