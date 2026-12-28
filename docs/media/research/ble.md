# Research brief: Bluetooth Classic, for chapter `ble`

**[TESTED]**: run by `ble-checks.py` (ffmpeg 6.1, tshark 4.2). Sources read 28 December 2026.

## 1. Identity

R8, `ble`, part `rf`; `needs` unchanged. **125 → 145 minutes** [TESTED]: today's 124.4; `bredr` 278 words, 5 code lines, 2.2; `a2dp` 380 words, 14 code lines, 4.7; practice 13.0; total 144.3.

## 2. Already in the book

Linked: `ble#family`, `#stack`, `#pairing`, `#weak`; `rfdev-alfa#endpoints`; `hw-embedded#uart`; `os-internals#scheduling`.

## 3. After this chapter the reader can

- Say how Classic shares a piconet, and what crosses HCI.
- Compute an SBC frame length and bit rate, and say why a call sounds different from music.

## 4. Sections

### `bredr` (follows `sc`): Bluetooth Classic: taking turns

**Draft.** Since the [first table](#ble/family), everything was Low Energy. Stereo music over A2DP uses the other radio, Classic.

A Classic network is a **piconet**: a central and peripherals that follow its clock and hopping pattern, at most seven of them active. Time is cut into slots of 625 µs, and a packet fills up to five. For data, a peripheral sends only just after the central addresses it, so the central **polls** them. It schedules by demand; strict turns would be [round robin](#os-internals/scheduling).

The data link, **ACL**, resends unacknowledged packets. A voice link, **SCO** or **eSCO**, has slots reserved at fixed intervals in both directions, because late speech is useless.

On a [serial line](#hw-embedded/uart) a byte before each [HCI](#ble/stack) packet gives its kind: `01` command, `02` data, `03` voice, `04` event. Over USB they normally use separate [endpoints](#rfdev-alfa/endpoints).

The [pairing methods](#ble/pairing) are the same, but the controller's link manager runs them, not SMP in the host. It then hands the host the **link key** over HCI to store, and asks for it next time. The controller does the link encryption too. This book leaves out Apple's PacketLogger, since HCI logs can hold Classic link keys, Low Energy long-term keys and readable data.

In L2CAP, where BLE used fixed channels, a Classic program opens a channel when it needs one and names the service by a **PSM**, much like a port number. **SDP** is the directory of what a device offers and how to reach it. **RFCOMM** imitates serial cables, for the Serial Port Profile and hands-free commands. A **profile** is the rulebook for one job: which protocols and settings both ends must use.

**Analogy.** A class where only the pupil just named may speak.

**Picture** (checks file): the Classic stack.

**Claims.** Piconet, links, HCI, keys [SOURCE 2-7]; PSM, SDP, RFCOMM, profile [SOURCE 2, 8, 9, 11]; PacketLogger [SOURCE 18].

### `a2dp` (follows `bredr`): Music over Classic: A2DP and SBC

**Draft.** **A2DP**, the Advanced Audio Distribution Profile, sends music from a source (a phone) to a sink (headphones). It uses **AVDTP** to set up a stream: discover what the other end has, ask what it can do, set one configuration, open, start. Those messages use one L2CAP channel and the sound a second. It runs on the data link, so a lost packet can be sent again while the sink plays from a buffer.

Every A2DP device supports **SBC**, Low Complexity Subband Coding, a lossy codec. Others, such as AAC, are optional.

SBC splits a short stretch of sound into 4 or 8 frequency bands, giving one sample per band in each **block**. A frame holds 4 to 16 blocks. The **bitpool** is a budget of bits per block, shared so that louder bands tend to get more, and quiet ones perhaps none. Stereo and joint stereo **share** the bitpool between two. In dual channel **each channel gets the whole of it**. Joint stereo can store a band as the sum and difference of left and right, with a flag per band (the last is always 0).

A frame is 4 bytes of header, a 4-bit scale factor (the band's size) for each band of each channel, any join flags, and the samples. The settings alone fix its length, and so the bit rate. For joint stereo at 44.1 kHz the specification recommends a bitpool of 53 for high quality: 119 bytes, 328 kbit/s, under a quarter of CD sound's 1,411. A2DP allows at most 320 kbit/s for mono and 512 for two channels. Several frames share one packet, and the sink can report its delay, so video can be kept in step.

**A call is different.** The microphone needs a voice link and a speech codec, such as mSBC, a relative of SBC, sampled at 16 kHz. Apple warns that sound gets worse while the microphone is in use.

The **Video Distribution Profile** (VDP) sends video over AVDTP, with H.263 as its required codec. **LE Audio** is a separate design on the Low Energy radio, with its own codec, **LC3**, and no A2DP or SBC. In December 2026 A2DP 1.4.1, VDP 1.1 and LE Audio's basic profile are all listed as adopted.

**Analogy.** A fixed pocket money: two children share it, or (dual channel) each gets the full sum.

**Picture** (checks file): the frame formulae.

**Run** (checks file): four recommended settings.

**Claims.** A2DP, SBC, limits [SOURCE 1], arithmetic [TESTED]; AVDTP [SOURCE 10]; calls [SOURCE 12, 17]; VDP, LE Audio, status [SOURCE 13-16].

## 5. Lab

`lab-ble-sbc` (widget `blesbc`), in `a2dp`: **Build an SBC frame.**

**Controls:** sample rate 44.1 or 48 kHz; mode mono, dual, stereo, joint; blocks 8 or 16; bands 4 or 8; bitpool 19, 35, 53. **Evidence:** the frame's parts in bits, length, milliseconds, kbit/s, and "A2DP's limit: 320 kbit/s for mono, 512 for two channels", marked "within" or "over". Every control changes it [TESTED].

**Question:** "Dual channel, 44.1 kHz, 16 blocks, 8 bands, bitpool 31. How many bytes is one frame?" No setting shows 136 [TESTED].

- **136** (right): "Each channel gets 31 bits in each of 16 blocks: 124 bytes, plus 4 and 8."
- 74: "You let the channels share the bitpool. Compare dual with stereo."
- 75: "That is the joint stereo sum, flags included."
- 124: "Samples only: the frame has other parts."

## 6. Project

`ble-project-a2dp`, **Follow a music stream**, 60 minutes, intermediate. Supplied: a made-up HCI capture as hex, with a Python line saving `a2dp.pcap`.

1. In Wireshark, list the PSMs opened, then the AVDTP commands.
2. Find what the sink offers and what the source set. Both give the bitpool as a range, 2 to 53.
3. Copy into Python one media packet's bytes after the count byte, which Wireshark calls Number of Frames (its lower four bits hold the 5). A frame begins `9c`, a settings byte, then the bitpool. With step 2's settings, check that five frames of the computed length fill the data.
4. Work out the bit rate (129.5 kbit/s). Why is it far below 328?
5. Optional, your own Mac: `system_profiler SPBluetoothDataType` (NOT RUN; output UNVERIFIED). Delete addresses, serial numbers and names before sharing.

Steps 1 to 4 [TESTED]; names are tshark 4.2's (Wireshark 5.0 NOT RUN). Never capture other people's devices.

## 7. Practice

- `ble-ex-route` (think): "Name link, protocol and codec: (a) music to headphones; (b) a call on that headset; (c) a GPS receiver seen as a serial port; (d) LE Audio hearing aids." Answer: (a) ACL, AVDTP, a shared codec; (b) SCO or eSCO, RFCOMM commands, a speech codec; (c) ACL, RFCOMM, none; (d) LE, its own profiles, LC3.
- `ble-classic-checkpoint`:
  1. Why can a Classic HCI log expose a link key? **The controller hands it to the host.** Wrong: inquiry broadcasts it; SDP publishes it; HCI is radio.
  2. An SBC source keeps its settings as a song falls silent. Bit rate? **The same.** Wrong: falls; zero; rises.
  3. Why does music turn dull when a headset microphone opens? **A two-way voice mode takes over.** Wrong: LE Audio takes over; SDP closes; hopping stops.

## 8. Build spec

**Files:** edit `chapters/ch_wl_02_ble.py`; add `src/ws-ble.js` (`__v3lab` controls, no new CSS), `labs/ble/make_a2dp.py` (from the checks' `capture()`), `labs/ble/a2dp-hex.txt`, `test/ble.py`. Pictures are `ASCII(...)`. `ble-checks.py` is no test: it fails after building.

**Text changes** (no locked box):

1. Opening: after "made-up smart lock." add "[Bluetooth Classic](#ble/bredr) follows the pairing story."
2. `family`: "The rest of this chapter … at the end." → "Most of this chapter is about BLE. [Classic](#ble/bredr) follows LE pairing, and its weaknesses are in [the table](#ble/weak)."
3. Subtitle: append "; and Bluetooth Classic, A2DP and the SBC codec".
4. Goals: add section 3's.
5. `summary`, first item: add "Classic carries music with A2DP and SBC." as its second sentence.
6. Closing: "and name the classes" → "say how Classic streams music, and name the classes".
7. Terms: piconet, ACL and SCO, PSM, SDP (Bluetooth), RFCOMM, profile (Bluetooth), A2DP, AVDTP, SBC, bitpool.

**Lead:** times, `dist/`, tables; `test/ble.py` in CI.

**Links to add later:** "lossy codec" → `#sound/smaller`; "CD sound" → `#sound/pcm`; "kept in step" → `#video/sync`; "Over USB" → `#hardware/usb`; from `sound#pc-audio` and `video#codecs` → `#ble/a2dp`; from `hardware#plug` → `ble`.

**Only if Gotti says yes** (PHY count). The table's four rows are three PHYs; Core 7.0 defines five [SOURCE 2, 19, 20].

- `ch_wl_02_ble.py`, `stack`: "The next section compares the four PHYs." → "The next section compares the PHYs."
- Same file, `ble-phy`: "There are four ways to do it, called **PHYs**. They use the same 40 channels and differ in speed and reach:" → "A way of doing it is a **PHY**. Bluetooth 5 and the nRF52840 have three: LE 1M, LE 2M and LE Coded (two codings). Core 7.0 has two more, one without GFSK. The three use the same 40 channels and differ in speed and reach:"
- Same file, goals: "Calculate the airtime of the four BLE PHYs" → "Calculate BLE airtime on LE 1M, LE 2M and both LE Coded codings"
- `ch_rf_05_nrf.py`, `follow`: "It also loses the connection if the devices change something in a packet that it missed: a new channel map, a new interval or a move to the faster 2M PHY, one of the four PHYs of [Bluetooth and Bluetooth Low Energy](#ble/ble-phy)." → the same, with "one of the PHYs of".

Table, heading and exercises stay.

## 9. Open questions for Gotti

1. The project goes beyond your request (60 minutes outside study time; the chapter's first). Recommend yes: only it shows the configuration allows a range of bitpools and each frame says which is used.
2. Make section 8's PHY correction? Recommend yes: "four PHYs" is wrong today.

## 10. Sources

B=https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/ ; C=B+Core_v7.0/out/en/ (2 November 2026); A=C+architecture,-change-history,-and-conventions/

1. A2DP: B+a2dp_v1-4-1_1752513648/A2DP_v1.4.1/out/en/index-en.html
2. Architecture: A+architecture--arch-.html
3. Baseband: C+br-edr-controller/baseband--bb--specification.html
4. HCI UART: C+host-controller-interface/uarttransport-layer-hci-uart--specification.html
5. HCI USB: C+host-controller-interface/usbtransport-layer-hci-usb--specification.html
6. HCI: C+host-controller-interface/host-controller-interface--hci--functional-specification.html
7. Security: C+br-edr-controller/security-sec--specification.html
8. L2CAP, SDP: C+host/logicallinkcontrol-andadaptationprotocol-l2cap--specification.html ; C+host/service-discovery-protocol--sdp--specification.html
9. Assigned Numbers: B+Assigned_Numbers/out/en/Assigned_Numbers.pdf
10. AVDTP: https://www.bluetooth.org/DocMan/handlers/DownloadDoc.ashx?doc_id=260860
11. RFCOMM: https://www.bluetooth.org/docman/handlers/DownloadDoc.ashx?doc_id=263754
12. HFP: B+hfp_v1-10_1777579152/HFP_v1.10/out/en/index-en.html
13. VDP: B+vdp_v1-1_1767010666/VDP_v1.0/out/en/index-en.html
14. BAP: B+bap_v1-0-3_1782503972/BAP_v1.0.3/out/en/index-en.html
15. Status: https://www.bluetooth.com/specifications/specs/
16. LE Audio: https://www.bluetooth.com/learn-about-bluetooth/feature-enhancements/le-audio/
17. Apple: https://support.apple.com/en-us/102217
18. Apple (archive): https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/Bluetooth/BT_Bluetooth_On_MOSX/BT_Bluetooth_On_MOSX.html
19. History: A+core-specification-change-history.html
20. nRF52840: https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/keyfeatures_html5.html
