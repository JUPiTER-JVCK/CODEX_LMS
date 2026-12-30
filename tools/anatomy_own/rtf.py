#!/usr/bin/env python3
"""Generate packages/anatomy/own/rtf.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "rtf",
        name="RTF",
        category="documents",
        exts=["rtf"],
        mime="application/rtf",
        summary=(
            "Rich Text Format represents a document as text, control words and nested groups. "
            "A group limits a formatting change or sends its contents to a destination such as "
            "the font table."
        ),
        sample_note=(
            "A 70-byte RTF document made for this book with one plain paragraph containing a bold "
            "word. Opening an `.rtf` file of your own shows its raw bytes; this sheet has no "
            "built-in parser for other RTF files."
        ),
        sample_label="One paragraph with a bold word (70 bytes)",
        spec_intro=[
            "Specification: Microsoft Rich Text Format (RTF) Version 1.5 Specification (public HTML mirror). Extensions use `.rtf` with media type `application/rtf` or `text/rtf`.",
        ],
        spec_mapped=[
            "Opening group `{` and RTF header control word (`\\rtf1`), character set and default font.",
            "Font table destination (`{\\fonttbl...}`) defining font zero (`Wave`).",
            "Paragraph body with a nested bold group (`{\\b Bold}`) followed by a plain full stop and closing brace.",
        ],
        spec_limits=[
            "This sample uses ASCII text, one font entry and one local formatting group.",
            "Real documents may include other character encodings, Unicode controls, pictures, binary data and destinations whose byte sequences depend on context.",
            "The RTF document syntax defines no file checksum.",
            "This sheet maps its built-in generated sample only. Opening another RTF file shows raw bytes.",
        ],
        spec_links=[
            ("Microsoft RTF 1.5 specification (mirror)", "https://www.biblioscape.com/rtf15_spec.htm"),
        ],
        faq=[
            ("What starts the document?",
             "An opening brace and the RTF version control word, normally `{\\rtf1`."),
            ("What is a control word?",
             "It begins with a backslash and letters, optionally followed by a signed decimal parameter. A space that delimits it is consumed by the reader."),
            ("How are literal braces stored?",
             "Escape them with backslashes. An unescaped brace opens or closes a group."),
            ("Why is the final full stop plain?",
             "The closing brace of the bold group restores the surrounding formatting before the full stop."),
            ("What does the font table supply?",
             "It associates numeric font identifiers with font definitions. In this sample, font zero is Wave."),
            ("What does the line ending do?",
             "Literal carriage returns and line feeds outside binary data can separate source lines. A `\\par` control marks a paragraph break."),
        ],
        links=[
            ("Microsoft RTF 1.5 specification (mirror)", "https://www.biblioscape.com/rtf15_spec.htm"),
        ],
        imhex_topic=None,
        posters=["rtf"],
        home=[],
    )
