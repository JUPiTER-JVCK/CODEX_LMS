#!/usr/bin/env python3
"""Build data/new/*.json from CHAPTER in each module, optionally selecting chapter IDs."""
import glob
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_chapters():
    """Read the chapter sources without writing generated files."""
    sys.path.insert(0, os.path.join(ROOT, 'chapters'))
    try:
        for path in sorted(glob.glob(os.path.join(ROOT, 'chapters/ch_*.py'))):
            name = os.path.basename(path)[:-3]
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            yield name, module.CHAPTER
    finally:
        sys.path.pop(0)


def main():
    only = sys.argv[1:]
    os.makedirs(os.path.join(ROOT, 'data/new'), exist_ok=True)
    if not only:
        for old in glob.glob(os.path.join(ROOT, 'data/new/*.json')):
            os.remove(old)
    for name, chapter in load_chapters():
        if only and chapter['id'] not in only:
            continue
        target = os.path.join(ROOT, 'data/new', name + '.json')
        with open(target, 'w', encoding='utf-8') as output:
            json.dump(chapter, output, ensure_ascii=False, indent=1)
        print('wrote', target, len(chapter['blocks']), 'blocks')


if __name__ == '__main__':
    main()
