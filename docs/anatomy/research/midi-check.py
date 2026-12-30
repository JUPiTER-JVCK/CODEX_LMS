"""Generate a format 0 Standard MIDI File with one note event pair."""

import io
import struct
import sys

from research_model import Sample, bit, require


TIMING = 480
NOTE = 60
TEMPO = 500_000


def vlq(value):
    digits = [value & 127]
    value >>= 7
    while value:
        digits.append((value & 127) | 128)
        value >>= 7
    return bytes(reversed(digits))


def make_sample():
    s = Sample("sample.mid", "midi")
    events = [
        b"\0\xff\x51\x03" + TEMPO.to_bytes(3, "big"),
        bytes((0, 0x90, NOTE, 64)),
        vlq(TIMING) + bytes((0x80, NOTE, 64)),
        b"\0\xff\x2f\0",
    ]
    s.group("MThd header")
    s.add("sig", "Header ID", "MThd", "Starts the Standard MIDI File header chunk.", b"MThd")
    s.add("len", "Header length", "6 bytes", "Length of the header body.", struct.pack(">I", 6))
    s.add("hdr", "Format", "Format 0", "One track holds the sequence.", b"\0\0")
    s.add("len", "Track count", "1 track", "Number of MTrk chunks.", b"\0\x01")
    s.add("hdr", "Division", "480 ticks per quarter note", "Selects metrical timing.",
          struct.pack(">H", TIMING), bits=[
              bit(15, 1, "Timing mode", "Selects the division interpretation.", {0: "Metrical", 1: "SMPTE"}),
              bit(0, 15, "Metrical division", "Ticks per quarter note when the timing mode is zero."),
          ])

    s.group("MTrk header")
    s.add("sig", "Track ID", "MTrk", "Starts the track chunk.", b"MTrk")
    length = sum(map(len, events))
    s.add("len", "Track length", f"{length} bytes", "Size of the track event stream.", struct.pack(">I", length))

    def quantity(k, name, val, desc, encoded):
        parts = []
        for i in range(len(encoded)):
            at = 8 * (len(encoded) - i - 1)
            parts.extend([
                bit(at + 7, 1, f"Byte {i + 1} continuation", "A set bit means another byte follows."),
                bit(at, 7, f"Byte {i + 1} value", "Seven data bits, most significant group first."),
            ])
        s.add(k, name, val, desc, encoded, bits=parts)

    def delta(encoded, ticks):
        quantity("len", "Delta time", f"{ticks} ticks", "Delay since the previous event.", encoded)

    def meta(event_type, length, subtype):
        s.add("hdr", "Meta event status", "0xFF", "Introduces a meta event.", b"\xff")
        s.add("hdr", "Meta event type", subtype, "Selects the event meaning.", bytes((event_type,)))
        quantity("len", "Meta data length", f"{length} bytes", "Length of the meta payload.", vlq(length))

    s.group("Set tempo")
    delta(events[0][:1], 0)
    meta(0x51, 3, "Set Tempo (0x51)")
    s.add("dat", "Tempo", "500,000 µs per quarter note", "Sets the quarter-note duration.", events[0][-3:])
    for name, event, ticks in (("Note on", events[1], 0), ("Note off", events[2], TIMING)):
        s.group(name)
        delta(event[:-3], ticks)
        s.add("hdr", "Channel message status", f"{name}, channel 1",
              "The upper nibble is the message type. The lower nibble encodes channel 1 as zero.",
              event[-3:-2], bits=[
                  bit(4, 4, "Message type", "Selects the channel message.", {8: "Note Off", 9: "Note On"}),
                  bit(0, 4, "Channel", "Zero-based MIDI channel number."),
              ])
        s.add("dat", "Note number", f"Note {NOTE}", "Selects the key.", event[-2:-1])
        s.add("dat", "Velocity", "64", "Velocity of the note message.", event[-1:])

    s.group("End of track")
    delta(events[3][:1], 0)
    meta(0x2F, 0, "End of Track (0x2F)")
    s.step("MThd header", "Read format 0, one track and 480 ticks per quarter note.")
    s.step("MTrk header", "Use the chunk length to bound the events. The first event sets the tempo.", through="Set tempo")
    s.step("Note on", "Start note 60. Read the two-byte delta time before Note Off and release the note one quarter note later.", through="Note off")
    s.step("End of track", "Read the zero-length End of Track meta event.")
    require(bytes(s.data[22:]) == b"".join(events), "Track map differs from the planned events")
    return s


def verify(s):
    b = s.data
    require(struct.unpack_from(">4sIHHH4sI", b) == (b"MThd", 6, 0, 1, TIMING, b"MTrk", len(b) - 22),
            "Wrong MIDI chunk lengths or division")
    require(b[-4:] == b"\0\xff\x2f\0", "Wrong End of Track record")
    try:
        from mido import MidiFile
    except ModuleNotFoundError as exc:
        print(f"SKIP Mido: {exc}", file=sys.stderr)
        return
    midi = MidiFile(file=io.BytesIO(b))
    require((midi.type, midi.ticks_per_beat, len(midi.tracks)) == (0, TIMING, 1),
            "Mido found a different MIDI header")
    tempo, on, off, end = midi.tracks[0]
    require((tempo.type, tempo.tempo, tempo.time) == ("set_tempo", TEMPO, 0), "Wrong tempo event")
    require((on.type, on.channel, on.note, on.velocity, on.time) == ("note_on", 0, NOTE, 64, 0),
            "Wrong Note On event")
    require((off.type, off.channel, off.note, off.velocity, off.time) == ("note_off", 0, NOTE, 64, TIMING),
            "Wrong Note Off event")
    require((end.type, end.time) == ("end_of_track", 0) and midi.length == 0.5, "Wrong end or duration")
    print("PASS Mido", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
