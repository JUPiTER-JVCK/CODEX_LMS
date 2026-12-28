PASS

Second review of `hdmi.md` (md5 `d7063d3e4f42c08ae77ad941b08d3feb`) with `hdmi-checks.py` (md5 `bc965cef1e48e41a653502d315ca9cf4`), 28 December 2026. The checks file exits 0. All 4 findings and all 13 points of the first review are closed. Nothing new would make the chapter wrong, unsafe, unbuildable or outside the rules. Five small points for the builder and one for the lead follow.

## For the builder

1. **`hdmi-ex-dp-link`: a mask one bit too wide still passes.** `dpcd[2] & 0x3F` is accepted, because no test sets bit 5, which the kernel lists as a flag since DisplayPort 1.3. Add `assert dp_link(bytes([0x14, 0x1E, 0xE4])) == (8.1, 4)`.
2. **`dp-adapters`, third line of the picture: "HDMI output --TMDS-->".** A newer HDMI output can also send FRL. Write `--HDMI-->`.
3. **`displayid`: panel C is not a download, but panels A and B are.** After "constructed like the others", add "and not among the downloads", so that nobody looks for it.
4. **First picture of `displayport`.** The hot plug line runs one column past the AUX arrow. Shorten it.
5. **If Gotti cuts the Python exercise,** the byte codes in `dp-aux` ("the byte 06 means …" to "the low five bits are the count") have no use left. Shorten them to one sentence.

## For the lead

1. **`hardware.md`** leaves the link to the DisplayPort section for later (line 512). The address is `#hdmi/displayport`. Its draft of `usb` still points to `#hdmi`.

## The first review

| # | Finding | State |
| --- | --- | --- |
| 1 | Pictures as `art` widgets could not be built | **Closed.** Four `ascii` blocks, 14 lines, no new art file |
| 2 | Adapter lab showed something false; question 2 was not a lab question | **Closed.** The lab is gone |
| 3 | HDMI Ethernet Channel: a remark of 2016 used for today | **Closed.** The quotation is gone, the cable page is dated |
| 4 | Gotti was not told what goes beyond his request | **Closed.** Section 9, item 1 |

| # | Point | State |
| --- | --- | --- |
| 1 | Exercise accepted a solution that ignores the lanes | Closed; point 1 above is a smaller gap |
| 2 | USB-C to HDMI was missing | Closed |
| 3 | Type 2: a buyer cannot read a register | Closed: "The packaging should name the largest mode" |
| 4 | "built for one direction" | Closed: "usually" |
| 5 | Flag byte 84 | Closed: `C4`, and `C2` for two lanes |
| 6 | UHBR column against 128/132 | Closed: the text now names error correction |
| 7 | 4K30 without a colour depth | Closed: the question is gone |
| 8 | DisplayID 2.1 sentence | Closed: removed |
| 9 | Edit by `images.md` not named | Closed |
| 10 | Second project after the first | Closed: there is no second project |
| 11 | "so screens can be chained" | Closed: "through a hub or through a monitor that passes streams on" |
| 12 | Padding only implied by the slides | Closed: the claim line says so |
| 13 | Checks file works only before building | Closed: stated in both files |

## What I checked again

**Dropped parts.** Nothing refers to the adapter lab, the dock exercise, the second project, `dp-streams` or the `dpcd` file any more: not the goals, the checkpoint, the glossary, the summary, the build spec or another brief. "Dock" appears once, as an example in the text on USB-C. Sources 1 to 25 are all used and all listed. No checkpoint question asks about something that was removed.

**Adapters.** A reader who buys on this text is not misled:
- Passive works only from a DP++ socket to an HDMI screen. Type 1 stops at 1080p60 as the example.
- HDMI output to DisplayPort monitor needs an active converter, usually for one direction, perhaps with its own power.
- USB-C to HDMI: first that a USB-C socket need not offer the mode at all, then that the adapter is a converter and that its promised modes count. The DisplayPort FAQ and source 16 support this.
- Checkpoint question 3, the mistakes list and the summary say the same.

**HDMI Ethernet Channel.** Every sentence is supported. The cable page lists "with Ethernet" for Standard, High Speed and Premium High Speed, and does not mention Ethernet for the two Ultra cables. The commands in the AV.link paragraph (turn on, play) are in source 22.

**Study time**, through the real `minutes()` with the drafts and practice as real blocks:

| Version | Brief | Mine | Shown |
| --- | --- | --- | --- |
| Today | 135.5 | 135.53 | 135 |
| Full brief | 175.5 | 175.79 | 175 |
| Full brief with the analogies printed | – | 176.22 | 175 |
| All six extras cut | 144.9 | 145.12 | 145 |

**Section 9.** The table is right. Without the lab I get 170, without the Python exercise 165, without the thinking question 170, without the checkpoint 170, without the MST sentences 175, without the pictures 175. All six together are 30.67 minutes. It says what was asked for, what goes beyond it, that each part can be cut alone, and what is recommended. Gotti can decide from it. The recommendation is reasonable: one lab, one exercise, one question and one checkpoint are normal for a section of this size. The title question lists every place I know of.

**Exercise.** The solution passes. Rejected, besides the seven in the checks file: 128/132 for every rate, always 24 bits, always HBR3, two lanes counted as four, 16/18, the clock of the visible frame, one lane only, the rate read from address 0. `& 0x0F` passes, which is harmless: lane counts are 1, 2 and 4.

**Pictures.** `ASCII(...)` makes a code block, so the lines count as study time, as the brief says. They use only plain characters, so the box check in `tools/lint_ascii.py` does not apply to them.

**Edits by other briefs.** `screens.md` (section 8, item 3), `images.md` (section 8, item 7) and `video.md` (section 8, item 5) are named and not drafted twice. I checked that all three still say what the brief claims. They touch `panels`, the opening, `chroma` and `timing`; this brief changes none of those.

**Rules.** The 9 new IDs are unused, the four new terms are not yet in the glossary, no existing ID changes, and `hdmi-project` stays as it is. The longest section draft has 545 words. All five coverage rows are covered. The chapter has no locked box. Nothing describes a way around HDCP.

**Lab.** One right choice: 25.92 carries 21.384, while 17.28, 12.96 and 19.342 do not. No setting shows 21.384.

**Sources.** All 25 were opened for the first review. No new source was added, so I compared the changed sentences with those copies and fetched nothing. Nothing was refused.

NOT RUN: a build, the browser tests, any Mac command, any display, cable or adapter.
