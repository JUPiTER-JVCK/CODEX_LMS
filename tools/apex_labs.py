#!/usr/bin/env python3
"""Write packages/apex/used.json: the vendored labs that some chapter shows, in reading order. Run it before `npm run apex`.

usage: python3 tools/apex_labs.py [--check]     (--check: exit 1 if the file is out of date, or a lab is placed twice)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build import assemble


def main():
    used, twice = [], []
    for chapter in assemble()['chapters']:
        for b in chapter['blocks']:
            if b['t'] == 'widget' and b['name'] == 'apex':
                (twice if b['args']['id'] in used else used).append(b['args']['id'])
    if twice:
        raise SystemExit('labs placed more than once: ' + ', '.join(twice))
    path = os.path.join(ROOT, 'packages/apex/used.json')
    new = json.dumps(sorted(used), indent=0) + '\n'
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    print(len(used), 'labs placed;', 'up to date' if new == old else 'used.json is out of date' if '--check' in sys.argv else 'wrote used.json')
    if '--check' in sys.argv:
        sys.exit(new != old)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new)


if __name__ == '__main__':
    main()
