#!/usr/bin/env python3
"""Generate packages/anatomy/own/jp2.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "jp2",
        name="JPEG 2000",
        category="images",
        exts=["jp2", "jpg2"],
        mime="image/jp2",
        summary=(
            "A JP2 file wraps a JPEG 2000 codestream in named boxes. The image header and "
            "colour information sit outside the codestream; coding parameters and tile data sit inside it."
        ),
        sample_note=(
            "A 175-byte JP2 file made for this book holding four lossless 8-bit greyscale samples. "
            "Opening a JP2 file of your own shows its raw bytes; this sheet has no built-in parser "
            "for other JP2 files."
        ),
        sample_label="2 × 2 greyscale (lossless 5/3)",
        spec_intro=[
            "Specification: ITU-T T.800 (August 2002), Annex A for codestream markers and Annex I for JP2. RFC 3745 registers `.jp2` (preferred), `.jpg2` and `image/jp2`.",
        ],
        spec_mapped=[
            "Signature box (`jP  `), file type box (`ftyp`), and image header box (`jp2h`) with `ihdr` and `colr`.",
            "Codestream box (`jp2c`) containing `SOC`, `SIZ`, `COD`, `QCD`, `SOT`, `SOD`, the 9-byte coded packet and `EOC`.",
        ],
        spec_limits=[
            "The usual `LBox` field counts the entire box; value 1 introduces an eight-byte `XLBox` length, and value 0 extends to end of file.",
            "Part 1 defines reversible and irreversible coding paths; this sample uses the reversible 5/3 path with one tile-part and one component.",
            "The map keeps the nine coded packet bytes together instead of assigning separate offsets to their bit-coded header and body.",
            "The mapped boxes and codestream markers define lengths and fixed signatures, with no packet checksum.",
            "This sheet maps its built-in generated sample only. Opening another JP2 file shows raw bytes.",
        ],
        spec_links=[
            ("ITU-T T.800 (08/2002), core coding system PDF", "https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-T.800-200208-S!!PDF-E&type=items"),
            ("RFC 3745, MIME type registrations for JPEG 2000", "https://www.rfc-editor.org/rfc/rfc3745"),
        ],
        faq=[
            ("How do I recognise JP2?",
             "The first 12 bytes are `00 00 00 0C 6A 50 20 20 0D 0A 87 0A`. They form a complete signature box."),
            ("What is the difference between JP2 and a raw codestream?",
             "JP2 adds a signature box, a file type box and image metadata. A raw codestream begins directly with the `SOC` marker `FF 4F`, which JP2 wraps inside its `jp2c` box."),
            ("Which box gives the dimensions?",
             "`ihdr`, the first child of `jp2h`, stores height before width. The `SIZ` marker segment repeats the geometry inside the codestream."),
            ("How does this file say it is greyscale?",
             "The `colr` box uses method 1 with enumerated colour space 17, which is greyscale in ITU-T T.800."),
            ("What bounds the tile-part?",
             "The `SOT` field `Psot` counts bytes from the `SOT` marker through the end of the tile-part data. Zero means the last tile-part runs to `EOC`; this sample stores 23 bytes."),
            ("Where does the codestream finish?",
             "The `EOC` marker `FF D9` closes the codestream."),
        ],
        links=[
            ("ITU-T T.800 (08/2002), core coding system PDF", "https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-T.800-200208-S!!PDF-E&type=items"),
            ("RFC 3745, MIME type registrations for JPEG 2000", "https://www.rfc-editor.org/rfc/rfc3745"),
        ],
        imhex_topic=None,
        posters=[],
        home=[],
    )
