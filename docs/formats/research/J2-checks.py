#!/usr/bin/env python3
"""Checks for docs/formats/research/J2.md (Carving, overlays and DEFLATE wrappers).

Run from anywhere with python3.12. This is a pre-build check: it executes the
exact fmt-ex-carve solution and check code from J2.md, proves 8 wrong solutions
fail (including missing IHDR check, IHDR length != 13, and IEND length != 0
with valid CRCs), verifies Exif thumbnail FF D9 order on make_samples.photo(),
checks raw DEFLATE / zlib / gzip wrappers (including FNAME > 10 B), checks the
ASCII diagram against tools/lint_ascii.py, verifies unused IDs/terms, link
targets, chapter anchors, zero long dashes, source citations, and exact
tools/restructure.py study-time arithmetic.
"""
import gzip
import io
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
FORENSICS_PY = open(os.path.join(ROOT, 'chapters', 'ch_sec_20b_forensics.py'), encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import make_samples  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, EX, H2, P, TABLE  # noqa: E402

done = []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. Real JPEG with Exif thumbnail: verify first FF D9 precedes main scan FF DA ----------------------------------
jpg, _ = make_samples.photo()
o = 2
thumb_eoi = None
main_sos = None
while o + 4 <= len(jpg) and jpg[o] == 0xff:
    m = jpg[o + 1]
    if m == 0xda:
        main_sos = o
        break
    ln = struct.unpack_from('>H', jpg, o + 2)[0]
    if m == 0xe1 and thumb_eoi is None:
        sub = jpg[o + 4:o + 2 + ln]
        t_soi = sub.find(b'\xff\xd8')
        if t_soi >= 0:
            t_eoi = sub.find(b'\xff\xd9', t_soi)
            if t_eoi >= 0:
                thumb_eoi = o + 4 + t_eoi
    o += 2 + ln
main_eoi = jpg.rfind(b'\xff\xd9')
check(thumb_eoi is not None and main_sos is not None, 'found Exif thumbnail EOI and main SOS in make_samples.photo()')
check(thumb_eoi < main_sos < main_eoi, f'thumbnail FF D9 ({thumb_eoi}) precedes main scan FF DA ({main_sos}) and main FF D9 ({main_eoi})')
check(thumb_eoi == 3920 and main_sos == 4898 and main_eoi == 6570, 'J2.md photo.jpg offsets match 3920, 4898, 6570')
check('leaves no main image at all' in BRIEF and 'cuts the main photo in half' not in BRIEF, 'J2.md fixes thumbnail cut wording')
check('three predictable ways' in BRIEF and 'four predictable ways' not in BRIEF, 'J2.md counts three failure modes, not four')

# ---- 2. Extract exact solution AND exact check code from J2.md; test 8 wrong solutions ------------------------------
sol_code = re.search(r'- \*\*Solution:\*\*\n  ```python\n(.*?)\n  ```', BRIEF, re.S).group(1)
sol_code = '\n'.join(ln[2:] if ln.startswith('  ') else ln for ln in sol_code.splitlines())
chk_code = re.search(r'- \*\*Check \(exact Python code[^\n]*:\*\*\n  ```python\n(.*?)\n  ```', BRIEF, re.S).group(1)
chk_code = '\n'.join(ln[2:] if ln.startswith('  ') else ln for ln in chk_code.splitlines())


def run_exact_check(fn):
    ns = {'carve_pngs': fn}
    exec(chk_code, ns)


sol_ns = {}
exec(sol_code, sol_ns)
carve_pngs = sol_ns['carve_pngs']
run_exact_check(carve_pngs)
done.append('J2.md carve_pngs solution passes exact J2.md check code')


def wrong_naive_footer(b):
    s = b.find(b'\x89PNG\r\n\x1a\n')
    e = b.find(b'IEND', s + 8)
    return [] if (s < 0 or e < 0) else [(s, e + 8)]


def _make_variant(check_crc=True, check_ihdr=True, check_ihdr_len=True, check_iend_len=True, accept_eof=False):
    def fn(b):
        found, pos = [], 0
        sig = b'\x89PNG\r\n\x1a\n'
        while True:
            s = b.find(sig, pos)
            if s < 0:
                return found
            p, first, ok_end = s + 8, True, None
            while p + 12 <= len(b):
                ln, ct = struct.unpack_from('>I4s', b, p)
                e = p + 12 + ln
                if e > len(b):
                    if accept_eof:
                        ok_end = len(b)
                    break
                if first:
                    if check_ihdr and ct != b'IHDR':
                        break
                    if check_ihdr_len and ln != 13:
                        break
                    first = False
                if check_crc:
                    body = b[p + 8:p + 8 + ln]
                    crc, = struct.unpack_from('>I', b, p + 8 + ln)
                    if (zlib.crc32(ct + body) & 0xffffffff) != crc:
                        break
                if ct == b'IEND':
                    if check_iend_len and ln != 0:
                        break
                    ok_end = e
                    break
                p = e
            if ok_end is not None:
                found.append((s, ok_end))
                pos = ok_end
            else:
                pos = s + 1
    return fn


def wrong_first_only(b):
    return carve_pngs(b)[:1]


def wrong_iend_plus8(b):
    return [(s, e - 4) for s, e in carve_pngs(b)]


for name, wfn in (
    ('naive find(SIG)..find(IEND)+8', wrong_naive_footer),
    ('no CRC verification', _make_variant(check_crc=False)),
    ('first valid match only', wrong_first_only),
    ('accept truncated at EOF', _make_variant(accept_eof=True)),
    ('IEND + 8 instead of + 12', wrong_iend_plus8),
    ('no IHDR first-chunk check', _make_variant(check_ihdr=False, check_ihdr_len=False)),
    ('IHDR without length 13', _make_variant(check_ihdr_len=False)),
    ('IEND without length 0', _make_variant(check_iend_len=False)),
    ('first chunk length 13 without checking IHDR name', _make_variant(check_ihdr=False, check_ihdr_len=True)),
):
    failed = False
    try:
        run_exact_check(wfn)
    except AssertionError:
        failed = True
    check(failed, f'wrong solution rejected by J2.md check code: {name}')

check((zlib.crc32(b'IEND') & 0xffffffff) == 0xae426082, 'IEND CRC-32 is AE 42 60 82')

# ---- 3. Verify raw DEFLATE, zlib, and gzip wrappers (including FNAME > 10 bytes) ------------------------------------
sample = b'CODEX_LMS compression wrapper check ' * 20
d_raw = (lambda c: c.compress(sample) + c.flush())(zlib.compressobj(9, zlib.DEFLATED, -15))
d_zlib = (lambda c: c.compress(sample) + c.flush())(zlib.compressobj(9, zlib.DEFLATED, 15))
d_gzip = (lambda c: c.compress(sample) + c.flush())(zlib.compressobj(9, zlib.DEFLATED, 31))

check(len(d_zlib) == len(d_raw) + 6 and d_zlib[:2] == b'\x78\xda', 'zlib adds 2B header (78 DA) + 4B trailer')
check((d_zlib[0] * 256 + d_zlib[1]) % 31 == 0, 'zlib (CMF*256 + FLG) % 31 == 0')
check(struct.unpack('>I', d_zlib[-4:])[0] == (zlib.adler32(sample) & 0xffffffff), 'zlib trailer is big-endian Adler-32')
check(len(d_gzip) == len(d_raw) + 18 and d_gzip[:3] == b'\x1f\x8b\x08', 'minimal gzip adds 10B header (1F 8B 08) + 8B trailer')
check(struct.unpack('<II', d_gzip[-8:]) == (zlib.crc32(sample) & 0xffffffff, len(sample)), 'gzip trailer is little-endian CRC-32 + ISIZE')
check(d_zlib[2:-4] == d_raw and d_gzip[10:-8] == d_raw, 'all three wrappers carry identical raw DEFLATE payload')

gz_named = io.BytesIO()
with gzip.GzipFile(filename='hello.txt', mode='wb', fileobj=gz_named, compresslevel=9, mtime=0) as g:
    g.write(sample)
gn = gz_named.getvalue()
check((gn[3] & 0x08) != 0 and gn[10:20] == b'hello.txt\x00' and len(gn) == len(d_raw) + 28,
      'gzip with FNAME stores null-terminated file name after byte 10 (> 10-byte header)')
check('At least 10 bytes starting `1F 8B 08`' in BRIEF and 'store the file name' in BRIEF,
      'codes#lz table says at least 10 bytes and mentions optional file name')

# ---- 4. ASCII diagram, zero long dashes, BMP sentence, forensics line 5, links/IDs/terms/sources --------------------
pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', BRIEF, re.S).group(1)
for line in pic.splitlines():
    check(len(line) <= 66, f'ASCII line <= 66 cols ({len(line)}): {line}')
check(not lint_ascii.check(pic), 'ASCII picture passes tools/lint_ascii.py')

check('—' not in BRIEF, 'no long dash (—) anywhere in J2.md')
check('file:///home' not in BRIEF and '/home/antigravity' not in BRIEF, 'no absolute VM paths in J2.md')

bmp_new = re.search(r'New bullet \(adds strictly \*\*one sentence\*\*\):\n\n> `(.+)`$', BRIEF, re.M).group(1)
bmp_tail = bmp_new.split('four bytes. ')[1]
check(len(re.findall(r'[.!?](?:\s|$)', bmp_tail)) == 1, f'BMP addition is strictly 1 sentence: {bmp_tail}')
check('Raymond Chen' in bmp_tail and 'not an official statement' in bmp_tail and 'negative height' in bmp_tail,
      'BMP sentence names Raymond Chen, non-official status, OS/2 origin and negative height')

fl5 = FORENSICS_PY.splitlines()[4]
check('[File Formats](#formats) is the home of signatures and of carving.' in fl5, 'forensics line 5 anchor matches')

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

for needle in ("with a broken hash function.''')", "H2('Practice', 'practice')", "EX('fmt-ex-wav'",
               "CHECK('fmt-checkpoint'", 'A BMP stores its rows **bottom-up**, padded to a multiple of four bytes.'):
    check(FORMATS_PY.count(needle) == 1, f'ch_found_formats.py anchor occurs once: {needle}')
check(CODES_PY.count("P('First replace repetitions, then give frequent things short codes:") == 1,
      'ch_found_03_codes.py anchor occurs once')

sources_sec = BRIEF.split('## 10. Sources')[1]
listed_sources = {int(n) for n in re.findall(r'^(\d+)\. ', sources_sec, re.M)}
cited_sources = set()
for grp in re.findall(r'\[SOURCE ([0-9, ]+)\]', BRIEF.split('## 10. Sources')[0]):
    cited_sources |= {int(x.strip()) for x in grp.split(',')}
check(listed_sources == set(range(1, 9)) and cited_sources == listed_sources, 'all sources 1..8 listed and cited')

# ---- 5. Draft word count and exact restructure.py minutes ------------------------------------------------------------
sec_body = BRIEF.split('### `carving` (follows `polyglots`, before `practice`): Finding files without a directory\n\n**Draft.** ')[1]
draft_prose = sec_body.split('\n\n**Comparison table (`TABLE`, title:')[0].strip()
draft_words = len(draft_prose.split())
check(draft_words <= 900, f'carving draft is {draft_words} words (<= 900)')

tbl_md = sec_body.split("**Comparison table (`TABLE`, title: `'How carving finds a file end'`):**\n\n")[1].split('\n\n**Analogy.**')[0].strip()
tbl_lines = [ln for ln in tbl_md.splitlines() if ln.startswith('|')]
analogy = sec_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()

sec_blocks = [H2('Finding files without a directory', 'carving')] + [P(p) for p in draft_prose.split('\n\n')] + [
    TABLE([c.strip() for c in tbl_lines[0].strip('|').split('|')], [[c.strip() for c in ln.strip('|').split('|')] for ln in tbl_lines[2:]], 'How carving finds a file end'),
    P('Analogy: ' + analogy), ASCII(pic),
]
prose_tbl_words = sum(len(restructure.text_of([b]).split()) for b in sec_blocks if b['t'] != 'code')
ascii_lines = sum(bool(x.strip()) for x in pic.splitlines())
bmp_add_words = len(bmp_tail.split())
ex_block = EX('fmt-ex-carve', 'Carve valid PNGs from raw bytes', 'py', 'p', 's', starter='st', check='c', hints=['h'], why='w')

ct_md = BRIEF.split("**Table (`TABLE`, title: `'Three wrappers around DEFLATE'`):**\n\n")[1].split('\n\nNo extra prose')[0].strip()
ct_lines = [ln for ln in ct_md.splitlines() if ln.startswith('|')]
ct_block = TABLE([c.strip() for c in ct_lines[0].strip('|').split('|')], [[c.strip() for c in ln.strip('|').split('|')] for ln in ct_lines[2:]], 'Three wrappers around DEFLATE')
ct_words = len(restructure.text_of([ct_block]).split())

fmt_today = restructure.minutes(next(c for c in book['chapters'] if c['id'] == 'formats')['blocks'])
codes_today = restructure.minutes(next(c for c in book['chapters'] if c['id'] == 'codes')['blocks'])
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
check(f'`codes` today: **{codes_today:.1f}** minutes (shown as **{restructure.in_fives(codes_today)}**)' in BRIEF, 'J2.md states exact codes today minutes')
check(f'New `TABLE` in `codes#lz`: **{ct_words} words**' in BRIEF, 'J2.md states exact codes#lz table words')
check(f'Total for `codes`: **{codes_after:.1f}** minutes (stays **{restructure.in_fives(codes_after)}**)' in BRIEF, 'J2.md states exact codes total minutes')
check(fmt_after <= 200 and fmt_add <= 40 and codes_after <= 200, 'chapter minute budgets satisfied')
check(BRIEF.count('\n## ') == 10, 'J2.md has 10 numbered headings')

print(f'{len(done)} checks passed, {len(BRIEF.split())} words in brief')
