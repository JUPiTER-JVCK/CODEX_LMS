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
    'zsh': ('computers', 'Explain what a computer does with your commands, combine them, and write shell scripts that process text and files.'),
    'code': ('code-hello', 'Write and debug programs, share them on GitHub, and build tested Python tools.'),
    'algo': ('structures', 'Choose a data structure and an algorithm that stay fast, and read a file format byte by byte.'),
    'found': ('machine', 'Explain a machine from a single switch up to the operating system that shares it among programs.'),
    'net': ('networks', 'Follow a request through addresses, routing, TCP, DNS and HTTP, capture it, and find the layer that fails.'),
    'data': ('csv', 'Ask questions in SQL, look inside a database, and judge what the numbers really show.'),
    'web': ('web-intro', 'Create a browser application, typed components and Node services.'),
    'srv': ('servers', 'Operate a service, look inside containers, describe a cloud as code, and keep many machines reliable.'),
    'mlearn': ('ml', 'Build models from scratch, from a straight line to a neural network, and test them honestly.'),
    'ai': ('ai-foundations', 'Open a transformer, give models documents and tools, and measure, defend and train them.'),
    'cry': ('crypto', 'Explain ciphers, hashes, signatures and certificates, and how TLS and IPsec put them together.'),
    'sec': ('sec-threat', 'Plan, harden, watch and defend systems, and respond when something goes wrong.'),
    'rf': ('rf-physics', 'Explain radio from the antenna to the protocol, and report only what the evidence supports.'),
    'hack': ('hack-rules', 'Apply rules of engagement and learn to check defensive controls in a lab.'),
    'field': ('itp-intro', 'Answer real questions about files, networks and machines from your terminal, with evidence.'),
    'proj': ('pr-map', 'Choose from fourteen build projects and two capstones, and finish one.'),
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
        hours[ch['part'] in ('field', 'proj')] += (ch.get('time') or 0) / 60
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
