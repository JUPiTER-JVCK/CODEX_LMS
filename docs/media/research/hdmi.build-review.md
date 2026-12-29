FIX

Chapter `hdmi` at 57b55a4, compared with the approved brief `docs/media/research/hdmi.md`, its review and the base 098cd03.
Built and tested in a copy, port 8964. Two things need work: the exercise accepts one natural wrong answer, and the test misses broken labs.
Text, figures, lab, pictures and panel C are right. A reader who buys an adapter or a cable on this text is not misled.
All changes below were applied together and tested (see the end). They are also in `proposed.patch` beside this file (`git apply` from the root).
Every old text stands exactly once at 57b55a4.

# To fix (2)

**1. `hdmi-ex-dp-link`: the check accepts the limits of HDMI.** The chapter has just taught that TMDS stops at 600 MHz and 18 Gbit/s.
A solution that carries one of them over (`clock_mhz <= 600 and ...`, or `min(18, ...)`) passes, because no mode that fits is faster than either limit. With the new line both fail.

`chapters/ch_found_hdmi.py`

Old:
```
_fits([0x11, 0x0A, 0x84], 360, 24, True, "8.64 on four lanes of 2.7, an exact fit")
```
New:
```
_fits([0x11, 0x0A, 0x84], 360, 24, True, "8.64 on four lanes of 2.7, an exact fit")
_fits(_new, 1188, 20, True, "23.76 on four lanes of 8.1 (the TMDS limits of HDMI do not count here)")
```

**2. `test/hdmi.py` passes with a broken lab.** I broke the lab and the chapter in 21 ways. The test caught 10 and missed 11:
the lanes control that does not redraw, two swapped feedbacks, a question that asks for 10 bits, a call to the network, the question's description, the name of the evidence,
the status role, the AUX arrow one way, the adapter picture with the wrong socket, a wrong rate byte, and a wrong checkpoint answer.
With the additions all 21 are caught, and the two wrong solutions of point 1 are in its list.

`test/hdmi.py`

Old:
```
    'the clock without blanking': (
```
New:
```
    'the 600 MHz limit of TMDS': ('return clock_mhz', 'return clock_mhz <= 600 and clock_mhz'),
    'the 18 Gbit/s limit of TMDS': (FIT, 'min(18 / 0.8, rate * lanes) * 8 / 10'),
    'the clock without blanking': (
```

`test/hdmi.py`

Old:
```
    for setting in product(*CONTROLS.values()):
        for label, option in zip(CONTROLS, setting):
            box.get_by_role('combobox', name=label, exact=True).select_option(str(option))
        assert shown(box) == wanted(*setting), (setting, shown(box))
```
New:
```
    now = dict(zip(CONTROLS, START))
    now['Lanes'] = 2
    for setting in product(*CONTROLS.values()):
        for label, option in zip(CONTROLS, setting):
            if now[label] == option:
                continue
            box.get_by_role('combobox', name=label, exact=True).select_option(str(option))
            now[label] = option
            assert shown(box) == wanted(*now.values()), (label, now, shown(box))
        assert shown(box) == wanted(*setting), (setting, shown(box))
```

`test/hdmi.py`

Old:
```
    assert not any(f'{QUESTION:g}' in reply for reply in replies.values()), 'a wrong answer gives the solution away'
```
New:
```
    assert not any(f'{QUESTION:g}' in reply for reply in replies.values()), 'a wrong answer gives the solution away'
    for name, clue in (('Four lanes of HBR2', 'three colours of 12 bits'), ('Two lanes of HBR3', 'Halving the lanes'), ('Two lanes of UHBR10', 'coding loss')):
        assert clue in replies[name], (name, replies[name])

    assert answer.get_attribute('aria-describedby') == f'{LAB}-question'
    expect(box.locator(f'#{LAB}-question')).to_contain_text('4K60 at 12 bits per colour')
    expect(box.get_by_label('What the mode needs and what the lanes carry')).to_have_count(1)
    expect(box.get_by_role('status')).to_have_count(1)
    box.get_by_role('combobox', name='Rate', exact=True).focus()
    before = shown(box)
    page.keyboard.press('ArrowUp')
    assert shown(box) != before, 'the rate does not follow the arrow keys'
    answer.select_option(label=fits[0])
    box.get_by_role('button', name='Check', exact=True).focus()
    page.keyboard.press('Enter')
    assert box.locator('.wave-result').inner_text() == right, 'Check does not work from the keyboard'
```

`test/hdmi.py`

Old:
```
        page.on('pageerror', lambda err: errors.append(str(err)))
```
New:
```
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('request', lambda call: call.url.startswith((ORIGIN, 'data:', 'blob:')) or errors.append('asks for ' + call.url))
```

`test/hdmi.py`

Old:
```
from served import BASE
```
New:
```
from served import BASE, ORIGIN
```

`test/hdmi.py`

Old:
```
        assert data == f'{4 * float(speed) * share:.2f}', (name, data)
```
New:
```
        assert data == f'{4 * float(speed) * share:.2f}', (name, data)
    codes = next(b for b in chapter['blocks'] if b['t'] == 'table' and b['head'][0] == 'Byte at address 1')
    assert codes['rows'] == [['06', '1.62'], ['0A', '2.7'], ['14', '5.4'], ['1E', '8.1']], codes['rows']
    adapters = next(b['code'] for b in chapter['blocks'] if b['t'] == 'code' and b['lang'] == 'ascii' and 'passive' in b['code'])
    for sender, link, adapter, screen in (('DP++', 'TMDS', 'passive adapter', 'HDMI'), ('DP', 'DP', 'active adapter', 'HDMI'), ('HDMI', 'HDMI', 'active converter', 'DP')):
        assert re.search(rf'^{re.escape(sender)} +\S*--{link}-+>\S* {adapter} +\S*-->\S* {screen}$', adapters, re.M), (sender, adapters)
    wires = next(b['code'] for b in chapter['blocks'] if b['t'] == 'code' and b['lang'] == 'ascii' and 'hot plug' in b['code'])
    assert re.search(r'lanes =+>', wires) and re.search(r'<-+ AUX: both ways -+>', wires) and re.search(r'<-+ hot plug: one wire -+⟫', wires), wires
    check = next(b for b in chapter['blocks'] if b.get('id') == 'hdmi-check-dp')
    right = [[o['text'] for o in q['options'] if o['ok']] for q in check['questions']]
    assert right == [['Reads of EDID and DPCD'], ['25.92 Gbit/s'], ['From a DP++ source to an HDMI screen'],
                     ['Its clock field stops at 655.35 MHz'], ['None'], ['AV.link']], right
```

# Smaller things (not blocking)

**S1. The lab prints "594 x 24 = 14.256".** Without units that sum is wrong (it is 14,256). With units it is right: MHz times bits gives thousandths of a Gbit/s.
The brief has the same words. At 390 px the line then wraps, as "Carried" already does. The new test text belongs to it.

`src/ws-hdmi.js`

Old:
```
'Needed: ' + clock + ' x ' + bpp + ' = '
```
New:
```
'Needed: ' + clock + ' MHz x ' + bpp + ' bits = '
```

`src/ws-hdmi.js`

Old:
```
Right. 594 × 36 is 21.384 Gbit/s
```
New:
```
Right. 594 MHz × 36 bits is 21.384 Gbit/s
```

`test/hdmi.py`

Old:
```
f'Needed: {clock:g} x {3 * bits} = 
```
New:
```
f'Needed: {clock:g} MHz x {3 * bits} bits = 
```

**S2. AUX, RBR and HBR are never written out.**

`chapters/ch_found_hdmi.py`

Old:
```
Beside the main link runs one more pair, the **AUX channel**.
```
New:
```
Beside the main link runs one more pair, the **AUX** (auxiliary) **channel**.
```

`chapters/ch_found_hdmi.py`

Old:
```
'The DisplayPort link rates')
```
New:
```
'The DisplayPort link rates (BR is bit rate: reduced, high, ultra-high)')
```

**S3. `dp-adapters`:** "The packaging should name the largest mode" stands only with the type 2 adapter. A buyer needs it for every kind, the active one too.

`chapters/ch_found_hdmi.py`

Old:
```
A type 2 adapter states its own limit in a register. The packaging should name the largest mode.
```
New:
```
A type 2 adapter states its own limit in a register. On any adapter, look for the largest mode on the packaging.
```

**S4. The exercise's message** says "True instead of True" when a solution returns the text `'True'`.

`chapters/ch_found_hdmi.py`

Old:
```
{about}: {got} instead of {expected}"
```
New:
```
{about}: {got!r} instead of {expected}"
```

# Language: the worst five

**1. `displayport`, why 17.82 appears twice.** The remark is useful, the sentence is a riddle.

`chapters/ch_found_hdmi.py`

Old:
```
(The TMDS rate of 8-bit 4K60 is 17.82 too, but there 30 bits were 24 after coding. Here they are 30 before it.)
```
New:
```
(The TMDS rate of 8-bit 4K60 was 17.82 too. That figure already included the coding. This one does not.)
```

**2. `dp-aux`, step 4.** "Timing" has meant the frame with its blanking in this chapter. Here it is the clock inside the data, a second meaning without a warning.

`chapters/ch_found_hdmi.py`

Old:
```
has it recovered the timing, and can it undo what the cable did to the signal? It can ask for a stronger or differently shaped signal.
```
New:
```
has it found the clock inside the data, and can it read the bits after the cable? It can ask for a stronger or differently shaped signal.
```

**3. `dp-adapters`, the clerk.** It is not said who the clerk is.

`chapters/ch_found_hdmi.py`

Old:
```
Think of a bilingual clerk. With one, a visitor needs only a signpost. Without one, the visitor needs an interpreter.
```
New:
```
A DP++ socket is like a clerk who speaks two languages. An active adapter is like an interpreter.
```

**4. `dp-adapters`, "The trick lives in ... no second language".** A figure of speech where the rule for the buyer stands.

`chapters/ch_found_hdmi.py`

Old:
```
The trick lives in the DisplayPort socket, so a passive adapter works one way: from a DP++ source to an HDMI screen. An HDMI output has no second language to switch to.
```
New:
```
The DisplayPort socket does the switching, so a passive adapter works one way: from a DP++ source to an HDMI screen. An HDMI output cannot switch to DisplayPort.
```

**5. Two short ones:** "a fast timing with no number", and "conduit", a rare word.

`chapters/ch_found_hdmi.py`

Old:
```
A fast timing with no number needs another place.'
```
New:
```
A fast mode without such a number needs another place for its clock.'
```

`chapters/ch_found_hdmi.py`

Old:
```
An empty conduit between two houses is no use if neither has a telephone.
```
New:
```
A telephone wire between two houses is no use if neither has a telephone.
```

No American spelling found. "Mode" has its warning at Alternate Mode.

# For the lead

1. **Your list is right.** Items 1, 2, 3 and 4: each old text stands once, also after the patch. I tried 1, 2, 3 and 5 in the copy, together with the patch:
   `consistency.py` 0 problems, `restructure.py check --phase 4` misses nothing, `study_times.py` up to date, `test/navviz.py` passes with 1633.
   Item 4 was not tried: `hardware#usb` is not in this branch.
2. **Old title:** no other place needs a change. What is left is the title of `hdmi-check` (allowed), the old plan and research files, the approved briefs, and the generated wiki table.
3. **Minutes:** 177.41 at 57b55a4, **177.45 with everything here**, shown as 175. From 177.5 it would show 180, so about 10 words are left. The limit of 200 is far.
   If `hardware` gets a longer title, count again after item 4.
4. **The lab's address `lab-lab-hdmi-dp-link` can stay.** `src/engine.js` puts `lab-` before every lab ID, and the ten older labs have the same form.
   Readers' progress does not use lab IDs; only the search and links do. A link from elsewhere must be `#hdmi/lab-lab-hdmi-dp-link`: the short form opens the chapter, not the lab. No link to it exists today.
5. No RFC is named. No change to `data/rfcs.json`.

# What was checked

| # | Result |
| --- | --- |
| 1 Brief | All there: E-EDID sentence, `displayid`, AV.link, HEC, `displayport`, `dp-aux`, `dp-adapters`, 4 pictures, lab, 2 exercises, 6 questions, 4 terms, 3 mistakes, summary, goal, new title and subtitle. All five analogies are in the text. The four builder points of the review that apply are done |
| Old text | Compared block by block: of 68 old blocks only three differ, the three the brief names. No ID lost, order kept. `hdmi-project` and `hdmi-check` are unchanged. No warning box exists. The sentences from `screens`, `images` and `video` are still there |
| Departures | All fine. Narrower pictures: nothing lost, none cut off at 390 px. Rate table: easier than the sentence, and the exercise needs it. Packet, register, dock, "mode": one short clause each. 17.82: worth saying, better wording above. Source list: stands before the closing paragraph, as it must. More checks: all right. First run block: same figures, output matches |
| 2 Numbers | Recomputed and right: 655.35, the 7 rows of the rate table, 14.256, 17.82, 28.512, 21.384, 148.5, 522.614 (3920 x 2222 x 60). The two new run blocks print what is shown. No Mac command was added |
| Sources | Opened again: the Linux CEC page (AV.link, 36 bytes), HDMI.org's cable page and HEC sheet, the DisplayPort FAQ (2.1b in January 2025, UHBR optional, Adaptive-Sync since 1.2a, HDCP), Linux `drm_dp.h`, `drm_dp_helper.c` (96.71%) and `drm_dp_dual_mode_helper.c` (165 MHz), StarTech (one direction, own power). All support the text. Not opened: VESA's pages |
| Buyer | Passive only from DP++ to HDMI; type 1 ends at 1080p60; HDMI to DisplayPort needs an active converter; a USB-C socket need not offer the mode; "with Ethernet" needs both devices; a version number is no feature list. The text, summary, mistakes and question 3 agree |
| 3 Lab | All 72 settings match a second model, every control changes a line, one right choice, no setting shows 21.384. No request but the page, no page error, no double ID. Done with the keyboard only, focus ring visible. The evidence is text, so it is its own text alternative. Looked at in light, dark and 390 px: no fault |
| 4 Exercises | Solution passes, starter fails. 731 correct spellings accepted, all of them right on the exact fit of 8.64. 28 other variants: 24 rejected; two accepted wrongly (To fix 1); masks `7` and `15` accepted, harmless, as lane counts are 1, 2 and 4. The thinking question and the six checkpoint questions have one right answer each |
| 5 Panel C | SHA-256 is that of the brief. Constructed, maker ZXQ, no serial number. I ran `edid-decode --check` again (same version): the listing is identical. Its first three lines say that it is constructed, which command ran and when |
| 6 Safety | HDCP is only named. No invitation to open anything. No outside call |
| 7 Homes | EDID, chroma, VRR and HDCP are linked, not explained again |
| 8 Tests | At 57b55a4: `test/hdmi.py`, `links`, `sources`, `blocks hdmi`, `wave1`, `restructure`, `ui_style --check`, `lint_ascii` pass. `consistency.py` has only the three M16 findings of generated files that the lead's list names |

**With all changes above together:** build, `test/hdmi.py`, `blocks hdmi`, `links`, `sources`, `ui_style`, `lint_ascii` pass, and the two wrong answers of point 1 are rejected.

**NOT RUN:** `npm test` and the full suites, `wave1` and `test/restructure.py` again after my changes, Safari or WebKit, a real phone, a screen reader, any Mac command, display, cable or adapter.
The copy is back at 57b55a4. My server is stopped.
