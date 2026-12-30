#!/usr/bin/env python3
"""Generate packages/anatomy/own/asn1.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "asn1",
        name="ASN.1",
        category="data",
        exts=["der", "asn1"],
        mime="application/octet-stream",
        summary=(
            "Abstract Syntax Notation One (ASN.1) defines data structures independently of a "
            "machine’s byte order. Distinguished Encoding Rules (DER) encode every value as a "
            "canonical tag, definite length and value (TLV) sequence."
        ),
        sample_note=(
            "A 21-byte ASN.1 DER `SEQUENCE` made for this book holding five primitive values "
            "(`INTEGER`, `BOOLEAN`, `OCTET STRING`, `UTF8String` and `NULL`). Opening a `.der` "
            "file of your own shows its raw bytes; this sheet has no built-in parser for other "
            "ASN.1 files."
        ),
        sample_label="DER SEQUENCE with 5 primitive values (21 bytes)",
        spec_intro=[
            "Specification: ITU-T Recommendation X.690 (ASN.1 encoding rules: BER, CER and DER) and the Microsoft Win32 DER encoding reference. Generic binary DER files commonly use `.der` and `application/octet-stream` (X.509 certificates use `application/x-x509-ca-cert`).",
        ],
        spec_mapped=[
            "Outer constructed `SEQUENCE` (`0x30`) with definite short-form length (19 bytes).",
            "`INTEGER` (`0x02`, value `42`), `BOOLEAN` (`0x01`, value `0xFF` for `TRUE`), `OCTET STRING` (`0x04`, `CODEX`), `UTF8String` (`0x0C`, `Hi`) and `NULL` (`0x05`, length 0).",
        ],
        spec_limits=[
            "DER requires definite lengths, minimal integer encodings, `0xFF` for `BOOLEAN TRUE` and sorted elements in `SET` / `SET OF`.",
            "BER (Basic Encoding Rules) is more permissive: it allows indefinite lengths terminated by `00 00`, non-minimal lengths, constructed strings and any non-zero byte for `BOOLEAN TRUE`.",
            "This sample uses short-form lengths and single-byte Universal tags only.",
            "This sheet maps its built-in generated sample only. Opening another ASN.1 file shows raw bytes.",
        ],
        spec_links=[
            ("ITU-T X.690, ASN.1 encoding rules (BER, CER, DER)", "https://www.itu.int/itu-t/recommendations/rec.aspx?rec=x.690"),
            ("Microsoft Learn, DER encoding of ASN.1 types", "https://learn.microsoft.com/en-us/windows/win32/seccertenroll/about-der-encoding-of-asn-1-types"),
        ],
        faq=[
            ("How does DER differ from BER?",
             "DER is a strict canonical subset of BER. Every valid value has one unique DER encoding, making it suitable for signatures, whereas BER allows multiple encodings including indefinite lengths (`80` … `00 00`)."),
            ("What are the bits inside a tag byte?",
             "Bits 7–6 give the class (`00` Universal, `01` Application, `10` Context-specific, `11` Private), bit 5 marks primitive (`0`) or constructed (`1`), and bits 4–0 give the tag number (`0`–`30`, with `31` reserved for multi-byte tags)."),
            ("Why is `BOOLEAN TRUE` encoded as `0xFF`?",
             "BER allows any non-zero byte, but DER restricts `TRUE` to `0xFF` so two encoders always produce identical bytes."),
            ("What does `05 00` mean?",
             "Universal primitive tag 5 is `NULL`, which always has zero length and no content bytes."),
            ("Does DER include a checksum?",
             "No. Integrity is normally provided by an outer signature or hash."),
        ],
        links=[
            ("ITU-T X.690, ASN.1 encoding rules (BER, CER, DER)", "https://www.itu.int/itu-t/recommendations/rec.aspx?rec=x.690"),
            ("Microsoft Learn, DER encoding of ASN.1 types", "https://learn.microsoft.com/en-us/windows/win32/seccertenroll/about-der-encoding-of-asn-1-types"),
        ],
        imhex_topic=None,
        posters=["asn1"],
        home=[],
    )
