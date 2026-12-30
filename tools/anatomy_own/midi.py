#!/usr/bin/env python3
"""Generate packages/anatomy/own/midi.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "midi",
        name="MIDI",
        category="audio",
        exts=["mid", "midi"],
        mime="audio/midi",
        summary=(
            "A Standard MIDI File stores timed musical events rather than recorded audio. "
            "Tracks carry note messages, tempo changes and other instructions for a sequencer or instrument."
        ),
        sample_note=(
            "A 42-byte format 0 Standard MIDI File made for this book that sets a tempo and holds "
            "middle C (note 60) for half a second. Opening a `.mid` file of your own shows its raw "
            "bytes; this sheet has no built-in parser for other MIDI files."
        ),
        sample_label="Format 0 (note 60, 0.5 s)",
        spec_intro=[
            "Specification: MIDI Manufacturers Association RP-001, Standard MIDI Files 1.0 (revised February 1996), published via the MIDI Association specification page.",
        ],
        spec_mapped=[
            "14-byte header chunk (`MThd`): length 6, format 0, 1 track and 480 ticks per quarter note.",
            "Track chunk (`MTrk`): 20-byte stream with `Set Tempo` (500,000 µs/quarter note), `Note On`, 2-byte VLQ delta time (480 ticks), `Note Off` and `End of Track`.",
        ],
        spec_limits=[
            "Each chunk length is a four-byte big-endian integer. Delta times are variable-length quantities (at most four bytes, maximum `0x0FFFFFFF`).",
            "Standard MIDI File defines no checksum field; chunk lengths and the `End of Track` meta event delimit each track.",
            "This sample uses format 0, metrical timing and explicit status bytes. SMPTE timing, multiple tracks and running status are not shown.",
            "This sheet maps its built-in generated sample only. Opening another MIDI file shows raw bytes.",
        ],
        spec_links=[
            ("MIDI Association Standard MIDI Files specification", "https://midi.org/standard-midi-files-specification"),
        ],
        faq=[
            ("What identifies the file?",
             "The first chunk starts with ASCII `MThd` followed by length 6. Its body holds the format number, track count and time division."),
            ("What differs between formats 0, 1 and 2?",
             "Format 0 stores one track. Format 1 holds one sequence across one or more synchronous tracks. Format 2 stores independent sequences in separate tracks."),
            ("How do I read a delta time?",
             "Read seven value bits from each byte, most significant group first. A high bit of 1 means another byte follows; 0 marks the final byte."),
            ("What is the note duration in the sample?",
             "Note Off follows Note On by 480 ticks. At 480 ticks per quarter note and 500,000 µs per quarter note, the note lasts half a second."),
            ("What is running status?",
             "A channel message may omit its status byte if the previous event used the same status. Meta and SysEx events cancel running status."),
            ("How does a track finish?",
             "Every track must close with the `End of Track` meta event (`FF 2F 00`), preceded by its own delta time."),
        ],
        links=[
            ("MIDI Association Standard MIDI Files specification", "https://midi.org/standard-midi-files-specification"),
            ("Apache Tika media type definitions", "https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml"),
        ],
        imhex_topic="Audio/MIDI",
        posters=["midi"],
        home=[],
    )
