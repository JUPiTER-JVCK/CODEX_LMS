# Windows Shell Link (LNK)

**Summary.** [SOURCE 1][SOURCE 2] Microsoft’s Shell Link (`.lnk`) binary format stores a Windows shortcut as a fixed 76-byte `ShellLinkHeader` (opening with size `0x0000004C` and the Shell Link CLSID), followed by optional `LinkTargetIDList`, `LinkInfo` and `StringData` sections controlled by `LinkFlags`, and a self-delimited `ExtraData` sequence ending in a 4-byte zero `TerminalBlock`.

**Extension and MIME type.** `.lnk`, `application/x-ms-shortcut` (or `application/octet-stream`).

**Specification.** [SOURCE 1] Microsoft `[MS-SHLLINK]: Shell Link (.LNK) Binary File Format` (Overview and Section 2.1 *ShellLinkHeader*, Section 2.3 *LinkInfo*, Section 2.4 *StringData*, Section 2.5 *ExtraData*).

**Posters.** [TESTED] none.

## Structure

[TESTED] This **complete, self-contained** 207-byte `.lnk` file (`sample.lnk`) encodes a synthetic shortcut pointing to `C:\CODEX\note.txt` on volume `CODEX` (`0x12345678`) with fixed timestamp `2025-01-01 00:00:00 UTC`, description `CODEX sample link` and relative path `.\note.txt`. It is opened cleanly by `lnkinfo` (`liblnk 20181227`, exit 0).

Run `python3 docs/anatomy/research/lnk-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | HeaderSize | [TESTED] 0x0000004C (76 bytes). Mandatory header size acting as the leading magic. |
| 4 | 16 | sig | LinkCLSID | [TESTED] 00021401-0000-0000-C000-000000000046. Fixed Shell Link class identifier GUID. |
| 20 | 4 | hdr | LinkFlags | [TESTED] 0x0000008E. HasLinkInfo (0x02) | HasName (0x04) | HasRelativePath (0x08) | IsUnicode (0x80). |
| 24 | 4 | hdr | FileAttributes | [TESTED] 0x00000020 (ARCHIVE). Target file attributes bitmask. |
| 28 | 24 | hdr | Timestamps (Creation/Access/Write) | [TESTED] 2025-01-01 00:00:00 UTC (x3). Three 64-bit Windows FILETIME timestamps of the target. |
| 52 | 4 | len | FileSize | [TESTED] 1,024 bytes. Lower 32 bits of the target file size. |
| 56 | 8 | hdr | IconIndex / ShowCommand | [TESTED] 0 / 1 (SW_SHOWNORMAL). Icon index and initial window state. |
| 64 | 12 | hdr | HotKey and reserved bytes | [TESTED] 0 (12 zero bytes). 2-byte HotKey plus 10 reserved zero bytes. |
| 76 | 8 | len | LinkInfoSize / HeaderSize | [TESTED] 69 / 28 bytes. Total LinkInfo size and header size. |
| 84 | 4 | hdr | LinkInfoFlags | [TESTED] 0x00000001 (VolumeIDAndLocalBasePath). Indicates local volume ID and path are present. |
| 88 | 16 | len | LinkInfo offsets | [TESTED] vol=28, local=50, net=0, suffix=68. Offsets relative to LinkInfo start for VolumeID, LocalBasePath, CommonNetworkRelativeLink and CommonPathSuffix. |
| 104 | 22 | hdr | VolumeID | [TESTED] Fixed (3), serial 0x12345678, label 'CODEX'. 22-byte VolumeID structure with drive type, serial number and NUL-terminated label. |
| 126 | 19 | str | LocalBasePath and suffix | [TESTED] C:\CODEX\note.txt\0 + \0. NUL-terminated ANSI target path and empty CommonPathSuffix. |
| 145 | 36 | str | NAME_STRING | [TESTED] CODEX sample link (17 UTF-16LE chars). 2-byte character count (17) followed by UTF-16LE description string. |
| 181 | 22 | str | RELATIVE_PATH | [TESTED] .\note.txt (10 UTF-16LE chars). 2-byte character count (10) followed by UTF-16LE relative path. |
| 203 | 4 | sig | ExtraData TerminalBlock | [TESTED] 0x00000000. 4-byte zero block size terminating ExtraData. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Bytes 0–75 hold the fixed 76-byte header: size 0x4C, Shell Link CLSID, LinkFlags 0x8E, FILETIME timestamps and target size 1,024.
2. [TESTED] Bytes 76–144 store the local volume serial 0x12345678, label 'CODEX' and target path 'C:\CODEX\note.txt'.
3. [TESTED] Bytes 145–206 carry counted UTF-16LE strings ('CODEX sample link' and '.\note.txt') and the 4-byte zero ExtraData terminator.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 2] Each optional `LinkTargetIDList`, `LinkInfo` and `StringData` entry is present if and only if its presence bit is set in `LinkFlags`, in the fixed order defined by `[MS-SHLLINK]`; `ExtraData` has no presence bit and ends with a 4-byte block size below `4` (`0x00000000`).
- [SOURCE 1] Real shortcuts often carry a `TrackerDataBlock` inside `ExtraData` containing the originating host’s NetBIOS name, volume GUID and MAC-derived object ID, making `.lnk` files valuable forensic artefacts.
- [TESTED] This sample omits `LinkTargetIDList` and `ExtraData` blocks (ending directly with the 4-byte `0x00000000` `TerminalBlock`). Note: `lnkinfo 20181227` has a known display quirk where it prints the file size in place of the window state and hot key fields; the sample bytes (`FileSize = 1,024`, `ShowCommand = 1`, `HotKey = 0`) are correct.

## Questions and answers

**What is the magic signature of a `.lnk` file?** [SOURCE 2] Bytes `0–3` must be `0x0000004C` (`76`, the header size) followed at bytes `4–19` by the constant CLSID `00021401-0000-0000-C000-000000000046` (stored in Microsoft’s mixed-endian GUID layout).

**How does a reader know which sections follow the 76-byte header?** [SOURCE 2] Presence bits in `LinkFlags` (offset `20`) switch on optional sections in fixed order — here `0x02` (`HasLinkInfo`), `0x04` (`HasName`) and `0x08` (`HasRelativePath`) — while other bits control encoding or behaviour (such as `0x80`, `IsUnicode`, which selects UTF-16LE for `StringData`). `ExtraData` has no presence flag and ends at a 4-byte `TerminalBlock` (`0x00000000`).

**Why do `.lnk` files matter in digital forensics?** [SOURCE 1] Even after a target file is deleted or a USB drive is unplugged, a `.lnk` file can retain recorded timestamps, target size and — when `LinkInfo` or `ExtraData` blocks are present — local volume serial, path and `TrackerDataBlock` machine identifiers.

**Does `.lnk` include a checksum?** [SOURCE 1][SOURCE 2] No. Readers check `HeaderSize = 0x4C`, the fixed CLSID and internal length fields, but modified values inside go undetected.

## Web references

- [SOURCE 1] [Microsoft `[MS-SHLLINK]`: Shell Link (.LNK) Binary File Format](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943) (opened 2026-12-30; Overview, LinkInfo, StringData and ExtraData)
- [SOURCE 2] [Microsoft `[MS-SHLLINK]` Section 2.1: ShellLinkHeader](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15) (opened 2026-12-30; 76-byte header layout and LinkFlags)
