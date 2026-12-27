#!/usr/bin/env python3
"""Checkpoint options in the built book.

The web page, the terminal reader and the Mac app all read dist/index.html, so one order there is the order every reader sees.
The order comes from the question and does not change between builds. IDs stay. A checkpoint with three or more questions
does not keep every right answer in one place. Explanations do not name a position such as "the first option"."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build  # noqa: E402

HTML = open(os.path.join(ROOT, 'dist/index.html'), encoding='utf-8').read()
BOOK = json.loads(re.search(r'<script id="book-data" type="application/json">(.*?)</script>', HTML, re.S).group(1))
POSITION = re.compile(
    r'\b(the )?(first|second|third|fourth|last) (option|choice)\b|\boption [A-D1-4]\b',
    re.I)
bad = 0


def check(ok, what):
    global bad
    bad += not ok
    if not ok:
        print('FAIL', what)


def checkpoints(book):
    def walk(blocks):
        for block in blocks or []:
            if block.get('t') == 'checkpoint':
                yield block
            elif block.get('t') in ('callout', 'project'):
                yield from walk(block.get('blocks'))
    for chapter in book['chapters']:
        for block in walk(chapter.get('blocks')):
            yield chapter['id'], block


def places(question):
    options = question.get('options') or []
    if not options:
        return None
    return tuple(i for i, option in enumerate(options) if option.get('ok'))


seen = list(checkpoints(BOOK))
check(seen, 'the built book has checkpoints')
ids = [block['id'] for _, block in seen]
check(len(ids) == len(set(ids)), 'checkpoint IDs stay unique')

again = build.order_checkpoints(build.assemble())
built = {block['id']: block for _, block in checkpoints({'chapters': again['chapters']})}
for chapter_id, block in seen:
    other = built.get(block['id'])
    check(other is not None, block['id'] + ' is still in the book')
    if not other:
        continue
    check(len(other['questions']) == len(block['questions']), block['id'] + ' keeps its questions')
    for left, right in zip(block['questions'], other['questions']):
        check([o['text'] for o in left.get('options') or []] == [o['text'] for o in right.get('options') or []],
              block['id'] + ' keeps the same option order on a second build')
        check([o['text'] for o in left.get('options') or [] if o.get('ok')] == [o['text'] for o in right.get('options') or [] if o.get('ok')],
              block['id'] + ' keeps the same right answer')
    if len(block['questions']) < 3:
        continue
    choice = [places(q) for q in block['questions'] if places(q)]
    check(len(set(choice)) > 1, '%s %s keeps the right answer in one place %s' % (chapter_id, block['id'], choice[:1]))
    for question in block['questions']:
        text = (question.get('q') or '') + ' ' + (question.get('why') or '')
        check(not POSITION.search(text), block['id'] + ' names a position: ' + text[:120])

print('checkpoints', len(seen), 'problems', bad)
sys.exit(1 if bad else 0)
