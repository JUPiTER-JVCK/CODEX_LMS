# RTF

**Summary.** [SOURCE 1] Rich Text Format represents a document as text, control words and nested groups. A group can limit a formatting change or send its contents to a destination such as the font table.

**Extension and MIME type.** [SOURCE 2] `.rtf`, `application/rtf` or `text/rtf`.

**Specification.** [SOURCE 1] Microsoft *Rich Text Format (RTF) Version 1.5 Specification*, opened in a public HTML mirror.

**Posters.** [TESTED] `rtf`.

## Structure

[TESTED] The 70-byte sample contains one plain paragraph with a bold word. Pandoc parsed the paragraph and preserved its bold formatting. UnRTF extracted the expected text.

Run `python3.12 docs/anatomy/research/rtf-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | sig | Opening brace | [TESTED] {. Opens the outer document group. |
| 1 | 5 | hdr | RTF version | [TESTED] 1. The control word is rtf with parameter 1. |
| 6 | 5 | hdr | Character set | [TESTED] ANSI. Declares the document character set. |
| 11 | 6 | hdr | Default font | [TESTED] Font 0. Selects the default font table entry. |
| 17 | 9 | hdr | Font table group | [TESTED] fonttbl. Starts the font-table destination. |
| 26 | 10 | hdr | Font entry | [TESTED] Font 0, unknown family. Opens an entry and declares fnil. |
| 36 | 5 | str | Font name | [TESTED] Wave. A semicolon terminates the name. |
| 41 | 2 | hdr | Font table closing braces | [TESTED] Two braces. Close the font entry and then the font table. |
| 43 | 4 | hdr | Select font | [TESTED] Font 0. The space terminates the control word. |
| 47 | 7 | str | Ordinary text | [TESTED] Normal. The trailing space belongs to the paragraph. |
| 54 | 4 | hdr | Bold group start | [TESTED] Bold on. Opens a local group and enables bold. |
| 58 | 4 | str | Bold text | [TESTED] Bold. Inherits bold from the group. |
| 62 | 1 | hdr | Bold group end | [TESTED] One closing brace. Returns to the surrounding formatting. |
| 63 | 1 | str | Full stop | [TESTED] Full stop. Ordinary punctuation after the bold group. |
| 64 | 4 | hdr | Paragraph end | [TESTED] par. Ends the paragraph. |
| 68 | 1 | hdr | Final brace | [TESTED] One closing brace. Closes the outer document group. |
| 69 | 1 | gap | Line ending | [TESTED] LF. Ends the source line. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the root group, RTF version and default font.
2. [TESTED] Find the Wave font name in entry zero.
3. [TESTED] Follow the plain text into the local bold group. The full stop follows the closing brace.
4. [TESTED] Close the outer group.
<!-- END GENERATED tour -->

## Limits

- [TESTED] The sample uses ASCII text, one font entry and one local formatting group.
- [SOURCE 1] Real documents may include other character encodings, Unicode controls, pictures, binary data and destinations. Their byte sequences must be read in context.
- [SOURCE 1] The RTF document syntax defines no file checksum.

## Questions and answers

**What starts the document?** [SOURCE 1] An opening brace and the RTF version control word, normally `{\rtf1`.

**What is a control word?** [SOURCE 1] It begins with a backslash and letters, optionally followed by a signed decimal parameter. A space that delimits it is consumed by the reader.

**How are literal braces stored?** [SOURCE 1] Escape them with backslashes. An unescaped brace opens or closes a group.

**Why is the final full stop plain?** [TESTED] The closing brace of the bold group restores the surrounding formatting before the full stop.

**What does the font table supply?** [SOURCE 1] It associates numeric font identifiers with font definitions. [TESTED] In this sample, font zero is Wave.

**What does the line ending do?** [SOURCE 1] Literal carriage returns and line feeds outside binary data can separate source lines. A `\par` control marks a paragraph break.

## Web references

- [SOURCE 1] [Microsoft RTF 1.5 specification, public mirror](https://www.biblioscape.com/rtf15_spec.htm)
- [SOURCE 2] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
