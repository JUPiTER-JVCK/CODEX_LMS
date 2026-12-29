#!/usr/bin/env python3
"""Checks for docs/formats/research/J1.md (Packages and installers, pilot job J1).

Run from anywhere with python3.12. This is a pre-build check: it verifies the
generated hello.deb sample, the exact 31-field layout and malformed-input guards
for P.deb, real CLI tools (file, ar, dpkg-deb, tar, cc), arithmetic constants,
ASCII diagram width/lint, unused IDs/terms, existing link targets, and exact
tools/restructure.py study-time arithmetic.
"""
import gzip
import io
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF = open(os.path.join(HERE, 'J1.md'), encoding='utf-8').read()
FORMATS_PY = open(os.path.join(ROOT, 'chapters', 'ch_found_formats.py'), encoding='utf-8').read()
SUPPLY_PY = open(os.path.join(ROOT, 'chapters', 'ch_sec_17_supply.py'), encoding='utf-8').read()

sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import lint_ascii  # noqa: E402
import restructure  # noqa: E402
from lib import ASCII, CHECK, H2, P, Q, TABLE, WIDGET  # noqa: E402

done, skipped = [], []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- 1. Deterministic hello.deb generator (stdlib only) -------------------------------------------------------------
MTIME = 1773480413  # 2026-03-14 09:26:53 UTC, matching notes.tar in tools/make_samples.py
CONTROL_TXT = (
    b'Package: hello-codex\n'
    b'Version: 1.0\n'
    b'Architecture: all\n'
    b'Maintainer: Codex Lab <lab@example.com>\n'
    b'Description: Minimal Debian package\n'
    b' Installs one text file.\n'
)
README_TXT = b'Hello from inside a Debian package.\n'


def make_targz(entries):
    raw = io.BytesIO()
    old = tarfile.RECORDSIZE
    tarfile.RECORDSIZE = tarfile.BLOCKSIZE
    try:
        with tarfile.open(fileobj=raw, mode='w', format=tarfile.USTAR_FORMAT) as t:
            for name, data, mode in entries:
                ti = tarfile.TarInfo(name)
                ti.size = len(data)
                ti.mtime = MTIME
                ti.mode = mode
                ti.uid = 0
                ti.gid = 0
                ti.uname = 'root'
                ti.gname = 'root'
                t.addfile(ti, io.BytesIO(data))
    finally:
        tarfile.RECORDSIZE = old
    gz = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=gz, compresslevel=9, mtime=0) as g:
        g.write(raw.getvalue())
    return raw.getvalue(), gz.getvalue()


def ar_member(name, data, mode=0o100644):
    hdr = (
        f'{name:<16}'
        + f'{MTIME:<12}'
        + f'{"0":<6}'
        + f'{"0":<6}'
        + f'{mode:o}'.ljust(8)
        + f'{len(data):<10}'
        + '`\n'
    ).encode('ascii')
    assert len(hdr) == 60
    return hdr + data + (b'\n' if len(data) & 1 else b'')


CTRL_TAR, CTRL_GZ = make_targz([('./control', CONTROL_TXT, 0o644)])
DATA_TAR, DATA_GZ = make_targz([('./usr/share/doc/hello-codex/README.txt', README_TXT, 0o644)])
DEB = (
    b'!<arch>\n'
    + ar_member('debian-binary', b'2.0\n')
    + ar_member('control.tar.gz', CTRL_GZ)
    + ar_member('data.tar.gz', DATA_GZ)
)

check(len(DEB) == 576, f'hello.deb total size is 576 bytes (got {len(DEB)})')
check(len(CTRL_TAR) == 2048 and len(CTRL_GZ) == 221 and (len(CTRL_GZ) & 1) == 1, 'control.tar.gz is 221 bytes (odd), uncompressed 2048')
check(len(DATA_TAR) == 2048 and len(DATA_GZ) == 162 and (len(DATA_GZ) & 1) == 0, 'data.tar.gz is 162 bytes (even), uncompressed 2048')
check(CTRL_GZ[:10] == b'\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff', 'control.tar.gz has expected 10-byte gzip header')
check(DATA_GZ[:10] == b'\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\xff', 'data.tar.gz has expected 10-byte gzip header')
check(f'{zlib.crc32(CTRL_TAR):08x}' == '87d34f8b', 'control.tar.gz CRC-32 is 87d34f8b')
check(f'{zlib.crc32(DATA_TAR):08x}' == '984fe57c', 'data.tar.gz CRC-32 is 984fe57c')
check(struct.unpack('<II', CTRL_GZ[-8:]) == (zlib.crc32(CTRL_TAR), len(CTRL_TAR)), 'control.tar.gz trailer matches CRC-32 and ISIZE')
check(struct.unpack('<II', DATA_GZ[-8:]) == (zlib.crc32(DATA_TAR), len(DATA_TAR)), 'data.tar.gz trailer matches CRC-32 and ISIZE')
check(DEB[353:354] == b'\n', 'pad byte at offset 353 is 0x0A')
check(DEB == b'!<arch>\n' + ar_member('debian-binary', b'2.0\n') + ar_member('control.tar.gz', CTRL_GZ) + ar_member('data.tar.gz', DATA_GZ), 'hello.deb build is deterministic')

# ---- 2. Verify with real CLI tools ----------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as td:
    deb_path = os.path.join(td, 'hello.deb')
    with open(deb_path, 'wb') as fh:
        fh.write(DEB)

    for tool, args, wants in (
        ('file', [deb_path], ['Debian binary package (format 2.0)', 'control.tar.gz', 'data compression gz']),
        ('ar', ['tv', deb_path], ['debian-binary', 'control.tar.gz', 'data.tar.gz', '221', '162']),
        ('dpkg-deb', ['--info', deb_path], ['new Debian package, version 2.0.', 'size 576 bytes: control archive=221 bytes.', '153 bytes,     6 lines      control', 'Package: hello-codex', 'Minimal Debian package']),
        ('dpkg-deb', ['--contents', deb_path], ['-rw-r--r-- root/root        36 2026-03-14 09:26 ./usr/share/doc/hello-codex/README.txt']),
    ):
        if shutil.which(tool):
            out = subprocess.run([tool] + args, capture_output=True, text=True, check=True).stdout
            for w in wants:
                check(w in out, f'{tool} {" ".join(args[:1])} reports {w!r}')
        else:
            skipped.append(tool)

    if shutil.which('ar') and shutil.which('tar'):
        subprocess.run(['ar', 'x', deb_path], cwd=td, check=True)
        c_out = subprocess.run(['tar', '-tzvf', os.path.join(td, 'control.tar.gz')], capture_output=True, text=True, check=True).stdout
        d_out = subprocess.run(['tar', '-tzvf', os.path.join(td, 'data.tar.gz')], capture_output=True, text=True, check=True).stdout
        check('./control' in c_out and '153' in c_out, 'ar x + tar -tzvf lists ./control')
        check('./usr/share/doc/hello-codex/README.txt' in d_out and '36' in d_out, 'ar x + tar -tzvf lists README.txt')
        p_ar = subprocess.run(['ar', 'p', deb_path, 'control.tar.gz'], capture_output=True, check=True)
        p_tar = subprocess.run(['tar', '-tzvf', '-'], input=p_ar.stdout, capture_output=True, check=True).stdout.decode('utf-8')
        check('./control' in p_tar and '153' in p_tar, 'ar p control.tar.gz | tar -tzvf - lists ./control')
    else:
        skipped.append('ar+tar')

    if shutil.which('cc') and shutil.which('ar') and shutil.which('file'):
        cfile = os.path.join(td, 'add.c')
        ofile = os.path.join(td, 'add.o')
        afile = os.path.join(td, 'libadd.a')
        open(cfile, 'w', encoding='utf-8').write('int add(int a, int b) { return a + b; }\n')
        subprocess.run(['cc', '-c', cfile, '-o', ofile], check=True)
        subprocess.run(['ar', 'rcs', afile, ofile], check=True)
        ab = open(afile, 'rb').read()
        check(ab[:8] == b'!<arch>\n', 'static library .a starts with !<arch>\\n')
        check(ab[8:24].decode('ascii').rstrip() == '/', 'GNU ar .a has symbol table member /')
        check('current ar archive' in subprocess.run(['file', afile], capture_output=True, text=True, check=True).stdout, 'file identifies libadd.a as current ar archive')
        check('add.o' in subprocess.run(['ar', 'tv', afile], capture_output=True, text=True, check=True).stdout, 'ar tv lists add.o in libadd.a')
    else:
        skipped.append('cc/ar')


# ---- 3. Reference P.deb parser + exact match with J1.md field table + malformed inputs -----------------------------
def perm_str(mode):
    k = 'rwxrwxrwx'
    return '-' + ''.join(k[i] if mode & (1 << (8 - i)) else '-' for i in range(9))


def fmt_ts(ts):
    import datetime
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')


def parse_deb(u):
    fs = []
    err = None

    def add(o, n, name, val, g, note=''):
        fs.append((o, n, name, val, g, note))

    if len(u) < 8 or u[:8] != b'!<arch>\n':
        return {'kind': 'Debian package (.deb, ar archive)', 'fields': fs,
                'err': 'Not an ar archive: expected !<arch>\\n in the first 8 bytes.'}

    add(0, 8, 'ar signature', '!<arch>\\n', 'mg',
        'Fixed 8 bytes at offset 0 identifying a Unix ar archive. Both .deb packages and .a static libraries start here.')
    o, k = 8, 0
    members = []
    while o < len(u) and k < 64:
        k += 1
        if o + 60 > len(u):
            add(o, len(u) - o, f'member {k}: truncated header', f'{len(u) - o} of 60 bytes', 'me',
                'The file ended inside a 60-byte ar member header.')
            err = 'Truncated ar member header.'
            break
        raw_name = u[o:o + 16].decode('ascii', 'replace').rstrip()
        date_s = u[o + 16:o + 28].decode('ascii', 'replace').strip()
        uid_s = u[o + 28:o + 34].decode('ascii', 'replace').strip()
        gid_s = u[o + 34:o + 40].decode('ascii', 'replace').strip()
        mode_s = u[o + 40:o + 48].decode('ascii', 'replace').strip()
        size_s = u[o + 48:o + 58].decode('ascii', 'replace').strip()
        fmag = u[o + 58:o + 60]

        name_notes = {
            'debian-binary': '16 ASCII bytes, padded with spaces. deb(5) puts debian-binary first.',
            'control.tar.gz': 'Metadata archive: holds the control file and optional maintainer scripts (preinst, postinst, prerm, postrm).',
            'data.tar.gz': 'Payload archive: files extracted into the system root during installation.',
        }
        add(o, 16, f'member {k}: name', raw_name, 'ty', name_notes.get(raw_name, ''))
        ts_val = f'{int(date_s)} = {fmt_ts(int(date_s))}' if date_s.isdigit() else date_s
        add(o + 16, 12, f'member {k}: timestamp', ts_val, 'me',
            'Decimal seconds since 1970-01-01 UTC, space-padded.' if k == 1 else '')
        add(o + 28, 12, f'member {k}: owner and group ids', f'{uid_s} / {gid_s}', 'me',
            '6-byte decimal uid followed by 6-byte decimal gid.' if k == 1 else '')
        mode_val = f'{int(mode_s, 8):o} (octal) = {perm_str(int(mode_s, 8))}' if re.fullmatch(r'[0-7]+', mode_s) else mode_s
        add(o + 40, 8, f'member {k}: mode', mode_val, 'me',
            'Octal file type and permission bits, space-padded.' if k == 1 else '')

        if not re.fullmatch(r'\d+', size_s):
            add(o + 48, 10, f'member {k}: size', 'invalid size (non-decimal bytes)', 'ln',
                'ar stores member size as ASCII decimal digits.')
            add(o + 58, 2, f'member {k}: header end', '`\\n' if fmag == b'`\n' else fmag.hex(' ').upper(), 'mg',
                'Fixed bytes 60 0A closing every 60-byte ar member header.' if k == 1 else '')
            err = f'Invalid size field in member {k}.'
            break

        size = int(size_s)
        d = o + 60
        size_note = (
            'Decimal byte count of the member data, not counting this 60-byte header or any pad byte.' if k == 1 else
            f'Odd length, so one 0x0A pad byte follows at offset {d + size} to keep the next header even-aligned.' if (size & 1) and d + size < len(u) else
            'Even length, so no pad byte follows.' if (size & 1) == 0 else ''
        )
        add(o + 48, 10, f'member {k}: size', f'{size} bytes', 'ln', size_note)
        add(o + 58, 2, f'member {k}: header end', '`\\n' if fmag == b'`\n' else fmag.hex(' ').upper(), 'mg',
            'Fixed bytes 60 0A closing every 60-byte ar member header.' if k == 1 else '')
        if fmag != b'`\n':
            err = f'Missing header end bytes in member {k}.'
            break

        members.append((raw_name, d, size))
        if d + size > len(u):
            avail = max(0, len(u) - d)
            if avail > 0:
                add(d, avail, f'{raw_name}: data (truncated)', f'{avail} of {size} bytes (file ends early)', 'da',
                    f'The header promises {size} bytes, but only {avail} remain before the end of the file.')
            err = f'Member {raw_name} is truncated ({avail} of {size} bytes).'
            break

        if raw_name == 'debian-binary':
            ver = u[d:d + size].decode('ascii', 'replace').replace('\n', '\\n')
            add(d, size, 'debian-binary: format version', ver, 'da',
                'Plain text version line. dpkg requires the major version to be 2.')
        elif raw_name.endswith('.tar.gz') and size >= 18 and u[d:d + 2] == b'\x1f\x8b':
            gz_note = 'Fixed gzip signature inside the ar member.' if k == 2 else ''
            hdr_note = 'Standard 10-byte gzip header with mtime 0 for deterministic bytes.' if k == 2 else ''
            tar_desc = './control' if raw_name.startswith('control') else './usr/share/doc/hello-codex/README.txt'
            add(d, 2, f'{raw_name}: gzip magic', '1F 8B', 'mg', gz_note)
            add(d + 2, 8, f'{raw_name}: gzip header', f'method {u[d + 2]} (deflate), flags 0x{u[d + 3]:02x}, mtime {struct.unpack_from("<I", u, d + 4)[0]}', 'me', hdr_note)
            add(d + 10, size - 18, f'{raw_name}: compressed tar', f'{size - 18} bytes of DEFLATE data', 'da',
                f'DEFLATE-compressed USTAR tar archive containing {tar_desc}.')
            crc_v, isz = struct.unpack_from('<II', u, d + size - 8)
            add(d + size - 8, 4, f'{raw_name}: gzip CRC-32', f'{crc_v:08x}', 'ck',
                f'Little-endian CRC-32 of the uncompressed {isz}-byte tar archive.')
            add(d + size - 4, 4, f'{raw_name}: uncompressed size', f'{isz} bytes', 'ln',
                'Little-endian original size modulo 2^32 (ISIZE).')
        else:
            add(d, size, f'{raw_name}: data', f'{size} bytes', 'da', '')

        nxt = d + size
        if size & 1 and nxt < len(u):
            add(nxt, 1, f'member {k}: pad byte', f'0x{u[nxt]:02X} (\\n)' if u[nxt] == 10 else f'0x{u[nxt]:02X}', 'pd',
                'ar aligns member headers to even byte offsets, so an odd-sized member is followed by one newline byte.')
            nxt += 1
        if nxt <= o:
            err = 'Parser stopped to avoid an infinite loop.'
            break
        o = nxt

    return {'kind': 'Debian package (.deb, ar archive)', 'fields': fs, 'members': members, 'err': err}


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


res = parse_deb(DEB)
check(res['err'] is None, 'parse_deb succeeds cleanly on hello.deb')
check(len(res['fields']) == 31, f'hello.deb produces 31 fields (got {len(res["fields"])})')
check([m[0] for m in res['members']] == ['debian-binary', 'control.tar.gz', 'data.tar.gz'], 'members appear in deb(5) order')
check(res['fields'][0][:4] == (0, 8, 'ar signature', '!<arch>\\n'), 'signature at offset 0, size 8 is !<arch>\\n')
check('2.0' in res['fields'][7][3], 'debian-binary content contains 2.0')
check_layout(res['fields'], len(DEB), require_full=True)
done.append('all 31 fields lie in bounds, non-overlapping, covering all 576 bytes with zero gaps')

# Parse the exact field table out of J1.md and assert 100% verbatim match
tbl_sec = BRIEF.split('| Offset | Size | Name | Value | Group | Note |\n| ---: | ---: | --- | --- | --- | --- |\n')[1].split('\n\n')[0]
md_rows = []
for line in tbl_sec.splitlines():
    cols = [c.strip() for c in line.strip('|').split('|')]
    assert len(cols) == 6, cols
    def unbt(s):
        if s.startswith('`` ') and s.endswith(' ``'):
            return s[3:-3]
        if s.startswith('`') and s.endswith('`'):
            return s[1:-1]
        return s
    md_rows.append((int(cols[0]), int(cols[1]), unbt(cols[2]), unbt(cols[3]), unbt(cols[4]), cols[5]))
check(md_rows == res['fields'], f'J1.md field table matches parse_deb verbatim ({len(md_rows)} rows)')

# Malformed inputs (PLAN.md Section 7.3)
r_empty = parse_deb(b'')
check(r_empty['err'] is not None and len(r_empty['fields']) == 0, 'empty file returns error and 0 fields')

r_half = parse_deb(DEB[:288])
check_layout(r_half['fields'], 288)
check(r_half['err'] is not None and len(r_half['fields']) == 15, f'cut-in-half file returns 15 safe fields and error (got {len(r_half["fields"])})')

bad_ff = bytearray(DEB)
bad_ff[120:124] = b'\xff\xff\xff\xff'
r_ff = parse_deb(bytes(bad_ff))
check_layout(r_ff['fields'], len(bad_ff))
check(r_ff['err'] is not None and len(r_ff['fields']) < 31 and any('invalid size' in f[3] for f in r_ff['fields']), 'FF FF FF FF size field stops safely with error')

bad_big = bytearray(DEB)
bad_big[120:130] = b'9999999999'
r_big = parse_deb(bytes(bad_big))
check_layout(r_big['fields'], len(bad_big))
check(r_big['err'] is not None and len(r_big['fields']) < 31 and any('truncated' in f[2] for f in r_big['fields']), '9999999999 ASCII size field clamps safely with error')

# ---- 4. Arithmetic, packed binary layouts & primary-source constants -------------------------------------------------
check(16 + 12 + 6 + 6 + 8 + 10 + 2 == 60, 'ar header sums to 60 bytes')
check(b'`\n' == bytes([0x60, 0x0A]), 'ARFMAG is 0x60 0x0A')
if os.path.exists('/usr/include/ar.h'):
    arh = open('/usr/include/ar.h', encoding='utf-8').read()
    check('#define ARFMAG\t"`\\n"' in arh, '/usr/include/ar.h confirms ARFMAG = "`\\n"')
check('0x96' not in BRIEF, 'J1.md does not repeat FreeBSD ar(5) 0x96 typo')
check(f'{9_999_999_999 / (1024 ** 2):.2f}' == '9536.74', '10-digit ar decimal max is 9536.74 MiB')

# MS-CFB header (Source 5: [MS-CFB] 2.2) and directory entry (Source 7: [MS-CFB] 2.6.1)
CFB_FMT = '<8s16sHHHHH6sIIIIIIIII109I'
CFB_SIG = bytes.fromhex('D0 CF 11 E0 A1 B1 1A E1')
ENDOFCHAIN, FREESECT = 0xFFFFFFFE, 0xFFFFFFFF
cfb_v3 = struct.pack(CFB_FMT, CFB_SIG, b'\0' * 16, 0x003E, 0x0003, 0xFFFE, 0x0009, 0x0006, b'\0' * 6,
                     0, 1, 1, 0, 0x00001000, ENDOFCHAIN, 0, ENDOFCHAIN, 0, *([FREESECT] * 109))
cfb_v4 = struct.pack(CFB_FMT, CFB_SIG, b'\0' * 16, 0x003E, 0x0004, 0xFFFE, 0x000C, 0x0006, b'\0' * 6,
                     1, 1, 1, 0, 0x00001000, ENDOFCHAIN, 0, ENDOFCHAIN, 0, *([FREESECT] * 109)) + b'\0' * 3584
check(len(cfb_v3) == 512 and len(cfb_v4) == 4096, 'packed MS-CFB v3 header is 512 B and padded v4 header is 4,096 B')
check(cfb_v3[:8] == CFB_SIG and struct.unpack_from('<H', cfb_v3, 28)[0] == 0xFFFE, 'MS-CFB signature and little-endian byte order match')
check(1 << struct.unpack_from('<H', cfb_v3, 30)[0] == 512, 'MS-CFB v3 sector shift decodes to 512 bytes')
check(1 << struct.unpack_from('<H', cfb_v4, 30)[0] == 4096, 'MS-CFB v4 sector shift decodes to 4,096 bytes')
check(1 << struct.unpack_from('<H', cfb_v3, 32)[0] == 64, 'MS-CFB mini sector shift decodes to 64 bytes')
check(struct.unpack_from('<I', cfb_v3, 56)[0] == 4096, 'MS-CFB mini stream cutoff is 4,096 bytes')
check(struct.unpack_from('<I', cfb_v3, 60)[0] == ENDOFCHAIN and struct.unpack_from('<I', cfb_v3, 76)[0] == FREESECT,
      'MS-CFB ENDOFCHAIN (0xFFFFFFFE) and FREESECT (0xFFFFFFFF) unpacked from header')
DIR_FMT = '<64sHBBIII16sIQQIQ'
dir_entry = struct.pack(DIR_FMT, 'Root Entry'.encode('utf-16le').ljust(64, b'\0'), 22, 5, 1,
                        FREESECT, FREESECT, FREESECT, b'\0' * 16, 0, 0, 0, 0, 0)
check(len(dir_entry) == 128 and (1 << struct.unpack_from('<H', cfb_v3, 30)[0]) // len(dir_entry) == 4,
      'MS-CFB directory entry is 128 bytes (4 per 512-byte v3 sector)')
for want in ('D0 CF 11 E0 A1 B1 1A E1', '512-byte header', '128-byte UTF-16LE directory entries',
             '512-byte sectors (four directory entries per sector)', '4,096-byte sectors',
             '64-byte mini-sectors', '0xFFFFFFFE', '0xFFFFFFFF'):
    check(want in BRIEF, f'J1.md CFB claim matches packed check: {want}')

# UDIF koly trailer (Source 11: libyal/libmodi 2.3)
KOLY_FMT = '>4sIIIQQQQQII16sII128sQQ120sII128sIQIII'
koly = struct.pack(KOLY_FMT, b'koly', 4, 512, 1, 0, 0, 1024, 0, 0, 1, 1, b'\0' * 16,
                   0, 0, b'\0' * 128, 1024, 2048, b'\0' * 120, 0, 0, b'\0' * 128, 1, 4096, 0, 0, 0)
check(len(koly) == 512, f'packed UDIF koly trailer is 512 bytes (got {len(koly)})')
check(koly[0:4] == b'koly' and struct.unpack_from('>I', koly, 4)[0] == 4 and struct.unpack_from('>I', koly, 8)[0] == 512,
      'koly offsets 0, 4, 8 match signature, version 4, size 512')
check(struct.unpack_from('>QQ', koly, 24) == (0, 1024), 'koly offsets 24 and 32 match 8-byte data fork offset and size')
check(struct.unpack_from('>QQ', koly, 216) == (1024, 2048), 'koly offsets 216 and 224 match 8-byte XML plist offset and size')
check(struct.unpack_from('>Q', koly, 492)[0] == 4096, 'koly offset 492 matches 8-byte sector count')
for want in ('version `4`', 'trailer size `512`', 'offset 24, 8-byte size at 32',
             'offset 216, 8-byte size at 224', 'offset 492'):
    check(want in BRIEF, f'J1.md koly claim matches packed check: {want}')

# Checkpoint Q1: answer 438 never appears in hello.deb field table
q1_ans = 72 + 60 + 305 + 1
check((72 + 60 + 305) % 2 == 1 and q1_ans == 438, 'Q1 offset arithmetic gives 438')
check(len({438, 437, 377, 440}) == 4, 'Q1 choices are distinct')
check(all(str(q1_ans) not in f'{f[0]} {f[1]} {f[3]}' for f in res['fields']), 'Q1 answer 438 is not shown in hello.deb fields')

# ---- 5. ASCII diagram width & lint_ascii.py check -------------------------------------------------------------------
pic = re.search(r'\*\*Picture\*\* \(`ASCII`\):\n\n```\n(.*?)\n```', BRIEF, re.S).group(1)
for line in pic.splitlines():
    check(len(line) <= 66, f'ASCII line <= 66 cols ({len(line)}): {line}')
check(not lint_ascii.check(pic), 'ASCII picture passes tools/lint_ascii.py')

# ---- 6. Book integration: links, unused IDs, unused terms, anchors, word count, minutes -----------------------------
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

for target in set(re.findall(r'\]\(#([a-z0-9-]+(?:/[a-z0-9-]+)?)\)', BRIEF)) - {'formats/packages'}:
    check(target in routes, f'link target exists in book: #{target}')
for new_id in ('formats#packages', 'fmt-pkg-check', 'deb'):
    check(new_id not in used_ids, f'new ID unused: {new_id}')
check('fmt-pkg-project' not in BRIEF, 'no standalone PROJECT block ID remains in J1.md')

expected_terms = ('ar archive', 'Debian package', 'maintainer script', 'Compound File Binary', 'UDIF', 'koly trailer', 'static library')
for new_term in expected_terms:
    check(new_term.lower() not in used_terms, f'new term unused: {new_term}')
    check(f"('{new_term}', '" in BRIEF, f'glossary definition present in J1.md: {new_term}')

for needle in ("*BLOCKS('formats-mac')", "H2('Inside a JPEG', 'jpeg')", "CHECK('fmt-checkpoint'",
               'SH("tail -c 200 some.pdf")', "H2('Key terms and what comes next', 'glossary-and-next-steps')", "terms = ["):
    check(FORMATS_PY.count(needle) == 1, f'ch_found_formats.py anchor occurs once: {needle}')
for needle in ('python3 -m pip install --require-hashes -r requirements.txt', "EX('secsup-ex-lock'"):
    check(SUPPLY_PY.count(needle) == 1, f'ch_sec_17_supply.py anchor occurs once: {needle}')

# Removed claims/tools and source citation completeness
for banned in ('7z l', 'aapt', '000C1084'):
    check(banned not in BRIEF, f'removed item absent from J1.md: {banned}')
sources_sec = BRIEF.split('## 10. Sources')[1]
listed_sources = {int(n) for n in re.findall(r'^(\d+)\. ', sources_sec, re.M)}
cited_sources = set()
for grp in re.findall(r'\[SOURCE ([0-9, ]+)\]', BRIEF.split('## 10. Sources')[0]):
    cited_sources |= {int(x.strip()) for x in grp.split(',')}
check(listed_sources == set(range(1, 12)), f'Section 10 lists sources 1..11 (got {sorted(listed_sources)})')
check(cited_sources == listed_sources, f'every listed source is cited and vice versa (cited={sorted(cited_sources)})')

# Draft word count and exact study time (including formats#real addition)
sec_body = BRIEF.split('### `packages` (follows `mac-formats`, before `jpeg`): Packages and installers\n\n**Draft.** ')[1]
draft_prose = sec_body.split('\n\n**Comparison table (`TABLE`):**')[0].strip()
draft_words = len(draft_prose.split())
check(draft_words <= 900, f'packages draft is {draft_words} words (<= 900)')

tbl_md = sec_body.split('**Comparison table (`TABLE`):**\n\n')[1].split('\n\n**Analogy.**')[0].strip()
tbl_lines = [ln for ln in tbl_md.splitlines() if ln.startswith('|')]
t_head = [c.strip() for c in tbl_lines[0].strip('|').split('|')]
t_rows = [[c.strip() for c in ln.strip('|').split('|')] for ln in tbl_lines[2:]]
analogy = sec_body.split('**Analogy.** ')[1].split('\n\n**Picture**')[0].strip()

sec_blocks = [H2('Packages and installers', 'packages')] + [P(p) for p in draft_prose.split('\n\n')] + [
    TABLE(t_head, t_rows),
    P('Analogy: ' + analogy),
    ASCII(pic),
    WIDGET('fmtanat', samples=[]),
]
real_code = re.search(r'\*\*Exact addition to `formats#real`\*\*[^\n]*\n\n```python\n(.*?)\n```', BRIEF, re.S).group(1)
from lib import SH  # noqa: E402
real_blocks = eval('[' + ','.join(line.strip() for line in real_code.splitlines() if line.strip()) + ']', {'SH': SH, 'P': P})
real_words = sum(len(restructure.text_of([b]).split()) for b in real_blocks if b['t'] != 'code')
real_sh_lines = sum(sum(bool(x.strip()) for x in b['code'].splitlines()) for b in real_blocks if b['t'] == 'code')

check_block = CHECK('fmt-pkg-check', 'Packages and installers check',
                    Q('q1', [('a', True)], 'w1'), Q('q2', [('a', True)], 'w2'), Q('q3', [('a', True)], 'w3'))
fmt_ch = next(c for c in book['chapters'] if c['id'] == 'formats')
sup_ch = next(c for c in book['chapters'] if c['id'] == 'sec-supply')
fmt_today = restructure.minutes(fmt_ch['blocks'])
sup_today = restructure.minutes(sup_ch['blocks'])

sup_add_text = re.search(r'\*\*Two-sentence addition for `sec-supply#lock`\*\*[^\n]*\n\n> ([^\n]+)', BRIEF).group(1)
sup_add_min = restructure.minutes([P(sup_add_text)])

prose_tbl_blocks = [b for b in sec_blocks if b['t'] not in ('code', 'widget')]
prose_tbl_words = sum(len(restructure.text_of([b]).split()) for b in prose_tbl_blocks)
ascii_lines = sum(bool(x.strip()) for x in pic.splitlines())
added_min = restructure.minutes(sec_blocks + real_blocks + [check_block])
fmt_after = fmt_today + added_min
sup_after = sup_today + sup_add_min

print(f'packages prose+table+heading+analogy: {prose_tbl_words} words (draft body only: {draft_words} words), ascii: {ascii_lines} lines')
print(f'formats#real addition: {real_words} words, {real_sh_lines} shell lines ({restructure.minutes(real_blocks):.2f} min)')
print(f'formats: {fmt_today:.2f} + {added_min:.2f} = {fmt_after:.2f} -> shown as {restructure.in_fives(fmt_after)}')
print(f'sec-supply: {sup_today:.2f} + {sup_add_min:.2f} = {sup_after:.2f} -> shown as {restructure.in_fives(sup_after)}')

check(f'`formats` today: **{fmt_today:.1f}** minutes (shown as **{restructure.in_fives(fmt_today)}**)' in BRIEF, 'J1.md states exact formats today minutes')
check(f'prose and table **{prose_tbl_words} words**, ASCII **{ascii_lines} lines**' in BRIEF, 'J1.md states exact words and ASCII lines')
check(f'Addition to `formats#real`: **{real_words} words**, **{real_sh_lines}** shell lines' in BRIEF, 'J1.md states exact formats#real addition')
check(f'Total for `formats`: **{fmt_after:.1f}** minutes (shown as **{restructure.in_fives(fmt_after)}**' in BRIEF, 'J1.md states exact formats total minutes')
check(f'**{restructure.in_fives(fmt_today)} → {restructure.in_fives(fmt_after)} minutes**' in BRIEF, 'J1.md identity line matches in_fives')
check(f'**{sup_today:.1f} → {sup_after:.1f}** minutes (stays **{restructure.in_fives(sup_after)}**)' in BRIEF, 'J1.md states exact sec-supply minutes')
check(fmt_after <= 200 and added_min <= 55, 'formats stays <= 200 and J1 <= 55 min budget')
check(BRIEF.count('\n## ') == 10, 'J1.md has 10 numbered headings')
check('file://' not in BRIEF or 'file://' in BRIEF.split('## 8. Build spec')[1].split('## 9.')[0], 'no VM file:// links in J1.md')
check('file:///home' not in BRIEF and '/home/antigravity' not in BRIEF, 'no absolute VM paths in J1.md')

# Static-library <= 2 sentences and sec-supply <= 2 sentences
para_a = next(p for p in draft_prose.split('\n\n') if 'static library' in p)
check(len(re.findall(r'[.!?](?:\s|$)', para_a)) <= 2, 'static library paragraph is at most 2 sentences')
check(len(re.findall(r'[.!?](?:\s|$)', sup_add_text)) <= 2, 'sec-supply addition is at most 2 sentences')

print(f'{len(done)} checks passed, {len(BRIEF.split())} words in brief' + (f'; SKIPPED: {", ".join(skipped)}' if skipped else ''))
