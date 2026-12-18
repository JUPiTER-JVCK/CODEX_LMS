#!/usr/bin/env python3
"""Fit the Field Projects (iTERMiNAL) section into data/book.json.

The ten projects and their intro are new chapters (chapters/ch_itp_*.py, part 'proj', section 'Field Projects (iTERMiNAL)').
The chapters that follow them in the Projects part live in data/book.json and had no section, so the sidebar showed them
under the Field Projects heading. This gives them their own section. The Welcome map is managed by add_v3_updates.py.

Running it twice changes nothing.

usage: python3 tools/add_itp.py            (writes data/book.json)
       python3 tools/add_itp.py --check    (exit 1 if anything would change)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')

AFTER_SECTION = 'Capstones and next steps'
AFTER_IDS = ['capstone', 'web-capstone', 'next']

def apply(book):
    changes = []
    chs = {c['id']: c for c in book['chapters']}
    for cid in AFTER_IDS:
        c = chs[cid]
        if c.get('section') != AFTER_SECTION:
            c['section'] = AFTER_SECTION
            changes.append('section of ' + cid)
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
