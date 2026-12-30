#!/usr/bin/env python3
"""Generate packages/anatomy/own/eps.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "eps",
        name="EPS",
        category="documents",
        exts=["eps", "epsf"],
        mime="application/postscript",
        summary=(
            "Encapsulated PostScript describes a graphic for inclusion in a larger PostScript "
            "document. Its Document Structuring Conventions comments identify the file and bound "
            "the marks."
        ),
        sample_note=(
            "A 132-byte text EPS graphic made for this book that draws and fills one triangle. "
            "Opening an `.eps` file of your own shows its raw bytes; this sheet has no built-in "
            "parser for other EPS files."
        ),
        sample_label="One filled triangle (132 bytes)",
        spec_intro=[
            "Specification: Adobe Encapsulated PostScript File Format Specification, version 3.0 (Technical Note 5002), summarised by the Library of Congress format description and Artifex Ghostscript documentation. Common extensions are `.eps` and `.epsf` (`application/postscript`).",
        ],
        spec_mapped=[
            "Header comment (`%!PS-Adobe-3.0 EPSF-3.0`) and bounding box comments (`%%BoundingBox` and `%%HiResBoundingBox`).",
            "PostScript path commands moving to `(1, 1)`, drawing two straight edges to `(8, 1)` and `(4, 7)`, closing and filling.",
            "Trailing `%%EOF` comment marking the end of the file.",
        ],
        spec_limits=[
            "This is the plain-text EPS form. An EPS file can also carry a preview image, including inside a DOS EPS binary wrapper.",
            "EPS embeds a PostScript program with constraints that let an importer place it inside another document. This sample uses only a path and fill.",
            "The text EPS identification and bounding comments do not include a content checksum.",
            "This sheet maps its built-in generated sample only. Opening another EPS file shows raw bytes.",
        ],
        spec_links=[
            ("Library of Congress, Encapsulated PostScript", "https://www.loc.gov/preservation/digital/formats/fdd/fdd000246.shtml"),
            ("Artifex, Using Ghostscript", "https://ghostscript.readthedocs.io/en/latest/Use.html"),
        ],
        faq=[
            ("How do I recognise this EPS file?",
             "The first line reads `%!PS-Adobe-3.0 EPSF-3.0`."),
            ("What are the four bounding-box values?",
             "Lower-left X and Y, then upper-right X and Y, in PostScript points."),
            ("Where does the picture live?",
             "The body moves to the first point, adds two straight segments, closes the path and fills it."),
            ("Can EPS contain a preview image?",
             "Yes. A preview lets applications place an EPS graphic without interpreting its PostScript."),
            ("What closes the document structure?",
             "The `%%EOF` comment at the end of the file marks the end of the PostScript stream."),
        ],
        links=[
            ("Library of Congress, Encapsulated PostScript", "https://www.loc.gov/preservation/digital/formats/fdd/fdd000246.shtml"),
            ("Artifex, Using Ghostscript", "https://ghostscript.readthedocs.io/en/latest/Use.html"),
        ],
        imhex_topic=None,
        posters=["eps"],
        home=[],
    )
