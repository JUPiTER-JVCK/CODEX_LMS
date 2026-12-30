# Standard MIDI File

**Summary.** [SOURCE 1] A Standard MIDI File stores timed events. A track can carry note messages, tempo changes and other instructions for a sequencer or instrument.

**Extension and MIME type.** [SOURCE 3] `.mid` and `.midi`, commonly `audio/midi`.

**Specification.** [SOURCE 1] MIDI Manufacturers Association RP-001, *Standard MIDI Files 1.0*, revised February 1996. The PDF linked from the official MIDI Association page opened without an account. [SOURCE 2]

**Posters.** [TESTED] `midi`. The related `rmi` poster shows a RIFF wrapper around an SMF.

## Structure

[TESTED] This 42-byte format 0 file sets a tempo and holds note 60 for half a second. Run `python3 docs/anatomy/research/midi-check.py`. The checker verifies the chunk bounds and terminating event. Mido 1.3.3 opened the file and returned the expected tempo, note events and duration.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Header ID | [TESTED] MThd. Starts the Standard MIDI File header chunk. |
| 4 | 4 | len | Header length | [TESTED] 6 bytes. Length of the header body. |
| 8 | 2 | hdr | Format | [TESTED] Format 0. One track holds the sequence. |
| 10 | 2 | len | Track count | [TESTED] 1 track. Number of MTrk chunks. |
| 12 | 2 | hdr | Division | [TESTED] 480 ticks per quarter note. Selects metrical timing. |
| 14 | 4 | sig | Track ID | [TESTED] MTrk. Starts the track chunk. |
| 18 | 4 | len | Track length | [TESTED] 20 bytes. Size of the track event stream. |
| 22 | 1 | len | Delta time | [TESTED] 0 ticks. Delay since the previous event. |
| 23 | 1 | hdr | Meta event status | [TESTED] 0xFF. Introduces a meta event. |
| 24 | 1 | hdr | Meta event type | [TESTED] Set Tempo (0x51). Selects the event meaning. |
| 25 | 1 | len | Meta data length | [TESTED] 3 bytes. Length of the meta payload. |
| 26 | 3 | dat | Tempo | [TESTED] 500,000 µs per quarter note. Sets the quarter-note duration. |
| 29 | 1 | len | Delta time | [TESTED] 0 ticks. Delay since the previous event. |
| 30 | 1 | hdr | Channel message status | [TESTED] Note on, channel 1. The upper nibble is the message type. The lower nibble encodes channel 1 as zero. |
| 31 | 1 | dat | Note number | [TESTED] Note 60. Selects the key. |
| 32 | 1 | dat | Velocity | [TESTED] 64. Velocity of the note message. |
| 33 | 2 | len | Delta time | [TESTED] 480 ticks. Delay since the previous event. |
| 35 | 1 | hdr | Channel message status | [TESTED] Note off, channel 1. The upper nibble is the message type. The lower nibble encodes channel 1 as zero. |
| 36 | 1 | dat | Note number | [TESTED] Note 60. Selects the key. |
| 37 | 1 | dat | Velocity | [TESTED] 64. Velocity of the note message. |
| 38 | 1 | len | Delta time | [TESTED] 0 ticks. Delay since the previous event. |
| 39 | 1 | hdr | Meta event status | [TESTED] 0xFF. Introduces a meta event. |
| 40 | 1 | hdr | Meta event type | [TESTED] End of Track (0x2F). Selects the event meaning. |
| 41 | 1 | len | Meta data length | [TESTED] 0 bytes. Length of the meta payload. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read format 0, one track and 480 ticks per quarter note.
2. [TESTED] Use the chunk length to bound the events. The first event sets the tempo.
3. [TESTED] Start note 60. Read the two-byte delta time before Note Off and release the note one quarter note later.
4. [TESTED] Read the zero-length End of Track meta event.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The length of a chunk is a four-byte big-endian integer. A delta time is a variable-length quantity with at most four bytes and a maximum value of `0x0FFFFFFF`.
- [SOURCE 1] Standard MIDI File defines no checksum field. The length fields bound the chunks and the End of Track event closes each track.
- [TESTED] This map is for format 0 with metrical timing and explicit channel-message status bytes. SMPTE timing, multiple tracks and running status are outside the sample.

## Questions and answers

**What identifies the file?** [SOURCE 1] The first chunk has the type `MThd`. Its data gives the format, number of tracks and time division.

**What differs between formats 0, 1 and 2?** [SOURCE 1] Format 0 uses one track. Format 1 holds one sequence in one or more synchronous tracks. Format 2 contains independent track sequences.

**How do I read a delta time?** [SOURCE 1] Read seven value bits from each byte, most significant group first. A high bit of one means another byte follows.

**What is the note duration in the sample?** [TESTED] Note Off follows Note On by 480 ticks. With 480 ticks per quarter note and 500,000 microseconds per quarter note, it lasts half a second.

**What is running status?** [SOURCE 1] A channel event can omit the status byte when the previous event supplied the same running status. The rule applies across the delta time. Meta and SysEx events cancel running status.

**How does the track finish?** [SOURCE 1] Its last event must be End of Track, meta type `2F` with data length zero. It still has a delta time.

## Web references

- [SOURCE 1] [MIDI Manufacturers Association RP-001 PDF](https://drive.usercontent.google.com/download?id=1t4jcCCKoi5HMi7YJ6skvZfKcefLhhOgU&export=download)
- [SOURCE 2] [MIDI Association Standard MIDI Files specification page](https://midi.org/standard-midi-files-specification)
- [SOURCE 3] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
