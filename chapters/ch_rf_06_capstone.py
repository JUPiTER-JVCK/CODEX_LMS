from rf import *

# The last chapter of Wireless and Radio. Lab: rfreport. It cites the fixtures and captures of the chapters before it.
ITEMS = [
    ('LabNet-6 requires protected management frames.', True, 'In scope. wifi-beacons.pcap, packets 3 and 6, wlan.rsn.capabilities.mfpr = 1.'),
    ('NextDoor uses WPA2.', False, 'The BSSID 02:99:99:00:00:09 is not on the asset list. Leave the neighbour out, even if the statement is true.'),
    ('The lab sensor’s carrier moved 8 kHz over five sweeps.', True, 'In scope and measured: rtl_power_433.csv. The report must add that a receiver warming up could cause part of it.'),
    ('The lab room reached 85 °C at 11:10.', False, 'The reading is real, but the claim is not supported: the readings before and after are normal. Report a suspect reading instead.'),
    ('The 6 GHz access point is switched off, because the 6.12.28 computer could not hear it.', False, 'That computer’s regulatory setting disables 6 GHz. The access point was never tested, and wifi-beacons.pcap contains its beacons.'),
    ('LabLock paired with Just Works and has no protection against an active attacker.', True, 'In scope. ble-pairing.pcap, packets 5 and 6: capability 0x03, MITM flag off.'),
    ('The adapter can inject frames on kernel 6.18.', False, 'A mode in a driver’s list is a claim by the driver. Nobody tested injection.'),
]

blocks = [
    P('''[Testing Wireless Security](#wltest) ended by showing how to write one finding: what is wrong, how bad it is, and how somebody can repeat it. “What radio devices do I own, and what do they give away?” It is a small question with a surprisingly good answer: a list you can defend. In this capstone you combine the Wi-Fi adapter, the SDR and the nRF52840 dongle in one short report about an imaginary home lab.
    A page full of decoded data is not a report. A report says what was allowed, what was observed, what it means and how somebody else can repeat it. You will plan the observation, put several clocks on one timeline, work through the layers, decide how serious each finding is with the [four questions](#wltest/severity), and read a complete sample report before you write your own.'''),
    permission(),
    no_hardware('All evidence comes from the lab files of the earlier chapters on radio and its three instruments.'),

    H2('One question, three instruments', 'plan'),
    ASCII('''
      ⟪y:scope + permission⟫ ──▶ ⟪b:observe⟫ ──▶ ⟪b:capture + hash⟫ ──▶ ⟪b:decode⟫
              ▲                                              │
              │                                              ▼
          ⟪g:report⟫ ◀──────── ⟪g:validate⟫ ◀──────── ⟪b:interpret⟫
                          ⟪d:second capture,⟫      ⟪d:asset list first⟫
                          ⟪d:CRC, other tool⟫
    '''),
    TABLE(['Instrument', 'Good question', 'Blind spot'], [
        ['Wi-Fi adapter', 'Which of my access points require PMF, protected management frames?', 'one channel at a time; limits set by country and driver'],
        ['RTL-SDR', 'Does my sensor transmit, and is its frequency steady?', 'short messages between sweeps; nothing above 1766 MHz'],
        ['nRF52840 dongle', 'How does my lock pair? Which channel does my mesh use?', 'one radio, one channel or one connection'],
    ], 'Choose the instrument by its blind spot'),
    P('''None of these can prove that a device is absent. “Not heard on channel 15 from 14:00 to 14:10” is a result. “There is no Zigbee network” is not.'''),

    H3('Plan the session before you plug anything in', 'session'),
    P('''Good evidence is mostly decided before the first packet. Write one line for each question, and choose instrument, place, channel, duration and *what would count as an answer*:'''),
    TABLE(['Question', 'Instrument and setting', 'How long', 'Answer if…'], [
        ['Does each access point require PMF?', 'adapter, monitor mode, the AP’s own channel', '10 seconds each', 'the RSN element, the list of a network’s ciphers and key methods, is read from two beacons'],
        ['How does the lock pair?', 'dongle with BLE sniffer firmware, 1 metre away', 'one pairing, repeated once', 'pairing request and response are both captured'],
        ['Does the sensor use a fixed ID?', 'SDR with `rtl_433`, own model only', 'one hour, then again after a battery change', 'two IDs can be compared'],
        ['Is the sensor’s carrier steady?', 'SDR with `rtl_power`, fixed gain', '40 minutes after a warm-up of 20', 'five sweeps and a reference carrier'],
        ['Which channel does the mesh use?', 'dongle with 802.15.4 firmware', 'one minute on each of 16 channels', 'the known PAN ID is seen'],
    ], 'A plan for the imaginary lab'),
    P('''The last column protects you from yourself. If you decide *afterwards* what counts, you will find that whatever you happened to capture was enough.'''),

    H2('Scope comes first', 'scope'),
    P('''The asset list is the permission slip in a form that a program can read. Whatever is not on it does not appear in the report by name, address or behaviour.'''),
    fixture('assets.json'),
    RUN('''
    assets = {"02:1a:11:00:00:01", "02:1a:11:00:00:03", "Lab-Thermo/42", "c2:5e:10:00:00:01"}
    observed = [
        ("wifi-beacons.pcap", "02:1a:11:00:00:03"),
        ("wifi-beacons.pcap", "02:99:99:00:00:09"),
        ("rtl433_lab.jsonl",  "Lab-Thermo/42"),
        ("rtl433_lab.jsonl",  "Other-Sensor/7"),
        ("ble-pairing.pcap",  "c2:5e:10:00:00:01"),
    ]
    for source, ident in observed:
        if ident in assets:
            print(source, ident)
    print("out of scope, not listed:", sum(ident not in assets for _, ident in observed))
    '''),

    P('''Notice what the last line does. It says *that* other devices were heard, which is honest and explains gaps, and it does not say *which*. The identifiers of strangers do not belong in a printout, a screenshot or a commit.'''),
    H3('Collect less', 'minimise'),
    TABLE(['Stage', 'Habit'], [
        ['Before', 'filter by your own address in the capture tool, so that other traffic is never written'],
        ['During', 'short sessions, low gain, close to your own device'],
        ['After', 'cut the file down to your own assets, hash the result, and delete the rest on a date that you wrote down'],
        ['In the report', 'show the field you need, not the whole packet'],
        ['Later', 'state who may read the files and when they will be destroyed'],
    ], 'Data that you never collected cannot leak'),
    P('''Cutting a file changes it. Hash the original and the cut version, and record the command that made one from the other. `editcap` and `tshark -w` are made for this, and [Wireshark Packet Analysis](#wireshark/pcap-format) shows them.'''),

    H2('One timeline from three clocks', 'timeline'),
    P('''Somebody presses the button on the phone. The lock opens, and at the same moment the sensor reports a draught. Did one follow the other? Three instruments recorded it, and each has its own clock. The Wi-Fi capture has the computer’s time. The dongle [counts from the moment you plugged it in](#rfdev-nrf/time). `rtl_433` prints whole seconds in local time. If you simply sort the numbers, you get a story that never happened.'''),
    ASCII('''
      true time      ──────●───────────────────────────●──────────▶
                       ⟪y:event A⟫                     ⟪y:event B⟫
      Wi-Fi          ──────●───────────────────────────●──────────▶   ⟪d:correct⟫
      BLE dongle     ───●───────────────────────────●─────────────▶   ⟪d:always 2.4 s early:⟫ ⟪b:offset⟫
      SDR computer   ──────●─────────────────────────────●────────▶   ⟪d:runs slow by 15 ppm:⟫ ⟪r:drift⟫
    '''),
    P('''Two different errors are at work. An **offset** is the same all the time and disappears after one correction. **Drift** grows. To measure both, you need two events that *every* instrument can see, one at the beginning and one at the end. In radio work you can make such an event yourself: switch your own access point off and on, press a button on your own sensor, or start your own beacon. Then a straight line does the rest:'''),
    RUN('''
    def align(local_a, true_a, local_b, true_b):
        rate = (true_b - true_a) / (local_b - local_a)
        return lambda t: true_a + (t - local_a) * rate, (1 / rate - 1) * 1e6

    # two marks, seen by each instrument: its own time and the reference time, in seconds
    ble, ble_ppm = align(12.400, 100.000, 3612.436, 3700.000)
    sdr, sdr_ppm = align(103.000, 100.000, 3702.946, 3700.000)
    print(f"dongle clock error {ble_ppm:+.0f} ppm, SDR computer {sdr_ppm:+.0f} ppm")

    events = [("BLE  write request to the lock", ble(1812.500)),
              ("SDR  sensor reports 18.9 C", sdr(1905.000)),
              ("WiFi phone reconnects", 1899.950)]
    for name, when in sorted(events, key=lambda e: e[1]):
        print(f"{when:10.3f}  {name}")
    '''),
    P('''Now the order means something, but not more than your accuracy allows. The marks were read to about 50 ms for the Wi-Fi capture and to a whole second for `rtl_433`. So “the write came before the sensor’s report” is safe, with two seconds between them. An order of two events 0.3 seconds apart would not be. **Give each time its uncertainty, and refuse to order events that are closer than that.**
    And even a correct order does not show a cause. “After” is an observation. “Because” needs a repetition: do it ten times, and sometimes do *not* press the button.'''),
    CALLOUT('try', 'Merge captures', 'With files of the same link type, `mergecap -w all.pcapng a.pcap b.pcap` sorts by time stamp, and `editcap -t -2.4 in.pcap out.pcap` shifts one file by an offset first. pcapng can also hold *different* link types in one file, so Wi-Fi and BLE packets can stand in one list. Keep the originals.'),

    H2('Negative results: what does “not seen” mean?', 'absence'),
    P('''Absence is the hardest finding. You listened and heard nothing. How strong is that? There is a rule of thumb for it. If something was looked for *n* times under the same conditions and never seen, its true frequency is probably, at 95 per cent confidence, below about **3 divided by n**:'''),
    RUN('''
    for n in (5, 20, 100, 1000):
        exact = 1 - 0.05 ** (1 / n)
        print(f"{n:5} tries, never seen: it could still happen in up to {exact:6.1%} of cases   (3/n = {3 / n:.1%})")

    # one message every ten minutes, a receiver that hears 70% of them
    for minutes in (10, 30, 60):
        chance = 1 - 0.3 ** (minutes // 10)
        print(f"listening for {minutes} minutes finds the sensor with probability {chance:.2%}")
    '''),
    P('''The second part shows how to plan. If you want to say with some confidence that a certain kind of sensor is not there, you must first know how often it sends and how well you hear it. Prove that with a *known* device at the same place: **a negative result is only worth something if a positive one was possible.** So put your own sensor in the same corner first. If you cannot hear that one, silence means nothing.'''),

    H2('What may be reported?', 'evidence'),
    P('''A colleague has drafted seven lines. Some are true, some are unsupported, and at least one is true but none of your business. For each line ask three questions: is the asset in scope, was the evidence checked, and is the claim larger than the evidence?'''),
    WIDGET('rfreport', items=[{'text': t, 'keep': k, 'why': w} for t, k, w in ITEMS]),
    P('''The most dangerous line is the one about the 6 GHz access point. It treats a missing access point as a correct fact, with a “because” that nobody tested. The lab never tested the access point, and the capture contains its beacons.'''),

    H2('Work through the layers', 'layers'),
    P('''How do you know that you have not forgotten something? Walk up the stack for each asset. The table is the [layer-by-layer threat model](#wltest/diagnose) turned into a checklist, with the evidence that a *passive* observer can get:'''),
    TABLE(['Layer', 'Wi-Fi access point', 'BLE lock', 'Sensor at 433 MHz', 'Zigbee network'], [
        ['Radio', 'channel, width, level', 'PHY, advertising interval', 'frequency, drift, line code', 'channel 11 to 26'],
        ['Identity', 'BSSID, SSID', 'address type: fixed or changing?', 'ID: does it survive a battery change?', 'PAN ID, extended PAN ID'],
        ['Joining', 'WPA2, WPA3 or both; WPS', 'pairing method, Secure Connections', 'none', 'is joining open in the beacon?'],
        ['Protection', 'ciphers, PMF', 'is the link encrypted before commands?', 'check value: CRC or MAC?', 'security header, frame counter'],
        ['Behaviour', 'which stations, when', 'lengths and times', 'interval, gaps', 'who reports to whom'],
        ['Software', 'vendor elements', 'names, manufacturer data', 'model', 'stack profile'],
    ], 'What to look at, asset by asset'),
    P('''An empty cell is information too. The 433 MHz sensor has no joining step at all, so any transmitter that knows the format can take its place. Write such a thing as a property of the design, not as an attack that you have carried out. How serious a finding is, you judge with the [four questions](#wltest/severity) from Testing Wireless Security.'''),

    H2('Evidence that can be repeated', 'chain'),
    P('''Hash a capture before you open it. If the hash still matches next month, you are discussing the same file. A hash does not show that the capture was made honestly or that the clock was right. Write those down separately.'''),
    FILE('findings.csv', '''asset,claim,evidence,confidence,limits
02:1a:11:00:00:03,requires PMF,wifi-beacons.pcap:wlan.rsn.capabilities.mfpr,high,two beacons on one channel
Lab-Thermo/42,carrier moved 8 kHz in 40 minutes,rtl_power_433.csv:peak,medium,no reference signal was recorded
c2:5e:10:00:00:01,pairs without MITM protection,ble-pairing.pcap:btsmp.mitm_flag,high,one pairing
'''),
    TABLE(['Confidence', 'Use it when'], [
        ['**High**', 'the field states it directly, and a check or a second frame agrees'],
        ['**Medium**', 'it was measured, but another cause has not been excluded'],
        ['**Low**', 'one observation, or it depends on community reports [CR]'],
    ], 'Say how sure you are'),

    H3('Write down the instrument, too', 'versions'),
    P('''The chapters before this one gave many reasons why the same hardware can behave differently tomorrow. This block costs two minutes and saves days:'''),
    TEXT('''
    SESSION      LAB-2026-12-01-A        observer: (you)        place: lab room, table by the window
    TIME         13:50 to 14:40 local (UTC+1), computer synchronised with NTP at 13:45
    ADAPTER      Alfa AWUS036AXML, 0e8d:7961, USB 3 port, 5000M
                 kernel 6.12.28, mt7921u, patch 20260224110909a, firmware 20260224110949
                 country DE (iw reg get), monitor interface mon0, channel 36, 80 MHz
    SDR          RTL-SDR Blog V3, serial LAB00001, librtlsdr (version), gain 20.7 dB fixed, 0 ppm set
    DONGLE       MDBT50Q-CX-40, sniffer firmware (file name, SHA-256), extcap (version)
    TOOLS        tshark (version), rtl_433 (version), Python (version)
    DEVIATIONS   adapter lost at 14:12 for 4 s (dmesg), capture restarted as file 2
    '''),
    P('''The last line is the one people leave out, and it is the one that creates trust. Something always goes wrong. A log in which nothing ever did was probably written afterwards.'''),
    RUN('''
    import hashlib, json

    files = {"wifi-ch36.pcap": b"first capture", "wifi-ch36-2.pcap": b"after the restart"}
    log = [{"file": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} for name, data in files.items()]

    chain = ""                                              # each line also covers the line before it
    for entry in log:
        chain = hashlib.sha256((chain + json.dumps(entry, sort_keys=True)).encode()).hexdigest()
        print(entry["file"], entry["bytes"], entry["sha256"][:16], "chain", chain[:16])
    '''),
    P('''The chained value makes the *list* tamper-evident. Whoever changes an early entry changes all later values. Send the last one to a colleague by e-mail at the end of the day, and nobody can quietly rewrite the log, you included. It is the idea of a [hash chain](#crypto-hashing) in five lines.'''),

    H2('The legal frame, with one country as an example', 'law'),
    CALLOUT('danger', 'Not legal advice', 'These are short paraphrases of **United States** rules, read in December 2026, to show the kinds of law involved. Other countries differ, some of them sharply. When a job depends on the answer, ask a lawyer where you are.'),
    TABLE(['Rule', 'The idea'], [
        ['18 U.S.C. § 2511 (interception)', 'intentionally intercepting electronic communications is prohibited. There are exceptions, for example for some radio readily accessible to the general public; encrypted transmissions are not in that group'],
        ['47 U.S.C. § 605 (publication)', 'even where receiving is lawful, passing on or using an intercepted communication can be prohibited'],
        ['47 CFR § 15.5 (interference)', 'unlicensed devices must not cause harmful interference, and must stop when told'],
        ['47 CFR § 15.9 (eavesdropping)', 'such devices may not be used to overhear private conversations without the consent of the people involved'],
        ['18 U.S.C. § 1030 (computer access)', 'access without authorisation is a separate offence. This text was not re-read for this course'],
    ], 'Five different questions'),
    P('''The course rules are stricter and simpler:'''),
    UL('Capture your own networks and devices, equipment you have written permission to test, or broadcasts meant for the public.', 'Write the scope down before you start.', 'Never transmit deauthentication, jamming or injected frames outside an isolated lab with your own equipment.', 'Do not decrypt, publish or keep other people’s traffic.'),

    H2('A complete sample report', 'sample'),
    P('''This is a full report about part of the imaginary lab. It is short on purpose. Read it once as its author, and once as somebody who wants to find a mistake in it:'''),
    TEXT('''
    WIRELESS OBSERVATION REPORT                                 LAB-2026-12

    1  SUMMARY
       Six devices were authorised and five were examined. LabNet and LabNet-5 still accept the
       older WPA2. The door lock can be paired without protection against an active attacker.
       We recommend re-pairing it in a controlled place and asking the maker about passkey support.
       Nothing was transmitted during this work.

    2  SCOPE AND PERMISSION
       Written permission of the owner, 28 November 2026. Assets: assets.json (6 entries).
       Method: passive reception only. Other people's devices were heard and were not recorded.

    3  FINDINGS

       F1  LabNet and LabNet-5 still accept WPA2 clients
           Severity    low (confidence: high)
           Observed    02:1a:11:00:00:01 offers PSK only, 02:1a:11:00:00:02 offers PSK and SAE.
                       Both are capable of PMF, and neither requires it.
           Evidence    wifi-beacons.pcap, packets 1 and 2, wlan.rsn.akms.type and wlan.rsn.capabilities.mfpr
           Meaning     Older devices can join with WPA2. Their handshakes can be recorded and
                       guessed at offline, so the passphrase must be long.
           Advice      List the devices that need WPA2. Without any, switch to WPA3 only.
           Limits      Configuration only. No client was observed and no passphrase was tested.

       F2  LabLock pairs without protection against an active attacker
           Severity    medium (confidence: high)
           Observed    Both sides report no input and no output (0x03). The MITM and
                       Secure Connections flags are off.
           Evidence    ble-pairing.pcap, packets 5 and 6, btsmp.io_capability, mitm_flag, sc_flag
           Meaning     The method is Just Works in the legacy form. Somebody who records the whole
                       pairing can calculate the keys.
           Advice      Pair again in a place without strangers in range. Ask the maker for LE Secure
                       Connections and a passkey.
           Limits      One pairing was observed. Later connections were not examined.

       F3  The carrier of Lab-Thermo moved by 8 +/- 1 kHz in 40 minutes
           Severity    none (confidence: medium)
           Observed    Five sweeps, peaks from 433.920 to 433.928 MHz, step 1 kHz.
           Evidence    rtl_power_433.csv, strongest bin of each row
           Meaning     About 18 ppm. The receiver itself may have contributed while warming up.
           Advice      Repeat with a reference carrier before the sensor is blamed.
           Limits      No reference was recorded.

       F4  LabNet-6 requires protected management frames
           Severity    low (confidence: high)
           Observed    02:1a:11:00:00:03 requires PMF.
           Evidence    wifi-beacons.pcap, packets 3 and 6, wlan.rsn.capabilities.mfpr
           Meaning     A forged unprotected management frame would be ignored on this network.
           Advice      Keep PMF required.
           Limits      Beacons only. The observing computer did not survey 6 GHz itself.

    4  NOT EXAMINED
       lab-zigbee: a capture exists, and the network key was not used. Joining was not tested.
       6 GHz: the adapter's country setting disabled the band on the observing computer, so a live
       survey of that band was not done. The LabNet-6 beacon is in wifi-beacons.pcap from this capture.

    5  METHOD, TOOLS AND FILES
       Session log with versions and deviations: appendix A. SHA-256 of every file: appendix B.
       Raw files are kept until 31 January 2027 and then deleted.
    '''),
    P('''Look at the construction. The **summary** can be read alone by somebody who has no time and knows no acronyms. Each finding keeps **observed** and **meaning** apart, so a reader may accept the first and dispute the second. F3 has no severity, because it is a measurement and not a weakness, and it was not dressed up as one. Section 4 says what was *not* done, before anybody has to ask.'''),
    TABLE(['Tempting sentence', 'What is wrong', 'Better'], [
        ['“The lock is insecure.”', 'a verdict without a measure', '“The lock pairs with Just Works (F2).”'],
        ['“An attacker could easily open the door.”', 'not tested; “easily” is a feeling', '“Somebody who records the pairing can calculate the keys.”'],
        ['“All networks were checked.”', 'which, how, when?', '“Five of six authorised assets were examined.”'],
        ['“The tool reported no problems.”', 'hides who judged', '“No beacon in the file lacks an RSN element.”'],
        ['“Signal strength shows that the sensor is 12 m away.”', 'false precision', '“The level fell by 15 dB when the door was closed.”'],
    ], 'Five sentences to rewrite'),
    H3('Review it like an opponent', 'review'),
    OL('Cover the text and look only at the evidence column. Would *you* reach the same meaning?', 'For each finding, invent one other explanation. If you cannot rule it out, it belongs in “limits”.', 'Search for “all”, “none”, “never”, “secure” and “because”. Each needs proof or a smaller word.', 'Check every number against the file. Copying errors are the commonest errors.', 'Ask whether anything identifies a person who gave no permission.', 'Read the summary to somebody without technical training. What do they think they should do now?'),

    H2('Project: the home radio inventory', 'project'),
    PROJECT('rf-capstone-project', 'A radio inventory somebody can repeat', 'intermediate', 120, ['scope', 'evidence', 'wireless analysis', 'reporting'],
            P('''Write a two-page report about the assets in `assets.json`, using only the lab files. If you own one of the instruments, you may add your own devices in a separate section.'''),
            OL('Copy the scope and the asset list. State who gave permission.', 'Record tools and versions. For live work, add the kernel, the firmware and the country setting.', 'Record the SHA-256 of every file you use.', 'Fill in `findings.csv` with at least five findings from three different files.', 'Give each finding a confidence and one limit.', 'Exchange reports with somebody, or wait a day, and repeat every finding from the text alone.'),
            H3('It is finished when'),
            UL('every finding cites a file and a field', 'no asset outside the list appears', 'no sentence says that something is absent when it was only not heard', 'no capability is claimed that nobody tested', 'a reader can repeat each step')),

    H2('Practice', 'practice'),
    EX('rf-capstone-ex-findings', 'Check a report automatically', 'py',
       '''Write `problems(findings, assets)`. Each finding is a dictionary with `asset` and `evidence`. Return a list of `(index, reason)` pairs in order. Use `"out of scope"` when the asset is not in `assets`, and `"no citation"` when the evidence is not in the form `file:field` with text on both sides. Report both, in that order, if both apply.''',
       '''
       def problems(findings, assets):
           out = []
           for i, finding in enumerate(findings):
               if finding["asset"] not in assets:
                   out.append((i, "out of scope"))
               name, _, field = finding["evidence"].partition(":")
               if not name.strip() or not field.strip():
                   out.append((i, "no citation"))
           return out
       ''',
       hints=['`"a:b".partition(":")` gives three parts, even when there is no colon.'],
       why='A program can check that a citation exists. Only a person can check that it supports the claim.',
       starter='def problems(findings, assets):\n    return []',
       check='''
       _a = {"ap", "lock"}
       _f = [{"asset": "ap", "evidence": "x.pcap:rsn"}, {"asset": "nextdoor", "evidence": "x.pcap:rsn"},
             {"asset": "lock", "evidence": "x.pcap"}, {"asset": "who", "evidence": ":rsn"}]
       assert problems(_f, _a) == [(1, "out of scope"), (2, "no citation"), (3, "out of scope"), (3, "no citation")]
       '''),
    EX('rf-capstone-ex-manifest', 'Has the evidence changed?', 'py',
       '''Write `changed(files, manifest)`. `files` maps names to bytes and `manifest` maps names to SHA-256 hex digests. Return the sorted names that are missing from `files` or whose digest differs.''',
       '''
       import hashlib

       def changed(files, manifest):
           return sorted(name for name, digest in manifest.items()
                         if name not in files or hashlib.sha256(files[name]).hexdigest() != digest)
       ''',
       hints=['Loop over the manifest, not over the files. Otherwise a missing file goes unnoticed.'],
       why='A missing file is a change too. Checks that loop over what is present cannot see what is absent.',
       starter='def changed(files, manifest):\n    return []',
       check='''
       import hashlib as _h
       _d = lambda b: _h.sha256(b).hexdigest()
       assert changed({"a": b"1", "b": b"2"}, {"a": _d(b"1"), "b": _d(b"x"), "c": _d(b"3")}) == ["b", "c"]
       assert changed({"a": b"1"}, {"a": _d(b"1")}) == []
       '''),
    EX('rf-capstone-ex-timeline', 'Put two clocks on one line', 'py',
       '''Write `to_reference(t, mark_a, mark_b)`. Each mark is a pair `(local, reference)`: the same event as seen by the instrument and by the reference clock. Return the reference time for the instrument’s time `t`, rounded to 3 decimals, with offset and drift corrected. Raise `ValueError` if both marks have the same local time.''',
       '''
       def to_reference(t, mark_a, mark_b):
           (la, ra), (lb, rb) = mark_a, mark_b
           if la == lb:
               raise ValueError("two different marks are needed")
           return round(ra + (t - la) * (rb - ra) / (lb - la), 3)
       ''',
       hints=['It is the straight line through two points.'],
       why='With one mark you can correct the offset and must hope that nothing drifts. With two you know.',
       starter='def to_reference(t, mark_a, mark_b):\n    return round(t + mark_a[1] - mark_a[0], 3)',
       check='''
       assert to_reference(5, (0, 100), (10, 110)) == 105.0
       assert to_reference(50, (0, 0), (100, 101)) == 50.5
       assert to_reference(0, (10, 100), (20, 110)) == 90.0
       try:
           to_reference(1, (5, 5), (5, 6))
       except ValueError:
           pass
       else:
           raise AssertionError("Reject identical marks")
       '''),
    EX('rf-capstone-ex-order', 'May you say “before”?', 'py',
       '''Write `order(a, b)`. Each event is `(time, uncertainty)` in seconds, meaning time ± uncertainty. Return `"a first"`, `"b first"` or `"cannot say"`. You can say something only if the two ranges do not touch.''',
       '''
       def order(a, b):
           if a[0] + a[1] < b[0] - b[1]:
               return "a first"
           if b[0] + b[1] < a[0] - a[1]:
               return "b first"
           return "cannot say"
       ''',
       hints=['Compare the latest possible time of one event with the earliest possible time of the other.'],
       why='“Cannot say” is a result. It prevents a story from being built on 200 milliseconds that nobody measured.',
       starter='def order(a, b):\n    return "a first" if a[0] < b[0] else "b first"',
       check='''
       assert order((10.0, 0.05), (12.0, 1.0)) == "a first"
       assert order((12.0, 1.0), (10.0, 0.05)) == "b first"
       assert order((10.0, 0.05), (10.3, 0.5)) == "cannot say"
       assert order((1, 0), (2, 1)) == "cannot say", "The ranges touch at 1"
       '''),
    EX('rf-capstone-ex-rewrite', 'Rewrite a finding', 'think',
       '''A draft says: “Our professional scan proves that there are no rogue access points and that the network is completely secure. The neighbour’s router (NextDoor) is badly configured.” The scan hopped over 24 channels for five minutes on one afternoon. Rewrite it so that every sentence is supported.''',
       '''“On 1 December 2026, from 14:00 to 14:05, the 2.4 and 5 GHz bands were surveyed passively by hopping over 24 channels. Each channel was observed for about 4 per cent of the time. Every access point that used one of the owner’s network names was on the asset list. An access point that was switched off, used another name, or was not transmitting during those five minutes would not have been found. 6 GHz was not surveyed. The security of the network as a whole was not assessed.”
The sentence about the neighbour is removed. It is outside the permission, whether or not it is true.''',
       hints=['What was measured, when and for how long?', 'Which words claim more than that?', 'Is every device in the draft on the asset list?'],
       why='The new version is longer, less impressive and far more useful. It also survives a question.'),

    CHECK('rf-capstone-checkpoint', 'The report',
          Q('A statement about a neighbour’s network is correct. Does it belong in the report?', [('Yes, accuracy is what counts', False), ('No, it is out of scope', True)], 'Permission limits what you report, not only what you attack.'),
          Q('Your sniffer heard nothing on channel 15. Which sentence is supported?', [('There is no Zigbee network here', False), ('Nothing was heard on channel 15 during the capture', True), ('The hub is broken', False)], 'State the channel and the time.'),
          Q('Two instruments differ by exactly 2.4 s at the start and by 3.1 s an hour later. What do you need?', [('One offset for everything', False), ('An offset and a drift correction, from two common marks', True), ('Nothing: the difference is small', False)], 'The difference grew, so it is not only an offset.'),
          Q('You listened for a rogue sensor for ten minutes and heard nothing. What makes that result stronger?', [('Writing “proved” in the report', False), ('Showing that a known sensor at the same place was heard', True), ('Raising the gain until noise appears', False)], 'A negative result counts only if a positive one was possible.'),
          Q('Where does “the receiver may have contributed to the drift” belong?', [('Nowhere: it weakens the report', False), ('Under the limits of that finding', True), ('In a footnote about the weather', False)], 'It is an explanation that was not ruled out.'),
          Q('What does a matching SHA-256 show?', [('The file has not changed since it was hashed', True), ('The capture was lawful', False), ('The sender is genuine', False)], 'It says nothing about how the file was made.'),
          Q('What is the main reason to add limits to a finding?', [('To protect the author from questions', False), ('So the reader knows what was not excluded', True), ('To make the report longer', False)], 'A finding without limits invites a larger conclusion than you measured.')),

    H2('Sources', 'sources'),
    P('''The hardware statements come from Alfa’s product pages, the RTL-SDR Blog V3 datasheet, Nordic’s sniffer guides, the published source code of Linux, librtlsdr and Nordic’s update tool, the Zephyr board pages, Raytac’s user manual, and public driver discussions, all read in December 2026. Datasheets change and drivers change faster, so check before you quote a number.'''),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''To go deeper into the protocols, return to [Wi-Fi](#wifi), [Bluetooth and BLE](#ble) and [Zigbee, Thread and Matter](#lowpower). To design protection tests, use [Testing Wireless Security](#wltest).
    Next in the book is Ethical Hacking. It starts with [Rules, Law and Your Lab](#hack-rules), where the scope and permission you practised here become formal rules of engagement.'''),
]

CHAPTER = chapter('rf-capstone', 'RF Capstone: Scope, Evidence and a Wireless Report',
                  'Combine three instruments, keep to the asset list, separate findings from guesses, and write a report that can be repeated',
                  'wltest', 105,
                  ['Choose an instrument by its blind spot', 'Filter evidence by an authorised asset list', 'Correct offset and drift, and order events only where the accuracy allows it', 'Say how strong a negative result is', 'Reject claims that are out of scope or larger than the evidence', 'Write findings with citations, confidence and limits', 'Name the kinds of law that apply to radio work'],
                  blocks, [('asset list', 'the devices and networks you are authorised to observe'), ('evidence citation', 'a pointer to the exact file and field that support a statement'), ('confidence', 'how strongly the evidence supports a claim'), ('blind spot', 'what an instrument cannot observe'), ('clock offset', 'a constant difference between two clocks'), ('clock drift', 'a difference between two clocks that grows with time'), ('data minimisation', 'collecting and keeping only what the question needs')],
                  part='rf', file='92f-rf-capstone.gm',
                  needs=['rfdev-wifimon', 'sdr-decode', 'wltest'],
                  summary=[
                      'A report says what was allowed, what was observed, what it means, and how somebody else can repeat it. A page of decoded data is not a report.',
                      'Choose an instrument by its blind spot. Whatever is not on the asset list does not appear in the report by name, address or behaviour.',
                      'Three instruments have three clocks. Two events that every instrument can see are enough to correct both offset and drift. Give each time its uncertainty, and do not order events that are closer than that.',
                      '“Not seen” is a result only if a positive result was possible. Put a known device in the same place first.',
                      'Hash a capture before you open it, and write down the instrument and the versions. Keep what you observed apart from what it means, and keep a claim no larger than the evidence.',
                  ])
