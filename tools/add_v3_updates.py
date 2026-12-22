#!/usr/bin/env python3
"""Update the Welcome map and Node chapter from the v3 source tree."""
import argparse
import copy
import json
from pathlib import Path

from add_node_v3 import apply_node_refresh
from build import merge_chapters, place, toc
from chapters import load_chapters

ROOT = Path(__file__).resolve().parents[1]

OUTCOMES = {
    'start': ('welcome', 'Set up a lab and use the book’s practice loop.'),
    'found': ('thinking', 'Explain the machine, its data and networks, then review a change on GitHub.'),
    'zsh': ('zsh-basics', 'Compose commands and write shell tools that process text and files.'),
    'code': ('code-hello', 'Practise variables, control flow and data structures in both languages.'),
    'net': ('net-local', 'Read local addressing, connections and wireless traffic.'),
    'py': ('py-start', 'Build Python tools for files, processes and network data.'),
    'data': ('csv', 'Query related data, explore patterns and evaluate a small model.'),
    'web': ('web-intro', 'Create a browser application, typed components and Node services.'),
    'srv': ('servers', 'Operate a service and review an infrastructure plan.'),
    'ai': ('ai-foundations', 'Budget model requests, assemble streams and evaluate bounded agent tasks.'),
    'sec': ('crypto', 'Explain cryptography, certificates and protected transport.'),
    'rf': ('rf-physics', 'Explain radio from the antenna to the protocol, and report only what the evidence supports.'),
    'hack': ('hack-rules', 'Apply rules of engagement and learn to check defensive controls in a lab.'),
    'proj': ('httpclient', 'Use Web Studio, the Field Projects and capstones to work from question to report.'),
    'ref': ('atlas', 'Look up commands, values and terms while practising.'),
}


def apply_welcome(book, related):
    welcome = next(ch for ch in book['chapters'] if ch['id'] == 'welcome')
    blocks = welcome['blocks']
    index = next(i for i, block in enumerate(blocks) if block.get('id') == 'map')
    intro, diagram, table = blocks[index + 1:index + 4]
    assert intro['t'] == 'p' and diagram['lang'] == 'ascii' and table['head'][0] == 'Part'
    parts = related['parts']
    rows = []
    for part in parts:
        nums = [ch['num'] for ch in related['chapters'] if ch['part'] == part['id']]
        if not nums:
            raise ValueError('Part has no chapters: ' + part['id'])
        span = f'{nums[0]:03d}–{nums[-1]:03d}'
        target, outcome = OUTCOMES[part['id']]
        rows.append((part['id'], part['title'], span, target, outcome))
    # A single column keeps the flow readable at mobile widths.
    width = max(len(label) for _, label, *_ in rows)
    flow = []
    for i, (_, label, span, _, _) in enumerate(rows):
        if i:
            flow.append('  ↓')
        flow.append(f'  {label:<{width}}  {span}')
    intro['text'] = 'The book has fifteen parts. Follow them in order or use this map to choose a starting point. The chapter numbers below match Contents, the web sidebar and the terminal reader.'
    diagram['code'] = '\n'.join(flow)
    table['rows'] = [[title, f'{span} · [Open {title}](#{target})', outcome] for _, title, span, target, outcome in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = ROOT / 'data/book.json'
    raw = path.read_text(encoding='utf-8')
    book = json.loads(raw)
    parts = json.loads((ROOT / 'data/parts.json').read_text(encoding='utf-8'))
    chapters = place(copy.deepcopy(merge_chapters(book['chapters'], [chapter for _, chapter in load_chapters()], parts)))
    apply_welcome(book, toc({'chapters': chapters}, parts))
    apply_node_refresh(book)
    changed = book != json.loads(raw)
    if changed and not args.check:
        path.write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding='utf-8')
    print('add_v3_updates:', 'would update Welcome or Node' if changed and args.check
          else 'updated Welcome or Node' if changed else 'up to date')
    return int(args.check and changed)


if __name__ == '__main__':
    raise SystemExit(main())
