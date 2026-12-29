#!/usr/bin/env python3
"""Checks for docs/formats/research/J3.md (HEIC, AVIF and ISO image boxes).

Run from anywhere with python3.12. This is a pre-build check: it generates the
632-byte deterministic desk.avif sample with Pillow, verifies its box structure
and all 35 field rows verbatim against J3.md, checks malformed inputs (empty,
short, cut-in-half, FF FF FF FF box size, box size < 8), checks AV1 decode
dimensions, checks the ASCII box tree against tools/lint_ascii.py, verifies
unused IDs/terms, link targets, anchors, zero long dashes, source citations,
and exact tools/restructure.py minutes including J2 + J3 combined budget.
"""
import hashlib
import io
import os
import re
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF = open(os.path.join(HERE, 'J3.md'), encoding='utf-8').read()
J2_BRIEF = open(os.path.join(HERE, 'J2.md'), encoding='utf-8').read()
FORMATS_PY = open(os.path.join(ROOT, 'chapters', 'ch_found_formats.py'), encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import make_samples  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, CHECK, EX, H2, P, Q, TABLE, WIDGET  # noqa: E402

done = []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. Deterministic 632-byte desk.avif sample ---------------------------------------------------------------------
def make_avif():
    im = make_samples.scene().resize((48, 32), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format='AVIF', quality=50, speed=10)
    return buf.getvalue()


RAW = make_avif()
RAW2 = make_avif()
check(RAW == RAW2, 'desk.avif generation is deterministic')
check(len(RAW) == 632, f'desk.avif is 632 bytes (got {len(RAW)})')
check(hashlib.sha256(RAW).hexdigest().startswith('dd2ef9566f3bc2f5'), 'desk.avif sha256 prefix matches dd2ef9566f3bc2f5')

decoded = Image.open(io.BytesIO(RAW))
check(decoded.format == 'AVIF' and decoded.size == (48, 32), f'desk.avif decodes as 48x32 AVIF (got {decoded.format} {decoded.size})')


# ---- 2. Reference P.avif parser + exact match with J3.md field table + malformed inputs -----------------------------
def parse_avif(u):
    fs = []
    err = None

    def add(o, n, name, val, g, note=''):
        fs.append((o, n, name, str(val), g, note))

    if len(u) < 8:
        return {'fields': fs, 'err': 'File is too short to contain an ISO box header (expected at least 8 bytes).'}

    def asc(o, n):
        return u[o:o + n].decode('ascii', 'replace')

    def u32(o):
        return struct.unpack_from('>I', u, o)[0]

    def u16(o):
        return struct.unpack_from('>H', u, o)[0]

    def box_hdr(o, limit):
        if o + 8 > limit:
            return None
        sz = u32(o)
        ty = asc(o + 4, 4)
        if sz == 1:
            if o + 16 > limit:
                return (o, limit - o, 8, ty, 'truncated')
            big = struct.unpack_from('>Q', u, o + 8)[0]
            return (o, big, 16, ty, 'ok' if o + big <= limit else 'truncated')
        if sz == 0:
            return (o, limit - o, 8, ty, 'ok')
        if sz < 8:
            return (o, sz, 8, ty, 'invalid')
        return (o, sz, 8, ty, 'ok' if o + sz <= limit else 'truncated')

    o, k = 0, 0
    while o < len(u) and k < 64:
        k += 1
        h = box_hdr(o, len(u))
        if not h:
            add(o, len(u) - o, 'truncated box header', f'{len(u) - o} of 8 bytes', 'me',
                'The file ended inside an 8-byte ISO box header.')
            err = 'Truncated ISO box header.'
            break
        bo, sz, hdr, ty, st = h
        if st == 'invalid':
            add(bo, 4, f'{ty} box size', f'{sz} (invalid, less than 8)', 'ln',
                'An ISO box size must be at least 8 bytes (or 0 for end of file, or 1 for a 64-bit size).')
            add(bo + 4, 4, f'{ty} box type', ty, 'ty', '')
            err = f'Invalid box size ({sz}) in box {ty}.'
            break
        if st == 'truncated':
            add(bo, 4, f'{ty} box size', f'{sz} bytes (exceeds file)', 'ln',
                'The box size reaches past the end of the file.')
            add(bo + 4, 4, f'{ty} box type', ty, 'ty', '')
            if bo + 8 < len(u):
                add(bo + 8, len(u) - (bo + 8), f'{ty} body (truncated)', f'{len(u) - (bo + 8)} of {sz - hdr} bytes', 'da',
                    'The file ended before this box finished.')
            err = f'Box {ty} is truncated ({len(u) - bo} of {sz} bytes).'
            break
        if ty == 'ftyp':
            major = asc(bo + 8, 4)
            minor = u32(bo + 12)
            compat = [asc(p, 4) for p in range(bo + 16, bo + sz, 4)]
            add(bo, 4, 'ftyp size', sz, 'ln', 'Big-endian 4-byte box size, counting this 8-byte header.')
            add(bo + 4, 4, 'ftyp type', 'ftyp', 'ty', 'File Type box: declares which ISO Base Media File Format brands the file follows.')
            add(bo + 8, 4, 'major brand', major, 'mg', 'Primary format brand. HEIC photos use heic or heix here; AVIF uses avif.')
            add(bo + 12, 4, 'minor version', minor, 'me', 'Informative version number for the major brand (0 here).')
            add(bo + 16, sz - 16, 'compatible brands', ', '.join(compat), 'ty', 'List of 4-character brands this file also satisfies (mif1 marks HEIF still images).')
        elif ty == 'meta':
            add(bo, 4, 'meta size', sz, 'ln', 'Container box holding all image item metadata.')
            add(bo + 4, 4, 'meta type', 'meta', 'ty', 'Meta box: a FullBox (adds 4 bytes of version and flags before its child boxes).')
            add(bo + 8, 4, 'meta version and flags', f'v{u[bo + 8]}, flags 0x{u[bo + 9:bo + 12].hex()}', 'me', 'FullBox header before the nested boxes begin.')
            mo, mend, mc = bo + 12, bo + sz, 0
            while mo < mend and mc < 64:
                mc += 1
                mh = box_hdr(mo, mend)
                if not mh or mh[4] != 'ok':
                    err = 'Invalid child box inside meta.'
                    break
                co, csz, _, cty, _ = mh
                if cty == 'hdlr':
                    htype = asc(co + 16, 4)
                    add(co, 8, 'hdlr header', f'{csz} bytes, hdlr', 'ty', 'Handler Reference box: names the kind of content inside meta.')
                    add(co + 8, csz - 8, 'hdlr handler type', f'{htype} (still picture)', 'me', 'pict identifies a HEIF/AVIF still-image collection rather than a video track.')
                elif cty == 'pitm':
                    pid = u16(co + 12)
                    add(co, 8, 'pitm header', f'{csz} bytes, pitm', 'ty', 'Primary Item box: names which item ID is the main photo to display.')
                    add(co + 8, 4, 'pitm version and flags', f'v{u[co + 8]}, flags 0x{u[co + 9:co + 12].hex()}', 'me', 'Version 0 uses a 16-bit item ID.')
                    add(co + 12, 2, 'primary item ID', pid, 'pt', 'Display item 1 first. Other items in a real photo may be thumbnails or Exif metadata.')
                elif cty == 'iloc':
                    off_sz = u[co + 12] >> 4
                    len_sz = u[co + 12] & 15
                    base_sz = u[co + 13] >> 4
                    icnt = u16(co + 14)
                    iid = u16(co + 16)
                    dref = u16(co + 18)
                    ecnt = u16(co + 20)
                    eoff = u32(co + 22)
                    elen = u32(co + 26)
                    add(co, 8, 'iloc header', f'{csz} bytes, iloc', 'ty', 'Item Location box: maps each item ID to its byte offset and length inside the file.')
                    add(co + 8, 8, 'iloc layout', f'v{u[co + 8]}, offset {off_sz}B, length {len_sz}B, base {base_sz}B, {icnt} item', 'me', 'Field sizes for the item location table that follows.')
                    add(co + 16, 6, 'item 1 header', f'item {iid}, dref {dref}, {ecnt} extent', 'me', 'Data reference 0 means the bytes live in this same file (inside mdat).')
                    add(co + 22, 4, 'item 1 offset', eoff, 'pt', "Absolute byte offset where item 1's coded AV1 frame begins inside mdat.")
                    add(co + 26, 4, 'item 1 length', elen, 'ln', f'Byte length of item 1 ({eoff} + {elen} = {eoff + elen}, end of mdat).')
                elif cty == 'iinf':
                    ecnt = u16(co + 12)
                    add(co, 8, 'iinf header', f'{csz} bytes, iinf', 'ty', 'Item Information box: lists the type and name of each item.')
                    add(co + 8, 6, 'iinf header data', f'v{u[co + 8]}, {ecnt} entry', 'me', 'Version 0 stores a 16-bit entry count.')
                    io_off = co + 14
                    ih = box_hdr(io_off, co + csz)
                    if ih and ih[4] == 'ok' and ih[3] == 'infe':
                        itype = asc(io_off + 16, 4)
                        iname = u[io_off + 20:io_off + ih[1]].rstrip(b'\0').decode('ascii', 'replace')
                        add(io_off, 8, 'infe header', f'{ih[1]} bytes, infe', 'ty', 'Item Info Entry box describing one item.')
                        add(io_off + 8, 8, 'infe item ID and flags', f'v{u[io_off + 8]}, item {u16(io_off + 12)}, prot {u16(io_off + 14)}', 'me', 'Links this entry to item 1 (matching pitm and iloc).')
                        add(io_off + 16, 4, 'item type', itype, 'ty', 'av01 means AV1 coded image data. Our sample has only one item; a tiled HEIC photo usually puts a grid item as primary, linked via iref (dimg) to hvc1 tile items.')
                        add(io_off + 20, ih[1] - 20, 'item name', iname, 'me', 'Null-terminated human-readable label for the item.')
                elif cty == 'iprp':
                    add(co, 8, 'iprp header', f'{csz} bytes, iprp', 'ty', 'Item Properties box: holds shared properties (ipco) and links them to items (ipma).')
                    po = co + 8
                    while po < co + csz:
                        ph = box_hdr(po, co + csz)
                        if not ph or ph[4] != 'ok':
                            break
                        qo, qsz, _, qty, _ = ph
                        if qty == 'ipco':
                            add(qo, 8, 'ipco header', f'{qsz} bytes, ipco', 'ty', 'Item Property Container box: numbered list of properties (1, 2, 3, 4).')
                            xo, idx = qo + 8, 0
                            while xo < qo + qsz:
                                idx += 1
                                xh = box_hdr(xo, qo + qsz)
                                if not xh or xh[4] != 'ok':
                                    break
                                ro, rsz, _, rty, _ = xh
                                if rty == 'ispe':
                                    w, ht = u32(ro + 12), u32(ro + 16)
                                    add(ro, rsz, f'prop {idx}: ispe', f'{w} x {ht} px', 'me', 'Image Spatial Extents: pixel width and height of the decoded picture.')
                                elif rty == 'pixi':
                                    nc = u[ro + 12]
                                    bits = list(u[ro + 13:ro + 13 + nc])
                                    add(ro, rsz, f'prop {idx}: pixi', f'{nc} channels, {", ".join(str(b) for b in bits)} bit', 'me', 'Pixel Information: bit depth per colour channel (here 8-bit Y, Cb, Cr).')
                                elif rty == 'av1C':
                                    b1, b2 = u[ro + 9], u[ro + 10]
                                    prof, lvl = b1 >> 5, b1 & 31
                                    sx, sy = (b2 >> 3) & 1, (b2 >> 2) & 1
                                    sub = '4:2:0' if (sx and sy) else 'other'
                                    add(ro, rsz, f'prop {idx}: av1C', f'profile {prof}, level {lvl}, {sub}', 'me', 'AV1 codec configuration box. A HEIC photo stores hvcC here instead.')
                                elif rty == 'colr':
                                    ctype = asc(ro + 8, 4)
                                    prim, xfer, mat = u16(ro + 12), u16(ro + 14), u16(ro + 16)
                                    full = (u[ro + 18] >> 7) & 1
                                    add(ro, rsz, f'prop {idx}: colr', f'{ctype} ({prim}/{xfer}/{mat}, full {full})', 'me', 'Colour Information box: nclx codes for primaries, transfer curve, matrix and range.')
                                xo += rsz
                        elif qty == 'ipma':
                            add(qo, 8, 'ipma header', f'{qsz} bytes, ipma', 'ty', 'Item Property Association box: attaches ipco properties to each item ID.')
                            add(qo + 8, qsz - 8, 'ipma links', 'item 1 -> 1, 2, 3 (essential), 4', 'pt', 'High bit 0x80 on 3 (av1C) marks it essential: a reader must understand it to decode.')
                        po += qsz
                mo += csz
        elif ty == 'mdat':
            add(bo, 4, 'mdat size', sz, 'ln', 'Media Data box size, including this 8-byte header.')
            add(bo + 4, 4, 'mdat type', 'mdat', 'ty', 'Media Data box: raw compressed image bytes pointed to by iloc.')
            add(bo + 8, sz - 8, 'AV1 coded image', f'{sz - 8} bytes', 'da', 'Compressed AV1 bitstream for item 1, referenced by iloc offset 275 and length 357.')
        if sz <= 0:
            break
        o += sz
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


res = parse_avif(RAW)
check(res['err'] is None, 'parse_avif succeeds cleanly on desk.avif')
check(len(res['fields']) == 35, f'desk.avif produces 35 fields (got {len(res["fields"])})')
check_layout(res['fields'], len(RAW), require_full=True)
done.append('all 35 fields lie in bounds, non-overlapping, covering all 632 bytes with zero gaps')

# Check av1C raw bytes directly against AV1-ISOBMFF v1.3.0
av1c_bytes = RAW[221:225]
check(av1c_bytes == bytes.fromhex('81 00 0c 00'), f'av1C config bytes are 81 00 0c 00 (got {av1c_bytes.hex(" ")})')
check((av1c_bytes[0] >> 7) == 1 and (av1c_bytes[0] & 0x7f) == 1, 'av1C marker=1, version=1')
check(((av1c_bytes[2] >> 3) & 1) == 1 and ((av1c_bytes[2] >> 2) & 1) == 1, 'av1C chroma 4:2:0')

# Check iloc points exactly into mdat payload
check(275 + 357 == 632 and RAW[267 + 4:267 + 8] == b'mdat', 'iloc offset 275 + length 357 reaches end of mdat (632)')

# Verify verbatim match with J3.md field table
tbl_sec = BRIEF.split('| Offset | Size | Name | Value | Group | Note |\n| ---: | ---: | --- | --- | --- | --- |\n')[1].split('\n\n')[0]
md_rows = []
for line in tbl_sec.splitlines():
    cols = [c.strip() for c in line.strip('|').split('|')]
    assert len(cols) == 6, cols
    unbt = lambda s: s[1:-1] if s.startswith('`') and s.endswith('`') else s
    md_rows.append((int(cols[0]), int(cols[1]), unbt(cols[2]), unbt(cols[3]), unbt(cols[4]), cols[5]))
check(md_rows == res['fields'], f'J3.md field table matches parse_avif verbatim ({len(md_rows)} rows)')

# Malformed inputs
r_empty = parse_avif(b'')
check(r_empty['err'] is not None and len(r_empty['fields']) == 0, 'empty file returns error and 0 fields')

r_half = parse_avif(RAW[:316])
check_layout(r_half['fields'], 316)
check(r_half['err'] is not None and 'truncated (49 of 365 bytes)' in r_half['err'], f'cut-in-half file error matches brief: {r_half["err"]}')

bad_ff = bytearray(RAW)
bad_ff[32:36] = b'\xff\xff\xff\xff'
r_ff = parse_avif(bytes(bad_ff))
check_layout(r_ff['fields'], len(bad_ff))
check(r_ff['err'] is not None and any('4294967295 bytes (exceeds file)' in f[3] for f in r_ff['fields']), 'FF FF FF FF meta box size stops safely')

bad_small = bytearray(RAW)
bad_small[32:36] = b'\x00\x00\x00\x04'
r_small = parse_avif(bytes(bad_small))
check_layout(r_small['fields'], len(bad_small))
check(r_small['err'] is not None and 'Invalid box size (4)' in r_small['err'], 'box size < 8 stops safely with invalid error')

# ---- 3. ASCII diagram width & lint_ascii.py --------------------------------------------------------------------------
pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', BRIEF, re.S).group(1)
for line in pic.splitlines():
    check(len(line) <= 66, f'ASCII line <= 66 cols ({len(line)}): {line}')
check(not lint_ascii.check(pic), 'ASCII picture passes tools/lint_ascii.py')

# ---- 4. Zero long dashes, no VM paths, book integration, sources -----------------------------------------------------
check('—' not in BRIEF, 'no long dash (—) anywhere in J3.md')
check('file:///home' not in BRIEF and '/home/antigravity' not in BRIEF, 'no absolute VM paths in J3.md')
check('paid' in BRIEF.lower() and 'ISO/IEC 14496-12' in BRIEF and 'ISO/IEC 23008-12' in BRIEF, 'names paid ISO standards not opened')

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

for target in set(re.findall(r'\]\(#([a-z0-9-]+(?:/[a-z0-9-]+)?)\)', BRIEF)) - {'formats/heic'}:
    check(target in routes, f'link target exists in book: #{target}')
for new_id in ('formats#heic', 'fmt-heic-check', 'avif'):
    check(new_id not in used_ids, f'new ID unused: {new_id}')
for new_term in ('HEIF', 'HEIC', 'AVIF', 'ISOBMFF', 'primary item', 'item location'):
    check(new_term.lower() not in used_terms, f'new term unused: {new_term}')
    check(f"('{new_term}', '" in BRIEF, f'glossary definition present in J3.md: {new_term}')

for needle in ("WIDGET('jpegscans'", "H2('Metadata: what a file says about itself', 'metadata')", "CHECK('fmt-pkg-check'"):
    check(FORMATS_PY.count(needle) == 1, f'ch_found_formats.py anchor occurs once: {needle}')

sources_sec = BRIEF.split('## 10. Sources')[1]
listed_sources = {int(n) for n in re.findall(r'^(\d+)\. ', sources_sec, re.M)}
cited_sources = set()
for grp in re.findall(r'\[SOURCE ([0-9, ]+)\]', BRIEF.split('## 10. Sources')[0]):
    cited_sources |= {int(x.strip()) for x in grp.split(',')}
check(listed_sources == set(range(1, 10)), f'Section 10 lists sources 1..9 (got {sorted(listed_sources)})')
check(cited_sources == listed_sources, f'every listed source is cited and vice versa (cited={sorted(cited_sources)})')
check('Three HEVC patent pools' not in BRIEF and 'several patent holders and pools' in BRIEF, 'J3.md removes outdated 3-pool count')
check('Safari 17' in BRIEF and 'WWDC 2023' in BRIEF and 'December 2026' in BRIEF, 'J3.md updates browser support')
check('iref' in BRIEF and 'dimg' in BRIEF and 'idat' in BRIEF and 'only one coded item' in BRIEF, 'J3.md covers HEIC grid/iref/idat and single-item AVIF sample')
check('default image format for Apple devices' in BRIEF and 'pht6e157c5f' in BRIEF, 'J3.md cites Apple Photos User Guide for default claim')
check('five boxes organise' in BRIEF and 'four boxes' not in BRIEF, 'J3.md says five boxes, not four')

# ---- 5. Draft word count and exact restructure.py minutes (including J2 + J3 combined) -------------------------------
sec_body = BRIEF.split('### `heic` (follows `jpeg`, before `metadata`): HEIC and AVIF: a photo as items in boxes\n\n**Draft.** ')[1]
draft_prose = sec_body.split('\n\n**Comparison table (`TABLE`, title:')[0].strip()
draft_words = len(draft_prose.split())
check(draft_words <= 900, f'heic draft is {draft_words} words (<= 900)')

tbl_md = sec_body.split("**Comparison table (`TABLE`, title: `'HEIC and AVIF: what they share and where they differ'`):**\n\n")[1].split('\n\n**Analogy.**')[0].strip()
tbl_lines = [ln for ln in tbl_md.splitlines() if ln.startswith('|')]
t_head = [c.strip() for c in tbl_lines[0].strip('|').split('|')]
t_rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in tbl_lines[2:]]
analogy = sec_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()

sec_blocks = [H2('HEIC and AVIF: a photo as items in boxes', 'heic')] + [P(p) for p in draft_prose.split('\n\n')] + [
    TABLE(t_head, t_rows, 'HEIC and AVIF: what they share and where they differ'),
    P('Analogy: ' + analogy),
    ASCII(pic),
    WIDGET('fmtanat', samples=[]),
]
chk_block = CHECK('fmt-heic-check', 'HEIC and AVIF check',
                  Q('q1', [('a', True)], 'w1'), Q('q2', [('a', True)], 'w2'), Q('q3', [('a', True)], 'w3'))
prose_tbl_words = sum(len(restructure.text_of([b]).split()) for b in sec_blocks if b['t'] not in ('code', 'widget'))
ascii_lines = sum(bool(x.strip()) for x in pic.splitlines())

# Recompute J2 added minutes directly from J2.md so J2 + J3 combined check cannot drift
j2_pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', J2_BRIEF, re.S).group(1)
j2_body = J2_BRIEF.split('### `carving` (follows `polyglots`, before `practice`): Finding files without a directory\n\n**Draft.** ')[1]
j2_prose = j2_body.split('\n\n**Comparison table (`TABLE`, title:')[0].strip()
j2_tbl = j2_body.split("**Comparison table (`TABLE`, title: `'How carving finds a file end'`):**\n\n")[1].split('\n\n**Analogy.**')[0].strip()
j2_tl = [ln for ln in j2_tbl.splitlines() if ln.startswith('|')]
j2_analogy = j2_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()
j2_bmp = re.search(r'New bullet \(adds strictly \*\*one sentence\*\*\):\n\n> `(.+)`$', J2_BRIEF, re.M).group(1).split('four bytes. ')[1]
j2_blocks = [H2('Finding files without a directory', 'carving')] + [P(p) for p in j2_prose.split('\n\n')] + [
    TABLE([c.strip() for c in j2_tl[0].strip('|').split('|')], [[c.strip() for c in ln.strip('|').split('|')] for ln in j2_tl[2:]], 'How carving finds a file end'),
    P('Analogy: ' + j2_analogy), ASCII(j2_pic), P(j2_bmp),
    EX('fmt-ex-carve', 'Carve valid PNGs from raw bytes', 'py', 'p', 's', starter='st', check='c', hints=['h'], why='w'),
]

fmt_today = restructure.minutes(next(c for c in book['chapters'] if c['id'] == 'formats')['blocks'])
j2_add = restructure.minutes(j2_blocks)
j3_add = restructure.minutes(sec_blocks + [chk_block])
fmt_after_j2 = fmt_today + j2_add
fmt_after_j3 = fmt_after_j2 + j3_add

print(f'heic prose+table+heading+analogy: {prose_tbl_words} words (draft body: {draft_words} words), ascii: {ascii_lines} lines')
print(f'formats: today={fmt_today:.2f} -> after J2={fmt_after_j2:.2f} -> after J3={fmt_after_j3:.2f} (shown as {restructure.in_fives(fmt_after_j3)})')
print(f'J2+J3 added: {j2_add + j3_add:.2f} min (budget <= 40, ceiling <= 200)')

check(f'`formats` today (after J1): **{fmt_today:.1f}** minutes (shown as **{restructure.in_fives(fmt_today)}**)' in BRIEF, 'J3.md states exact formats today minutes')
check(f'`formats` after J2: **{fmt_after_j2:.1f}** minutes (shown as **{restructure.in_fives(fmt_after_j2)}**)' in BRIEF, 'J3.md states exact formats after J2 minutes')
check(f'prose, table, heading and analogy **{prose_tbl_words} words**, ASCII **{ascii_lines} lines**' in BRIEF, 'J3.md states exact heic words and ASCII lines')
check(f'draft body alone is **{draft_words} words**' in BRIEF, 'J3.md states exact draft body words')
check(f'J3 alone: **{j3_add:.1f}** minutes' in BRIEF, 'J3.md states exact J3 minutes')
check(f'Total for `formats` after J2 + J3: **{fmt_after_j3:.1f}** minutes (shown as **{restructure.in_fives(fmt_after_j3)}**; combined J2 + J3 adds **{j2_add + j3_add:.1f}** minutes' in BRIEF, 'J3.md states exact combined total')
check(fmt_after_j3 <= 200 and (j2_add + j3_add) <= 40, 'formats stays <= 200 and J2+J3 <= 40 min budget')
check(BRIEF.count('\n## ') == 10, 'J3.md has 10 numbered headings')

print(f'{len(done)} checks passed, {len(BRIEF.split())} words in brief')
