#!/usr/bin/env python3
"""Generate packages/anatomy/own/cpio.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "cpio",
        name="CPIO",
        category="archives",
        exts=["cpio"],
        mime="application/x-cpio",
        summary=(
            "A cpio archive stores entries sequentially, each with a header, file name and "
            "optional contents. Variants differ in numeric encoding (binary, octal or hexadecimal) "
            "and alignment padding."
        ),
        sample_note=(
            "A 248-byte System V CRC (`070702`) archive made for this book with `a.txt` and a "
            "`TRAILER!!!` entry. Opening a `.cpio` file of your own shows its raw bytes; this "
            "sheet has no built-in parser for other cpio archives."
        ),
        sample_label="SVR4 CRC (070702, a.txt + trailer)",
        spec_intro=[
            "Specification: the Linux kernel initramfs buffer format documents `newc` (`070701`) and `crc` (`070702`); libarchive’s `cpio(5)` manual documents the older binary and portable octal variants.",
        ],
        spec_mapped=[
            "110-byte ASCII hexadecimal header for `a.txt`: magic `070702`, inode, mode, UID/GID, links, time, sizes, device numbers and `c_check` sum.",
            "NUL-terminated file name, 7-byte payload and 4-byte alignment padding byte.",
            "Closing `TRAILER!!!` entry with zero file size, zero data sum and 3 bytes of trailing alignment padding.",
        ],
        spec_limits=[
            "The `newc` and `crc` size and checksum fields are eight ASCII hex digits; the data sum wraps modulo 2³².",
            "Older binary variants use 2-byte alignment, portable ASCII (`odc`) uses octal fields without alignment padding, and `newc`/`crc` use hex fields with 4-byte alignment.",
            "This sample covers one regular file and a trailer; it does not show hard links, device nodes or a compressed initramfs wrapper.",
            "This sheet maps its built-in generated sample only. Opening another cpio file shows raw bytes.",
        ],
        spec_links=[
            ("Linux kernel initramfs buffer format", "https://www.kernel.org/doc/html/latest/driver-api/early-userspace/buffer-format.html"),
            ("libarchive cpio(5) format manual", "https://manpages.debian.org/unstable/libarchive-dev/cpio.5.en.html"),
        ],
        faq=[
            ("What is the difference between `070701` and `070702`?",
             "Both share the same ASCII hexadecimal layout. `070701` (`newc`) leaves `c_check` as zero; `070702` (`crc`) stores an unsigned byte sum of the file data."),
            ("Is the CRC variant’s check a polynomial CRC?",
             "No. Despite the name, it is the unsigned sum of the file’s bytes modulo 2³²."),
            ("What counts towards the name size?",
             "The terminating NUL byte is included in `c_namesize`. Alignment padding after the name is separate."),
            ("What changes for an older cpio archive?",
             "Binary archives use numeric octal `070707`; portable ASCII (`odc`) starts with the six ASCII characters `070707`. Always identify the variant before parsing sizes."),
            ("How does the sample mark the end?",
             "A final header names `TRAILER!!!` with zero file size and zero data sum. The Linux initramfs grammar also allows omitting the trailer."),
            ("How do I find the next header?",
             "For `newc` and `crc`, round the end of the file name up to a 4-byte boundary, add the file size, then round up to 4 bytes again."),
        ],
        links=[
            ("Linux kernel initramfs buffer format", "https://www.kernel.org/doc/html/latest/driver-api/early-userspace/buffer-format.html"),
            ("libarchive cpio(5) format manual", "https://manpages.debian.org/unstable/libarchive-dev/cpio.5.en.html"),
            ("Apache Tika media type definitions", "https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml"),
        ],
        imhex_topic="Archives/CPIO",
        posters=["cpio-bin", "cpio-ascii"],
        home=[],
    )
