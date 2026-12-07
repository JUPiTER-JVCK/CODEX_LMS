#!/usr/bin/env python3
"""Fit the Field Projects (iTERMiNAL) section into data/book.json.

The ten projects and their intro are new chapters (chapters/ch_itp_*.py, part 'proj', section 'Field Projects (iTERMiNAL)').
The chapters that follow them in the Projects part live in data/book.json and had no section, so the sidebar showed them
under the Field Projects heading. This gives them their own section, and adds the Field Projects to the Welcome chapter's
map of the book. The blocks are found by their content, not by position.

Running it twice changes nothing.

usage: python3 tools/add_itp.py            (writes data/book.json)
       python3 tools/add_itp.py --check    (exit 1 if anything would change)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')

AFTER_SECTION = 'Capstones and next steps'
AFTER_IDS = ['capstone', 'web-capstone', 'next']

PART_TEXT_OLD = 'then a Projects part (Wireshark, Nmap, the HTTP Client Workbench, hardening and two capstones)'
PART_TEXT_NEW = 'then a Projects part (Wireshark, Nmap, the HTTP Client Workbench, hardening, ten Field Projects that each answer one real question with iTERMiNAL and the ordinary command beside it, and two capstones)'

ROW_CHAPTERS = ('[Wireshark](#wireshark), [Nmap](#nmap), [HTTP Client Workbench](#httpclient), [Defending your Mac and servers](#defend). '
                'Field Projects: [start here](#itp-intro), [what is this file?](#itp-magic), [why does HTTPS fail?](#itp-cert), [what is on the wire?](#itp-pcap), '
                '[what does this program load?](#itp-binary), [what is in this message?](#itp-decode), [what is listening?](#itp-inventory), '
                '[reach the internal box](#itp-tunnels), [script the terminal](#itp-api), [get the data out](#itp-extract), [something is wrong](#itp-triage). '
                '[Capstone: netkit](#capstone), [Capstone: LAN dashboard](#web-capstone), [What next](#next)')
ROW_GOAL_ADD = ', work ten field projects from question to report (identify files by their bytes, debug a certificate chain, read packets and binaries, unwrap a phishing lure, inventory what listens, tunnel through a bastion, script the terminal, scrape politely, and work an incident)'
ROW_GOAL_ANCHOR = 'triage logs and respond to an incident'

# The Welcome diagram's chapter numbers (they had drifted before the Field Projects were added): label -> range.
MAP_NUMBERS = [('START⟫', '00-01'), ('FOUNDATIONS⟫', '02-06'), ('ZSH⟫', '07-12'), ('LEARN TO CODE⟫', '13-22'), ('NETWORK⟫', '23-36'),
               ('PYTHON⟫', '37-45'), ('WEB⟫', '46-56'), ('SERVERS & CLOUD⟫', '57-58'), ('SECURITY⟫', '59-70'), ('ETHICAL HACKING⟫', '71-82'),
               ('PROJECTS⟫', '83-100')]
MAP_CAPTION_OLD = 'hardening, netkit, LAN dashboard, roadmap'
MAP_CAPTION_NEW = 'hardening, ten field projects, netkit,\n                               LAN dashboard, roadmap'


def apply(book):
    changes = []
    chs = {c['id']: c for c in book['chapters']}
    for cid in AFTER_IDS:
        c = chs[cid]
        if c.get('section') != AFTER_SECTION:
            c['section'] = AFTER_SECTION
            changes.append('section of ' + cid)
    w = chs['welcome']
    for b in w['blocks']:
        if b.get('t') == 'p' and PART_TEXT_OLD in b.get('text', ''):
            b['text'] = b['text'].replace(PART_TEXT_OLD, PART_TEXT_NEW)
            changes.append('welcome: parts paragraph')
        if b.get('t') == 'table' and b.get('head', [None])[0] == 'Part':
            for r in b['rows']:
                if r[0] == 'Projects':
                    if r[1] != ROW_CHAPTERS:
                        r[1] = ROW_CHAPTERS
                        changes.append('welcome: projects chapters')
                    if ROW_GOAL_ADD not in r[2]:
                        assert ROW_GOAL_ANCHOR in r[2], 'the Projects row changed: update ROW_GOAL_ANCHOR'
                        r[2] = r[2].replace(ROW_GOAL_ANCHOR, ROW_GOAL_ANCHOR + ROW_GOAL_ADD)
                        changes.append('welcome: projects goals')
        if b.get('t') == 'code' and 'PROJECTS⟫' in b.get('code', ''):
            code = b['code']
            for label, nums in MAP_NUMBERS:
                code = re.sub(re.escape(label) + r' \d\d-\d\d\d?', label + ' ' + nums, code)
            code = code.replace(MAP_CAPTION_OLD, MAP_CAPTION_NEW)
            if code != b['code']:
                b['code'] = code
                changes.append('welcome: map numbers')
    return changes


def main():
    with open(PATH, encoding='utf-8') as f:
        raw = f.read()
    book = json.loads(raw)
    changes = apply(book)
    if '--check' in sys.argv:
        if changes:
            print('add_itp: would change: ' + '; '.join(changes))
            sys.exit(1)
        print('add_itp: up to date')
        return
    if changes:
        with open(PATH, 'w', encoding='utf-8') as f:
            json.dump(book, f, ensure_ascii=False, indent=1)
    print('add_itp: ' + ('; '.join(changes) if changes else 'nothing to change'))


if __name__ == '__main__':
    main()
