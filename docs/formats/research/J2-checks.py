#!/usr/bin/env python3
"""Checks for docs/formats/research/J2.md (Carving, overlays and DEFLATE wrappers).

Run from anywhere with python3.12. This is a pre-build check: it verifies the
fmt-ex-carve solution and check code, proves 5 wrong solutions fail, checks raw
DEFLATE / zlib / gzip wrappers with real Python zlib streams, checks the ASCII
diagram against tools/lint_ascii.py, verifies unused IDs/terms, link targets,
chapter anchors, zero long dashes in reader-visible text, source citations, and
exact tools/restructure.py study-time arithmetic.
"""
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF = open(os.path.join(HERE, 'J2.md'), encoding='utf-8').read()
FORMATS_PY = open(os.path.join(ROOT, 'chapters', 'ch_found_formats.py'), encoding='utf-8').read()
CODES_PY = open(os.path.join(ROOT, 'chapters', 'ch_found_03_codes.py'), encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, EX, H2, P, TABLE  # noqa: E402

done = []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. PNG carving exercise: solution + test fixture + 5 wrong solutions -------------------------------------------
def make_chunk(ctype, body):
    return struct.pack('>I', len(body)) + ctype + body + struct.pack('>I', zlib.crc32(ctype + body) & 0xffffffff)


PNG_SIG = b'\x89PNG\r\n\x1a\n'


def make_png(extra_chunks=()):
    ihdr = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
    idat = zlib.compress(b'\x00\xff\x00\x00', 9)
    parts = [PNG_SIG, make_chunk(b'IHDR', ihdr)]
    for t, body in extra_chunks:
        parts.append(make_chunk(t, body))
    parts.append(make_chunk(b'IDAT', idat))
    parts.append(make_chunk(b'IEND', b''))
    return b''.join(parts)


# Extract solution code directly from J2.md
sol_code = re.search(r'- \*\*Solution:\*\*\n  ```python\n(.*?)\n  ```', BRIEF, re.S).group(1)
sol_code = '\n'.join(ln[2:] if ln.startswith('  ') else ln for ln in sol_code.splitlines())
ns = {}
exec(sol_code, ns)
carve_pngs = ns['carve_pngs']

# Build deterministic composite blob
png1 = make_png([(b'tEXt', b'Note\x00fake IEND\xaeB`\x82 inside')])
png2 = make_png()
corrupt = bytearray(make_png())
corrupt[-20] ^= 0x01  # flip a byte inside IDAT payload (CRC fails)
truncated = make_png()[:-16]  # drop final chunk bytes (no IEND)
fake_sig = PNG_SIG + b'\x00\x00\x00\x04bad!'  # bad IHDR

parts = [
    b'NOISE_BEFORE',
    fake_sig,
    bytes(corrupt),
    b'GAP',
    png1,
    b'OVERLAY_AFTER_PNG1',
    png2,
    truncated,
]
blob = b''.join(parts)
s1 = blob.index(png1)
e1 = s1 + len(png1)
s2 = blob.index(png2, e1)
e2 = s2 + len(png2)


def run_suite(fn):
    res = fn(blob)
    assert res == [(s1, e1), (s2, e2)], f'expected {[(s1, e1), (s2, e2)]}, got {res}'
    assert blob[res[0][0]:res[0][1]] == png1, 'slice 1 mismatch'
    assert blob[res[1][0]:res[1][1]] == png2, 'slice 2 mismatch'
    nested = fake_sig + png2
    ns_at = len(fake_sig)
    assert fn(nested) == [(ns_at, ns_at + len(png2))], f'nested failed: {fn(nested)}'
    assert fn(b'no png here') == [] and fn(b'') == [], 'empty/miss failed'
    assert fn(truncated) == [], 'truncated alone must fail'


run_suite(carve_pngs)
done.append('J2.md carve_pngs solution passes full carving test suite')

# Test 5 wrong solutions: EVERY one must raise AssertionError
def wrong_naive_footer(b):
    s = b.find(PNG_SIG)
    e = b.find(b'IEND', s + 8)
    if s < 0 or e < 0:
        return []
    return [(s, e + 8)]


def wrong_no_crc(b):
    found, pos = [], 0
    while True:
        s = b.find(PNG_SIG, pos)
        if s < 0:
            return found
        p, first, ok_end = s + 8, True, None
        while p + 12 <= len(b):
            ln, ct = struct.unpack_from('>I4s', b, p)
            e = p + 12 + ln
            if e > len(b):
                break
            if first:
                if ct != b'IHDR' or ln != 13:
                    break
                first = False
            if ct == b'IEND':
                ok_end = e if ln == 0 else None
                break
            p = e
        if ok_end is not None:
            found.append((s, ok_end))
            pos = ok_end
        else:
            pos = s + 1


def wrong_first_only(b):
    r = carve_pngs(b)
    return r[:1]


def wrong_accept_truncated(b):
    found, pos = [], 0
    while True:
        s = b.find(PNG_SIG, pos)
        if s < 0:
            return found
        p, first, ok_end = s + 8, True, None
        while p + 12 <= len(b):
            ln, ct = struct.unpack_from('>I4s', b, p)
            e = p + 12 + ln
            if e > len(b):
                ok_end = len(b)
                break
            if first:
                if ct != b'IHDR' or ln != 13:
                    break
                first = False
            body = b[p + 8:p + 8 + ln]
            crc, = struct.unpack_from('>I', b, p + 8 + ln)
            if (zlib.crc32(ct + body) & 0xffffffff) != crc:
                break
            if ct == b'IEND':
                ok_end = e if ln == 0 else None
                break
            p = e
        if ok_end is not None:
            found.append((s, ok_end))
            pos = ok_end
        else:
            pos = s + 1


def wrong_iend_plus8(b):
    return [(s, e - 4) for s, e in carve_pngs(b)]


for name, wfn in (
    ('naive find(SIG)..find(IEND)+8', wrong_naive_footer),
    ('no CRC verification', wrong_no_crc),
    ('first valid match only', wrong_first_only),
    ('accept truncated at EOF', wrong_accept_truncated),
    ('IEND + 8 instead of + 12', wrong_iend_plus8),
):
    failed = False
    try:
        run_suite(wfn)
    except AssertionError:
        failed = True
    check(failed, f'wrong solution rejected by check suite: {name}')

# Verify decoy PNG IEND CRC bytes match literal in J2.md
check((zlib.crc32(b'IEND') & 0xffffffff) == 0xae426082, 'IEND CRC-32 is AE 42 60 82')

# ---- 2. Verify raw DEFLATE, zlib, and gzip wrappers with real Python zlib --------------------------------------------
sample = b'CODEX_LMS compression wrapper check ' * 20
raw_def = zlib.compressobj(9, zlib.DEFLATED, -15)
d_raw = raw_def.compress(sample) + raw_def.flush()
z_obj = zlib.compressobj(9, zlib.DEFLATED, 15)
d_zlib = z_obj.compress(sample) + z_obj.flush()
g_obj = zlib.compressobj(9, zlib.DEFLATED, 31)
d_gzip = g_obj.compress(sample) + g_obj.flush()

check(len(d_zlib) == len(d_raw) + 6, 'zlib adds exactly 2-byte header + 4-byte trailer')
check(d_zlib[:2] == b'\x78\xda', f'zlib level-9 header is 78 DA (got {d_zlib[:2].hex().upper()})')
cmf, flg = d_zlib[0], d_zlib[1]
check((cmf * 256 + flg) % 31 == 0, 'zlib (CMF*256 + FLG) % 31 == 0')
check(struct.unpack('>I', d_zlib[-4:])[0] == (zlib.adler32(sample) & 0xffffffff), 'zlib trailer is big-endian Adler-32')
check(len(d_gzip) == len(d_raw) + 18, 'gzip adds exactly 10-byte header + 8-byte trailer')
check(d_gzip[:3] == b'\x1f\x8b\x08', 'gzip header starts with 1F 8B 08 (method 8 = DEFLATE)')
check(struct.unpack('<II', d_gzip[-8:]) == (zlib.crc32(sample) & 0xffffffff, len(sample)), 'gzip trailer is little-endian CRC-32 + ISIZE')
check(d_zlib[2:-4] == d_raw and d_gzip[10:-8] == d_raw, 'all three wrappers carry the identical raw DEFLATE payload')

# Check codes#lz table claims exist in brief
for want in ('Raw DEFLATE', '78 DA', 'divisible by 31', 'Adler-32', '1F 8B 08', 'CRC-32', 'little-endian'):
    check(want in BRIEF, f'codes#lz table mentions verified fact: {want}')

# ---- 3. ASCII diagram width & lint_ascii.py --------------------------------------------------------------------------
pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', BRIEF, re.S).group(1)
for line in pic.splitlines():
    check(len(line) <= 66, f'ASCII line <= 66 cols ({len(line)}): {line}')
check(not lint_ascii.check(pic), 'ASCII picture passes tools/lint_ascii.py')

# ---- 4. Zero long dashes in reader-visible prose; BMP single sentence; paths/sources ---------------------------------
check('—' not in BRIEF, 'no long dash (—) anywhere in J2.md')
check('file:///home' not in BRIEF and '/home/antigravity' not in BRIEF, 'no absolute VM paths in J2.md')

bmp_new = re.search(r'New bullet \(adds strictly \*\*one sentence\*\*\):\n\n> `(.+)`$', BRIEF, re.M).group(1)
bmp_old = "**GIF and BMP**: numbers are **little-endian** (`19 00` is 25), unlike PNG's big-endian lengths. A BMP stores its rows **bottom-up**, padded to a multiple of four bytes."
# Compare added tail using plain sentence count (ignoring decimal in "2.0")
bmp_tail = bmp_new.split('four bytes. ')[1]
bmp_sentences = re.findall(r'[.!?](?:\s|$)', bmp_tail)
check(len(bmp_sentences) == 1, f'BMP addition is strictly 1 sentence (got {len(bmp_sentences)}): {bmp_tail}')
check('OS/2 Presentation Manager' in bmp_tail and 'negative height' in bmp_tail, 'BMP sentence mentions OS/2 origin and negative height')

# ---- 5. Book integration: links, unused IDs, unused terms, anchors, sources ------------------------------------------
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

for target in set(re.findall(r'\]\(#([a-z0-9-]+(?:/[a-z0-9-]+)?)\)', BRIEF)) - {'formats/carving'}:
    check(target in routes, f'link target exists in book: #{target}')
for new_id in ('formats#carving', 'fmt-ex-carve'):
    check(new_id not in used_ids, f'new ID unused: {new_id}')
for new_term in ('overlay', 'header-footer carving', 'object validation', 'fragmentation'):
    check(new_term.lower() not in used_terms, f'new term unused: {new_term}')
    check(f"('{new_term}', '" in BRIEF, f'glossary definition present in J2.md: {new_term}')

# Check book order claims
order = {c['id']: i for i, c in enumerate(book['chapters'])}
check(order['formats'] < order['codes'] < order['sec-files'] < order['forensics'] < order['itp-magic'],
      'chapter order matches formats < codes < sec-files < forensics < itp-magic')

for needle in ("with a broken hash function.''')", "H2('Practice', 'practice')", "EX('fmt-ex-wav'",
               "CHECK('fmt-checkpoint'", 'A BMP stores its rows **bottom-up**, padded to a multiple of four bytes.'):
    check(FORMATS_PY.count(needle) == 1, f'ch_found_formats.py anchor occurs once: {needle}')
check(CODES_PY.count("P('First replace repetitions, then give frequent things short codes:") == 1,
      'ch_found_03_codes.py anchor occurs once')

# Source citation completeness
sources_sec = BRIEF.split('## 10. Sources')[1]
listed_sources = {int(n) for n in re.findall(r'^(\d+)\. ', sources_sec, re.M)}
cited_sources = set()
for grp in re.findall(r'\[SOURCE ([0-9, ]+)\]', BRIEF.split('## 10. Sources')[0]):
    cited_sources |= {int(x.strip()) for x in grp.split(',')}
check(listed_sources == set(range(1, 9)), f'Section 10 lists sources 1..8 (got {sorted(listed_sources)})')
check(cited_sources == listed_sources, f'every listed source is cited and vice versa (cited={sorted(cited_sources)})')

# ---- 6. Draft word count and exact restructure.py minutes ------------------------------------------------------------
sec_body = BRIEF.split('### `carving` (follows `polyglots`, before `practice`): Finding files without a directory\n\n**Draft.** ')[1]
draft_prose = sec_body.split('\n\n**Comparison table (`TABLE`, title:')[0].strip()
draft_words = len(draft_prose.split())
check(draft_words <= 900, f'carving draft is {draft_words} words (<= 900)')

tbl_md = sec_body.split("**Comparison table (`TABLE`, title: `'How carving finds a file end'`):**\n\n")[1].split('\n\n**Analogy.**')[0].strip()
tbl_lines = [ln for ln in tbl_md.splitlines() if ln.startswith('|')]
t_head = [c.strip() for c in tbl_lines[0].strip('|').split('|')]
t_rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in tbl_lines[2:]]
analogy = sec_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()

sec_blocks = [H2('Finding files without a directory', 'carving')] + [P(p) for p in draft_prose.split('\n\n')] + [
    TABLE(t_head, t_rows, 'How carving finds a file end'),
    P('Analogy: ' + analogy),
    ASCII(pic),
]
prose_tbl_words = sum(len(restructure.text_of([b]).split()) for b in sec_blocks if b['t'] != 'code')
ascii_lines = sum(bool(x.strip()) for x in pic.splitlines())

bmp_add_words = len(bmp_tail.split())
ex_block = EX('fmt-ex-carve', 'Carve valid PNGs from raw bytes', 'py', 'p', 's', starter='st', check='c', hints=['h'], why='w')

# codes#lz table
ct_md = BRIEF.split("**Table (`TABLE`, title: `'Three wrappers around DEFLATE'`):**\n\n")[1].split('\n\nNote:')[0].strip()
ct_lines = [ln for ln in ct_md.splitlines() if ln.startswith('|')]
ct_head = [c.strip() for c in ct_lines[0].strip('|').split('|')]
ct_rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in ct_lines[2:]]
ct_block = TABLE(ct_head, ct_rows, 'Three wrappers around DEFLATE')
ct_words = len(restructure.text_of([ct_block]).split())

fmt_ch = next(c for c in book['chapters'] if c['id'] == 'formats')
codes_ch = next(c for c in book['chapters'] if c['id'] == 'codes')
fmt_today = restructure.minutes(fmt_ch['blocks'])
codes_today = restructure.minutes(codes_ch['blocks'])
fmt_add = restructure.minutes(sec_blocks + [P(bmp_tail), ex_block])
codes_add = restructure.minutes([ct_block])
fmt_after = fmt_today + fmt_add
codes_after = codes_today + codes_add

print(f'carving prose+table+heading+analogy: {prose_tbl_words} words (draft body: {draft_words} words), ascii: {ascii_lines} lines')
print(f'BMP sentence: {bmp_add_words} words ({restructure.minutes([P(bmp_tail)]):.2f} min)')
print(f'formats: {fmt_today:.2f} + {fmt_add:.2f} = {fmt_after:.2f} -> shown as {restructure.in_fives(fmt_after)}')
print(f'codes: {codes_today:.2f} + {codes_add:.2f} = {codes_after:.2f} -> shown as {restructure.in_fives(codes_after)} (table {ct_words} words)')

check(f'`formats` today: **{fmt_today:.1f}** minutes (shown as **{restructure.in_fives(fmt_today)}**)' in BRIEF, 'J2.md states exact formats today minutes')
check(f'prose, table, heading and analogy **{prose_tbl_words} words**, ASCII **{ascii_lines} lines**' in BRIEF, 'J2.md states exact carving words and ASCII lines')
check(f'draft body alone is **{draft_words} words**' in BRIEF, 'J2.md states exact draft body words')
check(f'One sentence added to `formats#anatomy` (BMP origin): **{bmp_add_words} words**' in BRIEF, 'J2.md states exact BMP words')
check(f'Total for `formats`: **{fmt_after:.1f}** minutes (shown as **{restructure.in_fives(fmt_after)}**' in BRIEF, 'J2.md states exact formats total minutes')
check(f'`formats`: **{restructure.in_fives(fmt_today)} → {restructure.in_fives(fmt_after)} minutes**' in BRIEF, 'J2.md identity formats line matches in_fives')
check(f'`codes` today: **{codes_today:.1f}** minutes (shown as **{restructure.in_fives(codes_today)}**)' in BRIEF, 'J2.md states exact codes today minutes')
check(f'New `TABLE` in `codes#lz`: **{ct_words} words**' in BRIEF, 'J2.md states exact codes#lz table words')
check(f'Total for `codes`: **{codes_after:.1f}** minutes (stays **{restructure.in_fives(codes_after)}**)' in BRIEF, 'J2.md states exact codes total minutes')
check(fmt_after <= 200 and fmt_add <= 40, 'formats stays <= 200 and J2 <= 40 combined budget')
check(codes_after <= 200, 'codes stays <= 200')
check(BRIEF.count('\n## ') == 10, 'J2.md has 10 numbered headings')

print(f'{len(done)} checks passed, {len(BRIEF.split())} words in brief')
