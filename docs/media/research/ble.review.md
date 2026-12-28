PASS

Second review of `ble.md` (md5 `576675524e23d5e47aa5d46260da29b5`) with `ble-checks.py` (md5 `bf8f62120bd00f1c77581f63a4a3ca84`), 28 December 2026. The checks file exits 0 (117 checks). My finding and all ten points are closed. Nothing new blocks the chapter. Six small points for the builder and three for the lead follow.

## The finding and the ten points

| # | Point | Now |
| --- | --- | --- |
| Finding | Lab shows rates over A2DP's limit | Closed. Both limits stand in the draft, in the lab's evidence ("within" or "over") and in the checks file. My own count still gives 34 of 96 over. The question's setting gives 375 kbit/s, and 136 is shown nowhere |
| 1 | Pairing: say what stays the same | Closed, with the link to `#ble/pairing` |
| 2 | HCI logs hold BLE keys too | Closed |
| 3 | USB endpoints "normally" separate | Closed |
| 4 | "Everything so far was Low Energy" | Closed, with a link to the first table |
| 5 | The last join flag is always 0 | Closed |
| 6 | Run block does not know dual channel | Closed by the comment |
| 7 | Feedback for 74 | Closed: "Compare dual with stereo" |
| 8 | Order and width of the formula picture | Closed: one order, short lines, `ASCII(...)` stated |
| 9 | The count byte | Closed: Number of Frames, lower four bits |
| 10 | tshark 4.2 against Wireshark 5.0; the checks file after building | Closed: both are stated |

## The PHY count, from the specification text

Section 3.2.2 of the architecture part ("LE generic packet structure") in each version:

| Core version | It says | Which |
| --- | --- | --- |
| 5.0 and 5.4 (opened) | "based on three PHYs" | LE 1M, LE 2M, LE Coded |
| 6.0, 6.1, 6.2, 6.3 (opened) | "based on four PHYs" | the three, and LE 2M 2BT, "used only for Channel Sounding" |
| 7.0 (opened) | "based on five PHYs" | the four, and LE HDT |

- S=8 (125 kb/s) and S=2 (500 kb/s) are called "two coding schemes" of **one** PHY, LE Coded, in every version.
- **The researcher is right**, and my first review was incomplete. The book's four rows are three PHYs. My remark compared only the count with Core 7.0.
- **Wrong today:** `ble#ble-phy` ("There are four ways to do it, called **PHYs**"), `ble#stack` ("the four PHYs"), the first goal of `ble` ("the four BLE PHYs"), and `rfdev-nrf#follow` ("one of the four PHYs"). Core 6.0 to 6.3 also count four, but not these four.
- **Not wrong:** the heading "four ways to send", the caption "One radio, four speeds", the table, the run block and the key term "LE Coded PHY". There are four ways and four speeds.
- **The proposed sentences are right.** Nordic's page for the nRF52840 lists "Bluetooth 5 – 2 Mbps, 1 Mbps, 500 kbps, and 125 kbps", which is those three PHYs with both codings. "One without GFSK" is LE HDT. "One of the PHYs of" is right for 2M.
- Each old sentence occurs once, and no other place in the book gives the count. I searched every exercise, question, project and lab in `ble`, `rfdev-nrf` and the five other radio chapters that could use it: no answer depends on the count.

## What else is new or changed

- **PacketLogger.** The reason is right: link keys and LE long-term keys do cross HCI. Source 18 supports only that the tool logs "all Bluetooth traffic being transmitted on the computer". It is an archive page from 2012.
- **Section 9.** The project is now shown to Gotti as going beyond his request, with its 60 minutes. The recommendation is fair: the lab cannot show that the configuration allows a range while each frame names the bitpool used. I agree with it.
- **Project.** The capture is byte for byte the one I worked through before. Step 3 no longer gives away the 47 bytes. Step 4's new question has a clear answer: the frames use bitpool 17, not 53.
- **Study time.** Real `minutes()`: 124.39 today, 144.45 with drafts, analogies and practice, 144.6 with the PHY change too. Shown as **145**.
- **The dropped link to `rfdev-alfa#composite`.** No home is missing. That section is the home of one USB device with several interfaces, and `bredr` no longer mentions this. `#rfdev-alfa/endpoints` and `#ble/stack` (controller, host, HCI) are linked. Coverage's row on device hardware is still covered.
- **Limits.** 1,800 of 1,800 words by the checks file's count, ten headings, all seven new IDs unused, no locked box touched. New sources 18 to 20 opened and support their claims, as limited above.

## For the builder

1. **"a lossy codec" and "CD sound" have no link in the draft.** Section 8 lists the links for later. `ble` is built in wave C, after `sound`, so put in every listed link whose target exists by then. Rule 5 needs the one to `#sound/smaller`. If `sound` were missing, use `#codes/lossy`.
2. **Write out two names at first use:** "**SDP**, the Service Discovery Protocol," and "a **PSM** (protocol/service multiplexer)". The new draft lost the first, and the style guide asks for it.
3. **PacketLogger sentence: tell the reader what to do.** It says why the book leaves the tool out, but the old advice has gone. Add: "If you ever make such a log, guard it like a password file."
4. **PHY sentence, "Core 7.0 has two more".** The reader has not met "Core". Write "Version 7.0 of the specification has two more".
5. **`bredr`, HCI bytes.** The draft no longer says who sends what. The goal is "what crosses HCI", so write "`01` command (to the controller), `02` data, `03` voice, `04` event (from it)".
6. **PHY changes only after Gotti's yes** to question 2. Heading, table and IDs stay.

## For the lead

1. **Section 9 no longer says that coverage asked for one section and the brief has two.** Mention it at Gate 1. Together they are 7 minutes of text and 13 of practice.
2. **Question 2 says "four PHYs" is wrong today.** That is right for the book's list. If Gotti asks: Core 6.0 to 6.3 also say four, but count LE 2M 2BT and not the two codings.
3. **The PHY change touches `chapters/ch_rf_05_nrf.py`**, which is not the `ble` builder's file. Make that edit yourself, or allow it.

## Not run or not checked

Every Mac step and Wireshark 5.0 are NOT RUN. I did not open Core 5.1 to 5.3. I did not check whether today's PacketLogger hides keys. No request was refused, and the three barred sites were not fetched. A few addresses that I guessed for older specifications and one for the link layer returned 404.
