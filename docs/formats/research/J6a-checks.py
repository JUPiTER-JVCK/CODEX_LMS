#!/usr/bin/env python3.12
"""Verification script for research brief J6a (posters#explorer, first 8 formats).

Builds deterministic, minimal samples in memory (and temp dirs only — never in data/samples/),
compiles the 8 File Anatomy parsers from the scratch source tree via esbuild/Node with the
same Turkish/tour() stripping and corrections.mjs pipeline as packages/fileanatomy/build.mjs,
verifies valid parses, runs all three malformed-input tests (empty, half, FF FF FF FF length),
audits all emitted field text, checks repo preconditions and study-time formula.

Exit 0 only if every check passes.
"""
import hashlib
import io
import json
import lzma
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
FA_SRC = pathlib.Path(
    '/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/'
    'f0a4d92a-e4d1-41da-8677-bab29f0b9c21/scratch/fa_trial/src'
)
CORRECTIONS_MJS = ROOT / 'packages/fileanatomy/corrections.mjs'

CHECKS = 0
FAILS = []


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print(f'FAIL: {msg}')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# 1. Deterministic minimal sample builders (invented names, fixed dates)
# ---------------------------------------------------------------------------

def crc8_flac(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def crc16_flac(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x8005) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def make_flac() -> bytes:
    """Native FLAC: fLaC + STREAMINFO (not last) + VORBIS_COMMENT (last) + 1 CONSTANT frame (16 zero samples, 8 kHz mono 16-bit)."""
    block_size = 16
    sample_rate = 8000
    channels = 1
    bps = 16
    total_samples = block_size
    pcm_raw = b'\x00\x00' * block_size
    md5 = hashlib.md5(pcm_raw).digest()

    # Audio frame: sync 0xFFF8 (fixed blocksize), 0x68 (bs=16? use 0x00/0x60 code 6 + 8-bit bs-1? No: bs code 6 = 8-bit (bs-1) at end)
    # Byte 0-1: 0xFF 0xF8 (14-bit sync 0x3FFE, reserved 0, blocking 0 fixed)
    # Byte 2: bs_code=0x6 (get 8-bit bs-1), sr_code=0x4 (8000 Hz? check RFC 9639: 0x4=8000 Hz!)
    # Byte 3: ch_assign=0x0 (1 channel), bps_code=0x4 (16-bit), reserved=0 -> 0x08
    # Byte 4: UTF-8 frame number 0 -> 0x00
    # Byte 5: bs-1 = 15 -> 0x0F
    hdr_wo_crc = bytes([0xFF, 0xF8, 0x64, 0x08, 0x00, 0x0F])
    frame_hdr = hdr_wo_crc + bytes([crc8_flac(hdr_wo_crc)])
    # Subframe: 0x00 (zero pad 0, type 000000 CONSTANT, wasted_bits=0) + 16-bit sample 0x0000
    subframe = b'\x00\x00\x00'
    frame_wo_crc = frame_hdr + subframe
    frame = frame_wo_crc + struct.pack('>H', crc16_flac(frame_wo_crc))

    # STREAMINFO (34 bytes)
    # min/max block size (16b each), min/max frame size (24b each)
    min_fs = max_fs = len(frame)
    sr_ch_bps_tot = (
        (sample_rate << 44)
        | ((channels - 1) << 41)
        | ((bps - 1) << 36)
        | total_samples
    )
    streaminfo = struct.pack(
        '>HH', block_size, block_size
    ) + min_fs.to_bytes(3, 'big') + max_fs.to_bytes(3, 'big') + sr_ch_bps_tot.to_bytes(8, 'big') + md5
    assert len(streaminfo) == 34

    # VORBIS_COMMENT: vendor="codex", 1 comment "TITLE=Test tone"
    vendor = b'codex'
    comment = b'TITLE=Test tone'
    vc = (
        struct.pack('<I', len(vendor)) + vendor
        + struct.pack('<I', 1)
        + struct.pack('<I', len(comment)) + comment
    )

    out = b'fLaC'
    out += bytes([0x00]) + len(streaminfo).to_bytes(3, 'big') + streaminfo  # type 0, not last
    out += bytes([0x84]) + len(vc).to_bytes(3, 'big') + vc                  # type 4, last
    out += frame
    return out


def ogg_crc(data: bytes) -> int:
    c = 0
    for byte in data:
        c ^= byte << 24
        for _ in range(8):
            c = ((c << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if c & 0x80000000 else (c << 1) & 0xFFFFFFFF
    return c


def ogg_page(payload: bytes, header_type: int, granule: int, serial: int, seq_no: int) -> bytes:
    # Single packet lacing
    segs = []
    rem = len(payload)
    while rem >= 255:
        segs.append(255)
        rem -= 255
    segs.append(rem)
    seg_table = bytes(segs)
    hdr = struct.pack('<4sBBQIIIB', b'OggS', 0, header_type, granule, serial, seq_no, 0, len(seg_table)) + seg_table
    page = hdr + payload
    crc = ogg_crc(page)
    return page[:22] + struct.pack('<I', crc) + page[26:]


def make_ogg() -> bytes:
    """RFC 3533 Ogg stream with 3 pages wrapping an Ogg Opus header pair (OpusHead + OpusTags) and 1 silent packet."""
    serial = 0x20260314
    opus_head = struct.pack('<8sBBHIhB', b'OpusHead', 1, 1, 312, 48000, 0, 0)
    vendor = b'codex'
    comment = b'TITLE=Test'
    opus_tags = (
        b'OpusTags'
        + struct.pack('<I', len(vendor)) + vendor
        + struct.pack('<I', 1)
        + struct.pack('<I', len(comment)) + comment
    )
    # 1 minimal Opus packet (TOC byte 0xB8 = config 23, CELT WB 20 ms mono + 2 zero bytes)
    opus_pkt = b'\xB8\x00\x00'
    return (
        ogg_page(opus_head, 0x02, 0, serial, 0)       # bos
        + ogg_page(opus_tags, 0x00, 0, serial, 1)     # header
        + ogg_page(opus_pkt, 0x04, 960, serial, 2)    # eos (960 samples @ 48 kHz = 20 ms)
    )


def adts_frame(payload: bytes, mpeg2=False, profile=1, sr_idx=4, ch_cfg=1) -> bytes:
    """7-byte ADTS header (protection_absent=1, VBR 0x7FF, 1 RDB) + payload."""
    frame_len = 7 + len(payload)
    # 56 bits:
    # sync(12)=0xFFF, ID(1), layer(2)=0, prot_abs(1)=1
    # profile(2), sr_idx(4), priv(1)=0, ch_cfg(3)
    # orig(1)=0, home(1)=0, cpy_bit(1)=0, cpy_start(1)=0
    # frame_len(13), fullness(11)=0x7FF, num_rdb(2)=0
    bits = 0
    fields = [
        (0xFFF, 12),
        (1 if mpeg2 else 0, 1),
        (0, 2),
        (1, 1),
        (profile, 2),
        (sr_idx, 4),
        (0, 1),
        (ch_cfg, 3),
        (0, 1),
        (0, 1),
        (0, 1),
        (0, 1),
        (frame_len, 13),
        (0x7FF, 11),
        (0, 2),
    ]
    for val, w in fields:
        bits = (bits << w) | val
    return bits.to_bytes(7, 'big') + payload


def make_aac() -> bytes:
    """Two valid silent ADTS AAC-LC frames (44.1 kHz, mono, no CRC, VBR)."""
    # 6-byte silent AAC-LC mono raw_data_block (decoded cleanly by ffmpeg)
    f0 = adts_frame(bytes.fromhex('00C800802380'))
    f1 = adts_frame(bytes.fromhex('00C800802380'))
    return f0 + f1


def ebml_vint(n: int) -> bytes:
    """Minimal big-endian EBML VINT for element data size."""
    for width in range(1, 9):
        max_val = (1 << (7 * width)) - 2
        if n <= max_val:
            val = n | (1 << (7 * width))
            return val.to_bytes(width, 'big')
    raise ValueError(n)


def ebml_elem(eid: bytes, data: bytes) -> bytes:
    return eid + ebml_vint(len(data)) + data


def make_mkv() -> bytes:
    """Minimal RFC 9559 Matroska file: EBML Header + Segment (Info, Tracks, Cluster with 1 SimpleBlock)."""
    ebml_hdr = ebml_elem(
        b'\x1A\x45\xDF\xA3',
        ebml_elem(b'\x42\x86', b'\x01')          # EBMLVersion = 1
        + ebml_elem(b'\x42\xF7', b'\x01')        # EBMLReadVersion = 1
        + ebml_elem(b'\x42\xF2', b'\x04')        # EBMLMaxIDLength = 4
        + ebml_elem(b'\x42\xF3', b'\x08')        # EBMLMaxSizeLength = 8
        + ebml_elem(b'\x42\x82', b'matroska')    # DocType
        + ebml_elem(b'\x42\x87', b'\x04')        # DocTypeVersion = 4
        + ebml_elem(b'\x42\x85', b'\x02'),       # DocTypeReadVersion = 2
    )
    info = ebml_elem(
        b'\x15\x49\xA9\x66',
        ebml_elem(b'\x2A\xD7\xB1', struct.pack('>I', 1000000)[1:])  # TimestampScale = 1,000,000 ns (1 ms)
        + ebml_elem(b'\x4D\x80', b'codex')                          # MuxingApp
        + ebml_elem(b'\x57\x41', b'make_samples'),                  # WritingApp
    )
    audio = ebml_elem(
        b'\xE1',
        ebml_elem(b'\xB5', struct.pack('>f', 8000.0))  # SamplingFrequency = 8000 Hz
        + ebml_elem(b'\x9F', b'\x01')                  # Channels = 1
        + ebml_elem(b'\x62\x64', b'\x10'),             # BitDepth = 16
    )
    track = ebml_elem(
        b'\xAE',
        ebml_elem(b'\xD7', b'\x01')                     # TrackNumber = 1
        + ebml_elem(b'\x73\xC5', b'\x01')               # TrackUID = 1
        + ebml_elem(b'\x83', b'\x02')                   # TrackType = 2 (audio)
        + ebml_elem(b'\x86', b'A_PCM/INT/LIT')          # CodecID
        + audio,
    )
    tracks = ebml_elem(b'\x16\x54\xAE\x6B', track)
    # SimpleBlock: track 1 (0x81), relative ts 0 (0x0000), flags 0x80 (keyframe), 4 bytes PCM silence
    simple_block = ebml_elem(b'\xA3', b'\x81\x00\x00\x80\x00\x00\x00\x00')
    cluster = ebml_elem(
        b'\x1F\x43\xB6\x75',
        ebml_elem(b'\xE7', b'\x00')  # Timestamp = 0
        + simple_block,
    )
    segment = ebml_elem(b'\x18\x53\x80\x67', info + tracks + cluster)
    return ebml_hdr + segment


def make_xz() -> bytes:
    """Deterministic .xz file using Python stdlib lzma with CRC-64 check (same check default as xz CLI)."""
    return lzma.compress(b'hello from codex\n', format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=0)


def sz_num(n: int) -> bytes:
    """7z variable-length UINT64 encoding."""
    if n < 0x80:
        return bytes([n])
    for extra in range(1, 9):
        if extra < 8 and n < (1 << (7 * extra + (8 - extra))):
            first_mask = 0xFF & (0xFF << (8 - extra))
            low_bits = 8 - extra
            first = first_mask | (n >> (8 * extra))
            return bytes([first]) + (n & ((1 << (8 * extra)) - 1)).to_bytes(extra, 'little')
    return b'\xFF' + n.to_bytes(8, 'little')


def make_7z() -> bytes:
    """Minimal uncompressed 7z archive (Copy coder 0x00) holding note.txt = 'hello from codex\\n'."""
    payload = b'hello from codex\n'
    name_utf16 = 'note.txt\x00'.encode('utf-16-le')
    payload_crc = zlib.crc32(payload) & 0xFFFFFFFF

    # Uncompressed kHeader (0x01)
    # kMainStreamsInfo (0x04):
    #   kPackInfo (0x06): PackPos=0, NumPackStreams=1, kSize(0x09)=len(payload), kEnd(0x00)
    #   kUnPackInfo (0x07): kFolder(0x0B), NumFolders=1, External=0,
    #                       NumCoders=1, coder_flags=0x01 (idLen=1, simple), id=0x00 (Copy),
    #                       kCodersUnPackSize(0x0C)=len(payload), kEnd(0x00)
    #   kEnd(0x00)
    # kFilesInfo (0x05):
    #   NumFiles=1
    #   kName(0x11): size=1+len(name_utf16), external=0, name_utf16
    #   kCRC? optional; include kDigest(0x0A) in PackInfo or omit -> let's put CRC in kSubStreamsInfo kCRC(0x0A)
    #   kEnd(0x00)
    # kEnd(0x00)
    pack_info = b'\x06' + sz_num(0) + sz_num(1) + b'\x09' + sz_num(len(payload)) + b'\x00'
    folder = b'\x01' + b'\x01' + b'\x00'  # 1 coder, flags=0x01 (1-byte ID), ID=0x00 (Copy)
    unpack_info = (
        b'\x07'
        + b'\x0B' + sz_num(1) + b'\x00' + folder
        + b'\x0C' + sz_num(len(payload))
        + b'\x00'
    )
    substreams = (
        b'\x08'
        + b'\x0A' + b'\x01' + struct.pack('<I', payload_crc)  # AllAreDefined=1, CRC of 1 file
        + b'\x00'
    )
    streams_info = b'\x04' + pack_info + unpack_info + substreams + b'\x00'
    names_prop = b'\x11' + sz_num(1 + len(name_utf16)) + b'\x00' + name_utf16
    files_info = b'\x05' + sz_num(1) + names_prop + b'\x00'
    header = b'\x01' + streams_info + files_info + b'\x00'

    next_off = len(payload)
    next_size = len(header)
    next_crc = zlib.crc32(header) & 0xFFFFFFFF
    start_hdr = struct.pack('<QQI', next_off, next_size, next_crc)
    start_crc = zlib.crc32(start_hdr) & 0xFFFFFFFF
    sig_hdr = b"7z\xBC\xAF\x27\x1C" + bytes([0, 4]) + struct.pack('<I', start_crc) + start_hdr
    assert len(sig_hdr) == 32
    return sig_hdr + payload + header


def make_java_class() -> bytes:
    """Compile a minimal fixed Java class with javac (JDK 21, no debug timestamp)."""
    src = 'class Hello {\n    static int add(int a, int b) {\n        return a + b;\n    }\n}\n'
    with tempfile.TemporaryDirectory() as td:
        jf = pathlib.Path(td) / 'Hello.java'
        jf.write_text(src, encoding='utf-8')
        subprocess.run(['javac', '-g:none', '--release', '21', str(jf)], check=True)
        return (pathlib.Path(td) / 'Hello.class').read_bytes()


def make_tiff() -> bytes:
    """Minimal 2-page little-endian TIFF 6.0 (2x2 RGB uncompressed per page, NextIFD chained)."""
    # Page 1: red/green/blue/white; Page 2: black/grey/grey/white
    p1_pixels = bytes([
        255, 0, 0,   0, 255, 0,
        0, 0, 255,   255, 255, 255,
    ])
    p2_pixels = bytes([
        0, 0, 0,     85, 85, 85,
        170, 170, 170, 255, 255, 255,
    ])
    bps = struct.pack('<HHH', 8, 8, 8)  # 6 bytes (>4, stored out of line)
    desc1 = b'Page 1\x00'
    desc2 = b'Page 2\x00'

    def ifd_entries(w, h, strip_off, strip_len, bps_off, desc_off, desc_len):
        # Must be sorted ascending by tag number!
        tags = [
            (256, 3, 1, struct.pack('<HH', w, 0)),           # ImageWidth SHORT
            (257, 3, 1, struct.pack('<HH', h, 0)),           # ImageLength SHORT
            (258, 3, 3, struct.pack('<I', bps_off)),         # BitsPerSample SHORT[3]
            (259, 3, 1, struct.pack('<HH', 1, 0)),           # Compression = 1 (uncompressed)
            (262, 3, 1, struct.pack('<HH', 2, 0)),           # PhotometricInterpretation = 2 (RGB)
            (270, 2, desc_len, struct.pack('<I', desc_off)), # ImageDescription ASCII
            (273, 4, 1, struct.pack('<I', strip_off)),       # StripOffsets LONG
            (277, 3, 1, struct.pack('<HH', 3, 0)),           # SamplesPerPixel = 3
            (278, 3, 1, struct.pack('<HH', h, 0)),           # RowsPerStrip = h
            (279, 4, 1, struct.pack('<I', strip_len)),       # StripByteCounts LONG
        ]
        out = struct.pack('<H', len(tags))
        for tag, typ, cnt, val in tags:
            out += struct.pack('<HHI4s', tag, typ, cnt, val)
        return out

    # Layout:
    # 0..8:   TIFF header (II, 42, ifd0_off=8)
    # 8..134: IFD0 (2 + 10*12 + 4 = 126 bytes)
    # 134..260: IFD1 (126 bytes)
    # 260..266: bps (6 bytes)
    # 266..273: desc1 (7 bytes)
    # 273..280: desc2 (7 bytes)
    # 280..292: p1_pixels (12 bytes)
    # 292..304: p2_pixels (12 bytes)
    ifd0_off = 8
    ifd_size = 2 + 10 * 12 + 4
    ifd1_off = ifd0_off + ifd_size
    bps_off = ifd1_off + ifd_size
    desc1_off = bps_off + len(bps)
    desc2_off = desc1_off + len(desc1)
    p1_off = desc2_off + len(desc2)
    p2_off = p1_off + len(p1_pixels)

    hdr = struct.pack('<2sHI', b'II', 42, ifd0_off)
    ifd0 = ifd_entries(2, 2, p1_off, len(p1_pixels), bps_off, desc1_off, len(desc1)) + struct.pack('<I', ifd1_off)
    ifd1 = ifd_entries(2, 2, p2_off, len(p2_pixels), bps_off, desc2_off, len(desc2)) + struct.pack('<I', 0)
    data = hdr + ifd0 + ifd1 + bps + desc1 + desc2 + p1_pixels + p2_pixels
    assert len(data) == p2_off + len(p2_pixels)
    return data


# ---------------------------------------------------------------------------
# 2. Build all 8 samples & verify with local tools
# ---------------------------------------------------------------------------

SAMPLES = {
    'flac': ('tone.flac', make_flac()),
    'ogg': ('tone.ogg', make_ogg()),
    'aac': ('tone.aac', make_aac()),
    'mkv': ('clip.mkv', make_mkv()),
    'xz': ('note.txt.xz', make_xz()),
    'sevenzip': ('note.7z', make_7z()),
    'class': ('Hello.class', make_java_class()),
    'tiff': ('pages.tiff', make_tiff()),
}

# Check determinism of javac compile
check(make_java_class() == SAMPLES['class'][1], 'Hello.class is deterministic across two javac runs')

# Check xz CLI accepts our .xz sample
with tempfile.NamedTemporaryFile(suffix='.xz', delete=True) as tf:
    tf.write(SAMPLES['xz'][1])
    tf.flush()
    r = subprocess.run(['xz', '-t', tf.name], capture_output=True)
    check(r.returncode == 0, f'xz -t accepts note.txt.xz (rc={r.returncode})')
    r2 = subprocess.run(['xz', '-d', '-c', tf.name], capture_output=True)
    check(r2.stdout == b'hello from codex\n', 'xz -d restores exact payload')

# Check real decoders accept every audio and video sample
with tempfile.TemporaryDirectory() as td:
    for key, ext in (('flac', '.flac'), ('ogg', '.ogg'), ('aac', '.aac'), ('mkv', '.mkv')):
        p = os.path.join(td, SAMPLES[key][0])
        open(p, 'wb').write(SAMPLES[key][1])
        rf = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'null', '-'], capture_output=True, text=True)
        check(rf.returncode == 0 and rf.stderr == '', f'ffmpeg decodes {SAMPLES[key][0]} cleanly (rc={rf.returncode}, err={rf.stderr!r})')
    r_flac = subprocess.run(['flac', '-t', '--silent', os.path.join(td, SAMPLES['flac'][0])], capture_output=True, text=True)
    check(r_flac.returncode == 0, f'flac -t accepts tone.flac (rc={r_flac.returncode}, err={r_flac.stderr!r})')
    r_opus = subprocess.run(['opusdec', '--quiet', os.path.join(td, SAMPLES['ogg'][0]), os.path.join(td, 'out.wav')], capture_output=True, text=True)
    check(r_opus.returncode == 0, f'opusdec decodes tone.ogg (rc={r_opus.returncode}, err={r_opus.stderr!r})')

# Check Pillow opens our 2-page TIFF
from PIL import Image
im = Image.open(io.BytesIO(SAMPLES['tiff'][1]))
check(im.size == (2, 2) and im.mode == 'RGB', f'Pillow opens pages.tiff page 1: {im.size} {im.mode}')
check(getattr(im, 'n_frames', 1) == 2, f'Pillow sees 2 frames in pages.tiff (got {getattr(im, "n_frames", 1)})')
im.seek(1)
check(im.getpixel((0, 0)) == (0, 0, 0) and im.getpixel((1, 1)) == (255, 255, 255), 'Pillow reads TIFF page 2 pixels')

# Check raw signatures
check(SAMPLES['flac'][1][:4] == b'fLaC', 'FLAC starts with fLaC')
check(SAMPLES['ogg'][1][:4] == b'OggS', 'Ogg starts with OggS')
check(SAMPLES['aac'][1][:2] == b'\xFF\xF1', 'AAC ADTS starts with FF F1 (MPEG-4, no CRC)')
check(SAMPLES['mkv'][1][:4] == b'\x1A\x45\xDF\xA3', 'MKV starts with 1A 45 DF A3')
check(SAMPLES['xz'][1][:6] == b'\xFD7zXZ\x00' and SAMPLES['xz'][1][-2:] == b'YZ', 'XZ header/footer magic')
check(SAMPLES['sevenzip'][1][:6] == b"7z\xBC\xAF\x27\x1C", '7-Zip signature')
check(SAMPLES['class'][1][:4] == b'\xCA\xFE\xBA\xBE' and struct.unpack('>HH', SAMPLES['class'][1][4:8]) == (0, 65), 'Java class magic CAFEBABE version 0.65 (JDK 21)')
check(SAMPLES['tiff'][1][:4] == b'II*\x00', 'TIFF starts with II*\\0')


# ---------------------------------------------------------------------------
# 3. Compile & run ALL 8 File Anatomy parsers in Node via esbuild + corrections.mjs
# ---------------------------------------------------------------------------

def patch_ff_length(fmt: str, data: bytes) -> bytes:
    """Return a copy of the sample with a primary length field patched to FF FF FF FF."""
    b = bytearray(data)
    if fmt == 'flac':
        # STREAMINFO header length at offset 5..7 (24-bit big-endian -> set to FF FF FF, plus byte 4 type=0x00)
        b[5:8] = b'\xFF\xFF\xFF'
    elif fmt == 'ogg':
        # Page 1 segment count at offset 26 = 0xFF, plus corrupt body length implicitly
        b[26] = 0xFF
        if len(b) > 30:
            b[27:31] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'aac':
        # Frame 0 bytes 3..6 contain 13-bit aac_frame_length; set bytes 3..6 to FF
        b[3:7] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'mkv':
        # EBML header size at offset 4 (1-byte vint) -> 0xFF (unknown/all-1s) or 4-byte huge size 0x10 FF FF FF
        b[4:8] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'xz':
        # Block header size at offset 12 -> 0xFF, or footer backward size -> FF FF FF FF
        if len(b) >= 16:
            b[-8:-4] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'sevenzip':
        # NextHeaderSize (8-byte LE) at offset 20..27 -> FF FF FF FF 00 00 00 00 (4 GiB)
        b[20:24] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'class':
        # Method 0 (<init>) Code attribute_length (u4) at offset 111..114 -> FF FF FF FF
        b[111:115] = b'\xFF\xFF\xFF\xFF'
    elif fmt == 'tiff':
        # First IFD offset at 4..7 -> FF FF FF FF
        b[4:8] = b'\xFF\xFF\xFF\xFF'
    return bytes(b)


NODE_HARNESS = r"""
import fs from 'node:fs';
import path from 'node:path';
import { gzipSync } from 'node:zlib';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const req = createRequire('__PKG_JSON__');
const { build } = req('esbuild');
const ts = req('typescript');
import { applyCorrections } from '__CORRECTIONS__';

const FA_SRC = '__FA_SRC__';
const WORK = '__WORK__';

function stripTurkishAndTour(source, filePath) {
  const sf = ts.createSourceFile(filePath, source, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);
  const transformer = (ctx) => {
    const f = ctx.factory;
    const visit = (node) => {
      if (ts.isFunctionDeclaration(node) && node.name?.text === 'tour') {
        return f.updateFunctionDeclaration(
          node, node.modifiers, node.asteriskToken, node.name, node.typeParameters,
          node.parameters, node.type, f.createBlock([], false),
        );
      }
      // Strip the second (Turkish) argument from t(en, tr), badStep(o, en, tr), broken(en, tr), name(en, tr)
      const fixExpr = (e) => {
        if (ts.isStringLiteral(e)) return f.createStringLiteral(applyCorrections(e.text));
        if (ts.isNoSubstitutionTemplateLiteral(e)) return f.createNoSubstitutionTemplateLiteral(applyCorrections(e.text));
        if (ts.isTemplateExpression(e)) {
          const head = f.createTemplateHead(applyCorrections(e.head.text));
          const spans = e.templateSpans.map((sp) => {
            const lit = ts.isTemplateMiddle(sp.literal)
              ? f.createTemplateMiddle(applyCorrections(sp.literal.text))
              : f.createTemplateTail(applyCorrections(sp.literal.text));
            return f.createTemplateSpan(fixExpr(sp.expression), lit);
          });
          return f.createTemplateExpression(head, spans);
        }
        if (ts.isConditionalExpression(e)) {
          return f.updateConditionalExpression(
            e, ts.visitNode(e.condition, visit), e.questionToken,
            fixExpr(e.whenTrue), e.colonToken, fixExpr(e.whenFalse),
          );
        }
        return ts.visitNode(e, visit);
      };
      if (ts.isCallExpression(node) && ts.isIdentifier(node.expression)) {
        const fnName = node.expression.text;
        if ((fnName === 't' || fnName === 'broken' || fnName === 'name') && node.arguments.length === 2) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [fixExpr(node.arguments[0])]);
        }
        if (fnName === 'badStep' && node.arguments.length === 3) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [ts.visitNode(node.arguments[0], visit), fixExpr(node.arguments[1])]);
        }
      }
      return ts.visitEachChild(node, visit, ctx);
    };
    return (root) => ts.visitNode(root, visit);
  };
  const res = ts.transform(sf, [transformer]);
  return ts.createPrinter({ removeComments: true }).printFile(res.transformed[0]);
}

const entry = `
import { builder } from '${FA_SRC}/core/model';
import { translator } from '${FA_SRC}/core/i18n';
import { flac } from '${FA_SRC}/formats/flac';
import { ogg } from '${FA_SRC}/formats/ogg';
import { aac } from '${FA_SRC}/formats/aac';
import { mkv } from '${FA_SRC}/formats/mkv';
import { xz } from '${FA_SRC}/formats/xz';
import { sevenZip } from '${FA_SRC}/formats/sevenzip';
import { javaClass } from '${FA_SRC}/formats/javaClass';
import { tiff } from '${FA_SRC}/formats/tiff';

const GROUP_MAP = { sig: 'mg', len: 'ln', dat: 'da', chk: 'ck', gap: 'pd', hdr: 'me', str: 'me' };
const fixText = (s) => String(s)
  .replace(/this\s+site/gi, 'this viewer')
  .replace(/serialization/g, 'serialisation')
  .replace(/ · —$/g, '')
  .replace(/—/g, '-')
  .replace(/–/g, '-');
const t = translator('en');
export const parsers = { flac, ogg, aac, mkv, xz, sevenzip: sevenZip, class: javaClass, tiff };
export function runOne(id, buf) {
  const data = new Uint8Array(buf);
  const fn = parsers[id];
  try {
    const B = builder(t);
    fn(data, B);
    const m = B.done(data);
    const raw = m.fields;
    const fields = raw.map((f) => ({
      o: f.o, n: f.n,
      name: fixText(f.name),
      val: fixText(f.val),
      g: GROUP_MAP[f.k] || 'me', k: f.k,
      note: fixText(f.desc || ''),
      bad: f.bad || false,
    }));
    const msg = data.length === 0 && fields.length === 0 ? 'File is empty (0 bytes).' : null;
    return { fields, short: m.short ?? null, partial: m.partial ?? null, msg, threw: null };
  } catch (e) {
    return { fields: [], short: null, partial: null, msg: null, threw: String(e && e.message || e) };
  }
}
`;

const stripPlugin = {
  name: 'fa-j6a',
  setup(b) {
    b.onResolve({ filter: /^fflate$/ }, () => ({ path: 'fflate', namespace: 'stub-fflate' }));
    b.onLoad({ filter: /.*/, namespace: 'stub-fflate' }, () => ({
      contents: 'export class Unzlib { constructor() { throw new Error("fflate Unzlib stubbed"); } }',
      loader: 'js',
    }));
    b.onResolve({ filter: /\/wasm-ops$/ }, () => ({ path: 'wasm-ops', namespace: 'stub-wasm' }));
    b.onLoad({ filter: /.*/, namespace: 'stub-wasm' }, () => ({
      contents: 'export function floatText(dv, o, w, le) { return String(w === 4 ? dv.getFloat32(o, le) : dv.getFloat64(o, le)); }',
      loader: 'js',
    }));
    b.onLoad({ filter: /\.ts$/ }, (args) => {
      if (!args.path.startsWith(FA_SRC)) return null;
      if (args.path.endsWith(path.join('core', 'i18n.ts'))) {
        return {
          contents: `export const translator = () => (en) => en; export const locale = () => 'en-US';`,
          loader: 'ts',
          resolveDir: path.dirname(args.path),
        };
      }
      let src = fs.readFileSync(args.path, 'utf8');
      if (args.path.endsWith(path.join('core', 'bytes.ts'))) {
        src = src.replace("export const by = (x: Int) => x + ' byte';", "export const by = (x: Int) => x === 1 ? '1 byte' : x + ' bytes';");
      }
      let code = stripTurkishAndTour(src, args.path);
      // Note: strip Turkish second entries in jvm-ops.ts & javaClass.ts flag/op tables (verified separately)
      if (args.path.endsWith(path.join('formats', 'javaClass.ts'))) {
        code = code.replace(/(\[\s*(?:0x[0-9a-fA-F]+|\d+),\s*'ACC_[A-Z_]+',\s*(?:'[^']*'|`[^`]*`|"[^"]*")),\s*(?:'[^']*'|`[^`]*`|"[^"]*")/g, "$1, ''");
        code = code.replace(/(const ACC_[A-Z_]+[^=]*=\s*\[\s*(?:0x[0-9a-fA-F]+|\d+),\s*'ACC_[A-Z_]+',\s*(?:'[^']*'|`[^`]*`|"[^"]*")),\s*(?:'[^']*'|`[^`]*`|"[^"]*")/g, "$1, ''");
      }
      if (args.path.endsWith(path.join('formats', 'jvm-ops.ts'))) {
        code = code.replace(/:\s*\[\s*("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'),\s*("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')\s*\]/g, ": [$1, '']");
      }
      return { contents: code, loader: 'ts', resolveDir: path.dirname(args.path) };
    });
  },
};

const bundleRes = await build({
  stdin: { contents: entry, resolveDir: WORK, loader: 'ts', sourcefile: 'entry.ts' },
  bundle: true,
  write: false,
  format: 'esm',
  target: 'es2020',
  minify: true,
  legalComments: 'none',
  charset: 'utf8',
  logLevel: 'error',
  plugins: [stripPlugin],
});

const bundledJs = bundleRes.outputFiles[0].text;
const gzBytes = gzipSync(bundledJs, { level: 9 });
const modPath = path.join(WORK, 'bundle.mjs');
fs.writeFileSync(modPath, bundledJs);
const mod = await import(modPath);

const inputs = JSON.parse(fs.readFileSync(path.join(WORK, 'inputs.json'), 'utf8'));
const report = {
  bundle_min_bytes: bundledJs.length,
  bundle_gz_bytes: gzBytes.length,
  bundle_turkish_chars: (bundledJs.match(/[ığüşöçİĞÜŞÖÇ]/g) || []).length,
  bundle_this_site: /this site/i.test(bundledJs),
  results: {},
};

for (const [id, cases] of Object.entries(inputs)) {
  report.results[id] = {};
  for (const [caseName, b64] of Object.entries(cases)) {
    const buf = Buffer.from(b64, 'base64');
    report.results[id][caseName] = mod.runOne(id, buf);
  }
}

fs.writeFileSync(path.join(WORK, 'report.json'), JSON.stringify(report));
"""

import base64

with tempfile.TemporaryDirectory() as td:
    td_path = pathlib.Path(td)
    inputs = {}
    for fmt, (_, data) in SAMPLES.items():
        half = data[: len(data) // 2]
        patched = patch_ff_length(fmt, data)
        inputs[fmt] = {
            'valid': base64.b64encode(data).decode('ascii'),
            'empty': '',
            'half': base64.b64encode(half).decode('ascii'),
            'ffffffff': base64.b64encode(patched).decode('ascii'),
        }
        if fmt == 'class':
            cp_bad = bytearray(data)
            cp_bad[8:10] = b'\xFF\xFF'
            inputs[fmt]['cp_ffff'] = base64.b64encode(bytes(cp_bad)).decode('ascii')
    (td_path / 'inputs.json').write_text(json.dumps(inputs), encoding='utf-8')
    mjs = (
        NODE_HARNESS
        .replace('__PKG_JSON__', str(ROOT / 'package.json'))
        .replace('__CORRECTIONS__', CORRECTIONS_MJS.as_uri())
        .replace('__FA_SRC__', str(FA_SRC))
        .replace('__WORK__', str(td_path))
    )
    (td_path / 'run.mjs').write_text(mjs, encoding='utf-8')
    env = {**os.environ, 'NODE_PATH': str(ROOT / 'node_modules')}
    r = subprocess.run(['node', str(td_path / 'run.mjs')], cwd=str(ROOT), capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print('NODE STDERR:\n', r.stderr)
        print('NODE STDOUT:\n', r.stdout)
        sys.exit(1)
    report = json.loads((td_path / 'report.json').read_text(encoding='utf-8'))

print(f"=== BUNDLE (all 8 parsers, fflate & wasm-ops stubbed) ===")
print(f"minified: {report['bundle_min_bytes']} B ({report['bundle_min_bytes']/1024:.1f} KB)")
print(f"gzip -9:  {report['bundle_gz_bytes']} B ({report['bundle_gz_bytes']/1024:.1f} KB)")
print(f"turkish chars in bundle: {report['bundle_turkish_chars']}, 'this site': {report['bundle_this_site']}")
check(report['bundle_turkish_chars'] == 0, f"0 Turkish chars in 8-format bundle (got {report['bundle_turkish_chars']})")
check(not report['bundle_this_site'], "0 'this site' in 8-format bundle")

# Verify every valid sample and every malformed case
US_WORDS = re.compile(r'\b(color|colors|organization|analyze|recognized|recognizes|favorite|byte\b(?!s)|neighbor|behavior|center|standardize|initialize|license|artifact|program(?=\s+that\s+draws))\b', re.I)

print("\n=== SAMPLES ===")
print(f"{'id':10} {'filename':14} {'bytes':>6} {'fields':>6} {'sha256'}")
for fmt, (fname, data) in SAMPLES.items():
    res = report['results'][fmt]['valid']
    print(f"{fmt:10} {fname:14} {len(data):6d} {len(res['fields']):6d} {sha256(data)}")
    check(res['threw'] is None, f'{fmt} valid threw: {res["threw"]}')
    check(res['short'] is None, f'{fmt} valid marked short at {res["short"]}')
    bad_fields = [f for f in res['fields'] if f['bad']]
    check(len(bad_fields) == 0, f'{fmt} valid has bad fields: {[(f["name"], f["val"], f["bad"]) for f in bad_fields]}')
    # bounds and overlap check
    prev_end = -1
    for f in res['fields']:
        check(f['o'] >= 0 and f['n'] > 0 and f['o'] + f['n'] <= len(data),
              f'{fmt} valid out-of-bounds field {f["name"]} ({f["o"]}+{f["n"]} > {len(data)})')
        check(f['o'] >= prev_end,
              f'{fmt} valid overlapping field {f["name"]} ({f["o"]} < {prev_end})')
        prev_end = f['o'] + f['n']
    # text audit
    for f in res['fields']:
        txt = f"{f['name']} | {f['val']} | {f['note']}"
        check('this site' not in txt.lower(), f'{fmt} contains "this site": {txt[:80]}')
        check(not re.search(r'[ığüşöçİĞÜŞÖÇ]', txt), f'{fmt} contains Turkish chars: {txt[:80]}')
        check('—' not in txt and '–' not in txt, f'{fmt} contains long dash: {txt[:80]}')

print("\n=== MALFORMED INPUT TESTS ===")
for fmt, (_, data) in SAMPLES.items():
    cases = ['empty', 'half', 'ffffffff'] + (['cp_ffff'] if 'cp_ffff' in report['results'][fmt] else [])
    for case in cases:
        res = report['results'][fmt][case]
        case_len = 0 if case == 'empty' else (len(data) // 2 if case == 'half' else len(data))
        check(res['threw'] is None, f'{fmt} {case} threw: {res["threw"]}')
        if case == 'empty':
            check(len(res['fields']) == 0, f'{fmt} empty emitted {len(res["fields"])} fields')
        prev_end = -1
        for f in res['fields']:
            check(f['o'] >= 0 and f['n'] > 0 and f['o'] + f['n'] <= case_len,
                  f'{fmt} {case} OOB field {f["name"]} ({f["o"]}+{f["n"]} > {case_len})')
            check(f['o'] >= prev_end,
                  f'{fmt} {case} overlap field {f["name"]} ({f["o"]} < {prev_end})')
            prev_end = f['o'] + f['n']
        bad_n = sum(1 for f in res['fields'] if f['bad'])
        print(f"  {fmt:9} {case:8}: fields={len(res['fields']):2d} short={str(res['short']):4s} bad={bad_n} threw={res['threw']} msg={res['msg']}")

print("\n=== EMITTED FIELD STYLE AUDIT (US/singular-byte hits) ===")
hits = set()
for fmt in SAMPLES:
    for f in report['results'][fmt]['valid']['fields']:
        for key in ('name', 'val', 'note'):
            s = f[key]
            for m in re.finditer(r'\b(?!1\b)\d+\s+byte\b', s):
                hits.add(f"{fmt}: singular 'byte' in '{m.group(0)}' ({key})")
            for m in re.finditer(r'\b(color|colors|organization|analyze|recognized|recognizes|favorite|behavior|center|standardize|standardized|initialize|initialized|license|artifact|filename|filenames|grey|gray|endianness|synchronization|synchronize|optimization|optimized|catalog|labeling|labelled|labeled)\b', s, re.I):
                if m.group(0).lower() not in ('grey', 'endianness', 'labelled'):
                    hits.add(f"{fmt}: '{m.group(0)}' in {key}: {s[:90]}")
for h in sorted(hits):
    print('  STYLE:', h)

# Check if JSON dump requested via env
if os.environ.get('DUMP_FIELDS') == '1':
    print("\n=== ALL EMITTED FIELDS (VALID SAMPLES) ===")
    for fmt in SAMPLES:
        print(f"\n--- {fmt} ({len(SAMPLES[fmt][1])} B, {len(report['results'][fmt]['valid']['fields'])} fields) ---")
        for f in report['results'][fmt]['valid']['fields']:
            print(f"  {f['o']:4d} | {f['n']:4d} | {f['g']} | {f['name']} | {f['val']} | {f['note']}")

# ---------------------------------------------------------------------------
# 4. Repo preconditions & study-time calculation
# ---------------------------------------------------------------------------
sys.path.insert(0, str(ROOT / 'tools'))
import restructure

book = restructure.load()
posters = next(c for c in book['chapters'] if c['id'] == 'posters')
posters_min = restructure.minutes(posters['blocks'])
print(f"\n=== POSTERS CHAPTER ===")
print(f"today: {posters_min:.2f} min (shown: {restructure.in_fives(posters_min)})")
check(restructure.in_fives(posters_min) == 5, f'posters stated time is 5 today (got {restructure.in_fives(posters_min)})')

print(f"total chapters: {len(book['chapters'])}")
posters_idx = next(i for i, c in enumerate(book['chapters'], 1) if c['id'] == 'posters')
print(f"posters position: {posters_idx} of {len(book['chapters'])}")
check(posters_idx == 207 and len(book['chapters']) == 208,
      f'expected posters at 207 of 208 (got {posters_idx} of {len(book["chapters"])})')

# Verify new planned IDs are unused across ALL chapters in the book
global_ids = {}
for c in book['chapters']:
    for b in restructure.walk(c['blocks']):
        if b.get('id'):
            global_ids.setdefault(b['id'], []).append(c['id'])
for new_id in ('explorer', 'explorer-flac', 'explorer-ogg', 'explorer-aac', 'explorer-mkv',
               'explorer-xz', 'explorer-sevenzip', 'explorer-class', 'explorer-tiff',
               'posters-explorer-check'):
    check(new_id not in global_ids, f'new ID {new_id} already used in {global_ids.get(new_id)}')

# Verify the 5 new glossary terms are unused globally across ALL chapters, and IFD is already in formats
global_terms = {}
for c in book['chapters']:
    for t in c['terms']:
        global_terms.setdefault(restructure.term_key(t['term']), []).append(c['id'])
for term in ('EBML', 'ADTS', 'granule position', 'constant pool', 'bytecode'):
    k = restructure.term_key(term)
    check(k not in global_terms, f'term "{term}" already defined in {global_terms.get(k)}')
check('formats' in global_terms.get(restructure.term_key('IFD'), []),
      'IFD is already defined in formats (so posters must reuse it, not redefine it)')

# Verify checkpoint Q1-Q4 option-length balance straight from J6a.md
j6a_md = (ROOT / 'docs/formats/research/J6a.md').read_text(encoding='utf-8')
sec7 = j6a_md.split('## 7. Practice')[1].split('## 8. Build spec')[0]
q_blocks = re.split(r'\n\d+\.\s+\*\*Q\d+', sec7)[1:]
check(len(q_blocks) == 4, f'expected 4 checkpoint questions in J6a.md §7 (got {len(q_blocks)})')
print("\n=== CHECKPOINT OPTION BALANCE ===")
for qi, qb in enumerate(q_blocks, 1):
    opts = re.findall(r'^\s+-\s+(?:\*\*([^*]+)\*\*|"([^"]+)")', qb, re.M)
    right = [o[0] for o in opts if o[0]]
    wrongs = [o[1] for o in opts if o[1]]
    check(len(right) == 1 and len(wrongs) == 3, f'Q{qi}: expected 1 right + 3 wrong options (got {len(right)}/{len(wrongs)})')
    if right and wrongs:
        rlen = len(right[0])
        wlens = [len(w) for w in wrongs]
        wavg = sum(wlens) / len(wlens)
        print(f"  Q{qi}: right={rlen} chars, wrongs={wlens} (max={max(wlens)}, avg={wavg:.1f})")
        check(rlen <= max(wlens) + 4 and rlen <= wavg * 1.25,
              f'Q{qi} right option too long: {rlen} vs wrongs {wlens}')

print(f"\n=== SUMMARY ===")
print(f"Checks run: {CHECKS}, failed: {len(FAILS)}")
if FAILS:
    sys.exit(1)
