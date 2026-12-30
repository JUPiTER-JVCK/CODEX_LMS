#!/usr/bin/env python3
"""Generate packages/anatomy/own/rpm.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "rpm",
        name="RPM",
        category="packages",
        exts=["rpm"],
        mime="application/x-rpm",
        summary=(
            "An RPM version 4 package holds a fixed 96-byte lead, a signature header, a main "
            "header of package metadata and file records, and a compressed archive payload."
        ),
        sample_note=(
            "A 2,046-byte unsigned `codex-sample` RPM v4 package made for this book containing "
            "one text file and no scripts or executables. Read it, do not run it. Opening an "
            "`.rpm` file of your own shows its raw bytes; this sheet has no built-in parser for "
            "other RPM files."
        ),
        sample_label="Unsigned codex-sample package (2,046 bytes)",
        spec_intro=[
            "Specification: RPM Version 4 File Format, signatures and digests, and tag reference, with gzip compression defined by RFC 1952. This sample is for inspection: read it, do not run it.",
        ],
        spec_mapped=[
            "96-byte lead starting with `ED AB EE DB`, package name (`codex-sample`), architecture and OS codes.",
            "Signature header with region trailer and digests covering the main header and combined header-plus-payload.",
            "Main header with package metadata, file table (distinguishing `FILERDEVS` tag 1033 and `FILEDEVICES` tag 1095) and payload digests.",
            "Gzip-compressed `newc` cpio payload mapped as one compressed stream region.",
        ],
        spec_limits=[
            "This map follows RPM version 4; other RPM versions revise regions, tags and verification rules.",
            "The compressed cpio archive stays inside a single DEFLATE region in the byte map.",
            "Digests detect changed bytes, whereas a public-key signature authenticates the publisher. This sample carries digests only, with no signing key or signature.",
            "This sheet maps its built-in generated sample only. Opening another RPM file shows raw bytes.",
        ],
        spec_links=[
            ("RPM version 4 file format", "https://rpm.org/docs/6.0.x/manual/format_v4.html"),
            ("RPM signatures and digests", "https://rpm.org/docs/4.20.x/manual/signatures_digests.html"),
            ("RPM tags", "https://rpm.org/docs/4.20.x/manual/tags.html"),
        ],
        faq=[
            ("What identifies the lead?",
             "The first four bytes are `ED AB EE DB`. The fixed lead always takes 96 bytes."),
            ("What does a header index record store?",
             "The numeric tag, storage type, offset in the header’s data store and item count."),
            ("Why are there two headers?",
             "The signature header stores integrity digests and signatures. The main header describes the package, its dependencies and its files."),
            ("What does this sample hash?",
             "The signature header stores SHA-1 and SHA-256 over the main header and MD5 over the main header plus stored payload. The main header stores SHA-256 tags for the stored and decoded payload and for the file contents."),
            ("What checks the gzip stream?",
             "Its trailer records CRC-32 of the uncompressed bytes and the uncompressed size modulo 2³²."),
            ("How should I handle this package?",
             "Read it, do not run it. Inspect the headers and payload digests without installing the package or running scripts."),
        ],
        links=[
            ("RPM version 4 file format", "https://rpm.org/docs/6.0.x/manual/format_v4.html"),
            ("RPM signatures and digests", "https://rpm.org/docs/4.20.x/manual/signatures_digests.html"),
            ("RPM tags", "https://rpm.org/docs/4.20.x/manual/tags.html"),
            ("RFC 1952, gzip format", "https://www.rfc-editor.org/rfc/rfc1952"),
        ],
        imhex_topic="Packages/RPM",
        posters=["rpm"],
        home=[],
    )
