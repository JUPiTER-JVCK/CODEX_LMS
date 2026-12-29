#!/usr/bin/env python3
"""Write packages/anatomy/used.json: the formats on the file-anatomy shelves that chapters show. Run it before `npm run anatomy`.

usage: python3 tools/anatomy_formats.py [--check]     (--check: exit 1 if the file is out of date, or a shelf is placed twice or in the wrong section)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build import assemble


def main():
    used, twice = [], []
    for chapter in assemble()['chapters']:
        section = ''
        for b in chapter['blocks']:
            if b['t'] == 'h' and b['level'] == 2:
                section = b['id']
            if b['t'] == 'widget' and b['name'] == 'anatomy':
                if b['args']['id'] != f'{chapter["id"]}#{section}':
                    raise SystemExit(f'the shelf {b["args"]["id"]} stands in {chapter["id"]}#{section}')
                for _, formats in b['args']['groups']:
                    for f in formats:
                        (twice if f['id'] in used else used).append(f['id'])
    if twice:
        raise SystemExit('formats placed more than once: ' + ', '.join(twice))
    path = os.path.join(ROOT, 'packages/anatomy/used.json')
    new = json.dumps(sorted(used), indent=0) + '\n'
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    print(len(used), 'formats placed;', 'up to date' if new == old else 'used.json is out of date' if '--check' in sys.argv else 'wrote used.json')
    if '--check' in sys.argv:
        sys.exit(new != old)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new)


if __name__ == '__main__':
    main()
