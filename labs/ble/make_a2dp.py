#!/usr/bin/env python3
"""Make a2dp-hex.txt, the made-up Bluetooth capture of the project "Follow a music stream".

usage: python3 make_a2dp.py        writes a2dp-hex.txt beside this file

A phone finds the sound service of a pair of headphones, sets up a stream and sends four media packets. No device took part:
the packets are put together here, and the address is invented. The sound in them is real SBC, a tone of 1,000 Hz from
    ffmpeg -f lavfi -i sine=frequency=1000:sample_rate=44100:duration=1 -ac 2 -c:a sbc -b:a 128k -f sbc tone.sbc
The capture holds HCI packets as they cross a serial line, with their direction in front (pcap link type 201).
"""
import struct
from pathlib import Path

HANDLE = 0x000B                                             # the number of the connection
SDP, AVDTP = 0x0001, 0x0019                                 # the two PSMs
DIRECTORY, SETUP, MEDIA = 0x0040, 0x0041, 0x0042            # the three L2CAP channels
SENT, RECEIVED = 0, 1

FRAMES = [bytes.fromhex(x) for x in (
    '9cbd111cfeb6643433000000037edabf6d60b6b1231a36c69126546a75b52edac06d7436b81b564da926d53b6b61b5',
    '9cbd118280b000000000000000d984ccab4ee925b157f76e8fe7143acf6126a2a6d06bd03b3b99bcc9eb14b212f9c5',
    '9cbd118280b000000000000000d0d8e3565a8ca4e254b80d688768833c753f2095c75e92b9f5dc848b65b49e6292d9',
    '9cbd118280b000000000000000aac6ed28682a281f12aa8bbde739a393956f3a941651d935101da72d18850b5a53a1',
    '9cbd118280b0000000000000007528e68e72d02e38d28dca2b5698bbb4f9a56aa2634a452e535cbbae6545d1525329')]


def packet(direction, kind, body):
    return struct.pack('>I', direction) + bytes([kind]) + body


def data(direction, channel, message):
    """An HCI data packet that holds one L2CAP message."""
    whole = struct.pack('<HH', len(message), channel) + message
    start = 0 if direction == SENT else 2                    # both mean: a new message starts here
    return packet(direction, 2, struct.pack('<HH', HANDLE | start << 12, len(whole)) + whole)


def signal(direction, code, number, body):
    """A message of L2CAP itself, on channel 1."""
    return data(direction, 1, struct.pack('<BBH', code, number, len(body)) + body)


def open_channel(psm, number, channel):
    """Ask for a channel by its PSM, then both ends configure it."""
    ask, accept = struct.pack('<HH', channel, 0), struct.pack('<HHH', channel, 0, 0)
    return [signal(SENT, 2, number, struct.pack('<HH', psm, channel)),
            signal(RECEIVED, 3, number, struct.pack('<HHHH', channel, channel, 0, 0)),
            signal(SENT, 4, number + 1, ask), signal(RECEIVED, 5, number + 1, accept),
            signal(RECEIVED, 4, number + 2, ask), signal(SENT, 5, number + 2, accept)]


def avdtp(number, command, question=b'', answer=b''):
    """One AVDTP command and the reply that accepts it."""
    return [data(SENT, SETUP, bytes([number << 4, command]) + question),
            data(RECEIVED, SETUP, bytes([number << 4 | 2, command]) + answer)]


def directory():
    """SDP: who is an Audio Sink (0x110B)? The answer names L2CAP, the PSM 0x0019 and the version of A2DP."""
    search = bytes.fromhex('350319110b' 'ffff' '35050a0000ffff' '00')
    record = bytes.fromhex('090001' '350319110b' '090004' '3510' '3506190100090019' '3506190019090103' '090009' '3508350619110d090104')
    lists = bytes([0x35, len(record) + 2, 0x35, len(record)]) + record
    reply = struct.pack('>H', len(lists)) + lists + b'\x00'
    return [data(SENT, DIRECTORY, struct.pack('>BHH', 6, 1, len(search)) + search),
            data(RECEIVED, DIRECTORY, struct.pack('>BHH', 7, 1, len(reply)) + reply)]


def capture():
    """The whole capture as the bytes of a pcap file."""
    address = bytes.fromhex('c25e10000003')[::-1]            # made up
    connected = b'\x00' + struct.pack('<H', HANDLE) + address + b'\x01\x01'
    end = bytes([1 << 2])                                    # stream end point 1
    sbc = bytes([1, 0, 7, 6, 0, 0])                          # media transport; then a codec: sound, SBC
    offers = sbc + bytes([0x3F, 0xFF, 2, 53])                # every setting, bitpool 2 to 53
    chosen = sbc + bytes([0x21, 0x15, 2, 53])                # 44.1 kHz, joint stereo, 16 blocks, 8 bands, bitpool 2 to 53
    packets = [packet(RECEIVED, 4, bytes([3, len(connected)]) + connected)]
    packets += open_channel(SDP, 1, DIRECTORY) + directory()
    packets += open_channel(AVDTP, 10, SETUP)
    packets += avdtp(1, 1, answer=bytes([1 << 2, 8]))        # discover
    packets += avdtp(2, 2, end, offers)                      # get capabilities
    packets += avdtp(3, 3, end + end + chosen)               # set configuration
    packets += avdtp(4, 6, end)                              # open
    packets += open_channel(AVDTP, 20, MEDIA)
    packets += avdtp(5, 7, end)                              # start
    for n in range(4):
        rtp = struct.pack('>BBHII', 0x80, 96, n, n * 5 * 128, 1)
        packets.append(data(SENT, MEDIA, rtp + bytes([5]) + b''.join(FRAMES)))
    out = struct.pack('<IHHiIII', 0xA1B2C3D4, 2, 4, 0, 0, 65535, 201)
    for i, p in enumerate(packets):
        out += struct.pack('<IIII', 1780000000, i * 5000, len(p), len(p)) + p
    return out


if __name__ == '__main__':
    text = capture().hex()
    lines = [text[i:i + 96] for i in range(0, len(text), 96)]
    Path(__file__).with_name('a2dp-hex.txt').write_text('\n'.join(lines) + '\n')
