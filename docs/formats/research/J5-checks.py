#!/usr/bin/env python3
"""Checks for docs/formats/research/J5.md (SQLite table leaf page + crypto-pki link).

Run from anywhere with python3.12. This is a pre-build check: it generates the
512-byte deterministic table-page.sqlite sample (page 2 of a real SQLite DB),
verifies its header, cell pointers, varints, serial types and all 24 field rows
verbatim against J5.md, tests malformed inputs (empty, wrong type, half-length,
FF FF cell count), checks ASCII diagram width/lint, unused IDs/terms, link
targets, chapter anchors, zero long dashes, source citations, and exact
tools/restructure.py study-time arithmetic for db-engine and crypto-pki.
"""
import hashlib
import os
import re
import sqlite3
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF = open(os.path.join(HERE, 'J5.md'), encoding='utf-8').read()
DBENG_PY = open(os.path.join(ROOT, 'chapters', 'ch_data_02c_engine.py'), encoding='utf-8').read()
PKI_PY = open(os.path.join(ROOT, 'chapters', 'ch_sec_07_pki.py'), encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, CHECK, H3, P, Q, TABLE, WIDGET  # noqa: E402

done = []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. Deterministic 512-byte SQLite page 2 sample -----------------------------------------------------------------
def make_sqlite_page():
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 't.sqlite')
        con = sqlite3.connect(p)
        con.execute('PRAGMA page_size=512')
        con.execute('PRAGMA journal_mode=DELETE')
        con.execute('CREATE TABLE items (name TEXT, qty INTEGER)')
        con.executemany('INSERT INTO items VALUES (?, ?)', [('bolt', 12), ('nut', 24), ('washer', 300)])
        con.commit()
        con.close()
        raw = open(p, 'rb').read()
    assert len(raw) == 1024 and raw[:16] == b'SQLite format 3\x00'
    return raw[512:1024]


PG2 = make_sqlite_page()
PG2_B = make_sqlite_page()
check(PG2 == PG2_B, 'table-page.sqlite generation is deterministic')
check(len(PG2) == 512, f'table-page.sqlite is 512 bytes (got {len(PG2)})')
check(hashlib.sha256(PG2).hexdigest().startswith('4ed1335fb5f8bd19'), 'table-page.sqlite sha256 prefix matches 4ed1335fb5f8bd19')


# ---- 2. Reference P.sqlite parser + verbatim table match + malformed inputs -----------------------------------------
def read_varint(u, o):
    if o >= len(u):
        raise ValueError('varint out of bounds')
    v = 0
    for i in range(8):
        if o + i >= len(u):
            raise ValueError('truncated varint')
        b = u[o + i]
        v = (v << 7) | (b & 0x7f)
        if not (b & 0x80):
            return v, i + 1
    if o + 8 >= len(u):
        raise ValueError('truncated 9-byte varint')
    return (v << 8) | u[o + 8], 9


def serial_info(st):
    if st == 0:
        return ('NULL', 0)
    if st in (1, 2, 3, 4):
        return (f'int{st * 8}', st)
    if st == 5:
        return ('int48', 6)
    if st == 6:
        return ('int64', 8)
    if st == 7:
        return ('float64', 8)
    if st == 8:
        return ('const 0', 0)
    if st == 9:
        return ('const 1', 0)
    if st >= 12 and st % 2 == 0:
        return (f'BLOB ({(st - 12) // 2} B)', (st - 12) // 2)
    return (f'TEXT ({(st - 13) // 2} B)', (st - 13) // 2)


def parse_sqlite_page(u):
    fs = []
    err = None

    def add(o, n, name, val, g, note=''):
        fs.append((o, n, name, str(val), g, note))

    if len(u) < 8:
        return {'fields': fs, 'err': 'Page is too short to hold an 8-byte SQLite B-tree leaf page header.'}
    ptype = u[0]
    if ptype != 0x0d:
        return {'fields': fs, 'err': f'Expected table B-tree leaf page type 0x0d, got 0x{ptype:02x}.'}
    freeblk = struct.unpack_from('>H', u, 1)[0]
    ncells = struct.unpack_from('>H', u, 3)[0]
    cstart = struct.unpack_from('>H', u, 5)[0]
    if cstart == 0:
        cstart = 65536
    frag = u[7]
    add(0, 1, 'page type', '0x0d (table leaf)', 'mg', 'Marks a B-tree leaf page storing table rows. Other values mean interior or index pages.')
    add(1, 2, 'first freeblock', freeblk, 'pt', 'Offset of the first freeblock on this page, or 0 if no gaps from deleted rows exist.')
    add(3, 2, 'cell count', ncells, 'ln', 'Number of live row pointers in the cell pointer array that starts at offset 8.')
    add(5, 2, 'cell content start', cstart, 'pt', 'Offset where the cell content area begins (cells are added backward toward offset 0).')
    add(7, 1, 'fragmented free bytes', frag, 'me', 'Loose free bytes inside the cell content area too small to form a freeblock.')

    if 8 + ncells * 2 > len(u):
        add(8, len(u) - 8, 'cell pointers (truncated)', f'{len(u) - 8} of {ncells * 2} bytes', 'pt',
            'The page ended inside the cell pointer array.')
        return {'fields': fs, 'err': f'Cell pointer array truncated ({ncells} cells claimed, only {len(u) - 8} bytes left).'}

    ptrs = []
    for i in range(min(ncells, 256)):
        po = struct.unpack_from('>H', u, 8 + i * 2)[0]
        ptrs.append(po)
        add(8 + i * 2, 2, f'cell pointer {i + 1}', po, 'pt', f'Byte offset on this page to row {i + 1} (sorted in rowid order).')

    ptr_end = 8 + len(ptrs) * 2
    gap_end = min([len(u)] + [p for p in ptrs if p >= ptr_end])
    if gap_end > ptr_end:
        add(ptr_end, gap_end - ptr_end, 'unallocated space', f'{gap_end - ptr_end} zero bytes', 'pd',
            'Empty middle of the slotted page: cell pointers grow toward higher offsets, cells grow toward lower offsets.')

    for off in sorted(set(ptrs)):
        if off < ptr_end or off >= len(u):
            err = f'Cell pointer {off} is outside valid page bounds ({ptr_end}..{len(u) - 1}).'
            break
        try:
            o = off
            pl_len, s1 = read_varint(u, o)
            o += s1
            rowid, s2 = read_varint(u, o)
            o += s2
            hdr_start = o
            hdr_len, s3 = read_varint(u, o)
            o += s3
            if hdr_start + hdr_len > len(u):
                err = f'Row {rowid} record header exceeds page bounds.'
                break
            st_types = []
            while o < hdr_start + hdr_len:
                st, sx = read_varint(u, o)
                o += sx
                st_types.append(st)
        except ValueError as e:
            err = str(e)
            break
        add(off, s1, f'row {rowid}: payload size', f'{pl_len} bytes', 'ln', 'Varint byte length of the record (header plus column values).')
        add(off + s1, s2, f'row {rowid}: rowid', rowid, 'ty', 'Varint integer key for this table row.')
        st_desc = ', '.join(f'{st} ({serial_info(st)[0]})' for st in st_types)
        add(hdr_start, hdr_len, f'row {rowid}: record header', f'{hdr_len} B: {st_desc}', 'me', 'Header length varint followed by one serial type varint per column.')
        vo = hdr_start + hdr_len
        for ci, st in enumerate(st_types):
            sname, sz = serial_info(st)
            if vo + sz > len(u):
                err = f'Row {rowid} column {ci + 1} exceeds page bounds.'
                break
            raw_v = u[vo:vo + sz]
            if st >= 13 and st % 2 == 1:
                disp = repr(raw_v.decode('utf-8', 'replace'))
            elif st in (1, 2, 3, 4, 5, 6):
                disp = str(int.from_bytes(raw_v, 'big', signed=True))
            else:
                disp = raw_v.hex(' ')
            add(vo, sz, f'row {rowid}: col {ci + 1}', disp, 'da', f'Decoded using serial type {st} ({sname}).')
            vo += sz
        if err:
            break
    return {'fields': fs, 'err': err}


def check_layout(fields, length, require_full=False):
    prev_end = 0
    for f in fields:
        o, n = f[0], f[1]
        assert 0 <= o and n >= 0 and o + n <= length, f'out of bounds: {f} in len {length}'
        assert o >= prev_end, f'overlap: {f} starts before {prev_end}'
        if require_full:
            assert o == prev_end, f'gap before {f}: expected {prev_end}'
        prev_end = o + n
    if require_full:
        assert prev_end == length, f'trailing gap: {prev_end} != {length}'


res = parse_sqlite_page(PG2)
check(res['err'] is None, 'parse_sqlite_page succeeds cleanly on table-page.sqlite')
check(len(res['fields']) == 24, f'table-page.sqlite produces 24 fields (got {len(res["fields"])})')
check_layout(res['fields'], len(PG2), require_full=True)
check(PG2[14:480] == b'\x00' * 466, 'unallocated space (14..479) is 466 zero bytes')
check(struct.unpack_from('>3H', PG2, 8) == (502, 493, 480), 'cell pointers match (502, 493, 480)')
check((29 - 13) // 2 == 8 and 29 not in (25, 19, 21), 'Q1 serial type 29 -> TEXT 8 B, not shown in sample')

# Verbatim match with J5.md field table
tbl_sec = BRIEF.split('| Offset | Size | Name | Value | Group | Note |\n| ---: | ---: | --- | --- | --- | --- |\n')[1].split('\n\n')[0]
md_rows = []
for line in tbl_sec.splitlines():
    cols = [c.strip() for c in line.strip('|').split('|')]
    assert len(cols) == 6, cols
    unbt = lambda s: s[1:-1] if s.startswith('`') and s.endswith('`') else s
    md_rows.append((int(cols[0]), int(cols[1]), unbt(cols[2]), unbt(cols[3]), unbt(cols[4]), cols[5]))
check(md_rows == res['fields'], f'J5.md field table matches parse_sqlite_page verbatim ({len(md_rows)} rows)')

# Malformed inputs
r_empty = parse_sqlite_page(b'')
check(r_empty['err'] is not None and len(r_empty['fields']) == 0, 'empty page returns error and 0 fields')

bad_type = bytearray(PG2)
bad_type[0] = 0x02
r_type = parse_sqlite_page(bytes(bad_type))
check(r_type['err'] is not None and 'got 0x02' in r_type['err'], 'wrong page type 0x02 stops safely')

r_half = parse_sqlite_page(PG2[:256])
check_layout(r_half['fields'], 256)
check(r_half['err'] is not None and 'outside valid page bounds' in r_half['err'], 'cut-in-half page stops safely')

bad_cnt = bytearray(PG2)
bad_cnt[3:5] = b'\xff\xff'
r_cnt = parse_sqlite_page(bytes(bad_cnt))
check_layout(r_cnt['fields'], len(bad_cnt))
check(r_cnt['err'] is not None and '65535 cells claimed, only 504 bytes left' in r_cnt['err'], 'FF FF cell count clamps safely')

# ---- 2b. Real DELETE of middle row (rowid 2, 'nut' at 493, 9 bytes) with secure_delete OFF and ON --------------------
for mode, expect_tail, expect_nut in (
    ('OFF', bytes.fromhex('01 6e 75 74 18'), True),
    ('ON', b'\x00\x00\x00\x00\x00', False),
):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, 'd.sqlite')
        con = sqlite3.connect(p)
        con.execute('PRAGMA page_size=512')
        con.execute('PRAGMA journal_mode=DELETE')
        con.execute(f'PRAGMA secure_delete={mode}')
        con.execute('CREATE TABLE items (name TEXT, qty INTEGER)')
        con.executemany('INSERT INTO items VALUES (?, ?)', [('bolt', 12), ('nut', 24), ('washer', 300)])
        con.commit()
        con.execute('DELETE FROM items WHERE rowid = 2')
        con.commit()
        after = open(p, 'rb').read()[512:1024]
        con.close()
    check(struct.unpack_from('>HH', after, 1) == (493, 2), f'DELETE secure_delete={mode}: freeblk=493, cell_count=2')
    check(struct.unpack_from('>2H', after, 8) == (502, 480), f'DELETE secure_delete={mode}: pointers=(502, 480)')
    check(after[493:497] == bytes.fromhex('00 00 00 09'), f'DELETE secure_delete={mode}: first 4B become freeblock header 00 00 00 09')
    check(after[497:502] == expect_tail, f'DELETE secure_delete={mode}: remaining 5B match expected')
    check((b'nut' in after) is expect_nut, f'DELETE secure_delete={mode}: nut present is {expect_nut}')

# ---- 3. ASCII diagram width & lint_ascii.py --------------------------------------------------------------------------
pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', BRIEF, re.S).group(1)
for line in pic.splitlines():
    check(len(line) <= 66, f'ASCII line <= 66 cols ({len(line)}): {line}')
check(not lint_ascii.check(pic), 'ASCII picture passes tools/lint_ascii.py')

# ---- 4. Zero long dashes, no VM paths, crypto-pki <= 2 sentences, links, IDs, terms, anchors, sources ---------------
check('—' not in BRIEF, 'no long dash (—) anywhere in J5.md')
check('file:///home' not in BRIEF and '/home/antigravity' not in BRIEF, 'no absolute VM paths in J5.md')
check('512-byte' in BRIEF and '4 KB' in BRIEF and 'fits on screen' in BRIEF, 'J5.md explains 512B sample vs 4 KB')
check('secure_delete' in BRIEF.split('## 4. Sections')[0] and 'secure_delete' in BRIEF.split('## 4. Sections')[1].split('## 5.')[0]
      and 'secure_delete' in BRIEF.split('## 8. Build spec')[1], 'secure_delete condition appears in goal, section, and summary')

pki_add = re.search(r'### Two-sentence addition for `crypto-pki#x509`[^\n]*\n\n> ([^\n]+)', BRIEF).group(1)
pki_sents = re.findall(r'[.!?](?:\s|$)', pki_add)
check(len(pki_sents) <= 2, f'crypto-pki addition is <= 2 sentences (got {len(pki_sents)})')
check('[P02: Read a certificate as bytes](#itp-cert/der)' in pki_add, 'crypto-pki addition links #itp-cert/der')

book = restructure.load()
routes = set(restructure.routes(book))
used_ids, used_terms = set(), set()
for c in book['chapters']:
    stack = list(c['blocks'])
    while stack:
        b = stack.pop()
        if isinstance(b.get('blocks'), list):
            stack += b['blocks']
        if b['t'] == 'widget':
            used_ids |= {b['name'], restructure.lab_id(b)}
        elif b.get('id'):
            used_ids.add(c['id'] + '#' + b['id'] if b['t'] == 'h' else b['id'])
    used_terms |= {t['term'].lower() for t in c.get('terms', [])}

for target in set(re.findall(r'\]\(#([a-z0-9-]+(?:/[a-z0-9-]+)?)\)', BRIEF)) - {'db-engine/page-bytes'}:
    check(target in routes, f'link target exists in book: #{target}')
for new_id in ('db-engine#page-bytes', 'dbeng-page-check', 'sqlite'):
    check(new_id not in used_ids, f'new ID unused: {new_id}')
for new_term in ('slotted page', 'cell pointer array', 'serial type', 'SQLite record', 'freeblock'):
    check(new_term.lower() not in used_terms, f'new term unused: {new_term}')
    check(f"('{new_term}', '" in BRIEF, f'glossary definition present in J5.md: {new_term}')

order = {c['id']: i for i, c in enumerate(book['chapters'])}
check(order['codes'] < order['db-engine'] < order['crypto-pki'] < order['itp-cert'] < order['itp-phone'],
      'chapter order matches codes < db-engine < crypto-pki < itp-cert < itp-phone')

for needle in ("Reading everything is a **full scan**.", "H2('B-trees: an index is a second, sorted copy', 'btree')", "CHECK('dbeng-check'"):
    check(DBENG_PY.count(needle) == 1, f'ch_data_02c_engine.py anchor occurs once: {needle}')
for needle in ("], 'Certificate file formats'),", "H2('See it for real: live certificates and your own files', 'real')"):
    check(PKI_PY.count(needle) == 1, f'ch_sec_07_pki.py anchor occurs once: {needle}')

sources_sec = BRIEF.split('## 10. Sources')[1]
listed_sources = {int(n) for n in re.findall(r'^(\d+)\. ', sources_sec, re.M)}
cited_sources = set()
for grp in re.findall(r'\[SOURCE ([0-9, ]+)\]', BRIEF.split('## 10. Sources')[0]):
    cited_sources |= {int(x.strip()) for x in grp.split(',')}
check(listed_sources == {1, 2, 3}, f'Section 10 lists sources 1..3 (got {sorted(listed_sources)})')
check(cited_sources == listed_sources, f'every listed source is cited and vice versa (cited={sorted(cited_sources)})')

# ---- 5. Draft word count and exact restructure.py minutes ------------------------------------------------------------
sec_body = BRIEF.split('### `page-bytes` (subsection inside `db-engine#pages`, before `btree`): Inside a table page, byte by byte\n\n**Draft.** ')[1]
draft_prose = sec_body.split('\n\n**Layout table (`TABLE`, title:')[0].strip()
draft_words = len(draft_prose.split())
check(draft_words <= 900, f'page-bytes draft is {draft_words} words (<= 900)')

tbl_md = sec_body.split("**Layout table (`TABLE`, title: `'Inside a SQLite table leaf page (page 2, 512 bytes)'`):**\n\n")[1].split('\n\n**Analogy.**')[0].strip()
tbl_lines = [ln for ln in tbl_md.splitlines() if ln.startswith('|')]
t_head = [c.strip() for c in tbl_lines[0].strip('|').split('|')]
t_rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in tbl_lines[2:]]
analogy = sec_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()

sec_blocks = [H3('Inside a table page, byte by byte', 'page-bytes')] + [P(p) for p in draft_prose.split('\n\n')] + [
    TABLE(t_head, t_rows, 'Inside a SQLite table leaf page (page 2, 512 bytes)'),
    P('Analogy: ' + analogy),
    ASCII(pic),
    WIDGET('fmtanat', samples=[]),
]
chk_block = CHECK('dbeng-page-check', 'SQLite page bytes check',
                  Q('q1', [('a', True)], 'w1'), Q('q2', [('a', True)], 'w2'), Q('q3', [('a', True)], 'w3'))
prose_tbl_words = sum(len(restructure.text_of([b]).split()) for b in sec_blocks if b['t'] not in ('code', 'widget'))
ascii_lines = sum(bool(x.strip()) for x in pic.splitlines())

db_today = restructure.minutes(next(c for c in book['chapters'] if c['id'] == 'db-engine')['blocks'])
pki_today = restructure.minutes(next(c for c in book['chapters'] if c['id'] == 'crypto-pki')['blocks'])
db_add = restructure.minutes(sec_blocks + [chk_block])
pki_add_min = restructure.minutes([P(pki_add)])
db_after = db_today + db_add
pki_after = pki_today + pki_add_min
pki_words = len(restructure.text_of([P(pki_add)]).split())

print(f'page-bytes prose+table+heading+analogy: {prose_tbl_words} words (draft body: {draft_words} words), ascii: {ascii_lines} lines')
print(f'db-engine: {db_today:.2f} + {db_add:.2f} = {db_after:.2f} -> shown as {restructure.in_fives(db_after)}')
print(f'crypto-pki: {pki_today:.2f} + {pki_add_min:.2f} = {pki_after:.2f} -> shown as {restructure.in_fives(pki_after)} ({pki_words} words)')

check(f'`db-engine` today: **{db_today:.1f}** minutes (shown as **{restructure.in_fives(db_today)}**)' in BRIEF, 'J5.md states exact db-engine today minutes')
check(f'prose, table, heading and analogy **{prose_tbl_words} words**, ASCII **{ascii_lines} lines**' in BRIEF, 'J5.md states exact page-bytes words and ASCII lines')
check(f'draft body alone is **{draft_words} words**' in BRIEF, 'J5.md states exact draft body words')
check(f'Total for `db-engine`: **{db_after:.1f}** minutes (shown as **{restructure.in_fives(db_after)}**' in BRIEF, 'J5.md states exact db-engine total minutes')
check(f'`db-engine`: **{restructure.in_fives(db_today)} → {restructure.in_fives(db_after)} minutes**' in BRIEF, 'J5.md identity db-engine line matches in_fives')
check(f'`crypto-pki` today: **{pki_today:.1f}** minutes (shown as **{restructure.in_fives(pki_today)}**)' in BRIEF, 'J5.md states exact crypto-pki today minutes')
check(f'Two-sentence addition in `crypto-pki#x509`: **{pki_words} words**' in BRIEF, 'J5.md states exact crypto-pki words')
check(f'Total for `crypto-pki`: **{pki_after:.1f}** minutes (stays **{restructure.in_fives(pki_after)}**)' in BRIEF, 'J5.md states exact crypto-pki total minutes')
check(db_after <= 200 and pki_after <= 200, 'db-engine and crypto-pki stay <= 200')
check(BRIEF.count('\n## ') == 10, 'J5.md has 10 numbered headings')

print(f'{len(done)} checks passed, {len(BRIEF.split())} words in brief')
