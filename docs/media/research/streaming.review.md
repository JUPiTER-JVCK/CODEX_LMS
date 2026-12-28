PASS

Second review of `streaming.md` (md5 `f6357496eedca49a9c988f58020c87ef`) with `streaming-checks.py` (`2ff996c7af185072d484aa1e30838b42`), 28 December 2026. The checks file exits 0 with ffmpeg 6.1.1 and Python 3.14.6. All 5 findings and all 14 points are closed. What is new is small and stands under "For the builder and the lead".

## The first findings

| # | Finding | State |
| --- | --- | --- |
| 1 | `inspect.py` stops step 1 on Python 3.14 | **Closed.** `check_stream.py`. Step 1 starts and serves on 3.14.6 from the unpacked folder. The checks file now also refuses any supplied name that Python's own library uses |
| 2 | `data/rfcs.json` missing | **Closed.** Section 8, item 12. Both titles agree with the RFC Editor's index; nothing goes into `extra`. See point 1 below |
| 3 | The share was not tested | **Closed.** Lab: at 7 Mbit/s, forgetting the 80% gives 6, and so does "nearest to the budget"; the right answer is 3. No setting shows 5.6. Exercise: both wrong solutions are now rejected |
| 4 | False durations in `low` | **Closed.** Six times 2.000 s in all three renditions |
| 5 | Missing homes | **Closed.** `tcp#congestion`, `net-reach#nq`, `vpn#leaks` in the table; `httpclient-explore` as item 13. The old sentence of item 13 occurs once. All five new link targets exist |

## The first points

| # | Point | State |
| --- | --- | --- |
| 1 | `video` first | closed, "Order" in section 8 |
| 2, 3 | more checks for `summary` and `lost` | closed |
| 4 | average of `mid` | closed: 30,381 against 28,827, explained |
| 5 | `HTTPError` | closed, with a link |
| 6 | one folder in the zip | closed: `stream/` |
| 7 | Systems A to D | closed. The name DVB-T comes from ETSI TR 101 290 (source 33). It names the DVB-T system and refers to EN 300 744, the standard that BT.1306-9 lists for System B |
| 8 | "up to about a second long" | closed |
| 9 | second edition of HLS | closed as an instruction for the day of building. Looked up again today: still "In Final Review" since 21 December, no number, not in the RFC index |
| 10 | Safari | closed: no "only" |
| 11 | sound alone, satellite and cable | closed, one sentence each |
| 12 | two buffer settings with the same evidence | closed: 2 Mbit/s instead of 1.5; every control now changes the evidence from every setting |
| 13 | MPD not in the checks file | closed |
| 14 | study time | closed, see below |

## For the builder and the lead

1. **`data/rfcs.json` first.** Item 12 must be in the branch before the builder starts: without it the first build stops, and the file is not among those a builder may change. The build also reads numbers in links, so `rfc-editor.org/rfc/rfc3551` in the chapter needs an entry too.
2. **The BBC figure:** its report is from 2017 and counts from the encoder's input; our model counts from the camera. Write "the BBC reported 3 to 6 seconds for its broadcasts in 2017". The conclusion does not change.
3. **`streaming-ex-cache`:** the answer lost its second half. Print "playlists for seconds, segments for long". `scale` teaches both.
4. **The checks file also holds `LIVE`, `STARTER` and the exercise assertions.** Line 3 of the brief does not name them. Build `stream.zip` from the same `live.py` and `check_stream.py` that lie in `labs/streaming/`, and let `test/streaming.py` compare them.
5. **Steps 2, 6 and 7:** print the full addresses, `http://127.0.0.1:8000/master.m3u8` and `http://127.0.0.1:8001/live.m3u8`. The brief shortened them.

## What was checked again

**The project, from an empty folder with the zip alone** (85 KB, 113,000 characters as base64), on Python 3.14.6. I finished `check_stream.py` myself from the text of steps 3 and 4:

| Rendition | Declared peak, average | Measured peak, average | Statuses | Starts with a key frame |
| --- | --- | --- | --- | --- |
| `low` | 40,608, 23,312 | the same | six times 200 | 0 and 3 only |
| `mid` | 71,440, 28,827 | 71,440, 30,381 | `seg4.ts` 404 | all five |
| `high` | 41,109, 41,109 | **130,096**, 41,109 | six times 200 | all six |

Exactly the three intended faults remain. The checks file also compares sizes, codecs, time stamps and packet counters, and finds no fourth. `live.py` listens on `127.0.0.1` only: the socket list shows that address alone, and a request to the machine's other address is refused. Its playlist moved from piece 0 to 13 in half a minute, with two restarts marked. Safari and all Mac steps: **NOT RUN**.

**Time.** The book rounds to the nearest five: `in_fives()` in `tools/restructure.py` is `5 * round(x / 5)`, and 117.54 gives **120**. It is 0.04 above the border, so a cut of about nine words gives 115. Whichever `tools/study_times.py` says after the build is right. Not padded.

**What was cut for the word limit** (5,998 of 6,000): the origin of the first four television systems, one closing sentence in `broadcast`, a few claim notes and the text of points 3 to 5. No fact, section, lab or answer that the chapter needs is gone.

**The aerial.** Limited to "a stream with ordinary segments", with the BBC's figures from source 36 and "Low-latency streams can draw level" from source 5. Both sources say so.

**Exercises.** Nine wrong solutions of my own that were not in the checks file, at least two for each function, are all rejected.

**Sources opened today:** 2, 27, 28, 33 and 36 again, and the RFC Editor's index. The others were opened for the first review and their claims have not changed. Source 30 (`atsc.org`) was not requested; `iso.org` was not contacted. No request was refused.

**Unchanged and still right:** coverage of both rows, unused IDs, the place between `webproto` and `capture`, one right answer in each lab, still pictures without flashing, `ASCII(...)` pictures, no locked box, no real or public test stream, nothing on recording or decrypting protected streams.
