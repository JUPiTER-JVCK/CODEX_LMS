#!/usr/bin/env python3
"""Style guardrail for CODEX_LMS CSS (Batch D).

Scans src/*.css for off-style values against the rules in docs/ui/STYLE.md:
  - loose colours: hex / rgb() / hsl() outside :root token blocks
  - off-style border-radius values
  - off-style font sizes
  - non-canonical @media width breakpoints

Usage:
  python3 tools/ui_style.py           print current totals and per-file counts
  python3 tools/ui_style.py --check   exit 1 if any file adds off-style values beyond docs/ui/style-baseline.json
  python3 tools/ui_style.py --update  write docs/ui/style-baseline.json from the current tree
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASELINE_PATH = os.path.join(ROOT, 'docs/ui/style-baseline.json')

CANONICAL_RADII = {
    '0', '0px', 'var(--r)', 'var(--r-sm)', '4px', '50%', '20px', '999px',
}

CANONICAL_FONT_SIZES = {
    '10.5px', '11px', '11.5px', '12px', '12.5px', '12.75px', '13px', '13.5px',
    '14px', '14.5px', '15px', '16px', '16.5px', '19px', '21px', 'inherit',
    'clamp(25px,3.4vw,32px)',
}

CANONICAL_BREAKPOINTS = {'600px', '700px', '900px'}

COLOR_RE = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^)]+\)|hsla?\([^)]+\)')
RADIUS_RE = re.compile(r'border-radius\s*:\s*([^;}\n]+)')
FONT_SIZE_RE = re.compile(r'font-size\s*:\s*([^;}\n]+)')
FONT_SHORT_RE = re.compile(r'(?<![-\w])font\s*:\s*([^;}\n]+)')
FONT_TOK_RE = re.compile(r'(clamp\([^)]+\)|\d+(?:\.\d+)?(?:px|rem|em|pt))')
MEDIA_RE = re.compile(r'@media[^{]+')
BP_RE = re.compile(r'(?:min|max)-width\s*:\s*(\d+(?:\.\d+)?px)')
ROOT_BLOCK_RE = re.compile(r':root(?:\[[^\]]+\]|:not\([^)]+\))?\s*\{[^{}]*\}', re.S)


def norm(val):
    return re.sub(r'\s+', ' ', val.replace('!important', '').strip()).lower()


def is_canonical_font_size(val):
    v = norm(val)
    if v in CANONICAL_FONT_SIZES:
        return True
    if v.startswith('var(') or v.startswith('max('):
        return True
    if re.fullmatch(r'(?:\d*\.\d+|\d+)(?:em|rem)', v):
        return True
    return False


def scan_file(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding='utf-8') as f:
        raw = f.read()
    txt = re.sub(r'/\*.*?\*/', '', raw, flags=re.S)
    no_root = ROOT_BLOCK_RE.sub('', txt)

    loose_colors = [m.group(0).lower() for m in COLOR_RE.finditer(no_root)]
    all_radii = [norm(m.group(1)) for m in RADIUS_RE.finditer(txt)]
    off_radii = [r for r in all_radii if r not in CANONICAL_RADII]

    all_fonts = []
    for m in FONT_SIZE_RE.finditer(txt):
        all_fonts.append(norm(m.group(1)))
    for m in FONT_SHORT_RE.finditer(txt):
        fm = FONT_TOK_RE.search(m.group(1))
        if fm:
            all_fonts.append(norm(fm.group(1)))
    off_fonts = [fs for fs in all_fonts if not is_canonical_font_size(fs)]

    all_bps = []
    for m in MEDIA_RE.finditer(txt):
        for bm in BP_RE.finditer(m.group(0)):
            all_bps.append(bm.group(1).lower())
    off_bps = [bp for bp in all_bps if bp not in CANONICAL_BREAKPOINTS]

    return {
        'colors': loose_colors,
        'radii': off_radii,
        'fonts': off_fonts,
        'breakpoints': off_bps,
        'all_radii': all_radii,
        'all_fonts': all_fonts,
        'all_bps': all_bps,
    }


def scan_all():
    files = sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, 'src/*.css')))
    per_file = {}
    distinct = {
        'loose_colors': set(),
        'corner_sizes': set(),
        'font_sizes': set(),
        'breakpoints': set(),
    }
    for rel in files:
        res = scan_file(rel)
        distinct['loose_colors'].update(res['colors'])
        distinct['corner_sizes'].update(res['all_radii'])
        distinct['font_sizes'].update(res['all_fonts'])
        distinct['breakpoints'].update(res['all_bps'])
        per_file[rel] = {
            'colors': dict(sorted(collections.Counter(res['colors']).items())),
            'radii': dict(sorted(collections.Counter(res['radii']).items())),
            'fonts': dict(sorted(collections.Counter(res['fonts']).items())),
            'breakpoints': dict(sorted(collections.Counter(res['breakpoints']).items())),
        }
    return per_file, distinct


def make_baseline(per_file, distinct):
    files_out = {}
    for rel, cats in per_file.items():
        entry = {k: v for k, v in cats.items() if v}
        if entry:
            files_out[rel] = entry
    return {
        'summary': {
            'loose_color_occurrences': sum(sum(c['colors'].values()) for c in per_file.values()),
            'distinct_loose_colors': len(distinct['loose_colors']),
            'distinct_corner_sizes': len(distinct['corner_sizes']),
            'distinct_font_sizes': len(distinct['font_sizes']),
            'distinct_breakpoints': len(distinct['breakpoints']),
        },
        'files': files_out,
    }


def check_against_baseline(per_file):
    if not os.path.exists(BASELINE_PATH):
        raise SystemExit(f'Missing baseline {BASELINE_PATH}; run python3 tools/ui_style.py --update')
    with open(BASELINE_PATH, encoding='utf-8') as f:
        base = json.load(f)['files']
    problems = []
    for rel, cats in per_file.items():
        allowed = base.get(rel, {})
        for cat in ('colors', 'radii', 'fonts', 'breakpoints'):
            cur_map = cats[cat]
            base_map = allowed.get(cat, {})
            for val, count in sorted(cur_map.items()):
                lim = base_map.get(val, 0)
                if count > lim:
                    problems.append(f'{rel}: new off-style {cat[:-1] if cat.endswith("s") else cat} {val!r} ({count} > baseline {lim})')
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='Fail if any CSS file adds new off-style values beyond baseline')
    ap.add_argument('--update', action='store_true', help='Write docs/ui/style-baseline.json from current CSS files')
    args = ap.parse_args()

    per_file, distinct = scan_all()
    if args.update:
        data = make_baseline(per_file, distinct)
        os.makedirs(os.path.dirname(BASELINE_PATH), exist_ok=True)
        with open(BASELINE_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, sort_keys=False)
            f.write('\n')
        print(f'wrote {os.path.relpath(BASELINE_PATH, ROOT)}:', data['summary'])
        return 0

    if args.check:
        problems = check_against_baseline(per_file)
        if problems:
            print('ui_style: off-style CSS additions found (see docs/ui/STYLE.md):')
            for p in problems:
                print('  FAIL', p)
            return 1
        summary = make_baseline(per_file, distinct)['summary']
        print(
            f"ui_style: ok ({summary['loose_color_occurrences']} loose colours / "
            f"{summary['distinct_loose_colors']} distinct, {summary['distinct_corner_sizes']} corner sizes, "
            f"{summary['distinct_font_sizes']} font sizes, {summary['distinct_breakpoints']} breakpoints)"
        )
        return 0

    summary = make_baseline(per_file, distinct)['summary']
    print('Summary:', json.dumps(summary, indent=2))
    for rel, cats in per_file.items():
        counts = {k: sum(v.values()) for k, v in cats.items() if v}
        if counts:
            print(f'  {rel}: {counts}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
