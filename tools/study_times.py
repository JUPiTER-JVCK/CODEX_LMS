#!/usr/bin/env python3
"""Keep each chapter's stated study time equal to the formula in tools/restructure.py.

usage: python3.12 tools/study_times.py           print stated and formula times that differ
       python3.12 tools/study_times.py --check   exit 1 if any stated time differs
       python3.12 tools/study_times.py --write   write the formula time into the chapter sources

Field projects, build projects, Welcome, the reference part and the placeholder chapter hardware state their own time and are left alone.
After --write, run tools/chapters.py, tools/build.py, tools/add_v3_updates.py and tools/sync_docs.py so Welcome and the generated tables repeat the new times.
"""
import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import restructure as R  # noqa: E402

def follows_formula(chapter):
    """Field projects, build projects, Welcome and the reference chapters state their own time. Hardware is still a placeholder."""
    return chapter['id'] not in R.OUTSIDE and chapter.get('part') not in R.FREE


def mismatches(book):
    times = R.study_times(book)
    found = []
    for chapter in book['chapters']:
        if not follows_formula(chapter):
            continue
        stated = chapter.get('time') or 0
        formula = times[chapter['id']]
        if stated != formula:
            found.append((chapter['id'], stated, formula))
    return found


def write_python(chapter_id, formula):
    for path in sorted((ROOT / 'chapters').glob('ch_*.py')):
        text = path.read_text(encoding='utf-8')
        tree = ast.parse(text)
        target = None
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if not isinstance(node.func, ast.Name) or node.func.id != 'chapter':
                continue
            if not node.args or not isinstance(node.args[0], ast.Constant) or node.args[0].value != chapter_id:
                continue
            target = node.args[4]
            break
        if target is None:
            continue
        lines = text.splitlines(keepends=True)
        start = sum(len(line) for line in lines[:target.lineno - 1]) + target.col_offset
        end = sum(len(line) for line in lines[:target.end_lineno - 1]) + target.end_col_offset
        path.write_text(text[:start] + str(formula) + text[end:], encoding='utf-8')
        return path
    return None


def write_base(chapter_id, formula):
    for path in sorted((ROOT / 'data' / 'base').glob('*.json')):
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('id') != chapter_id:
            continue
        data['time'] = formula
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        return path
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    book = R.load()
    found = mismatches(book)
    for ident, stated, formula in found:
        print(f'{ident}: stated {stated}, formula {formula}')
    if args.write:
        for ident, stated, formula in found:
            path = write_python(ident, formula) or write_base(ident, formula)
            if path is None:
                raise SystemExit(f'no source file for {ident}')
            print(f'wrote {formula} into {path.relative_to(ROOT)}')
        print(f'study times: updated {len(found)}')
        return 0
    if not found:
        print('study times: up to date')
        return 0
    print(f'study times: {len(found)} differ')
    return 1 if args.check else 0


if __name__ == '__main__':
    raise SystemExit(main())
