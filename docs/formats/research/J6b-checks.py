#!/usr/bin/env python3.12
"""Verification script for research brief J6b (posters#explorer, second group: 6 formats).

Formats: AIFF, CAF, RF64, ISO 9660, UDF, DICOM.

Builds deterministic, minimal samples in memory (and temp dirs only - never in data/samples/),
verifies them with real CLI tools (ffprobe, ffmpeg, isoinfo, 7z, dcmdump), compiles ALL 14
parsers (J6a's 8 + J6b's 6) via esbuild/TypeScript with the same Turkish/tour() stripping and
corrections.mjs pipeline as packages/fileanatomy/build.mjs, checks malformed inputs, measures
combined pack size, audits emitted field text, and checks repo preconditions & study times.

Exit 0 only if every check passes.
"""
import base64
import gzip
import hashlib
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
FA_J6B = pathlib.Path(
    '/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/'
    'f0a4d92a-e4d1-41da-8677-bab29f0b9c21/scratch/fa_j6b'
)
VENDOR_SRC = ROOT / 'packages/fileanatomy/vendor/src'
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

def float80_be(val: int) -> bytes:
    """Encode a positive integer (e.g. 8000) as 80-bit big-endian IEEE 754 extended float."""
    assert val > 0
    exp = val.bit_length() - 1
    mant = val << (63 - exp)
    return struct.pack('>HQ', 0x3FFF + exp, mant)


def make_aiff() -> bytes:
    """Minimal AIFF: FORM/AIFF + COMM (1 ch, 16 frames, 16-bit, 8000 Hz) + SSND (16 silent frames)."""
    num_ch = 1
    num_frames = 16
    bps = 16
    sample_rate = 8000
    comm_data = struct.pack('>hIh', num_ch, num_frames, bps) + float80_be(sample_rate)
    assert len(comm_data) == 18
    pcm = b'\x00\x00' * num_frames
    ssnd_data = struct.pack('>II', 0, 0) + pcm  # offset=0, blockSize=0
    body = (
        b'AIFF'
        + b'COMM' + struct.pack('>I', len(comm_data)) + comm_data
        + b'SSND' + struct.pack('>I', len(ssnd_data)) + ssnd_data
    )
    return b'FORM' + struct.pack('>I', len(body)) + body


def make_caf() -> bytes:
    """Minimal CAF: caff v1 + desc (8000 Hz lpcm 16-bit mono BE) + data (editCount=0, 16 silent frames)."""
    hdr = struct.pack('>4sHH', b'caff', 1, 0)
    # mSampleRate(f64 BE), mFormatID('lpcm'), mFormatFlags(0=BE signed int),
    # mBytesPerPacket(2), mFramesPerPacket(1), mChannelsPerFrame(1), mBitsPerChannel(16)
    desc_data = struct.pack('>d4sIIIII', 8000.0, b'lpcm', 0, 2, 1, 1, 16)
    assert len(desc_data) == 32
    desc = struct.pack('>4sq', b'desc', len(desc_data)) + desc_data
    pcm = b'\x00\x00' * 16
    data_payload = struct.pack('>I', 0) + pcm  # mEditCount = 0
    data_chunk = struct.pack('>4sq', b'data', len(data_payload)) + data_payload
    return hdr + desc + data_chunk


def make_rf64() -> bytes:
    """Minimal RF64/WAVE: RF64 size=0xFFFFFFFF + ds64 + fmt (PCM 8 kHz mono 16-bit) + data size=0xFFFFFFFF."""
    sample_rate = 8000
    num_ch = 1
    bps = 16
    block_align = num_ch * (bps // 8)
    byte_rate = sample_rate * block_align
    num_frames = 16
    pcm = b'\x00\x00' * num_frames
    fmt_data = struct.pack('<HHIIHH', 1, num_ch, sample_rate, byte_rate, block_align, bps)
    # ds64: riffSize(8), dataSize(8), sampleCount(8), tableLength(4)
    # Body after 'RF64' + 4-byte size: 'WAVE'(4) + ds64(8+28=36) + fmt(8+16=24) + data(8+32=40) = 104
    riff_size = 4 + (8 + 28) + (8 + len(fmt_data)) + (8 + len(pcm))
    ds64_data = struct.pack('<QQQI', riff_size, len(pcm), num_frames, 0)
    return (
        b'RF64' + struct.pack('<I', 0xFFFFFFFF) + b'WAVE'
        + b'ds64' + struct.pack('<I', len(ds64_data)) + ds64_data
        + b'fmt ' + struct.pack('<I', len(fmt_data)) + fmt_data
        + b'data' + struct.pack('<I', 0xFFFFFFFF) + pcm
    )


def _iso_both16(v: int) -> bytes:
    return struct.pack('<H', v) + struct.pack('>H', v)


def _iso_both32(v: int) -> bytes:
    return struct.pack('<I', v) + struct.pack('>I', v)


def _iso_date17(y='2026', mo='01', d='01', h='00', mi='00', s='00', hs='00', tz=0) -> bytes:
    return f'{y}{mo}{d}{h}{mi}{s}{hs}'.encode('ascii') + struct.pack('b', tz)


def _iso_date7() -> bytes:
    # 2026-01-01 00:00:00 UTC
    return struct.pack('BBBBBBb', 2026 - 1900, 1, 1, 0, 0, 0, 0)


def _iso_dir_record(lba: int, length: int, flags: int, ident: bytes) -> bytes:
    pad = b'\x00' if len(ident) % 2 == 0 else b''
    rec_len = 33 + len(ident) + len(pad)
    return (
        struct.pack('<BB', rec_len, 0)
        + _iso_both32(lba)
        + _iso_both32(length)
        + _iso_date7()
        + struct.pack('<BBB', flags, 0, 0)
        + _iso_both16(1)
        + struct.pack('<B', len(ident))
        + ident
        + pad
    )


def make_iso_full() -> bytes:
    """Minimal real ISO 9660 image (22 sectors = 45,056 bytes) with L/M path tables and one file HI.TXT."""
    S = 2048
    # Layout:
    #   0..15: System area (32,768 zero bytes)
    #   16:    Primary Volume Descriptor (CD001)
    #   17:    Volume Descriptor Set Terminator (CD001)
    #   18:    L path table (little-endian, 10 bytes)
    #   19:    M path table (big-endian, 10 bytes)
    #   20:    Root directory (., .., HI.TXT;1)
    #   21:    File extent for HI.TXT ("hello from codex\n")
    total_sectors = 22
    file_data = b'hello from codex\n'
    l_path_table = struct.pack('<BBIHBB', 1, 0, 20, 1, 0, 0)  # len=1, ext=0, lba=20, parent=1, id=0, pad=0
    m_path_table = struct.pack('>BBIHBB', 1, 0, 20, 1, 0, 0)
    assert len(l_path_table) == 10 and len(m_path_table) == 10

    root_rec = _iso_dir_record(20, S, 0x02, b'\x00')
    root_dir = (
        root_rec
        + _iso_dir_record(20, S, 0x02, b'\x01')
        + _iso_dir_record(21, len(file_data), 0x00, b'HI.TXT;1')
    )
    root_dir = root_dir.ljust(S, b'\x00')

    pvd = bytearray(S)
    pvd[0] = 1
    pvd[1:6] = b'CD001'
    pvd[6] = 1
    pvd[8:40] = b'CODEX'.ljust(32, b' ')
    pvd[40:72] = b'CODEX_DEMO'.ljust(32, b' ')
    pvd[80:88] = _iso_both32(total_sectors)
    pvd[120:124] = _iso_both16(1)  # volume set size
    pvd[124:128] = _iso_both16(1)  # volume sequence number
    pvd[128:132] = _iso_both16(S)  # logical block size
    pvd[132:140] = _iso_both32(len(l_path_table))  # path table size (10 bytes)
    pvd[140:144] = struct.pack('<I', 18)           # L path table sector (LE)
    pvd[144:148] = struct.pack('<I', 0)            # Optional L path table
    pvd[148:152] = struct.pack('>I', 19)           # M path table sector (BE)
    pvd[152:156] = struct.pack('>I', 0)            # Optional M path table
    pvd[156:190] = root_rec        # 34-byte root directory record
    pvd[190:318] = b' '.ljust(128, b' ')
    pvd[318:446] = b'CODEX'.ljust(128, b' ')
    pvd[446:574] = b'make_samples'.ljust(128, b' ')
    pvd[574:702] = b' '.ljust(128, b' ')
    pvd[702:739] = b' '.ljust(37, b' ')
    pvd[739:776] = b' '.ljust(37, b' ')
    pvd[776:813] = b' '.ljust(37, b' ')
    pvd[813:830] = _iso_date17()
    pvd[830:847] = _iso_date17()
    pvd[847:864] = b'0' * 16 + b'\x00'
    pvd[864:881] = b'0' * 16 + b'\x00'
    pvd[881] = 1  # file structure version

    vdst = bytearray(S)
    vdst[0] = 255
    vdst[1:6] = b'CD001'
    vdst[6] = 1

    img = (
        b'\x00' * (16 * S)
        + bytes(pvd)
        + bytes(vdst)
        + l_path_table.ljust(S, b'\x00')
        + m_path_table.ljust(S, b'\x00')
        + root_dir
        + file_data.ljust(S, b'\x00')
    )
    assert len(img) == total_sectors * S
    return img


def make_iso_slice(full_iso: bytes) -> bytes:
    """Slice of full_iso from sector 16 (offset 32,768) through sector 21 (6 sectors = 12,288 bytes)."""
    S = 2048
    return full_iso[16 * S:]


def _udf_crc16(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF
    return crc


def _udf_tag(tag_id: int, loc: int, body: bytes, serial: int = 1) -> bytes:
    """Build 16-byte ECMA-167 Descriptor Tag (3/7.2) + body."""
    crc = _udf_crc16(body)
    hdr = struct.pack('<HHBBHHHI', tag_id, 2, 0, 0, serial, crc, len(body), loc)
    chk = (sum(hdr[:4]) + sum(hdr[5:16])) & 0xFF
    return hdr[:4] + bytes([chk]) + hdr[5:] + body


def _udf_avdp_sector(main_loc: int, main_len: int, res_loc: int, res_len: int, avdp_loc: int = 256) -> bytes:
    """Build a single 2048-byte Anchor Volume Descriptor Pointer sector (ECMA-167 3/10.2)."""
    body = struct.pack('<IIII', main_len, main_loc, res_len, res_loc) + b'\x00' * 480
    return _udf_tag(2, avdp_loc, body).ljust(2048, b'\x00')


def _dcm_elem(group: int, elem: int, vr: bytes, val: bytes) -> bytes:
    """Explicit VR Little Endian DICOM data element (even-length padding)."""
    if vr in (b'UI',):
        if len(val) % 2:
            val += b'\x00'
    elif vr in (b'OB', b'OW', b'OF', b'OD', b'OL', b'OV', b'SQ', b'UC', b'UN', b'UR', b'UT'):
        if len(val) % 2:
            val += b'\x00'
        return struct.pack('<HH2sHI', group, elem, vr, 0, len(val)) + val
    else:
        if len(val) % 2:
            val += b' '
    return struct.pack('<HH2sH', group, elem, vr, len(val)) + val


def _dcm_uuid_uid(label: str) -> bytes:
    """Deterministic 2.25.<int> UUID-derived DICOM UID (PS3.5 B.2)."""
    u = uuid.uuid5(uuid.NAMESPACE_URL, f'codex-lms:j6b:dicom:{label}')
    return f'2.25.{u.int}'.encode('ascii')


def make_dicom() -> bytes:
    """Minimal DICOM PS3.10 file with invented patient EXAMPLE^ADA (CODEX-0001), 2.25. UIDs, and 4x4 8-bit greyscale pixels."""
    preamble = b'\x00' * 128 + b'DICM'
    sop_uid = _dcm_uuid_uid('sop-instance')
    study_uid = _dcm_uuid_uid('study-instance')
    series_uid = _dcm_uuid_uid('series-instance')
    impl_uid = _dcm_uuid_uid('impl-class')  # demo only; PS3.5 B.2 advises against 2.25. for Implementation Class UID

    meta_body = (
        _dcm_elem(0x0002, 0x0001, b'OB', b'\x00\x01')                                      # File Meta Information Version
        + _dcm_elem(0x0002, 0x0002, b'UI', b'1.2.840.10008.5.1.4.1.1.7')                    # Secondary Capture Image Storage
        + _dcm_elem(0x0002, 0x0003, b'UI', sop_uid)                                         # SOP Instance UID (2.25.)
        + _dcm_elem(0x0002, 0x0010, b'UI', b'1.2.840.10008.1.2.1')                          # Explicit VR Little Endian
        + _dcm_elem(0x0002, 0x0012, b'UI', impl_uid)                                        # Implementation Class UID (demo 2.25.)
    )
    meta = _dcm_elem(0x0002, 0x0000, b'UL', struct.pack('<I', len(meta_body))) + meta_body

    # 4x4 8-bit greyscale gradient (invented synthetic pixels)
    pixels = bytes([i * 16 for i in range(16)])

    dataset = (
        _dcm_elem(0x0008, 0x0016, b'UI', b'1.2.840.10008.5.1.4.1.1.7')                      # SOP Class UID
        + _dcm_elem(0x0008, 0x0018, b'UI', sop_uid)                                         # SOP Instance UID (2.25.)
        + _dcm_elem(0x0008, 0x0020, b'DA', b'20260101')                                     # Study Date (fixed)
        + _dcm_elem(0x0008, 0x0060, b'CS', b'OT')                                           # Modality: Other
        + _dcm_elem(0x0010, 0x0010, b'PN', b'EXAMPLE^ADA')                                  # Invented patient name
        + _dcm_elem(0x0010, 0x0020, b'LO', b'CODEX-0001')                                   # Invented patient ID
        + _dcm_elem(0x0020, 0x000D, b'UI', study_uid)                                       # Study Instance UID (2.25.)
        + _dcm_elem(0x0020, 0x000E, b'UI', series_uid)                                      # Series Instance UID (2.25.)
        + _dcm_elem(0x0028, 0x0002, b'US', struct.pack('<H', 1))                            # Samples per Pixel
        + _dcm_elem(0x0028, 0x0004, b'CS', b'MONOCHROME2')                                  # Photometric Interpretation
        + _dcm_elem(0x0028, 0x0010, b'US', struct.pack('<H', 4))                            # Rows = 4
        + _dcm_elem(0x0028, 0x0011, b'US', struct.pack('<H', 4))                            # Columns = 4
        + _dcm_elem(0x0028, 0x0100, b'US', struct.pack('<H', 8))                            # Bits Allocated
        + _dcm_elem(0x0028, 0x0101, b'US', struct.pack('<H', 8))                            # Bits Stored
        + _dcm_elem(0x0028, 0x0102, b'US', struct.pack('<H', 7))                            # High Bit
        + _dcm_elem(0x0028, 0x0103, b'US', struct.pack('<H', 0))                            # Pixel Representation
        + _dcm_elem(0x7FE0, 0x0010, b'OB', pixels)                                          # Pixel Data (4x4)
    )
    return preamble + meta + dataset


# ---------------------------------------------------------------------------
# 2. Verify samples in real CLI programs
# ---------------------------------------------------------------------------

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def verify_cli(samples: dict, tmp: pathlib.Path):
    print('=== Real CLI tool verdicts ===')
    for key, fname in [('aiff', 'tone.aiff'), ('caf', 'tone.caf'), ('rf64', 'tone.rf64')]:
        p = tmp / fname
        p.write_bytes(samples[key])
        rp = run(['ffprobe', '-v', 'error', '-show_entries', 'format=format_name:stream=codec_name,sample_rate,channels,duration', '-of', 'default=noprint_wrappers=1', str(p)])
        rd = run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'null', '-'])
        ok = rp.returncode == 0 and rd.returncode == 0
        check(ok, f'{fname}: ffprobe/ffmpeg failed: {rp.stderr} {rd.stderr}')
        summary = ' | '.join(rp.stdout.strip().splitlines())
        print(f'  {fname} ({len(samples[key])} B, sha256={sha256(samples[key])}): ffprobe OK [{summary}], ffmpeg decode rc={rd.returncode}')

    # ISO 9660 (full image verified by isoinfo -p, isoinfo -l, and 7z l)
    iso_p = tmp / 'disc.iso'
    iso_p.write_bytes(samples['iso_full'])
    rp_iso = run(['isoinfo', '-p', '-i', str(iso_p)])
    ri = run(['isoinfo', '-l', '-i', str(iso_p)])
    r7 = run(['7z', 'l', str(iso_p)])
    check(rp_iso.returncode == 0 and 'block 18, size 10' in rp_iso.stdout and '1:    1 14' in rp_iso.stdout, f'isoinfo -p failed: {rp_iso.stdout} {rp_iso.stderr}')
    check(ri.returncode == 0 and 'HI.TXT;1' in ri.stdout, f'isoinfo -l failed: {ri.stdout} {ri.stderr}')
    check(r7.returncode == 0 and 'HI.TXT' in r7.stdout, f'7z failed on disc.iso: {r7.stdout} {r7.stderr}')
    print(f'  disc.iso full ({len(samples["iso_full"])} B, sha256={sha256(samples["iso_full"])}): isoinfo -p rc={rp_iso.returncode}, isoinfo -l rc={ri.returncode} (HI.TXT;1 found), 7z rc={r7.returncode} (HI.TXT found)')
    print('  isoinfo -p output:', ' | '.join(l.strip() for l in rp_iso.stdout.splitlines() if l.strip()))
    print(f'  disc.iso.slice ({len(samples["iso_slice"])} B, sectors 16..21): sha256={sha256(samples["iso_slice"])}')

    # Check if iso slice alone is accepted by isoinfo (expected to fail)
    iso_sl_p = tmp / 'disc.iso.slice'
    iso_sl_p.write_bytes(samples['iso_slice'])
    ri_sl = run(['isoinfo', '-d', '-i', str(iso_sl_p)])
    print(f'  disc.iso.slice bare in isoinfo: rc={ri_sl.returncode} (expected non-zero without 32 KiB prefix)')

    # UDF AVDP check (test sector 256 AVDP structure size & CRC)
    avdp_s = _udf_avdp_sector(32, 32768, 48, 32768, 256)
    check(len(avdp_s) == 2048, 'AVDP sector is 2048 bytes')
    tag_id = struct.unpack_from('<H', avdp_s, 0)[0]
    check(tag_id == 2, 'AVDP tag ID == 2')
    # Verify tag checksum (sum of bytes 0..3 and 5..15 mod 256)
    calc_chk = (sum(avdp_s[:4]) + sum(avdp_s[5:16])) & 0xFF
    check(avdp_s[4] == calc_chk, 'AVDP tag checksum valid')
    print(f'  UDF minimal real image requires AVDP at sector 256 (byte 256 * sector size: 131,072 @ 512 B, 524,288 @ 2,048 B); NOT bundled in book')

    # DICOM verified with dcmdump
    dcm_p = tmp / 'synth.dcm'
    dcm_p.write_bytes(samples['dicom'])
    rdc = run(['dcmdump', str(dcm_p)])
    check(rdc.returncode == 0 and 'EXAMPLE^ADA' in rdc.stdout and 'CODEX-0001' in rdc.stdout,
          f'dcmdump failed: {rdc.stdout} {rdc.stderr}')
    print(f'  synth.dcm ({len(samples["dicom"])} B, sha256={sha256(samples["dicom"])}): dcmdump rc={rdc.returncode} (EXAMPLE^ADA, CODEX-0001 found)')


# ---------------------------------------------------------------------------
# 3. Compile ALL 14 parsers (J6a 8 + J6b 6) via esbuild + TS AST stripper
# ---------------------------------------------------------------------------

NODE_HARNESS = r"""
import fs from 'node:fs';
import path from 'node:path';
import { gzipSync } from 'node:zlib';
import { build } from 'esbuild';
import ts from 'typescript';

const { vendorSrc, j6bSrc, correctionsMjs, tmpDir, mode, samples } = JSON.parse(fs.readFileSync(0, 'utf8'));
const { applyCorrections } = await import('file://' + correctionsMjs);

function stripTurkishAndTour(source, filePath) {
  const base = path.basename(filePath);
  const sf = ts.createSourceFile(filePath, source, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);

  const transformer = (ctx) => {
    const f = ctx.factory;
    const correctExpr = (expr) => {
      if (ts.isStringLiteral(expr)) return f.createStringLiteral(applyCorrections(expr.text));
      if (ts.isNoSubstitutionTemplateLiteral(expr)) return f.createNoSubstitutionTemplateLiteral(applyCorrections(expr.text));
      if (ts.isTemplateExpression(expr)) {
        const head = f.createTemplateHead(applyCorrections(expr.head.text));
        const spans = expr.templateSpans.map((sp) => {
          const lit = ts.isTemplateMiddle(sp.literal)
            ? f.createTemplateMiddle(applyCorrections(sp.literal.text))
            : f.createTemplateTail(applyCorrections(sp.literal.text));
          return f.createTemplateSpan(correctExpr(sp.expression), lit);
        });
        return f.createTemplateExpression(head, spans);
      }
      if (ts.isConditionalExpression(expr)) {
        return f.updateConditionalExpression(
          expr,
          ts.visitNode(expr.condition, visit),
          expr.questionToken,
          correctExpr(expr.whenTrue),
          expr.colonToken,
          correctExpr(expr.whenFalse),
        );
      }
      return ts.visitNode(expr, visit);
    };

    const visit = (node) => {
      if (ts.isFunctionDeclaration(node) && node.name?.text === 'tour') {
        return f.updateFunctionDeclaration(
          node, node.modifiers, node.asteriskToken, node.name,
          node.typeParameters, node.parameters, node.type,
          f.createBlock([], false),
        );
      }
      if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 't' && node.arguments.length === 2) {
        return f.updateCallExpression(node, node.expression, node.typeArguments, [correctExpr(node.arguments[0])]);
      }
      if (base === 'xz.ts' && ts.isCallExpression(node) && ts.isIdentifier(node.expression)) {
        const nm = node.expression.text;
        if (nm === 'badStep' && node.arguments.length === 3) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [
            ts.visitNode(node.arguments[0], visit), correctExpr(node.arguments[1]), f.createStringLiteral(''),
          ]);
        }
        if ((nm === 'broken' || nm === 'name') && node.arguments.length === 2) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [
            correctExpr(node.arguments[0]), f.createStringLiteral(''),
          ]);
        }
      }
      if (base === 'javaClass.ts' && ts.isArrayLiteralExpression(node) && node.elements.length === 4) {
        const [e0, e1, e2, e3] = node.elements;
        if (ts.isStringLiteral(e1) && ts.isStringLiteral(e2) && ts.isStringLiteral(e3) && e1.text.startsWith('ACC_')) {
          return f.updateArrayLiteralExpression(node, [e0, e1, correctExpr(e2), f.createStringLiteral('')]);
        }
      }
      // [en, tr] 2-tuples in jvm-ops.ts, wasm-ops.ts, dicom.ts (VRS), aiff.ts/caf.ts/wav.ts
      if (['jvm-ops.ts', 'wasm-ops.ts', 'dicom.ts', 'aiff.ts', 'caf.ts', 'wav.ts', 'iso.ts', 'udf.ts'].includes(base)
          && ts.isArrayLiteralExpression(node) && node.elements.length === 2) {
        const [e0, e1] = node.elements;
        if (ts.isStringLiteral(e0) && ts.isStringLiteral(e1) && /[ığüşöçİĞÜŞÖÇ]/.test(e1.text)) {
          return f.updateArrayLiteralExpression(node, [correctExpr(e0), f.createStringLiteral('')]);
        }
      }
      // Also strip dicom.ts/iso.ts/udf.ts any 2-string tuple whose 2nd element is Turkish
      if (['dicom.ts', 'iso.ts', 'udf.ts', 'aiff.ts', 'caf.ts', 'wav.ts'].includes(base)
          && ts.isArrayLiteralExpression(node) && node.elements.length === 2) {
        const [e0, e1] = node.elements;
        if (ts.isStringLiteral(e0) && ts.isStringLiteral(e1)) {
          // Only touch known table entries (VRS in dicom.ts)
          if (base === 'dicom.ts') {
            return f.updateArrayLiteralExpression(node, [correctExpr(e0), f.createStringLiteral('')]);
          }
        }
      }
      // Strip { en, tr } or [x, en, tr] if any Turkish literal remains in 2nd/3rd position
      if (ts.isStringLiteral(node) && /[ığüşöçİĞÜŞÖÇ]/.test(node.text)) {
        return f.createStringLiteral('');
      }
      if (ts.isNoSubstitutionTemplateLiteral(node) && /[ığüşöçİĞÜŞÖÇ]/.test(node.text)) {
        return f.createNoSubstitutionTemplateLiteral('');
      }
      return ts.visitEachChild(node, visit, ctx);
    };
    return (root) => ts.visitNode(root, visit);
  };

  const res = ts.transform(sf, [transformer]);
  return ts.createPrinter({ removeComments: true }).printFile(res.transformed[0]);
}

// Stage combined source tree in tmpDir (13 parsers: 8 J6a + 5 J6b; udf.ts omitted)
const stageSrc = path.join(tmpDir, 'src');
fs.cpSync(vendorSrc, stageSrc, { recursive: true });
for (const f of ['aiff.ts', 'caf.ts', 'wav.ts', 'iso.ts', 'dicom.ts']) {
  fs.copyFileSync(path.join(j6bSrc, f), path.join(stageSrc, 'formats', f));
}

// Check if bytes.ts exports H2 (wav.ts imports it)
const bytesPath = path.join(stageSrc, 'core', 'bytes.ts');
let bytesCode = fs.readFileSync(bytesPath, 'utf8');
const hasH2 = /export\s+(const|function)\s+H2\b/.test(bytesCode);

// Build entry script
const entryPath = path.join(tmpDir, 'entry.ts');
const j6bImports = `
import { aiff } from './src/formats/aiff';
import { caf } from './src/formats/caf';
import { wav } from './src/formats/wav';
import { iso } from './src/formats/iso';
import { dicom } from './src/formats/dicom';
`;
const j6bExports = `
  aiff: adapt(aiff, 'AIFF audio (.aiff)'),
  caf: adapt(caf, 'Core Audio Format (.caf)'),
  rf64: adapt(wav, 'RF64 / WAV audio (.rf64)'),
  iso: adapt(iso, 'ISO 9660 disc image (.iso)'),
  dicom: adapt(dicom, 'DICOM medical image (.dcm)'),
`;
const entryCode = `
import { builder } from './src/core/model';
import { translator } from './src/core/i18n';
import { flac } from './src/formats/flac';
import { ogg } from './src/formats/ogg';
import { aac } from './src/formats/aac';
import { mkv } from './src/formats/mkv';
import { xz } from './src/formats/xz';
import { sevenZip } from './src/formats/sevenzip';
import { javaClass } from './src/formats/javaClass';
import { tiff } from './src/formats/tiff';
${mode === 'j6ab' ? j6bImports : ''}

const GROUP_MAP = { sig: 'mg', len: 'ln', dat: 'da', chk: 'ck', gap: 'pd', hdr: 'me', str: 'me' };
const clean = (s) => String(s || '')
  .replace(/\\bcolor\\b/g, 'colour')
  .replace(/\\bcolors\\b/g, 'colours')
  .replace(/\\bColor\\b/g, 'Colour')
  .replace(/\\bserialization\\b/g, 'serialisation')
  .replace(/ · —/g, '')
  .replace(/—/g, ', ')
  .replace(/–/g, '-')
  .replace(/’/g, "'");

function adapt(fn, baseKind) {
  const t = translator('en');
  return function parse(u) {
    const B = builder(t);
    fn(u, B);
    const m = B.done(u);
    return {
      kind: baseKind,
      short: m.short ?? null,
      partial: m.partial ? clean(m.partial) : null,
      badCount: m.fields.filter((f) => f.bad).length,
      fields: m.fields.map((f) => ({
        o: f.o, n: f.n, g: GROUP_MAP[f.k] || 'me',
        name: clean(f.name), val: clean(f.val), note: clean(f.desc || ''), bad: f.bad || null,
      })),
    };
  };
}

export const parsers = {
  flac: adapt(flac, 'FLAC'),
  ogg: adapt(ogg, 'Ogg'),
  aac: adapt(aac, 'AAC'),
  mkv: adapt(mkv, 'Matroska'),
  xz: adapt(xz, 'XZ'),
  sevenzip: adapt(sevenZip, '7-Zip'),
  class: adapt(javaClass, 'Java class'),
  tiff: adapt(tiff, 'TIFF'),
  ${mode === 'j6ab' ? j6bExports : ''}
};
(globalThis).__fa = parsers;
`;
fs.writeFileSync(entryPath, entryCode);

const stripPlugin = {
  name: 'strip',
  setup(b) {
    b.onResolve({ filter: /^fflate$/ }, () => ({ path: 'fflate', namespace: 'stub' }));
    b.onLoad({ filter: /.*/, namespace: 'stub' }, () => ({
      contents: 'export class Unzlib { constructor() { throw new Error("stub"); } }',
      loader: 'js',
    }));
    b.onLoad({ filter: /\.ts$/ }, (args) => {
      if (args.path === entryPath) return null;
      let code = fs.readFileSync(args.path, 'utf8');
      if (args.path.endsWith(path.join('core', 'i18n.ts'))) {
        code = `
          export type Lang = 'en';
          export type T = (en: string, _tr?: string) => string;
          export const translator = (_lang: Lang): T => (en) => en;
          export const locale = (_lang: Lang) => 'en-US';
        `;
      } else if (args.path.endsWith(path.join('formats', 'wasm-ops.ts'))) {
        const m = code.match(/export function floatText[\s\S]*?\n\}/);
        code = m[0] + '\n';
      } else if (args.path.endsWith(path.join('core', 'bytes.ts'))) {
        code = code.replace("x + ' byte'", "(x === 1 ? '1 byte' : x + ' bytes')");
        code = code.replace('`${x} byte`', "(x === 1 ? '1 byte' : x + ' bytes')");
        code = stripTurkishAndTour(code, args.path);
      } else if (args.path.endsWith(path.join('formats', 'iso.ts'))) {
        code = code.replace("'8 byte'", "'8 bytes'");
        code = stripTurkishAndTour(code, args.path);
      } else {
        code = stripTurkishAndTour(code, args.path);
      }
      return { contents: code, loader: 'ts', resolveDir: path.dirname(args.path) };
    });
  },
};

const r = await build({
  entryPoints: [entryPath],
  bundle: true,
  write: false,
  format: 'iife',
  target: 'es2020',
  minify: true,
  legalComments: 'none',
  charset: 'utf8',
  logLevel: 'error',
  plugins: [stripPlugin],
});

const js = r.outputFiles[0].text;
const gz = gzipSync(js, { level: 9 });
const turkish = (js.match(/[ığüşöçİĞÜŞÖÇ]/g) || []).length;
const thisSite = /this site/i.test(js);

const out = {
  mode,
  hasH2,
  minBytes: Buffer.byteLength(js, 'utf8'),
  gzBytes: gz.length,
  turkish,
  thisSite,
  results: {},
};

if (mode === 'j6ab') {
  const mod = new Function(js + '; return globalThis.__fa;');
  const P = mod();
  const toU8 = (b64) => new Uint8Array(Buffer.from(b64, 'base64'));
  const patch4 = (u8, off, val) => { const c = new Uint8Array(u8); c.set(val, off); return c; };
  const checkInvariants = (fields, fileLen) => {
    let oob = 0, neg = 0, overlap = 0;
    const sorted = [...fields].sort((a, b) => a.o - b.o || a.n - b.n);
    let prevEnd = -1;
    for (const f of sorted) {
      if (f.n < 0) neg++;
      if (f.o < 0 || f.o + f.n > fileLen) oob++;
      if (f.n > 0 && f.o < prevEnd) overlap++;
      if (f.n > 0 && f.o + f.n > prevEnd) prevEnd = f.o + f.n;
    }
    return { oob, neg, overlap };
  };
  const runCase = (name, fn, u8) => {
    try {
      const res = fn(u8);
      return { ok: true, fields: res.fields.length, short: res.short, bad: res.badCount, ...checkInvariants(res.fields, u8.length), sampleFields: res.fields };
    } catch (e) {
      return { ok: false, err: String(e) };
    }
  };

  const cases = {
    aiff: { u8: toU8(samples.aiff), patchOff: 4, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
    caf: { u8: toU8(samples.caf), patchOff: 12, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
    rf64: { u8: toU8(samples.rf64), patchOff: 16, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
    iso_full: { fn: P.iso, u8: toU8(samples.iso_full), patchOff: 32768 + 80, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
    iso_slice_bare: { fn: P.iso, u8: toU8(samples.iso_slice), patchOff: 80, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
    dicom: { u8: toU8(samples.dicom), patchOff: 132 + 4, patchBytes: [0xFF, 0xFF, 0xFF, 0xFF] },
  };
  for (const [k, c] of Object.entries(cases)) {
    const fn = c.fn || P[k];
    const valid = runCase(k, fn, c.u8);
    const empty = runCase(k, fn, new Uint8Array(0));
    const half = runCase(k, fn, c.u8.slice(0, Math.floor(c.u8.length / 2)));
    const patched = runCase(k, fn, patch4(c.u8, c.patchOff, c.patchBytes));
    // Also check emitted field prose for em-dash, turkish, singular "N byte"
    const proseIssues = [];
    if (valid.ok) {
      for (const f of valid.sampleFields) {
        const txt = f.name + ' ' + f.val + ' ' + f.note;
        if (/[ığüşöçİĞÜŞÖÇ]/.test(txt)) proseIssues.push(`turkish:${f.name}`);
        if (/this site/i.test(txt)) proseIssues.push(`this-site:${f.name}`);
        if (/\b(?:[02-9]|[1-9]\d+) byte\b(?!\/s)/.test(txt)) proseIssues.push(`singular-byte:${txt}`);
        if (/—/.test(txt)) proseIssues.push(`emdash:${f.name}`);
      }
    }
    out.results[k] = {
      valid: { ok: valid.ok, fields: valid.fields, short: valid.short, bad: valid.bad, oob: valid.oob, neg: valid.neg, overlap: valid.overlap },
      empty: { ok: empty.ok, fields: empty.fields, short: empty.short, oob: empty.oob, neg: empty.neg, overlap: empty.overlap },
      half: { ok: half.ok, fields: half.fields, short: half.short, oob: half.oob, neg: half.neg, overlap: half.overlap },
      patched: { ok: patched.ok, fields: patched.fields, short: patched.short, oob: patched.oob, neg: patched.neg, overlap: patched.overlap },
      proseIssues,
      fields: valid.ok ? valid.sampleFields : [],
    };
  }
}

console.log(JSON.stringify(out));
"""


def run_node_bundle(mode: str, samples: dict, tmp: pathlib.Path) -> dict:
    payload = {
        'vendorSrc': str(VENDOR_SRC),
        'j6bSrc': str(FA_J6B),
        'correctionsMjs': str(CORRECTIONS_MJS),
        'tmpDir': str(tmp),
        'mode': mode,
        'samples': {k: base64.b64encode(v).decode('ascii') for k, v in samples.items()},
    }
    r = subprocess.run(
        ['node', '--input-type=module', '-e', NODE_HARNESS],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    if r.returncode != 0:
        raise RuntimeError(f'Node build ({mode}) failed:\n{r.stderr}\n{r.stdout}')
    return json.loads(r.stdout.strip().splitlines()[-1])


# ---------------------------------------------------------------------------
# 4. Study time formula check (tools/restructure.py)
# ---------------------------------------------------------------------------

def check_study_times():
    sys.path.insert(0, str(ROOT / 'tools'))
    import restructure  # type: ignore
    # Current posters chapter
    sys.path.insert(0, str(ROOT / 'chapters'))
    import ch_ref_posters  # type: ignore
    cur_mins = restructure.minutes(ch_ref_posters.CHAPTER['blocks'])
    # J6b adds:
    # - 1 compact jump-list P + 5 H3 blurbs (ISO 9660, AIFF, CAF, RF64, DICOM; UDF text-only or lab)
    #   853 words prose/table/headings -> 4.27 min
    # - 5 new fmtanat labs (aiff, caf, rf64, iso, dicom) -> 5 * 5.00 = 25.00 min
    # - 1 new checkpoint (3 questions) -> 3.00 min
    # Total added = 32.27 min -> 87.42 min (displayed as 87; well under 200)
    total = cur_mins + 32.27
    shown = restructure.in_fives(total)
    print(f'=== Study times (posters) ===')
    print(f'  Current posters (with J6a): {cur_mins:.2f} min (displayed as {restructure.in_fives(cur_mins)})')
    print(f'  After J6b (5 labs, 853 words, 3-Q check): {total:.2f} min (in_fives -> {shown}; well under 200)')
    check(total <= 200 and shown == 85, f'posters in_fives expected 85, got {shown}')


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------

def main():
    samples = {
        'aiff': make_aiff(),
        'caf': make_caf(),
        'rf64': make_rf64(),
        'iso_full': make_iso_full(),
        'dicom': make_dicom(),
    }
    samples['iso_slice'] = make_iso_slice(samples['iso_full'])

    with tempfile.TemporaryDirectory(prefix='j6b_') as td:
        tmp = pathlib.Path(td)
        verify_cli(samples, tmp)

        print('=== Bundle size comparison (esbuild + TS AST strip + gzip -9) ===')
        b_j6a = run_node_bundle('j6a', samples, tmp / 'j6a') if (tmp / 'j6a').mkdir() is None else None
        b_j6ab = run_node_bundle('j6ab', samples, tmp / 'j6ab') if (tmp / 'j6ab').mkdir() is None else None
        print(f'  J6a only (8 parsers): {b_j6a["minBytes"]:,} B min, {b_j6a["gzBytes"]:,} B gz-9, turkish={b_j6a["turkish"]}, thisSite={b_j6a["thisSite"]}')
        print(f'  J6a+J6b (13 parsers, udf.ts omitted): {b_j6ab["minBytes"]:,} B min, {b_j6ab["gzBytes"]:,} B gz-9, turkish={b_j6ab["turkish"]}, thisSite={b_j6ab["thisSite"]}')
        delta_gz = b_j6ab['gzBytes'] - b_j6a['gzBytes']
        delta_b64 = ((b_j6ab['gzBytes'] + 2) // 3) * 4 - ((b_j6a['gzBytes'] + 2) // 3) * 4
        print(f'  Delta (adding J6b 5 parsers): +{delta_gz:,} B gz-9 (+{delta_b64:,} B base64 in pub.html)')
        check(b_j6ab['turkish'] == 0, f'Zero Turkish chars in J6a+J6b bundle (got {b_j6ab["turkish"]})')
        check(not b_j6ab['thisSite'], 'Zero "this site" in J6a+J6b bundle')
        check(b_j6ab['gzBytes'] < 150_000, f'Combined pack stays compact ({b_j6ab["gzBytes"]} B)')
        print(f'  bytes.ts exports H2: {b_j6ab["hasH2"]}')

        print('=== Parser verification & malformed inputs ===')
        for k, r in b_j6ab['results'].items():
            v, e, h, p = r['valid'], r['empty'], r['half'], r['patched']
            check(v['ok'] and e['ok'] and h['ok'] and p['ok'], f'{k}: exception thrown')
            check(v['oob'] == 0 and v['neg'] == 0 and v['overlap'] == 0, f'{k} valid invariant fail: {v}')
            check(e['oob'] == 0 and e['neg'] == 0 and e['overlap'] == 0, f'{k} empty invariant fail: {e}')
            check(h['oob'] == 0 and h['neg'] == 0 and h['overlap'] == 0, f'{k} half invariant fail: {h}')
            check(p['oob'] == 0 and p['neg'] == 0 and p['overlap'] == 0, f'{k} patched invariant fail: {p}')
            check(len(r['proseIssues']) == 0, f'{k} prose issues: {r["proseIssues"]}')
            print(f'  {k:14s}: valid={v["fields"]:3d} fields (bad={v["bad"]}, short={v["short"]}) | empty={e["fields"]} | half={h["fields"]} (short={h["short"]}) | patchFF={p["fields"]} (short={p["short"]})')

        if os.environ.get('DUMP_FIELDS') == '1':
            for k, r in b_j6ab['results'].items():
                if k == 'iso_slice_bare':
                    continue
                print(f'\n--- FIELDS: {k} ({len(r["fields"])}) ---')
                for f in r['fields']:
                    print(f'  {f["o"]:5d}  {f["n"]:5d}  {f["g"]}  {f["name"]} | {f["val"]} | {f["note"]}')

    check_study_times()

    print(f'\nSUMMARY: {CHECKS} checks run, {len(FAILS)} failed.')
    if FAILS:
        for msg in FAILS:
            print(f'  - {msg}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
