"""Build and verify a complete 207-byte Windows Shell Link (.lnk) file."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import LNK
from research_model import Sample, require

CLSID = bytes.fromhex("01 14 02 00 00 00 00 00 c0 00 00 00 00 00 00 46")


def make_sample():
    b = LNK
    s = Sample("sample.lnk", "lnk")

    s.group("ShellLinkHeader (76 bytes)")
    s.add("sig", "HeaderSize", "0x0000004C (76 bytes)", "Mandatory header size acting as the leading magic.", b[0:4])
    s.add("sig", "LinkCLSID", "00021401-0000-0000-C000-000000000046", "Fixed Shell Link class identifier GUID.", b[4:20])
    s.add("hdr", "LinkFlags", "0x0000008E",
          "HasLinkInfo (0x02) | HasName (0x04) | HasRelativePath (0x08) | IsUnicode (0x80).", b[20:24])
    s.add("hdr", "FileAttributes", "0x00000020 (ARCHIVE)", "Target file attributes bitmask.", b[24:28])
    s.add("hdr", "Timestamps (Creation/Access/Write)", "2025-01-01 00:00:00 UTC (x3)",
          "Three 64-bit Windows FILETIME timestamps of the target.", b[28:52])
    s.add("len", "FileSize", "1,024 bytes", "Lower 32 bits of the target file size.", b[52:56])
    s.add("hdr", "IconIndex / ShowCommand", "0 / 1 (SW_SHOWNORMAL)", "Icon index and initial window state.", b[56:64])
    s.add("hdr", "HotKey and reserved bytes", "0 (12 zero bytes)", "2-byte HotKey plus 10 reserved zero bytes.", b[64:76])

    s.group("LinkInfo (69 bytes)")
    s.add("len", "LinkInfoSize / HeaderSize", "69 / 28 bytes", "Total LinkInfo size and header size.", b[76:84])
    s.add("hdr", "LinkInfoFlags", "0x00000001 (VolumeIDAndLocalBasePath)", "Indicates local volume ID and path are present.", b[84:88])
    s.add("len", "LinkInfo offsets", "vol=28, local=50, net=0, suffix=68",
          "Offsets relative to LinkInfo start for VolumeID, LocalBasePath, CommonNetworkRelativeLink and CommonPathSuffix.", b[88:104])
    s.add("hdr", "VolumeID", "Fixed (3), serial 0x12345678, label 'CODEX'",
          "22-byte VolumeID structure with drive type, serial number and NUL-terminated label.", b[104:126])
    s.add("str", "LocalBasePath and suffix", "C:\\CODEX\\note.txt\\0 + \\0",
          "NUL-terminated ANSI target path and empty CommonPathSuffix.", b[126:145])

    s.group("StringData and ExtraData")
    s.add("str", "NAME_STRING", "CODEX sample link (17 UTF-16LE chars)",
          "2-byte character count (17) followed by UTF-16LE description string.", b[145:181])
    s.add("str", "RELATIVE_PATH", ".\\note.txt (10 UTF-16LE chars)",
          "2-byte character count (10) followed by UTF-16LE relative path.", b[181:203])
    s.add("sig", "ExtraData TerminalBlock", "0x00000000", "4-byte zero block size terminating ExtraData.", b[203:207])

    s.step("ShellLinkHeader (76 bytes)",
           "Bytes 0–75 hold the fixed 76-byte header: size 0x4C, Shell Link CLSID, LinkFlags 0x8E, FILETIME timestamps and target size 1,024.")
    s.step("LinkInfo (69 bytes)",
           "Bytes 76–144 store the local volume serial 0x12345678, label 'CODEX' and target path 'C:\\CODEX\\note.txt'.")
    s.step("StringData and ExtraData",
           "Bytes 145–206 carry counted UTF-16LE strings ('CODEX sample link' and '.\\note.txt') and the 4-byte zero ExtraData terminator.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 207, "LNK sample must be 207 bytes")
    hdr_sz, = struct.unpack_from("<I", b, 0)
    require(hdr_sz == 0x4C and b[4:20] == CLSID, "Bad LNK header size or CLSID")
    flags, attrs = struct.unpack_from("<II", b, 20)
    require((flags, attrs) == (0x8E, 0x20), "LNK flags/attrs mismatch")
    require(b[203:207] == b"\x00\x00\x00\x00", "Missing ExtraData terminal block")
    if shutil.which("lnkinfo"):
        with tempfile.TemporaryDirectory() as td:
            lp = Path(td) / "sample.lnk"
            lp.write_bytes(b)
            res = subprocess.run(["lnkinfo", str(lp)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("C:\\CODEX\\note.txt" in res.stdout and "CODEX sample link" in res.stdout and "0x12345678" in res.stdout,
                    f"Unexpected lnkinfo output: {res.stdout}")
            print("PASS lnkinfo (liblnk)", file=sys.stderr)
    else:
        print("SKIP lnkinfo: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
