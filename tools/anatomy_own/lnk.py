#!/usr/bin/env python3
"""Generate packages/anatomy/own/lnk.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "lnk",
        name="LNK",
        category="disks",
        exts=["lnk"],
        mime="application/x-ms-shortcut",
        summary=(
            "Microsoft’s Shell Link (`.lnk`) binary format stores a Windows shortcut as a fixed "
            "76-byte `ShellLinkHeader` (opening with size `0x0000004C` and the Shell Link CLSID), "
            "followed by optional `LinkTargetIDList`, `LinkInfo` and `StringData` sections "
            "controlled by `LinkFlags`, and a sequence of self-identifying `ExtraData` blocks "
            "ending with a 4-byte zero `TerminalBlock`."
        ),
        sample_note=(
            "This sample (`sample.lnk`, 207 bytes) is a complete, self-contained synthetic `.lnk` "
            "shortcut pointing to `C:\\CODEX\\note.txt` on volume `CODEX` (`0x12345678`) with "
            "fixed timestamp `2025-01-01 00:00:00 UTC`, description `CODEX sample link` and "
            "relative path `.\\note.txt`. Opening a `.lnk` file of your own shows its raw bytes; "
            "this sheet has no built-in parser for other LNK files."
        ),
        sample_label="Complete synthetic Windows Shell Link file (207 bytes)",
        spec_intro=[
            "Specification: Microsoft `[MS-SHLLINK]`: Shell Link (.LNK) Binary File Format (Overview, Section 2.1 ShellLinkHeader, Section 2.3 LinkInfo, Section 2.4 StringData and Section 2.5 ExtraData).",
        ],
        spec_mapped=[
            "76-byte `ShellLinkHeader`: `HeaderSize` (`0x0000004C`), `LinkCLSID` (`00021401-0000-0000-C000-000000000046`), `LinkFlags` (`0x0000008E`), `FileAttributes` (`0x00000020`), three `2025-01-01 00:00:00 UTC` FILETIME timestamps, `FileSize` (`1,024`), `ShowCommand` (`SW_SHOWNORMAL`) and zero `HotKey`.",
            "69-byte `LinkInfo`: `VolumeID` (Fixed drive, serial `0x12345678`, label `CODEX`) and `LocalBasePath` `C:\\CODEX\\note.txt`.",
            "Counted UTF-16LE `NAME_STRING` (`CODEX sample link`), `RELATIVE_PATH` (`.\\note.txt`) and 4-byte zero `ExtraData TerminalBlock` (`0x00000000`).",
        ],
        spec_limits=[
            "Each optional section (`LinkTargetIDList`, `LinkInfo` and each `StringData` entry) is present when its bit is set in `LinkFlags`, in the fixed order defined by `[MS-SHLLINK]`. `ExtraData` has no presence flag and instead consists of self-identifying blocks ending with a 4-byte `TerminalBlock`.",
            "Real shortcuts often carry a `TrackerDataBlock` inside `ExtraData` containing the originating host’s NetBIOS name, volume GUID and MAC-derived object ID, making `.lnk` files valuable forensic artefacts.",
            "This sample omits `LinkTargetIDList` and `ExtraData` blocks, ending directly with the 4-byte `0x00000000` `TerminalBlock`.",
            "This sheet maps its built-in generated sample only. Opening another `.lnk` file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft [MS-SHLLINK]: Shell Link (.LNK) Binary File Format", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943"),
            ("Microsoft [MS-SHLLINK] Section 2.1: ShellLinkHeader", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15"),
        ],
        faq=[
            ("What is the magic signature of a `.lnk` file?",
             "Bytes 0 to 3 must be `0x0000004C` (76, the header size) followed at bytes 4 to 19 by the constant CLSID `00021401-0000-0000-C000-000000000046` (stored in Microsoft’s mixed-endian GUID layout)."),
            ("How does a reader know which sections follow the 76-byte header?",
             "Presence bits in `LinkFlags` (offset 20) switch on optional sections in fixed order — here `0x02` (`HasLinkInfo`), `0x04` (`HasName`) and `0x08` (`HasRelativePath`). Other bits control encoding or behaviour rather than presence (such as `0x80`, `IsUnicode`, which selects UTF-16LE for `StringData`). `ExtraData` has no presence flag; readers walk self-identifying blocks until the 4-byte `TerminalBlock`."),
            ("Why do `.lnk` files matter in digital forensics?",
             "Even after a target file is deleted or a USB drive is unplugged, a `.lnk` file can retain recorded timestamps, target size and, when present, local volume and path details from `LinkInfo` plus `TrackerDataBlock` machine identifiers."),
            ("Does `.lnk` include a checksum?",
             "No. Readers check `HeaderSize = 0x4C`, the fixed CLSID and internal length fields, but modified values inside go undetected."),
        ],
        links=[
            ("Microsoft [MS-SHLLINK]: Shell Link (.LNK) Binary File Format", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943"),
            ("Microsoft [MS-SHLLINK] Section 2.1: ShellLinkHeader", "https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15"),
        ],
        imhex_topic="Forensics and OS/LNK",
        posters=[],
        home=[],
    )
