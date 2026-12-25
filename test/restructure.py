"""The proof that nothing is lost has to work itself: every kind of loss is planted in a copy of the book, and tools/restructure.py
must report it. An unchanged book must pass.

usage: python3 test/restructure.py        (needs no server; reads the chapters as tools/build.py does)
"""
import collections, copy, json, os, pickle, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import restructure as R

problems = []


def expect(ok, text):
    print(('ok   ' if ok else 'FAIL ') + text)
    if not ok:
        problems.append(text)


def written():
    """When the generated chapters were last written: another tool may be reading them at this moment."""
    folder = os.path.join(ROOT, 'data/new')
    return {n: os.stat(os.path.join(folder, n)).st_mtime_ns for n in os.listdir(folder)} if os.path.isdir(folder) else {}


stamp = written()
BOOK = R.load()
expect(written() == stamp, 'reading the book leaves data/new/ alone')
BASE = R.snapshot(BOOK, 'test', 'none')


def chapter(book, ident):
    return next(c for c in book['chapters'] if c['id'] == ident)


def every(book, kind):
    """(list that holds the block, position, block, chapter) for each top-level block of one kind."""
    for c in book['chapters']:
        for i, b in enumerate(c['blocks']):
            if b['t'] == kind:
                yield c['blocks'], i, b, c


before, FROZEN = {}, pickle.dumps(BOOK)       # much quicker to copy than with deepcopy


def new_problems(change, phase, **given):
    """What check reports for a changed book and not for the book as it is, so the test keeps its meaning while the book changes."""
    book = pickle.loads(FROZEN)
    change(book)
    key = (phase, repr(given))
    if key not in before:
        before[key] = set(R.check(BOOK, BASE, phase, **given))
    return [p for p in R.check(book, BASE, phase, **given) if p not in before[key]]


def reported(change, phase, words, text, **given):
    found = new_problems(change, phase, **given)
    expect(any(all(w in p for w in words) for p in found), f'{text} {"" if found else "(nothing reported)"}{found[:2] if found and not any(all(w in p for w in words) for p in found) else ""}')
    return found


# ---- an unchanged book passes, before and after a trip through the file
expect(R.check(BOOK, BASE, 1) == [], 'an unchanged book passes')
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'baseline.json')
    R.write_snapshot(BASE, path)
    again = R.read_snapshot(path)
    expect(again == BASE and R.check(BOOK, again, 1) == [], 'a snapshot survives being written and read')
    moved = copy.deepcopy(BOOK)
    a, b = chapter(moved, 'thinking'), chapter(moved, 'github')
    at = next(i for i, x in enumerate(a['blocks']) if x['t'] == 'code')
    b['blocks'].insert(1, a['blocks'].pop(at))
    expect(R.check(moved, again, 1) == [], 'a block that moves to another chapter is not lost')

# ---- practice items, missions, puzzles
blocks, at, ex, home = next(every(BOOK, 'exercise'))


def drop_exercise(book):
    c = chapter(book, home['id'])
    c['blocks'] = [b for b in c['blocks'] if b.get('id') != ex['id'] or b['t'] != 'exercise']


found = reported(drop_exercise, 1, ['exercise', ex['id'], home['id']], 'a deleted exercise is reported')
expect(any('progress' in p and ex['id'] in p for p in found), 'and so is the progress key that goes with it')
reported(lambda b: chapter(b, home['id'])['blocks'][at].update(solution='true'), 3, ['exercise', ex['id'], 'changed'], 'a changed solution is reported')
reported(lambda b: chapter(b, home['id'])['blocks'][at].update(solution='true'), 6, ['exercise', ex['id'], 'changed'], 'a changed solution is reported in Phase 4 and later too')
expect(new_problems(lambda b: chapter(b, home['id'])['blocks'][at]['task'][0].update(text='The same task in better words.'), 4) == [],
       'the wording of a task may change from Phase 4 on')
at_quiz, quiz, quizhome, q_at = next((i, b, c, n) for _, i, b, c in every(BOOK, 'checkpoint') for n, q in enumerate(b['questions']) if len(q['options']) > 1)


def swap_answers(book):
    options = chapter(book, quizhome['id'])['blocks'][at_quiz]['questions'][q_at]['options']
    right, wrong = next(o for o in options if o['ok']), next(o for o in options if not o['ok'])
    right['text'], wrong['text'] = wrong['text'], right['text']


for phase in (3, 6):
    reported(swap_answers, phase, ['checkpoint', quiz['id']], f'a wrong answer that is now called right is reported in Phase {phase}')
expect(new_problems(lambda b: chapter(b, quizhome['id'])['blocks'][at_quiz]['questions'][q_at]['options'][0].update(text='The same option in better words'), 4) == [],
       'an option may be reworded from Phase 4 on')
reported(lambda b: b['missions'].pop(3), 1, ['mission', BOOK['missions'][3]['id']], 'a deleted mission is reported')
_, _, grid, gridhome = next(x for x in every(BOOK, 'widget') if x[2]['name'] == 'bitgrid')


def drop_grid(book):
    c = chapter(book, gridhome['id'])
    c['blocks'] = [b for b in c['blocks'] if not (b['t'] == 'widget' and b['args'].get('id') == grid['args']['id'])]


reported(drop_grid, 1, ['puzzle', grid['args']['id']], 'a deleted Bit puzzle is reported')
_, _, project, projecthome = next(every(BOOK, 'project'))


def swap_steps(book):
    b = next(b for b in chapter(book, projecthome['id'])['blocks'] if b.get('id') == project['id'])['blocks']
    heads = [i for i, x in enumerate(b) if x['t'] == 'h' and x['level'] == 3]
    b[heads[0]], b[heads[1]] = b[heads[1]], b[heads[0]]


reported(swap_steps, 6, ['project', project['id'], 'steps'], 'project steps in another order are reported in every phase')

# ---- cards, labs, code, tables
cards, at_card, card, cardhome = next(every(BOOK, 'cmd'))
reported(lambda b: chapter(b, cardhome['id'])['blocks'][at_card].update(name=card['name'] + ' renamed'), 1, ['card', card['name']], 'a renamed card is reported')
twin_key = next(k for k, n in collections.Counter(i['key'] for i in BASE['items'] if i['kind'] == 'card').items() if n > 1)      # the same ID and name in two chapters
twice, twin_home = twin_key.split(' ', 1)[1], next(i['ch'] for i in BASE['items'] if i['key'] == twin_key)


def drop_one_of_two(book):
    holder, i, _, _ = next(x for x in every(book, 'cmd') if x[2]['name'] == twice)
    del holder[i]


reported(drop_one_of_two, 1, ['card', twice], f'one of the two cards named {twice!r} is missed, although the other is still there')
_, at_lab, lab, labhome = next(x for x in every(BOOK, 'widget') if x[2]['name'] == 'apex')
reported(lambda b: chapter(b, labhome['id'])['blocks'][at_lab]['args'].update(id='other'), 1, ['lab', labhome['id']], 'a changed lab argument is reported')
_, at_code, code, codehome = next(every(BOOK, 'code'))
reported(lambda b: chapter(b, codehome['id'])['blocks'][at_code].update(code=code['code'] + '\nx'), 6, ['code', codehome['id']], 'a changed code block is reported in every phase')
_, at_table, _, tablehome = next(every(BOOK, 'table'))
reported(lambda b: chapter(b, tablehome['id'])['blocks'].pop(at_table), 6, ['table', tablehome['id']], 'a deleted table is reported in every phase')

# ---- text
_, at_p, para, phome = next(x for x in every(BOOK, 'p') if len(x[2]['text']) > 200)
reported(lambda b: chapter(b, phome['id'])['blocks'].pop(at_p), 3, ['paragraph', phome['id']], 'a deleted paragraph is reported up to Phase 3')
expect(new_problems(lambda b: chapter(b, phome['id'])['blocks'][at_p].update(text='Edited.'), 4) == [], 'and may be rewritten from Phase 4 on')

defined = next(c for c in BOOK['chapters'] if c['terms'])
reported(lambda b: chapter(b, defined['id'])['terms'][0].update({'def': 'Wrong.'}), 3, ['term', R.term_key(defined['terms'][0]['term'])], 'a changed definition is reported up to Phase 3')
expect(new_problems(lambda b: chapter(b, defined['id'])['terms'][0].update({'def': 'Better words.'}), 4) == [], 'and may be reworded from Phase 4 on')

# ---- locked warning boxes
at_box, box, boxhome = next((i, b, c) for _, i, b, c in every(BOOK, 'callout') if b['kind'] == 'danger')


def box_of(book):
    return chapter(book, boxhome['id'])['blocks'][at_box]


def soften(book):
    words = box_of(book)['blocks'][0]['text'].split(' ')
    words[2] = 'perhaps'
    box_of(book)['blocks'][0]['text'] = ' '.join(words)


for phase in (0, 3, 4, 6):
    found = reported(soften, phase, ['warning', boxhome['id']], f'one changed word in a warning box is reported in Phase {phase}')
locked = next(k for k in (p.split()[1] for p in found if p.startswith('warning')))
softened = copy.deepcopy(BOOK)
soften(softened)
wish = R.cell(R.text_of([box_of(softened)]))
expect(new_problems(soften, 6, approved=[(locked, wish)]) == [], 'a warning box that Gotti has approved passes')
expect(any(locked in p for p in new_problems(soften, 6, approved=[(locked, wish.replace('perhaps', 'maybe'))])), 'but not with another text than the one he approved')
drop_box = lambda b: chapter(b, boxhome['id'])['blocks'].pop(at_box)
expect(any(locked in p for p in new_problems(drop_box, 6, approved=[(locked, wish)])), 'a yes to a new text is no yes to deleting the box')
expect(new_problems(drop_box, 6, approved=[(locked, '(deleted)')]) == [], 'a box may go if the approved line says (deleted)')
copies = collections.Counter(i['key'] for i in BASE['items'] if i['kind'] == 'warning')
often = next(k for k, n in copies.items() if n > 1)


def drop_two(book):
    left = 2
    for c in book['chapters']:
        for b in [b for b in c['blocks'] if b['t'] == 'callout' and b['kind'] in R.LOCKED and R.digest(['warning', R.normal(b, set(BASE['titles']))]) == often]:
            if left:
                c['blocks'].remove(b)
                left -= 1


expect(any(often in p for p in new_problems(drop_two, 6, approved=[(often, '(deleted)')])), 'one yes covers one copy of a box that stands in several places')
with tempfile.TemporaryDirectory() as tmp:
    head = '| Box | Chapter | Old text | New text | Why | Answer |\n| --- | --- | --- | --- | --- | --- |\n'

    def answers(text):
        with open(os.path.join(tmp, 'locked-changes.md'), 'w', encoding='utf-8') as f:
            f.write(head + text)
        return R.read_approved(tmp)
    expect(answers('| `abc` | files | old | ls \\| wc | shorter | yes, fine |\n| `def` | files | old | new | why | no |\n| `123` | files | old | new | why | |\n') == [('abc', 'ls | wc')],
           'only lines with a yes count, and a pipe in the text is written \\|')
    try:
        answers('| `abc` | files | old | ls | wc | shorter | yes |\n')
        expect(False, 'a line with a pipe too many is refused')
    except SystemExit as e:
        expect('abc' in str(e), 'a line with a pipe too many is refused, not skipped')
nested = next((c['id'], p['id']) for _, _, p, c in every(BOOK, 'project') if any(b['t'] == 'callout' and b['kind'] in R.LOCKED for b in p['blocks']))


def soften_nested(book):
    p = next(b for b in chapter(book, nested[0])['blocks'] if b.get('id') == nested[1])
    next(b for b in p['blocks'] if b['t'] == 'callout' and b['kind'] in R.LOCKED)['title'] = 'A hint'


reported(soften_nested, 6, ['warning', nested[0]], 'a warning box inside a project is locked too')
titles = {c['id']: c['title'] for c in BOOK['chapters']}
at_link, linkhome = next((i, c) for _, i, b, c in every(BOOK, 'callout') if b['kind'] in R.LOCKED and any(f'[{titles[t]}](#{t})' in json.dumps(b, ensure_ascii=False) for t in titles))


def retitle(book):
    old = json.dumps(chapter(book, linkhome['id'])['blocks'][at_link], ensure_ascii=False)
    target = next(t for t in titles if f'[{titles[t]}](#{t})' in old)
    chapter(book, target)['title'] = 'Another Title'
    chapter(book, linkhome['id'])['blocks'][at_link] = json.loads(old.replace(f'[{titles[target]}](#{target})', f'[Another Title](#{target})'))


expect(not [p for p in new_problems(retitle, 6) if p.startswith('warning')], 'the title inside a link of a warning box may follow the chapter')

linked = next((c['id'], i, m[1], m[2]) for _, i, b, c in every(BOOK, 'p') for m in [re.search(r'\[([^\]]+)\]\(#([\w-]+)\)', b['text'])] if m and m[2] in titles and m[1] not in BASE['titles'])


def title_like_a_link(book):
    chapter(book, linked[3])['title'] = linked[2]


expect(not [p for p in new_problems(title_like_a_link, 3) if p.startswith('paragraph')], 'an untouched paragraph is no loss when a chapter gets the title that a link in it already has')

# ---- the ledger
key = next(i['key'] for i in BASE['items'] if i['kind'] == 'table' and i['ch'] == tablehome['id'])
drop_table = lambda b: chapter(b, tablehome['id'])['blocks'].pop(at_table)
changed_row = {'item': ex['id'], 'kind': 'exercise', 'from': home['id'], 'to': home['id'], 'action': 'changed', 'reason': 'names the new chapter'}
reword = lambda b: chapter(b, home['id'])['blocks'][at]['task'][0].update(text='Do it in the new chapter.')
expect(new_problems(reword, 3, ledger=[changed_row]) == [], 'an exercise with the action "changed" may have other words')
for change, what in ((drop_exercise, 'deleted'), (lambda b: b.update(chapters=[c for c in b['chapters'] if c['id'] != home['id']]), 'deleted with its chapter')):
    found = new_problems(change, 6, ledger=[changed_row])
    expect(any(p.startswith('exercise ' + ex['id']) for p in found) and any(p.startswith('progress ' + ex['id']) for p in found), f'but it may not be {what}')
last_step = lambda b: next(x for x in chapter(b, projecthome['id'])['blocks'] if x.get('id') == project['id'])['blocks']
project_row = {**changed_row, 'item': project['id'], 'kind': 'project'}


def drop_step(book):
    blocks = last_step(book)
    del blocks[[i for i, x in enumerate(blocks) if x['t'] == 'h' and x['level'] == 3][-1]:]


expect(any(p.startswith('progress ' + project['id'] + '#') for p in new_problems(drop_step, 6, ledger=[project_row])), 'nor may a project lose a step')
expect(any('still' in p for p in R.check(BOOK, BASE, 1, ledger=[{**changed_row, 'action': 'dropped'}])), 'an exercise in the ledger as dropped that is still there is reported')
expect(any('to' in p and ex['id'] in p for p in R.check(BOOK, BASE, 1, ledger=[{**changed_row, 'action': 'merged', 'to': ''}])), 'a merged item without the place it went to is reported')
twin_row = {'item': twin_key, 'kind': 'card', 'from': '', 'to': 'files', 'action': 'merged', 'reason': 'C22: it stands twice'}


def gut_twin(book):
    drop_one_of_two(book)
    next(b for _, _, b, _ in every(book, 'cmd') if b['name'] == twice).update(syntax='nothing', flags=[], examples=[])


expect(new_problems(drop_one_of_two, 3, ledger=[twin_row], redirects={f"{twin_home}/{twin_key.split(' ')[0]}": 'files'}) == [], 'one of two equal cards may go into the ledger')
for phase in (3, 6):
    reported(gut_twin, phase, ['card', twice, 'changed'], f'the card that stays is still protected in Phase {phase}', ledger=[twin_row])
reported(lambda b: chapter(b, cardhome['id'])['blocks'][at_card].update(gotchas=[]), 6, ['card', card['name']], 'the warnings of a card may not vanish in Phase 4') if card['gotchas'] else expect(False, 'the first card has a warning to test with')
later = copy.deepcopy(BOOK)
chapter(later, 'files')['blocks'].append({'t': 'code', 'lang': 'sh', 'attrs': {}, 'code': 'echo written in Phase 3', 'line': 1})
LATER = R.snapshot(later, 'phase3', 'none')
expect(any(p.startswith('code ') and 'phase3' in p for p in R.check(BOOK, BASE, 4, later=LATER)), 'from Phase 4 on, what Phase 3 has written is protected as well')
expect(R.check(later, BASE, 1, later=LATER) == [], 'and it is no loss before')
row = {'item': key, 'kind': 'table', 'from': tablehome['id'], 'to': '', 'action': 'dropped', 'reason': 'the same table stands in the next section'}
expect(new_problems(drop_table, 3, ledger=[row]) == [], 'an item in the ledger with a reason may be gone')
expect(any('reason' in p for p in R.check(BOOK, BASE, 1, ledger=[{**row, 'reason': ' '}])), 'a ledger line without a reason is reported')
expect(any('action' in p for p in R.check(BOOK, BASE, 1, ledger=[{**row, 'action': 'lost'}])), 'a ledger line with an unknown action is reported')
expect(any('still' in p for p in R.check(BOOK, BASE, 1, ledger=[row])), 'a ledger line for something that is still in the book is reported')
expect(any('baseline' in p for p in R.check(BOOK, BASE, 1, ledger=[{**row, 'item': 'nonsense'}])), 'a ledger line for something the old book never had is reported')

# ---- the way from chapter to chapter (Phase 2)
ORDER = [c for c in BOOK['chapters'] if c['part'] != 'ref']
fine = next(i for i in range(len(ORDER) - 2) if not [p for p in R.check(BOOK, BASE, 2) if p.startswith('next') and ORDER[i]['id'] in p])


def wrong_next(book):
    last = [b for b in chapter(book, ORDER[fine]['id'])['blocks'] if b['t'] == 'p'][-1]
    last['text'] = 'Next: [Something Else](#%s).' % ORDER[fine + 2]['id']


def says_wrong_next(text):
    def change(book):
        last = [b for b in chapter(book, ORDER[fine]['id'])['blocks'] if b['t'] == 'p'][-1]
        last['text'] = text.replace('NEXT', ORDER[fine + 1]['id']).replace('OTHER', ORDER[fine + 2]['id'])
    return any(p.startswith('next ' + ORDER[fine]['id']) for p in new_problems(change, 2))


expect(says_wrong_next('It is the base of [this one](#NEXT). Next: [Something Else](#OTHER).'), 'a paragraph that names the right chapter but announces another is reported')
expect(says_wrong_next('After [this](#NEXT): next in the book is Projects: [the map](#OTHER).'), 'also in the middle of a sentence')
expect(says_wrong_next('That is the [next chapter](#OTHER). See also [this](#NEXT).'), 'also when they are the text of the link')
expect(says_wrong_next('Continue to [Something](#OTHER), the next chapter. See also [this](#NEXT).'), 'also when the words follow the link')
for text in ('Next: [This](#NEXT), and later [That](#OTHER).', 'See [That](#OTHER). Next: [This](#NEXT).', 'Continue to [This](#NEXT), the next chapter, after [That](#OTHER).', 'See [That](#OTHER). Continue to [This](#NEXT).',
             'Bit has to look: that is the [next chapter](#NEXT). You have met it in [That](#OTHER).'):
    expect(not says_wrong_next(text), f'a right announcement passes: {text}')
found = reported(wrong_next, 2, ['next', ORDER[fine]['id'], ORDER[fine + 1]['id']], 'a wrong "next" link is reported')
expect(new_problems(wrong_next, 1) == [] or not any(p.startswith('next') for p in new_problems(wrong_next, 1)), 'but not before Phase 2')
box_after = {'t': 'callout', 'kind': 'try', 'title': 'Project', 'blocks': [{'t': 'p', 'text': 'Ready for [it](#pr-dns).', 'line': 1}], 'line': 1}
expect(not any(p.startswith('next') for p in new_problems(lambda b: chapter(b, ORDER[fine]['id'])['blocks'].append(box_after), 2)), 'a project box after the closing paragraph does not count')


# ---- double listings and project boxes, on a small book
def small():
    def ch(ident, part, *blocks, **more):
        return {'id': ident, 'title': ident.title(), 'sub': '', 'part': part, 'time': 0, 'level': 'core', 'goals': [], 'terms': [], 'blocks': list(blocks), **more}
    say = lambda t: {'t': 'p', 'text': t, 'line': 1}
    return {'parts': [['net', 'Networking'], ['web', 'Web'], ['proj', 'Projects']], 'missions': [], 'values': [], 'also': {'net': {'Projects': ['pr-one']}},
            'chapters': [ch('dns', 'net', say('Next: [Html](#html).'), copy.deepcopy({**box_after, 'blocks': [say('Ready for [one](#pr-one).')]})),
                         ch('html', 'web', say('Next: [One](#pr-one).')), ch('pr-one', 'proj', say('The end.'))]}


def small_problems(change, phase=2, **given):
    book = small()
    change(book)
    return R.check(book, R.snapshot(small(), 'small', 'none'), phase, **{'ledger': [], **given})


nothing = lambda b: None
expect(small_problems(nothing) == [], 'one project, one box and one double listing pass')
expect(any('box' in p and 'pr-one' in p for p in small_problems(lambda b: b['chapters'][0]['blocks'].pop())), 'a project without a box is reported')
expect(any('box' in p and 'pr-one' in p for p in small_problems(lambda b: b['chapters'][1]['blocks'].append(copy.deepcopy(b['chapters'][0]['blocks'][1])))), 'a project with two boxes is reported')
expect(any('box' in p and 'pr-one' in p for p in small_problems(lambda b: b['chapters'][1]['blocks'].append(b['chapters'][0]['blocks'].pop()))), 'a box in another part than the listing is reported')
expect(any('own part' in p for p in small_problems(lambda b: b['also'].update(proj={'Again': ['pr-one']}))), 'a chapter listed a second time in its own part is reported')
expect(any('two other parts' in p for p in small_problems(lambda b: b['also'].update(web={'Projects': ['pr-one']}))), 'a chapter listed in two other parts is reported')
expect(any('unknown' in p for p in small_problems(lambda b: b['also']['net'].update(More=['nowhere']))), 'a listing of a chapter that does not exist is reported')

# ---- redirects (Phase 3), terms and needs (Phase 4)
at_h, head, headhome = next((i, b, c) for _, i, b, c in every(BOOK, 'h'))
gone = lambda b: chapter(b, headhome['id'])['blocks'].pop(at_h)
route = f"{headhome['id']}/{head['id']}"
reported(gone, 3, ['redirect', route], 'a missing redirect is reported')
expect(not any(route in p and p.startswith('redirect') for p in new_problems(gone, 2)), 'but not before Phase 3')
expect(not any(p.startswith('redirect') for p in new_problems(gone, 3, redirects={route: 'welcome'})), 'a redirect to a live place passes')
expect(any(p.startswith('redirect') and route in p and 'nowhere' in p for p in R.check(BOOK, BASE, 3, redirects={route: 'welcome/nowhere'})), 'a redirect to a dead place is reported')
expect(any(p.startswith('redirect') and route in p for p in R.check(BOOK, BASE, 3, redirects={route: 'welcome'})), 'a redirect from a place that is still live is reported')


victim = BOOK['chapters'][-3]['id']


def absorb(book):
    book['chapters'] = [c for c in book['chapters'] if c['id'] != victim]


expect(any(f'redirect {victim}/' in p for p in new_problems(absorb, 3)), 'the sections of an absorbed chapter need redirects')
expect(any(f'redirect {victim}/' in p for p in new_problems(absorb, 3, redirects={victim: 'welcome'})), 'and the redirect of the chapter alone does not cover them')


def split_in_two(book):
    """The chapter goes, half of it to one chapter and half to another, as hack-identity does in C15."""
    blocks = chapter(book, victim)['blocks']
    absorb(book)
    heads = [i for i, b in enumerate(blocks) if b['t'] == 'h' and b['level'] == 2]
    half = heads[len(heads) // 2]
    book['chapters'][3]['blocks'] += blocks[:half]
    book['chapters'][4]['blocks'] += blocks[half:]


first_home, second_home = BOOK['chapters'][3]['id'], BOOK['chapters'][4]['id']
two = new_problems(split_in_two, 3, redirects={victim: first_home})
heads = [b['id'] for b in chapter(BOOK, victim)['blocks'] if b['t'] == 'h' and b['level'] == 2 and sum(r.endswith('/' + b['id']) for r in BASE['routes']) == 1]
expect(any(p.startswith(f'redirect {victim}/{heads[-1]}:') and f'{second_home}/{heads[-1]}' in p for p in two), 'a section that went to the second home needs a redirect of its own, and the tool says where to')
expect(not any(p.startswith(f'redirect {victim}/{heads[0]}:') for p in two), 'a section that has the same ID in the home of its chapter needs none')
every_one = {r: f"{second_home if r.split('/')[1] in {b.get('id') for b in chapter(BOOK, victim)['blocks']} else first_home}/{r.split('/')[1]}" for r in BASE['routes'] if r.startswith(victim + '/')}
expect(any(p.startswith(f'redirect {victim}/{heads[0]}:') and 'stands in' in p for p in new_problems(split_in_two, 3, redirects={victim: first_home, **{k: v for k, v in every_one.items() if v.split('/')[1] == heads[0]}, f'{victim}/{heads[0]}': f'{second_home}/{heads[-1]}'})), 'a redirect to another place than the one where the content stands is reported')
term = next(c['terms'][0] for c in BOOK['chapters'] if c['terms'])['term']
reported(lambda b: chapter(b, 'next')['terms'].append({'term': term.upper(), 'def': 'again', 'line': 1}), 4, ['term', term.lower()], 'a duplicate term is reported')
expect(new_problems(lambda b: chapter(b, 'next')['terms'].append({'term': term, 'def': 'again', 'line': 1}), 3) == [], 'but not before Phase 4')
reported(lambda b: chapter(b, 'setup').update(needs=['next']), 4, ['needs', 'setup', 'next'], 'a chapter that needs a later one is reported')
expect(new_problems(lambda b: chapter(b, 'setup').update(needs=['welcome']), 4) == [], 'a chapter that needs an earlier one passes')


# ---- facts: two versions of one chapter
def version(*sections):
    blocks = []
    for ident, *texts in sections:
        blocks.append({'t': 'h', 'level': 2, 'id': ident, 'text': ident.title(), 'line': 1})
        blocks += [x if isinstance(x, dict) else {'t': 'p', 'text': x, 'line': 1} for x in texts]
    return {'id': 'demo', 'title': 'Demo', 'terms': [], 'goals': [], 'blocks': blocks}


TEXT = ('A web server listens on port 8080. It answers only requests from your own machine, and it waits 30 seconds. '
        'Run `curl -v http://127.0.0.1:8080/` in a second tab and read `access.log`. More is in [Ports](#ports).')
LONG = 'One plain sentence about nothing in particular that fills the section with words. ' * 5
CARD = {'t': 'cmd', 'name': 'curl', 'cat': 'net', 'os': 'mac', 'sum': 'Ask a server.', 'syntax': 'curl URL', 'how': [], 'tags': [], 'see': [], 'flags': [], 'examples': [], 'gotchas': [], 'notes': [], 'line': 1}
old = version(('ports', TEXT, LONG), ('more', LONG))


def facts(new, was=old):
    return [str(f) for f in R.facts(was, new)]


expect(facts(old) == [], 'facts says nothing about an unchanged chapter')
found = facts(version(('ports', TEXT.replace('port 8080', 'port 8081'), LONG), ('more', LONG)))
expect(any('missing' in f and '8080' in f for f in found) and any('new' in f and '8081' in f for f in found), f'a changed port number is reported {found if not found else ""}')
found = facts(version(('ports', TEXT.replace('only ', ''), LONG), ('more', LONG)))
expect(any('missing' in f and '"only"' in f and 'requests from your own machine' in f for f in found), 'a dropped "only" is reported with its sentence')
found = facts(version(('ports', TEXT, LONG), ('more', ' '.join(LONG.split()[:int(len(LONG.split()) * .85)]))))
expect(any('more' in f and 'words' in f for f in found), 'a section cut by 15% is flagged')
found = facts(version(('ports', TEXT, LONG), ('more', ' '.join(LONG.split()[:int(len(LONG.split()) * .95)]))))
expect(not any('words' in f for f in found), 'a section cut by 5% is not')
found = facts(version(('ports', TEXT.replace('30 seconds', '30 minutes').replace('#ports', '#nmap').replace('curl -v', 'curl -I').replace('access.log', 'error.log'), LONG), ('more', LONG)))
for what in ('30 seconds', '#ports', 'curl -v', 'access.log'):
    expect(any('missing' in f and what in f for f in found), f'{what} is missed when it changes')
art = lambda gap: {'t': 'code', 'lang': 'ascii', 'attrs': {}, 'code': 'client ─' + '─' * gap + '▶ server', 'line': 1}
box = lambda gap: {'t': 'code', 'lang': 'ascii', 'attrs': {}, 'code': 'client' + ' ' * gap + '│ server', 'line': 1}
expect(facts(version(('ports', TEXT, box(9))), version(('ports', TEXT, box(3)))) == [], 'a diagram that only got other spacing is not reported')
expect(facts(version(('ports', TEXT, art(9))), version(('ports', TEXT, art(3)))) == [], 'nor one with a longer arrow')
found = facts(version(('ports', TEXT, LONG), ('more', LONG), ('commands', CARD)), version(('ports', TEXT, LONG, CARD), ('more', LONG)))
expect(not any('missing' in f or 'words' in f for f in found) and any('moved' in f and 'curl' in f and 'commands' in f for f in found), 'a card that moves to another section of the chapter counts as moved, not as lost')
expect(any('section' in f and 'more' in f for f in facts(version(('ports', TEXT, LONG)))), 'a section that is gone is reported')

for before_, after_ in (('AES-128', 'AES-256'), ('SHA-256', 'SHA-1'), ('IPv4', 'IPv6'), ('WPA2', 'WPA3'), ('802.11ac', '802.11ax'), ('CVE-2021-44228', 'CVE-2021-44229'), ('10-20 seconds', '10-90 seconds'),
                       ('−70 dBm', '70 dBm'), ('v3.12', 'v3.13'), ('0x1F', '0x2F'), ('three seconds', 'ten seconds'), ('TLS 1.2', 'TLS 1.3'), ('1,500 bytes', '1,400 bytes')):
    found = facts(version(('ports', f'It uses {after_} here.')), version(('ports', f'It uses {before_} here.')))
    expect(any('missing' in f for f in found) and any('new' in f for f in found), f'{before_} → {after_} is reported')
rest = {**old, 'title': 'Demo', 'sub': 'Port 80', 'goals': ['Open port 80 only on your own machine'], 'terms': [{'term': 'port', 'def': 'A number from 0 to 65535 that never leaves the header.'}]}
for part, new in (('definition', {'terms': [{'term': 'port', 'def': 'Wrong.'}]}), ('goal', {'goals': []}), ('subtitle', {'sub': 'Port 81'}), ('term', {'terms': []})):
    expect(facts({**rest, **new}, rest) != [], f'a changed or missing {part} is reported')
expect(facts(rest, rest) == [], 'and nothing if they are the same')
question = lambda right, wrong: {'t': 'checkpoint', 'id': 'q', 'title': 'Check', 'line': 1, 'questions': [{'q': 'Which?', 'options': [{'text': right, 'ok': True}, {'text': wrong, 'ok': False}], 'answers': [], 'why': 'Because.', 'line': 1}]}
expect(any('missing answer' in f for f in facts(version(('ports', question('closed', 'open'))), version(('ports', question('open', 'closed'))))), 'another right answer is reported')

# ---- the audit of Phase 1
with tempfile.TemporaryDirectory() as tmp:
    book = small()
    book['chapters'][0]['blocks'][:0] = [{'t': 'h', 'level': 2, 'id': 'a', 'text': 'A', 'line': 1}, {'t': 'h', 'level': 2, 'id': 'b', 'text': 'B', 'line': 1}]
    audit = lambda text: (open(os.path.join(tmp, 'U01.md'), 'w', encoding='utf-8').write(text), R.audit(book, tmp))[1]
    head = '## dns: Dns\nPurpose: x\n\n| Section | Verdict | Note |\n| --- | --- | --- |\n'
    expect(audit(head + '| a | keep | |\n| b | trim | home: http/tls |\n') == [], 'a chapter with a verdict for every section passes')
    expect([p for p in audit(head + '| a | keep | |\n') if 'dns/b' in p] != [], 'a section without a verdict is reported')
    expect([p for p in audit(head + '| a | keep | |\n| b | maybe | |\n') if 'dns/b' in p and 'maybe' in p] != [], 'an unknown verdict is reported')
    expect([p for p in audit(head + '| a | keep | |\n| b | drop | |\n') if 'dns/b' in p and 'note' in p] != [], 'a drop without a reason is reported')
    expect([p for p in audit(head + '| a | keep | |\n| b | keep | |\n| c | keep | |\n') if 'dns/c' in p] != [], 'a verdict for a section that does not exist is reported')

    whole = head + '| a | keep | |\n| b | keep | |\n'
    expect(audit(whole + '\n## Consolidation map\n\n| Row | Change | Why |\n| --- | --- | --- |\n| C18 | stays | x |\n') == [], 'a table after the chapters is not read as verdicts of the last one')
    expect([p for p in audit(head + '| a | retitle | |\n| b | keep | |\n') if 'dns/a' in p and 'note' in p] != [], 'a retitle without the new title is reported')

# ---- the tables of the plan
units, groups, order = R.units(), R.groups(), R.target_order()
shared = lambda sets: [c for c, n in collections.Counter(c for v in sets.values() for c in v).items() if n > 1]
expect(units and not shared(units), f'the {len(units)} units share no chapter')
expect(order and len(set(order)) == len(order), f'the target order names every chapter once ({len(order)}, those that a split will make included)')
expect(sorted(c for v in units.values() for c in v) == sorted(order), 'every chapter of the target order is in one unit')
head, rows = R.table('Group', 'Chapters')
wave_of = {row[0].split()[0]: row[head.index('Wave')] for row in rows}
for wave in sorted(set(wave_of.values())):
    side_by_side = {g: v for g, v in groups.items() if wave_of[g] == wave}
    expect(side_by_side and not shared(side_by_side), f'wave {wave}: {len(side_by_side)} merge groups that run at the same time share no chapter {shared(side_by_side)}')
in_book = {c['id'] for c in BOOK['chapters']}
expect(in_book <= set(order), f'every chapter of the book has a place in the target order {sorted(in_book - set(order))}')


with tempfile.TemporaryDirectory() as tmp:
    kept, R.ROOT = R.ROOT, tmp
    try:
        os.makedirs(os.path.join(tmp, R.DOCS))

        def orders(blueprint, plan='| Part | ID | Title | Chapters | Order |\n| ---: | --- | --- | ---: | --- |\n| 1 | `a` | Old | 1 | `old` |\n\ntext\n'):
            for name, text in (('PLAN.md', plan), ('BLUEPRINT.md', blueprint)):
                with open(os.path.join(tmp, R.DOCS, name), 'w', encoding='utf-8') as f:
                    f.write(text)
            try:
                return R.target_order()
            except SystemExit as e:
                return str(e)
        expect(orders('# B\n\n| Part | ID | Title | Chapters | Order |\n| --- | --- | --- | --- | --- |\n| 1 | `a` | New | 1 | `new` |\n') == ['new'], 'the order of the blueprint wins, also at the end of the file')
        expect(orders('| Part | ID | Title | Chapters | Hours | Order |\n| --- | --- | --- | --- | --- | --- |\n| 1 | `a` | New | 1 | 3 | `new` |\n\nx') == ['new'], 'and with a column more')
        expect('BLUEPRINT.md' in orders('# No table here\n'), 'a blueprint without an order stops the tool instead of being passed over')
    finally:
        R.ROOT = kept


# ---- unit-check, in a repository of its own
def git(where, *args):
    return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.test', '-C', where, *args], check=True, capture_output=True, text=True).stdout.strip()


def put(where, path, text):
    os.makedirs(os.path.dirname(os.path.join(where, path)) or '.', exist_ok=True)
    with open(os.path.join(where, path), 'w', encoding='utf-8') as f:
        f.write(text)


with tempfile.TemporaryDirectory() as tmp:
    git(tmp, 'init', '-q', '-b', 'lead')
    put(tmp, 'data/base/dns.json', '{"id": "dns"}')
    put(tmp, 'chapters/ch_html.py', "CHAPTER = chapter('html', 'Html')\n")
    put(tmp, 'chapters/ch_css.py', "CHAPTER = chapter(\n    'css', 'Css')\n")
    put(tmp, 'chapters/lib.py', '')
    put(tmp, 'data/placements.json', '{}')
    git(tmp, 'add', '-A'); git(tmp, 'commit', '-qm', 'base')
    names = {'U07': ['dns', 'html', 'js-data']}

    def branch(name, files):
        git(tmp, 'checkout', '-q', '-b', name, 'lead')
        for path, text in files.items():
            put(tmp, path, text)
        git(tmp, 'add', '-A'); git(tmp, 'commit', '-qm', name)
        git(tmp, 'checkout', '-q', 'lead')
        return R.unit_check(name, base='lead', root=tmp, names=names)

    own = {'data/base/dns.json': '{"id": "dns", "x": 1}', 'chapters/ch_html.py': "CHAPTER = chapter('html', 'New')\n",
           'docs/restructure/notes/U07.json': '{}', 'docs/restructure/changes/U07.md': 'x'}
    expect(branch('unit/U07', own) == [], 'a unit branch with its own chapters and its notes passes')
    expect(branch('unit/U07a', {**own, 'docs/restructure/notes/U07.json': '{"a": 1}'}) != [], 'half a unit writes its own notes file, not that of the whole unit')
    expect(any('data/placements.json' in p for p in branch('unit/U07b', {'data/placements.json': '{"move": {}}'})), 'a branch that edits data/placements.json is refused')
    expect(any('css' in p for p in branch('unit/U07c', {'chapters/ch_css.py': "CHAPTER = chapter('css', 'Mine')\n"})), 'a branch that edits a chapter of another unit is refused')
    expect(any('lib.py' in p for p in branch('unit/U07d', {'chapters/lib.py': 'x = 1\n'})), 'a branch that edits a shared helper is refused')
    expect(any('dist/' in p for p in branch('unit/U07e', {'dist/index.html': 'x'})), 'a branch that commits dist/ is refused')
    expect(branch('unit/U07f', {'chapters/ch_jsd.py': "from lib import *\nblocks = [*BLOCKS('js-arrays')]\nCHAPTER = chapter('js-data', 'Data')\n", 'data/blocks/js-arrays.json': '[]'}) == [],
           'a new chapter of the unit may bring stored blocks')
    git(tmp, 'checkout', '-q', 'lead')
    put(tmp, 'chapters/ch_jsd.py', "blocks = [*BLOCKS('js-arrays')]\nCHAPTER = chapter('js-data', 'Data')\n")
    put(tmp, 'data/blocks/js-arrays.json', '[]')
    put(tmp, 'chapters/ch_other.py', "blocks = [*BLOCKS('others')]\nCHAPTER = chapter('css2', 'Data')\n")
    put(tmp, 'data/blocks/others.json', '[]')
    git(tmp, 'add', '-A'); git(tmp, 'commit', '-qm', 'stored blocks')
    expect(branch('unit/U07k', {'data/blocks/js-arrays.json': '[1]'}) == [], 'stored blocks of a chapter of the unit may be edited alone')
    expect(any('others' in p and 'css2' in p for p in branch('unit/U07l', {'data/blocks/others.json': '[1]'})), 'stored blocks of another unit may not')
    git(tmp, 'branch', 'unit/U07m', 'lead')
    expect(any('nothing' in p for p in R.unit_check('unit/U07m', base='lead', root=tmp, names=names)), 'a branch without a commit is reported, because the work may not have been committed')
    expect(any('stray' in p for p in branch('unit/U07g', {'data/blocks/stray.json': '[]'})), 'stored blocks that no chapter of the unit uses are refused')
    git(tmp, 'branch', 'unit/U07h', 'lead')
    git(tmp, 'commit', '-q', '--allow-empty', '-m', 'the new book begins')
    first = git(tmp, 'rev-parse', 'lead~1')
    expect(any('U07h' in p and 'old book' in p for p in R.unit_check('unit/U07h', base='lead', root=tmp, names=names, old=first)), 'a branch that starts from the old book is refused')
    branch('unit/U07i', {'data/base/dns.json': '{"id": "dns", "x": 3}'})
    git(tmp, 'commit', '-q', '--allow-empty', '-m', 'the lead goes on')
    expect(R.unit_check('unit/U07i', base='lead', root=tmp, names=names, old=first) == [], 'a branch may be behind the lead by what was merged since')
    expect(any('unit/other' in p for p in R.unit_check('unit/other', base='lead', root=tmp, names=names)), 'a branch without a unit is refused')

# ---- the baseline is not overwritten by accident
kept = os.stat(os.path.join(ROOT, R.DOCS, 'baseline.json')).st_mtime_ns
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/restructure.py'), 'snapshot'], capture_output=True, text=True)
expect(r.returncode != 0 and 'baseline' in r.stderr and os.stat(os.path.join(ROOT, R.DOCS, 'baseline.json')).st_mtime_ns == kept, 'snapshot does not overwrite the baseline')

# ---- the concept list
listed = R.concepts(BOOK, order)
expect(len(listed) > 1500 and all(v['defined'] for v in listed.values()), f'every glossary term is listed with the chapters that define it ({len(listed)})')
aes = listed.get('aes') or next(v for k, v in listed.items() if k.startswith('aes'))
expect(aes['first'].split('/')[0] in in_book, 'with the place where it first appears')
lone = small()
lone['chapters'][0]['terms'] = []
lone['chapters'][0]['blocks'][:0] = [{'t': 'p', 'text': 'Open [the page](https://example.com/rest) on a Mac. Take big strides.', 'line': 1},
                                     {'t': 'code', 'lang': 'sh', 'attrs': {}, 'code': 'switch node', 'line': 1}, {'t': 'p', 'text': 'A STRIDE table and a REST call.', 'line': 1}]
lone['chapters'][1]['terms'] = [{'term': t, 'def': 'x', 'line': 1} for t in ('HTTPS', 'MAC', 'STRIDE', 'REST', 'node', 'page')]
early = {v['term'] for v in R.concepts(lone, ['dns', 'html', 'pr-one']).values() if v['early']}
expect(early == {'STRIDE', 'REST', 'page'}, f'an address, a word in code or "Mac" for MAC is no use of a term {sorted(early)}')
told = R.brief('U06')
for what, words in (('what the student has read', 'Part 3, Programming'), ('the rows of the plan', 'C18'), ('links that turn round', '#routing/learning'), ('links from other chapters', 'crypto-collisions (later)'),
                    ('the end of each chapter', 'Its own last paragraph'), ('the opening picture', 'Breadth-first'), ('the empty chapter', 'hardware')):
    expect(words in told, f'the brief of a unit names {what}')
expect(R.plain(chapter(BOOK, 'files')).count('\n') > 200 and len(R.plain(chapter(BOOK, 'files'), cards=True)) > len(R.plain(chapter(BOOK, 'files'))), 'read prints a chapter as text, and the whole cards when asked')

# ---- study time: one formula for every chapter
probe = [{'t': 'p', 'text': 'word ' * 400}, {'t': 'code', 'lang': 'run', 'attrs': {}, 'code': 'a = 1\n\nb = 2\n' * 3},
         {'t': 'callout', 'kind': 'note', 'title': '', 'blocks': [{'t': 'p', 'text': 'word ' * 200}]}]
expect(R.minutes(probe) == 200 * 3 / R.PACE['words'] + 6 / R.PACE['code'] + R.EACH['run'], 'study time counts words, lines of code without the empty ones, and what stands inside a box')
expect(R.minutes([{'t': 'exercise', 'type': 'py', 'prompt': 'word ' * 90}]) == R.EACH['py'], 'an exercise counts once, not by its words')
longer = R.study_times(BOOK)
expect(set(longer) == {c['id'] for c in BOOK['chapters']} and all(v % 5 == 0 and v > 0 for v in longer.values()), 'every chapter gets a time in steps of five minutes')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/restructure.py'), 'time', 'dns', 'dns/' + next(s for s, _ in R.sections(chapter(BOOK, 'dns')) if s)], capture_output=True, text=True)
expect(r.returncode == 0 and r.stdout.count('dns') == 2, 'time takes chapters and sections, to weigh a split')


# ---- a chapter listed in a second part (`also` in data/placements.json): the build marks it, and stops at every wrong entry
import build


def also(plan):
    """The chapters of a small book after build.place(), or the message with which it stops."""
    chapters = [{'id': i, 'part': p, 'file': i, 'blocks': []} for i, p in (('one', 'net'), ('two', 'proj'))]
    whole, read = json.dumps({'move': {}, 'sections': {}, 'art': {}, 'add': {}, 'also': plan}), build.rd
    build.rd = lambda path: whole if path == 'data/placements.json' else read(path)
    try:
        return {c['id']: c.get('also') for c in build.place(chapters, [('net', 'Networking'), ('web', 'Web'), ('proj', 'Projects')])}
    except SystemExit as e:
        return str(e)
    finally:
        build.rd = read


expect(also({'net': {'Projects': ['two']}}) == {'one': None, 'two': {'part': 'net', 'group': 'Projects'}}, 'the build marks a chapter that is also listed in another part')
for plan, word in (({'nowhere': {'P': ['two']}}, 'unknown part'), ({'net': {'P': ['three']}}, 'unknown chapter'), ({'net': {'P': ['one']}}, 'its own part'),
                   ({'net': {'P': ['two']}, 'web': {'P': ['two']}}, 'listed twice')):
    expect(word in str(also(plan)), 'the build stops at an entry under "also" with: ' + word)


# ---- data/redirects.json: the build stops at an old place that is still there and at a new one that does not exist
def redirects(plan):
    book = {'chapters': [{'id': i, 'title': i, 'blocks': [{'t': 'h', 'level': 2, 'id': 'real', 'text': 'Real'}]} for i in ('one', 'two')]}
    try:
        return build.checked_redirects(plan, book)
    except SystemExit as e:
        return str(e)


good = {'gone': 'one', 'gone/real': 'two/real', 'one/moved': 'two'}
expect(redirects(good) == good, 'redirects to live places pass')
for plan, word in (({'one': 'two'}, 'still live'), ({'one/real': 'two'}, 'still live'), ({'gone': 'three'}, 'does not exist'), ({'gone': 'one/nowhere'}, 'does not exist')):
    expect(word in str(redirects(plan)), f'the build stops at the redirect {plan}: {word}')

print('problems:', len(problems))
sys.exit(1 if problems else 0)
