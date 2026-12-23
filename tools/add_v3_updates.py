#!/usr/bin/env python3
"""Update the map of the book and the study time in the Welcome chapter (data/base/welcome.json)."""
import argparse
import copy
import json
from pathlib import Path

from build import load_base, merge_chapters, place, save_base, toc
from chapters import load_chapters

ROOT = Path(__file__).resolve().parents[1]
NUMBERS = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty '
           'twenty-one twenty-two twenty-three twenty-four twenty-five twenty-six twenty-seven twenty-eight twenty-nine thirty').split()

OUTCOMES = {
    'start': ('welcome', 'Set up a lab and use the book’s practice loop.'),
    'found': ('computers', 'Explain a machine from a single switch up to its files and networks, then review a change on GitHub.'),
    'zsh': ('zsh-basics', 'Compose commands and write shell tools that process text and files.'),
    'code': ('code-hello', 'Practise variables, control flow and data structures in both languages.'),
    'net': ('net-local', 'Follow a request through addresses, TCP, routing and HTTP, capture it, and do the same without a cable.'),
    'py': ('py-start', 'Build Python tools for files and networks, with data structures and algorithms that stay fast.'),
    'data': ('csv', 'Ask questions in SQL, look inside a database, judge chance, and build models from scratch.'),
    'web': ('web-intro', 'Create a browser application, typed components and Node services.'),
    'srv': ('servers', 'Operate a service, look inside the kernel and containers, and keep many machines reliable.'),
    'ai': ('ai-foundations', 'Open a transformer, give models documents and tools, and measure, defend and train them.'),
    'sec': ('crypto', 'Explain cryptography and protected transport, then plan, harden, watch and defend systems.'),
    'rf': ('rf-physics', 'Explain radio from the antenna to the protocol, and report only what the evidence supports.'),
    'hack': ('hack-rules', 'Apply rules of engagement and learn to check defensive controls in a lab.'),
    'proj': ('pr-map', 'Choose from fourteen build projects, thirteen Field Projects and two capstones, and finish one.'),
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
    intro['text'] = f'The book has {NUMBERS[len(parts)]} parts. Follow them in order or use this map to choose a starting point. The chapter numbers below match Contents, the web sidebar and the terminal reader.'
    diagram['code'] = '\n'.join(flow)
    table['rows'] = [[title, f'{span} · [Open {title}](#{target})', outcome] for _, title, span, target, outcome in rows]
    # The time estimate follows the chapters' own numbers.
    hours = {True: 0, False: 0}
    for ch in related['chapters']:
        hours[ch['part'] == 'proj'] += (ch.get('time') or 0) / 60
    reading, projects = (5 * round(hours[key] / 5) for key in (False, True))
    needs = next(block for block in blocks if block['t'] == 'table' and block['head'][0] == 'Item')
    time = next(row for row in needs['rows'] if row[0] == 'Time')
    time[1:] = [f'About {reading} hours of reading and practice for the whole book, and another {projects} for all the projects',
                'Nobody has to do it all: the [map](#welcome/map) shows where to start. Each chapter lists its own estimate; work in sessions of 45 to 90 minutes']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    book = load_base()
    before = copy.deepcopy(book)
    parts = json.loads((ROOT / 'data/parts.json').read_text(encoding='utf-8'))
    chapters = place(copy.deepcopy(merge_chapters(book['chapters'], [chapter for _, chapter in load_chapters()], parts)), parts)
    apply_welcome(book, toc({'chapters': chapters}, parts))
    changed = book != before
    if changed and not args.check:
        save_base(next(ch for ch in book['chapters'] if ch['id'] == 'welcome'))
    print('add_v3_updates:', 'would update Welcome' if changed and args.check
          else 'updated Welcome' if changed else 'up to date')
    return int(args.check and changed)


if __name__ == '__main__':
    raise SystemExit(main())
