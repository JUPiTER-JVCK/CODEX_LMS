from rf import *

# Part "RF & Wireless Instruments", chapter 6 of 6. Lab: rfreport. It cites the fixtures and captures of chapters 1 to 5.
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
    P('''“What radio devices do I own, and what do they give away?” It is a small question with a surprisingly good answer: a list you can defend. In this capstone you combine the Wi-Fi adapter, the SDR and the nRF52840 dongle in one short report about an imaginary home lab.
    A page full of decoded data is not a report. A report says what was allowed, what was observed, what it means and how somebody else can repeat it.'''),
    permission(),
    no_hardware('All evidence comes from the lab files of the previous five chapters.'),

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
        ['Wi-Fi adapter', 'Which of my access points require PMF?', 'one channel at a time; limits set by country and driver'],
        ['RTL-SDR', 'Does my sensor transmit, and is its frequency steady?', 'short messages between sweeps; nothing above 1766 MHz'],
        ['nRF52840 dongle', 'How does my lock pair? Which channel does my mesh use?', 'one radio, one channel or one connection'],
    ], 'Choose the instrument by its blind spot'),
    P('''None of these can prove that a device is absent. “Not heard on channel 15 from 14:00 to 14:10” is a result. “There is no Zigbee network” is not.'''),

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

    H2('What may be reported?', 'evidence'),
    P('''A colleague has drafted seven lines. Some are true, some are unsupported, and at least one is true but none of your business. For each line ask three questions: is the asset in scope, was the evidence checked, and is the claim larger than the evidence?'''),
    WIDGET('rfreport', items=[{'text': t, 'keep': k, 'why': w} for t, k, w in ITEMS]),
    P('''The most dangerous line is the one about the 6 GHz access point. It joins two correct facts, a silent receiver and a missing access point, with a “because” that nobody tested.'''),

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
    CHECK('rf-capstone-checkpoint', 'The report',
          Q('A statement about a neighbour’s network is correct. Does it belong in the report?', [('Yes, accuracy is what counts', False), ('No, it is out of scope', True)], 'Permission limits what you report, not only what you attack.'),
          Q('Your sniffer heard nothing on channel 15. Which sentence is supported?', [('There is no Zigbee network here', False), ('Nothing was heard on channel 15 during the capture', True), ('The hub is broken', False)], 'State the channel and the time.'),
          Q('What does a matching SHA-256 show?', [('The file has not changed since it was hashed', True), ('The capture was lawful', False), ('The sender is genuine', False)], 'It says nothing about how the file was made.'),
          Q('What is the main reason to add limits to a finding?', [('To protect the author from questions', False), ('So the reader knows what was not excluded', True), ('To make the report longer', False)], 'A finding without limits invites a larger conclusion than you measured.')),

    H2('Sources and next steps', 'sources'),
    P('''The hardware statements come from Alfa’s product pages, the RTL-SDR Blog V3 datasheet, Nordic’s sniffer guides, the Zephyr board pages, Raytac’s user manual, and public driver discussions, all read in December 2026. Datasheets change and drivers change faster, so check before you quote a number.'''),
    P('''To go deeper into the protocols, return to [Wi-Fi](#wifi), [Bluetooth and BLE](#ble) and [Zigbee, Thread and Matter](#lowpower). To design protection tests, use [Testing Wireless Security](#wltest).
    Next in the book is Ethical Hacking. It starts with [Rules, Law and Your Lab](#hack-rules), where the scope and permission you practised here become formal rules of engagement.'''),
]

CHAPTER = chapter('rf-capstone', 'RF Capstone: Scope, Evidence and a Wireless Report',
                  'Combine three instruments, keep to the asset list, separate findings from guesses, and write a report that can be repeated',
                  'rfdev-nrf', 120,
                  ['Choose an instrument by its blind spot', 'Filter evidence by an authorised asset list', 'Reject claims that are out of scope or larger than the evidence', 'Write findings with citations, confidence and limits', 'Name the kinds of law that apply to radio work'],
                  blocks, [('asset list', 'the devices and networks you are authorised to observe'), ('evidence citation', 'a pointer to the exact file and field that support a statement'), ('confidence', 'how strongly the evidence supports a claim'), ('blind spot', 'what an instrument cannot observe')],
                  part='rf', file='92f-rf-capstone.gm')
