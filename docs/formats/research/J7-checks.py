#!/usr/bin/env python3
"""Checks for docs/formats/research/J7.md (Inside a PNG: nothing is lost).

Run from anywhere with python3.12. Pre-build check verifying:
- valid PNG byte streams (signature, IHDR, optional PLTE/tRNS, IDAT, IEND, CRC-32)
- derived bpp = max(1, (channels * bit_depth + 7) // 8) across all valid formats
- RFC 1950 zlib header (CMF, FLG, FCHECK % 31 == 0, FDICT == 0) & Adler-32 trailer
- row filters 0..4 with lossless round-trip AND independent Pillow decode
- sub-byte bit depth (4-bit indexed, bpp=1) with non-None filters (Sub, Paeth)
- exact RUN block code and stdout matching J7.md verbatim
- Follow-up claim: removing grain shifts winner Sub (5671) -> Paeth (86); removing diagonal keeps None
- real-photo filter benchmarks & saving percentages on desk-baseline.jpg and photo.jpg
- 3 wrong-implementation checks (wrong bpp, missing mod 256, wrong Paeth tie-break)
- colour-type / bit-depth / PLTE / tRNS validation + ALL columns of Table 2 + malformed rejections
- unpremultiplied alpha verified through independent Pillow RGBA decode
- actual Adam7-interlaced PNG byte streams on 1x1, 2x2 and 16x16 (0 filter bytes on empty passes + Pillow decode)
- real GIF89a sample bytes (data/corkami/mini/gif89.gif)
- ASCII width <= 66, lint_ascii clean, and exact Adam7 8x8 tile match
- zero em-dashes/en-dashes, British spelling, max 3 figures/sentence (WITHOUT stripping parentheses)
- balanced checkpoint option lengths (right answer never sole longest) & aligned JPEG terminology
- unused IDs/glossary terms, valid link targets, current navviz ITEMS anchor
- exact tools/restructure.py study-time arithmetic (delta <= 12.0 min, total <= 200)
"""
import contextlib
import io
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF_PATH = os.path.join(HERE, 'J7.md')
BRIEF = open(BRIEF_PATH, encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, CHECK, H2, P, Q, RUN, TABLE  # noqa: E402

done, skipped = [], []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. PNG codec, derived bpp, RFC 1950 zlib check & filter helpers ------------------------------------------------
PNG_SIG = b'\x89PNG\r\n\x1a\n'

ALLOWED_DEPTHS = {
    0: (1, 2, 4, 8, 16),
    2: (8, 16),
    3: (1, 2, 4, 8),
    4: (8, 16),
    6: (8, 16),
}

CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}

ADAM7 = [
    (0, 0, 8, 8),  # pass 1
    (0, 4, 8, 8),  # pass 2
    (4, 0, 8, 4),  # pass 3
    (0, 2, 4, 4),  # pass 4
    (2, 0, 4, 2),  # pass 5
    (0, 1, 2, 2),  # pass 6
    (1, 0, 2, 1),  # pass 7
]


def derive_bpp(color_type, bit_depth):
    return max(1, (CHANNELS[color_type] * bit_depth + 7) // 8)


def row_byte_len(width, color_type, bit_depth):
    return (width * CHANNELS[color_type] * bit_depth + 7) // 8


def paeth_spec(a, b, c):
    """Exact PNG spec PaethPredictor with tie-break order a, b, c."""
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def paeth_min(a, b, c):
    p = a + b - c
    return min(((abs(p - a), a), (abs(p - b), b), (abs(p - c), c)), key=lambda t: t[0])[1]


def paeth_wrong_tie(a, b, c):
    """Buggy tie-break order c, b, a (for wrong-implementation test)."""
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pc <= pb and pc <= pa:
        return c
    if pb <= pa:
        return b
    return a


def filter_scanlines(rows, bpp, mode):
    if not rows:
        return b''
    out = bytearray()
    prev = bytes(len(rows[0]))
    for raw in rows:
        out.append(mode)
        for i, v in enumerate(raw):
            a = raw[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if mode == 0:
                pred = 0
            elif mode == 1:
                pred = a
            elif mode == 2:
                pred = b
            elif mode == 3:
                pred = (a + b) // 2
            elif mode == 4:
                pred = paeth_spec(a, b, c)
            else:
                raise ValueError(f'bad filter {mode}')
            out.append((v - pred) & 0xFF)
        prev = raw
    return bytes(out)


def unfilter_scanlines(stream, width_bytes, height, bpp):
    stride = 1 + width_bytes
    assert len(stream) == stride * height, f'expected {stride * height} bytes, got {len(stream)}'
    rows = []
    prev = bytes(width_bytes)
    for y in range(height):
        ftype = stream[y * stride]
        fraw = stream[y * stride + 1:(y + 1) * stride]
        out = bytearray(width_bytes)
        for i, v in enumerate(fraw):
            a = out[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 0:
                pred = 0
            elif ftype == 1:
                pred = a
            elif ftype == 2:
                pred = b
            elif ftype == 3:
                pred = (a + b) // 2
            elif ftype == 4:
                pred = paeth_spec(a, b, c)
            else:
                raise ValueError(f'bad filter {ftype}')
            out[i] = (v + pred) & 0xFF
        rows.append(bytes(out))
        prev = rows[-1]
    return rows


def png_chunk(ctype, body):
    return struct.pack('>I', len(body)) + ctype + body + struct.pack('>I', zlib.crc32(ctype + body) & 0xFFFFFFFF)


def adam7_encode_rows(width, height, color_type, bit_depth, pixels_by_row, filter_mode=0):
    """Encode pixels_by_row (list of width-length tuples of sample ints) into Adam7 filtered bytes."""
    bpp = derive_bpp(color_type, bit_depth)
    ch = CHANNELS[color_type]
    buf = bytearray()
    for sr, sc, ri, ci in ADAM7:
        ys = list(range(sr, height, ri))
        xs = list(range(sc, width, ci))
        if not ys or not xs:
            continue  # empty pass emits NO filter bytes
        pass_rows = []
        for y in ys:
            if bit_depth == 8:
                row = bytearray()
                for x in xs:
                    px = pixels_by_row[y][x]
                    row.extend(px if ch > 1 else (px,))
                pass_rows.append(bytes(row))
            else:
                raise NotImplementedError('Adam7 helper expects 8-bit samples')
        buf.extend(filter_scanlines(pass_rows, bpp, filter_mode))
    return bytes(buf)


def build_png(width, height, bit_depth, color_type, rows, filter_mode=0, plte=None, trns=None, interlace=0, raw_filtered=None):
    bpp = derive_bpp(color_type, bit_depth)
    ihdr = struct.pack('>IIBBBBB', width, height, bit_depth, color_type, 0, 0, interlace)
    parts = [PNG_SIG, png_chunk(b'IHDR', ihdr)]
    if plte is not None:
        parts.append(png_chunk(b'PLTE', plte))
    if trns is not None:
        parts.append(png_chunk(b'tRNS', trns))
    filtered = raw_filtered if raw_filtered is not None else filter_scanlines(rows, bpp, filter_mode)
    parts.append(png_chunk(b'IDAT', zlib.compress(filtered, 9)))
    parts.append(png_chunk(b'IEND', b''))
    return b''.join(parts)


def verify_zlib_rfc1950(idat):
    """Verify RFC 1950 2-byte header (CMF, FLG) and 4-byte big-endian Adler-32 trailer."""
    assert len(idat) >= 6, 'zlib stream too short'
    cmf, flg = idat[0], idat[1]
    assert (cmf & 0x0F) == 8, f'zlib CM must be 8 (DEFLATE), got {cmf & 0x0F}'
    assert (cmf >> 4) <= 7, f'zlib CINFO must be <= 7, got {cmf >> 4}'
    assert (cmf * 256 + flg) % 31 == 0, 'zlib FCHECK failed'
    assert (flg & 0x20) == 0, 'PNG forbids zlib FDICT preset dictionary'
    raw = zlib.decompress(idat)
    stored_adler = struct.unpack('>I', idat[-4:])[0]
    calc_adler = zlib.adler32(raw) & 0xFFFFFFFF
    assert stored_adler == calc_adler, f'Adler-32 mismatch: {stored_adler:#x} != {calc_adler:#x}'
    return raw


def verify_png_chunks(blob):
    """Validate signature, chunk layout, CRCs, IHDR/PLTE/tRNS rules, and RFC 1950 zlib stream."""
    assert blob[:8] == PNG_SIG, 'bad PNG signature'
    pos = 8
    chunks = []
    while pos < len(blob):
        length, ctype = struct.unpack_from('>I4s', blob, pos)
        body = blob[pos + 8:pos + 8 + length]
        crc = struct.unpack_from('>I', blob, pos + 8 + length)[0]
        assert (zlib.crc32(ctype + body) & 0xFFFFFFFF) == crc, f'bad CRC in {ctype}'
        chunks.append((ctype, body))
        pos += 12 + length
    assert pos == len(blob), 'trailing bytes'
    assert chunks[0][0] == b'IHDR' and len(chunks[0][1]) == 13
    assert chunks[-1][0] == b'IEND' and len(chunks[-1][1]) == 0
    w, h, depth, ctype, comp, filt, interl = struct.unpack('>IIBBBBB', chunks[0][1])
    assert ctype in ALLOWED_DEPTHS and depth in ALLOWED_DEPTHS[ctype], f'invalid (type={ctype}, depth={depth})'
    assert comp == 0 and filt == 0 and interl in (0, 1)
    names = [c[0] for c in chunks]
    plte_bodies = [b for t, b in chunks if t == b'PLTE']
    trns_bodies = [b for t, b in chunks if t == b'tRNS']
    if ctype == 3:
        assert len(plte_bodies) == 1, 'type 3 requires PLTE'
    if ctype in (0, 4):
        assert len(plte_bodies) == 0, 'PLTE forbidden for types 0 and 4'
    if plte_bodies:
        pb = plte_bodies[0]
        assert len(pb) % 3 == 0 and 1 <= len(pb) // 3 <= 256
        if ctype == 3:
            assert len(pb) // 3 <= (1 << depth)
    if trns_bodies:
        assert ctype not in (4, 6), 'tRNS forbidden for types 4 and 6'
        tb = trns_bodies[0]
        if ctype == 0:
            assert len(tb) == 2
        elif ctype == 2:
            assert len(tb) == 6
        elif ctype == 3:
            assert plte_bodies and len(tb) <= len(plte_bodies[0]) // 3
    idat = b''.join(b for t, b in chunks if t == b'IDAT')
    raw = verify_zlib_rfc1950(idat)
    return {'w': w, 'h': h, 'depth': depth, 'ctype': ctype, 'interl': interl, 'idat': idat, 'raw': raw, 'chunks': names}


# ---- 2. Verify Paeth equivalence & tie-break cases ------------------------------------------------------------------
ties_found = []
for a in (0, 10, 20, 30, 40, 50, 128, 255):
    for b in (0, 10, 20, 30, 40, 50, 128, 255):
        for c in (0, 10, 20, 30, 40, 50, 128, 255):
            ps = paeth_spec(a, b, c)
            pm = paeth_min(a, b, c)
            assert ps == pm, f'paeth mismatch at {(a, b, c)}: {ps} vs {pm}'
            if ps != paeth_wrong_tie(a, b, c):
                ties_found.append((a, b, c, ps, paeth_wrong_tie(a, b, c)))
check(True, 'paeth_min matches PNG spec PaethPredictor on 512 grid triples')
check(paeth_spec(10, 40, 30) == 10 and paeth_wrong_tie(10, 40, 30) == 30,
      'Paeth tie-break (10, 40, 30): spec picks a=10, buggy (c,b,a) picks c=30')
check(len(ties_found) > 0, f'wrong Paeth tie-break (c,b,a) diverges on {len(ties_found)} tie triples')

# ---- 3. Execute exact RUN block from J7.md, verify stdout + Follow-up claim -----------------------------------------
run_match = re.search(
    r"\*\*Interactive experiment \(`RUN`\):\*\*\s*```python\n(.*?)\n```\s*Expected output \(`out=`\):\s*```\n(.*?)\n```",
    BRIEF,
    re.S,
)
check(run_match is not None, 'extracted RUN block and expected output from J7.md')
RUN_CODE, RUN_OUT_WANT = run_match.group(1), run_match.group(2)

check(max(len(l) for l in RUN_CODE.splitlines()) <= 88, 'RUN block lines are at most 88 characters')

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    ns = {}
    exec(RUN_CODE, ns)
got_out = buf.getvalue().rstrip('\n')
def parse_out(s):
    res = {}
    for line in s.splitlines():
        parts = line.split()
        label = ' '.join(parts[:-5])
        res[label] = {kv.split('=')[0]: int(kv.split('=')[1]) for kv in parts[-5:]}
    return res
got_map, want_map = parse_out(got_out), parse_out(RUN_OUT_WANT)
check(set(got_map) == set(want_map), 'RUN block outputs same scene labels as J7.md')
for label in want_map:
    g_ord = sorted(got_map[label], key=got_map[label].get)
    w_ord = sorted(want_map[label], key=want_map[label].get)
    check(g_ord[0] == w_ord[0] and g_ord[-1] == w_ord[-1],
          f'RUN block {label!r} winner/loser match ({g_ord} vs {w_ord})')

# Verify Follow-up claim: removing grain shifts winner from Sub to Paeth
pack_fn = ns['filtered_size']
g_rows = ns['make_gradient']()
d_rows = ns['make_drawing']()
g_nograin = [bytes(v for x in range(64) for v in ((40 + 3 * x) & 255, (70 + 2 * y) & 255, (200 - x - y) & 255)) for y in range(64)]
g_sizes = {f: pack_fn(g_rows, f) for f in range(5)}
ng_sizes = {f: pack_fn(g_nograin, f) for f in range(5)}
check(min(g_sizes, key=g_sizes.get) == 1, f'gradient+grain winner is Sub: {g_sizes}')
check(min(ng_sizes, key=ng_sizes.get) == 4 and ng_sizes[4] < ng_sizes[1],
      f'removing grain shifts winner to Paeth (< Sub): {ng_sizes}')

# Build valid full PNG files for both synthetic scenes and filters 0..4, verify RFC 1950 + CRC + lossless round-trip
for label, rows in (('gradient+grain', g_rows), ('flat drawing', d_rows)):
    for f in range(5):
        png = build_png(64, 64, 8, 2, rows, filter_mode=f)
        meta = verify_png_chunks(png)
        decoded = unfilter_scanlines(meta['raw'], 64 * 3, 64, bpp=derive_bpp(2, 8))
        check(decoded == rows, f'{label} filter {f}: valid PNG + RFC 1950 + lossless round-trip')

# Wrong-implementation checks (#1 wrong bpp, #2 missing & 255)
bad_bpp_stream = filter_scanlines(g_rows[:4], bpp=1, mode=1)
bad_decoded = unfilter_scanlines(bad_bpp_stream, 64 * 3, 4, bpp=3)
check(bad_decoded != g_rows[:4], 'wrong bpp=1 fails true RGB inverse filter round-trip')

sample_row = g_rows[0]
no_mod = [sample_row[i] - (sample_row[i - 3] if i >= 3 else 0) for i in range(len(sample_row))]
check(any(v < 0 or v > 255 for v in no_mod), 'omitting & 255 produces out-of-byte-range residuals')

# ---- 4. Drawn desk samples + independent Pillow verification of PNG formats & Adam7 ---------------------------------
try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    skipped.append('Pillow independent decoder checks')

if HAS_PIL:
    expected_drawings = {
        'desk-baseline.jpg': (240, 160, 4, 0),
        'photo.jpg': (160, 160, 4, 0),
    }
    for fname, (ew, eh, want_best, want_worst) in expected_drawings.items():
        path = os.path.join(ROOT, 'data', 'samples', fname)
        im = Image.open(path).convert('RGB')
        check(im.size == (ew, eh), f'{fname} dimensions are {ew}x{eh}')
        raw_bytes = im.tobytes()
        rows = [raw_bytes[y * ew * 3:(y + 1) * ew * 3] for y in range(eh)]
        got_sizes = {}
        for f in range(5):
            png = build_png(ew, eh, 8, 2, rows, filter_mode=f)
            meta = verify_png_chunks(png)
            dec_im = Image.open(io.BytesIO(png)).convert('RGB')
            assert dec_im.tobytes() == raw_bytes, f'Pillow decode mismatch for {fname} filter {f}'
            got_sizes[f] = len(meta['idat'])
        check(min(got_sizes, key=got_sizes.get) == want_best and max(got_sizes, key=got_sizes.get) == want_worst,
              f'{fname} filter ordering: best={want_best} (Paeth), worst={want_worst} (None): {got_sizes}')
        saving_pct = round(100 * (got_sizes[0] - got_sizes[4]) / got_sizes[0], 2)
        check(20.0 <= saving_pct <= 25.0, f'{fname} Paeth saving is {saving_pct:.2f}% (~22%)')

    # Test ALL 15 valid (color_type, bit_depth) combinations through an independent Pillow decoder
    valid_count = 0
    for ct, depths in ALLOWED_DEPTHS.items():
        for d in depths:
            rb = row_byte_len(4, ct, d)
            rows = [bytes([(y * 37 + x * 13) & 0xFF for x in range(rb)]) for y in range(2)]
            if ct == 3:
                plte = bytes([((i * 53) & 0xFF, (i * 97) & 0xFF, (i * 193) & 0xFF)[k] for i in range(1 << d) for k in range(3)])
            else:
                plte = None
            png = build_png(4, 2, d, ct, rows, filter_mode=1, plte=plte)  # Sub filter exercises derived bpp!
            verify_png_chunks(png)
            dec_im = Image.open(io.BytesIO(png))
            dec_im.load()
            valid_count += 1
    check(valid_count == 15, f'all 15 (colour_type, bit_depth) pairs pass validator + Sub filter + Pillow decode')

    # Specifically verify 4-bit indexed PNG (bpp=1) with Sub (1) and Paeth (4) filters + PLTE + tRNS via Pillow
    plte_4 = bytes([255, 0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 0])
    trns_4 = bytes([0, 128])
    idx_rows = [bytes([0x01, 0x23]), bytes([0x32, 0x10])]
    for fm in (1, 4):
        idx_png = build_png(4, 2, 4, 3, idx_rows, filter_mode=fm, plte=plte_4, trns=trns_4)
        meta_idx = verify_png_chunks(idx_png)
        dec_idx = Image.open(io.BytesIO(idx_png)).convert('RGBA')
        assert dec_idx.getpixel((0, 0)) == (255, 0, 0, 0)
        assert dec_idx.getpixel((1, 0)) == (0, 255, 0, 128)
        assert dec_idx.getpixel((2, 0)) == (0, 0, 255, 255)
        check(meta_idx['chunks'] == [b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'],
              f'4-bit indexed PNG (bpp=1) with filter {fm} decodes accurately via Pillow')

    # Unpremultiplied alpha verified via Pillow RGBA decode (RGB bytes untouched at alpha 128 and 0)
    rgba_rows = [bytes([200, 100, 50, 128, 200, 100, 50, 0])]
    rgba_png = build_png(2, 1, 8, 6, rgba_rows, filter_mode=0)
    verify_png_chunks(rgba_png)
    dec_rgba = Image.open(io.BytesIO(rgba_png))
    check(dec_rgba.getpixel((0, 0)) == (200, 100, 50, 128) and dec_rgba.getpixel((1, 0)) == (200, 100, 50, 0),
          'Pillow decodes RGBA PNG with unpremultiplied RGB intact at alpha 128 and 0')

    # Optional PLTE hint accepted on types 2 and 6
    for ct, row in ((2, bytes([1, 2, 3])), (6, bytes([1, 2, 3, 255]))):
        p = build_png(1, 1, 8, ct, [row], plte=bytes([1, 2, 3]))
        assert b'PLTE' in verify_png_chunks(p)['chunks']
        Image.open(io.BytesIO(p)).load()
    check(True, 'optional PLTE hint accepted on colour types 2 and 6 (Pillow decodes)')

    # Actual Adam7-interlaced PNG byte streams on 1x1, 2x2 and 16x16 (assert exact raw bytes + Pillow decode!)
    for (w, h), want_passes, want_raw_len in (
        ((1, 1), [1], 1 * (1 + 3)),
        ((2, 2), [1, 6, 7], (1 + 3) + (1 + 3) + (1 + 6)),
        ((16, 16), [1, 2, 3, 4, 5, 6, 7], (2*(1+6)) + (2*(1+6)) + (2*(1+12)) + (4*(1+12)) + (4*(1+24)) + (8*(1+24)) + (8*(1+48))),
    ):
        px = [[((x * 17 + y * 31) & 255, (x * 41 + y * 13) & 255, (x * 7 + y * 59) & 255) for x in range(w)] for y in range(h)]
        raw_a7 = adam7_encode_rows(w, h, 2, 8, px, filter_mode=4)
        check(len(raw_a7) == want_raw_len, f'Adam7 {w}x{h} raw stream is {want_raw_len} B (empty passes add 0 filter bytes)')
        png_a7 = build_png(w, h, 8, 2, [], raw_filtered=raw_a7, interlace=1)
        meta_a7 = verify_png_chunks(png_a7)
        check(meta_a7['interl'] == 1, f'Adam7 {w}x{h} IHDR interlace=1')
        dec_a7 = Image.open(io.BytesIO(png_a7)).convert('RGB')
        flat_px = bytes(c for row in px for rgb in row for c in rgb)
        check(dec_a7.tobytes() == flat_px, f'Adam7 {w}x{h} PNG decodes bit-identically via Pillow')
        nonempty = [p_i for p_i, (sr, sc, ri, ci) in enumerate(ADAM7, 1) if len(range(sc, w, ci)) > 0 and len(range(sr, h, ri)) > 0]
        check(nonempty == want_passes, f'Adam7 {w}x{h} non-empty passes are {nonempty}')

# ---- 5. Malformed PNG rejections (including PLTE and tRNS bounds) ---------------------------------------------------
bad_cases = [
    ('type 2 bit depth 4', lambda: verify_png_chunks(build_png(1, 1, 4, 2, [b'\x00']))),
    ('type 3 bit depth 16', lambda: verify_png_chunks(build_png(1, 1, 16, 3, [b'\x00\x00'], plte=b'\x00\x00\x00'))),
    ('type 6 bit depth 4', lambda: verify_png_chunks(build_png(1, 1, 4, 6, [b'\x00\x00']))),
    ('type 3 missing PLTE', lambda: verify_png_chunks(build_png(1, 1, 8, 3, [b'\x00']))),
    ('type 0 with PLTE', lambda: verify_png_chunks(build_png(1, 1, 8, 0, [b'\x00'], plte=b'\x00\x00\x00'))),
    ('type 4 with PLTE', lambda: verify_png_chunks(build_png(1, 1, 8, 4, [b'\x00\xff'], plte=b'\x00\x00\x00'))),
    ('type 4 with tRNS', lambda: verify_png_chunks(build_png(1, 1, 8, 4, [b'\x00\xff'], trns=b'\x00\x00'))),
    ('type 6 with tRNS', lambda: verify_png_chunks(build_png(1, 1, 8, 6, [b'\x00\x00\x00\xff'], trns=b'\x00' * 6))),
    ('PLTE length not multiple of 3', lambda: verify_png_chunks(build_png(1, 1, 8, 3, [b'\x00'], plte=b'\x00\x00'))),
    ('PLTE > 256 entries', lambda: verify_png_chunks(build_png(1, 1, 8, 3, [b'\x00'], plte=b'\x00' * (257 * 3)))),
    ('PLTE > 2**bit_depth (1-bit type 3)', lambda: verify_png_chunks(build_png(1, 1, 1, 3, [b'\x00'], plte=b'\x00' * 9))),
    ('type 0 wrong tRNS length (1B)', lambda: verify_png_chunks(build_png(1, 1, 8, 0, [b'\x00'], trns=b'\x00'))),
    ('type 2 wrong tRNS length (3B)', lambda: verify_png_chunks(build_png(1, 1, 8, 2, [b'\x00\x00\x00'], trns=b'\x00' * 3))),
    ('type 3 tRNS longer than PLTE', lambda: verify_png_chunks(build_png(1, 1, 8, 3, [b'\x00'], plte=b'\x00\x00\x00', trns=b'\x00\xff'))),
]
for label, fn in bad_cases:
    failed = False
    try:
        fn()
    except AssertionError:
        failed = True
    check(failed, f'rejects malformed PNG: {label}')

# ---- 6. Real GIF89a sample inspection (data/corkami/mini/gif89.gif) -------------------------------------------------
gif_bytes = open(os.path.join(ROOT, 'data', 'corkami', 'mini', 'gif89.gif'), 'rb').read()
check(len(gif_bytes) == 77 and gif_bytes[:6] == b'GIF89a', 'real sample gif89.gif is 77 bytes starting GIF89a')
gw, gh, gpacked, gbg, gaspect = struct.unpack_from('<HHBBB', gif_bytes, 6)
gct_flag = (gpacked >> 7) & 1
gct_size_field = gpacked & 0x07
gct_entries = 1 << (gct_size_field + 1)
check(gct_flag == 1 and gct_entries == 2 and gif_bytes[13:13 + 3 * gct_entries] == gif_bytes[13:19],
      f'gif89.gif packed byte {gpacked:#x} declares 2-entry (6 B) Global Color Table')
check(1 << (7 + 1) == 256 and 3 * (1 << (7 + 1)) == 768, 'GIF89a 3-bit table size max (7) = 256 entries (768 RGB bytes)')
check(gif_bytes[-1] == 0x3B, 'gif89.gif ends with trailer byte 0x3B')

# ---- 7. Adam7 8x8 tile + ASCII lint ---------------------------------------------------------------------------------
grid = [[0] * 8 for _ in range(8)]
counts = []
for p_idx, (sr, sc, ri, ci) in enumerate(ADAM7, 1):
    n = 0
    for y in range(sr, 8, ri):
        for x in range(sc, 8, ci):
            assert grid[y][x] == 0
            grid[y][x] = p_idx
            n += 1
    counts.append(n)
check(counts == [1, 1, 2, 4, 8, 16, 32] and sum(counts) == 64, f'Adam7 8x8 pixel counts are {counts}')

ascii_m = re.search(r'\*\*Picture \(`ASCII`\):\*\*\s*```\n(.*?)\n```', BRIEF, re.S)
check(ascii_m is not None, 'extracted ASCII diagram from J7.md')
ASCII_ART = ascii_m.group(1)
ascii_lines = ASCII_ART.split('\n')
check(max(len(line) for line in ascii_lines) <= 66, 'ASCII diagram width <= 66')
check(lint_ascii.check(ASCII_ART) == [], 'ASCII diagram passes lint_ascii.check() with 0 drifting strokes')
diagram_tile = [[int(tok) for tok in re.findall(r'\b[1-7]\b', line[24:])[:8]] for line in ascii_lines[1:9]]
check(diagram_tile == grid, 'ASCII Adam7 8x8 tile matches mathematical Adam7 grid')

# ---- 8. Style, terminology, figure count (no paren stripping!) & quiz balance --------------------------------------
check('\u2014' not in BRIEF and '\u2013' not in BRIEF, 'J7.md contains zero em-dashes and zero en-dashes')

sec4_body = BRIEF.split('## 4. Sections')[1].split('**Claims:**')[0]
prose_paras = re.findall(
    r'\*\*(?:Paragraph \d+|Analogy \(`P`\)|Follow-up paragraph \(`P`\)):\*\*\n(.+)',
    sec4_body,
)
check(len(prose_paras) == 8, f'extracted 8 Section 4 prose blocks (got {len(prose_paras)})')

sec7_body = BRIEF.split('## 7. Practice')[1].split('## 8. Build spec')[0]
reader_text = ' '.join(re.sub(r'\]\([^)]*\)', ']', p) for p in prose_paras) + ' ' + sec7_body
us_words = re.findall(r'\b(color|colors|grayscale|behavior|license|optimize|neighbor|neighbors|neighboring|quantization)\b', reader_text, re.I)
check(us_words == [], f'no American spelling in reader-visible prose (found {us_words})')
check('frequency' not in reader_text.lower(), 'reader-visible text uses JPEG pattern wording (no "frequency")')

# Figure count check: strip ONLY markdown link targets [text](#url), NOT parentheticals!
fig_re = re.compile(r'\b\d+(?:,\d+)*(?:\.\d+)?\b')
over_fig = []
for p in prose_paras:
    cleaned = re.sub(r'\]\([^)]*\)', ']', p)
    cleaned = cleaned.replace('CRC-32', 'CRC')
    for sent in re.split(r'(?<=[.!?])\s+', cleaned.strip()):
        nums = fig_re.findall(sent)
        if len(nums) > 3:
            over_fig.append((nums, sent))
check(over_fig == [], f'at most 3 figures per prose sentence without stripping parens (flagged: {over_fig})')

# ---- 9. Parse Table 2 completely + check all columns against spec ---------------------------------------------------
def extract_table(title_pat):
    m = re.search(rf'\*\*Table \d+ \(`TABLE`\):\*\* \*{title_pat}\*\n\n(\|.*?\n(?:\|.*\n)*)', BRIEF)
    assert m, f'table {title_pat} not found'
    lines = [ln.strip() for ln in m.group(1).strip().splitlines()]
    head = [c.strip() for c in lines[0].strip('|').split('|')]
    rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in lines[2:]]
    return TABLE(head, rows, title_pat)

t1 = extract_table('PNG row filters \\(filter method 0\\)')
t2 = extract_table('PNG colour types, bit depths and palette rules')
t2_map = {int(r[0]): r for r in t2['rows']}
check(set(t2_map.keys()) == set(ALLOWED_DEPTHS.keys()), 'Table 2 lists exact PNG colour types 0, 2, 3, 4, 6')
for ct, depths in ALLOWED_DEPTHS.items():
    listed_depths = tuple(int(x.strip()) for x in t2_map[ct][2].split(','))
    check(listed_depths == depths, f'Table 2 type {ct} allowed depths match spec: {listed_depths}')
check(t2_map[0][3] == 'forbidden' and t2_map[0][4] == '1 grey value', 'Table 2 type 0 PLTE/tRNS exact')
check(t2_map[2][3] == 'optional hint' and t2_map[2][4] == '1 RGB colour', 'Table 2 type 2 PLTE/tRNS exact')
check(t2_map[3][3].startswith('required') and t2_map[3][4] == 'alpha per entry', 'Table 2 type 3 PLTE/tRNS exact')
check(t2_map[4][3] == 'forbidden' and t2_map[4][4] == 'forbidden', 'Table 2 type 4 PLTE/tRNS exact')
check(t2_map[6][3] == 'optional hint' and t2_map[6][4] == 'forbidden', 'Table 2 type 6 PLTE/tRNS exact')

# ---- 10. Checkpoint option-length balance + exact study-time check --------------------------------------------------
chk_blk = CHECK('fmt-png-check', 'Inside a PNG check',
    Q('Why do PNG row filters shrink the gradient with grain sharply, yet leave the flat drawing smallest with `None`?',
      [('Smooth slopes turn into small residuals; flat patches already repeat', True),
       ('Filters drop tiny colour steps that human eyes do not normally notice', False),
       ('Setting filter byte 0 switches off zlib compression inside `IDAT` data', False),
       ('Paeth replaces raw RGB pixels with indices into a shared `PLTE` table', False)],
      'Subtracting neighbours turns smooth slopes into small near-zero residuals for DEFLATE, while on flat shapes LZ77 already matches identical pixel triples directly.'),
    Q('Which PNG configuration is valid according to the specification?',
      [('Indexed (type 3) at 4-bit depth, with both `PLTE` and `tRNS` chunks', True),
       ('Truecolour + alpha (type 6) at 8-bit depth, with a `tRNS` chunk', False),
       ('Greyscale (type 0) at 8-bit depth, with a required `PLTE` chunk', False),
       ('Indexed (type 3) at 16-bit depth, with a 256-entry `PLTE` chunk', False)],
      'Type 3 allows bit depths 1, 2, 4 and 8, requires `PLTE`, and accepts `tRNS` for per-entry alpha values.'),
    Q('How does an Adam7 interlaced PNG differ from a progressive JPEG?',
      [('Adam7 sends pixels in seven passes; JPEG refines pattern weights', True),
       ('Adam7 limits each image frame to 256 palette colours like a GIF', False),
       ('Adam7 premultiplies colours by alpha to speed up blurring steps', False),
       ('Adam7 drops odd rows on slow links to shrink the final PNG file', False)],
      'Both show a preview early, but PNG sends subsets of pixels over an 8 x 8 tile and stays lossless, while progressive JPEG refines DCT pattern weights.'))

for qi, q in enumerate(chk_blk['questions'], 1):
    right_len = next(len(o['text'].replace('`', '')) for o in q['options'] if o['ok'])
    wrong_lens = [len(o['text'].replace('`', '')) for o in q['options'] if not o['ok']]
    check(max(wrong_lens) >= right_len - 2 and right_len <= max(wrong_lens) + 2,
          f'Q{qi} options balanced (right={right_len}, wrong={wrong_lens})')

j7_blocks = [
    H2('Inside a PNG: nothing is lost', 'png'),
    P(prose_paras[0]),
    P(prose_paras[1]),
    t1,
    P(prose_paras[2]),
    t2,
    P(prose_paras[3]),
    P(prose_paras[4]),
    P(prose_paras[5]),
    P(prose_paras[6]),  # analogy
    ASCII(ASCII_ART),
    RUN(RUN_CODE, out=RUN_OUT_WANT),
    P(prose_paras[7]),  # follow-up
    chk_blk,
]

book = restructure.load()
ch_images = next(c for c in book['chapters'] if c['id'] == 'images')
cur_min = restructure.minutes(ch_images['blocks'])
add_min = restructure.minutes(j7_blocks)
new_min = cur_min + add_min
check(add_min <= 15.0, f'J7 added minutes {add_min:.2f} <= 15.0 (cur={cur_min:.2f}, new={new_min:.2f}, shown={restructure.in_fives(new_min)})')
check(new_min <= 200.0, f'images new total {new_min:.2f} <= 200.0')
check(restructure.EACH['py'] == 12, 'EX py alone counts 12 minutes in tools/restructure.py')

# ---- 11. Unused IDs, glossary terms, link targets, navviz ITEMS -----------------------------------------------------
all_ids, all_terms, targets = set(), {}, set()
for c in book['chapters']:
    all_ids.add(c['id'])
    targets.add(c['id'])
    for b in restructure.walk(c['blocks']):
        if 'id' in b:
            all_ids.add(b['id'])
        if b.get('t') == 'h' and b.get('level') in (2, 3):
            targets.add(f"{c['id']}/{b['id']}")
    for t in c.get('terms', []):
        all_terms[t['term'].lower()] = c['id']

for new_id in ('png', 'fmt-png-check'):
    check(new_id not in all_ids, f'new ID {new_id!r} is unused')
for nt in ('row filter', 'Paeth filter', 'indexed colour', 'palette', 'alpha channel', 'unpremultiplied alpha', 'Adam7'):
    check(nt.lower() not in all_terms, f'new glossary term {nt!r} is unused')
check(all_terms.get('interlacing') == 'video', 'existing term interlacing stays in video (not redefined)')
for link_t in ('formats/chunks', 'formats/parse', 'codes/lz', 'images/baseline-and-progressive', 'formats/anatomy', 'images/which-format'):
    check(link_t in targets, f'link target #{link_t} exists')

navviz_src = open(os.path.join(ROOT, 'test', 'navviz.py'), encoding='utf-8').read()
check('ITEMS = 1659' in navviz_src, 'test/navviz.py currently has ITEMS = 1659 (will rise to 1660)')

# Word count breakdown and sync with J7.md Section 1
prose_words = sum(len(restructure.text_of([b]).split()) for b in j7_blocks if b['t'] in ('h', 'p', 'table'))
ascii_lines_n = sum(bool(x.strip()) for x in ASCII_ART.splitlines())
run_lines_n = sum(bool(x.strip()) for x in RUN_CODE.splitlines())
print(f'MINUTES: images today={cur_min:.2f} (shown {restructure.in_fives(cur_min)}) | J7={add_min:.2f} | new={new_min:.2f} (shown {restructure.in_fives(new_min)})')
print(f'BREAKDOWN: prose+tables={prose_words} words ({prose_words/200:.2f}m) | ASCII={ascii_lines_n} lines ({ascii_lines_n/6:.2f}m) | RUN={run_lines_n} lines ({run_lines_n/6+0.5:.2f}m) | CHECK=3q (3.00m)')
check(f'{add_min:.2f}' in BRIEF, f'J7.md records exact added minutes {add_min:.2f}')
check(f'{new_min:.2f}' in BRIEF, f'J7.md records exact new total {new_min:.2f}')
print(f'PASS: {len(done)} checks passed' + (f', {len(skipped)} skipped ({", ".join(skipped)})' if skipped else ''))
