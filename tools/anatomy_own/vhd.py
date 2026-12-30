#!/usr/bin/env python3
"""Generate packages/anatomy/own/vhd.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "vhd",
        name="VHD",
        category="disks",
        exts=["vhd"],
        mime="application/x-vhd",
        summary=(
            "Microsoft’s Virtual Hard Disk (`VHD`, version 1) wraps a virtual disk image in a "
            "big-endian 512-byte `conectix` footer (appended to fixed disks, and both prepended "
            "and appended to dynamic and differencing disks) validated by a one’s-complement "
            "byte-sum checksum."
        ),
        sample_note=(
            "This sample (`sample.vhd`, 1,024 bytes) is an illustrative Fixed VHD file with "
            "artificial geometry (`C=1, H=1, S=1`): one 512-byte raw virtual sector "
            "(`CODEX_LMS VHD FIXED SAMPLE SECTOR`, bytes 0 to 511) followed by a 512-byte "
            "big-endian `conectix` footer (bytes 512 to 1023). Microsoft specifies 3 MB as the "
            "minimum size for a virtual disk; this 1,024-byte fixture is scaled down for "
            "byte-by-byte inspection. Opening a VHD file of your own shows its raw bytes; this "
            "sheet has no built-in parser for other VHD files."
        ),
        sample_label="Illustrative Fixed VHD file with artificial geometry (1,024 bytes)",
        spec_intro=[
            "Specification: Microsoft Learn About VHD (Win32 Virtual Storage) and Joachim Metz (libvhdi) Virtual Hard Disk (VHD) image format specification (based on Microsoft’s VHD Image Format Specification v1.0).",
        ],
        spec_mapped=[
            "Single 512-byte raw virtual sector starting with ASCII `CODEX_LMS VHD FIXED SAMPLE SECTOR` followed by 479 zero bytes.",
            "512-byte big-endian `conectix` footer: `Features` (`0x00000002`), `File Format Version` `1.0`, `Data Offset` `0xFFFFFFFFFFFFFFFF`, `Time Stamp` `789,004,800` (`2025-01-01 00:00:00 UTC`), creator `codx` / `Wi2k`, 512-byte sizes, artificial CHS geometry `C=1, H=1, S=1`, `Disk Type` `2` (Fixed), one’s-complement `Checksum` `0xFFFFE8AA` and 16-byte `Unique ID`.",
        ],
        spec_limits=[
            "All multi-byte integers in the VHD footer (and dynamic disk header) are big-endian, unlike most PC disk formats.",
            "Microsoft’s About VHD documentation states a 2,040 GB maximum size for dynamic and differencing VHDs; fixed VHDs have no Block Allocation Table, and Microsoft specifies 3 MB as the minimum size for all virtual disk types. VHDX raises the maximum to 64 TB.",
            "The VHD epoch is `2000-01-01 00:00:00 UTC`, not the 1970 Unix epoch.",
            "This sample is an illustrative 1,024-byte fixed VHD with artificial geometry (`C=1, H=1, S=1`), well below Microsoft’s 3 MB minimum virtual disk size. Tools such as `qemu-img` need `-f vpc` to identify fixed VHDs because byte 0 holds raw disk data rather than `conectix`.",
            "This sheet maps its built-in generated sample only. Opening another VHD file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft Learn: About VHD", "https://learn.microsoft.com/en-us/windows/win32/vstor/about-vhd"),
            ("libvhdi: Virtual Hard Disk (VHD) image format specification", "https://raw.githubusercontent.com/libyal/libvhdi/main/documentation/Virtual%20Hard%20Disk%20(VHD)%20image%20format.asciidoc"),
        ],
        faq=[
            ("Why does a fixed VHD put `conectix` at the end of the file instead of offset 0?",
             "A fixed VHD is a raw disk image with a 512-byte footer appended, so raw sector tools can read the disk straight from byte 0 while VHD-aware tools inspect the last 512 bytes. Dynamic and differencing VHDs place a copy of the footer at byte 0 as well."),
            ("What byte order does the VHD footer use?",
             "All multi-byte integers in the 512-byte `conectix` footer (and dynamic disk header) are stored in big-endian byte order, unlike most PC disk formats."),
            ("What does `Data Offset = 0xFFFFFFFFFFFFFFFF` mean?",
             "In a fixed VHD (`Disk Type = 2`) there is no dynamic disk header, so `Data Offset` is set to all `0xFF` bytes. Dynamic (`3`) and differencing (`4`) VHDs point `Data Offset` to the 1,024-byte `cxsparse` dynamic header (usually at offset 512)."),
            ("Does VHD include a checksum?",
             "Yes, for the footer (and dynamic header): a 32-bit one’s-complement sum of all 512 footer bytes with the checksum field zeroed (`0xFFFFE8AA` here). Virtual sector data itself is not checksummed."),
        ],
        links=[
            ("Microsoft Learn: About VHD", "https://learn.microsoft.com/en-us/windows/win32/vstor/about-vhd"),
            ("libvhdi: Virtual Hard Disk (VHD) image format specification", "https://raw.githubusercontent.com/libyal/libvhdi/main/documentation/Virtual%20Hard%20Disk%20(VHD)%20image%20format.asciidoc"),
        ],
        imhex_topic="Disk and file systems/VHD",
        posters=[],
        home=[],
    )
