#!/usr/bin/env python3
"""Write packages/anatomy/used.json: the file-anatomy sheets that some chapter shows. Run it before `npm run anatomy`.

usage: python3 tools/anatomy_formats.py [--check]     (--check: exit 1 if the file is out of date, or a sheet is placed twice)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build import assemble


def main():
    used, twice = [], []
    for chapter in assemble()['chapters']:
        for b in chapter['blocks']:
            if b['t'] == 'widget' and b['name'] == 'anatomy':
                (twice if b['args']['id'] in used else used).append(b['args']['id'])
    if twice:
        raise SystemExit('sheets placed more than once: ' + ', '.join(twice))
    path = os.path.join(ROOT, 'packages/anatomy/used.json')
    new = json.dumps(sorted(used), indent=0) + '\n'
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    print(len(used), 'sheets placed;', 'up to date' if new == old else 'used.json is out of date' if '--check' in sys.argv else 'wrote used.json')
    if '--check' in sys.argv:
        sys.exit(new != old)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new)


if __name__ == '__main__':
    main()
