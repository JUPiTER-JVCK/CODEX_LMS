# EPS

**Summary.** [SOURCE 1] Encapsulated PostScript describes a graphic for inclusion in a larger PostScript document. Its Document Structuring Conventions comments identify the file and bound the marks.

**Extension and MIME type.** [SOURCE 1] `.eps` and `.epsf`. [SOURCE 2] `application/postscript`.

**Specification.** [SOURCE 1] Adobe *Encapsulated PostScript File Format Specification*, version 3.0, Technical Note 5002. [TESTED] The Adobe PDF and its web archive were unavailable from this session. I used the Library of Congress format description and Artifex's Ghostscript documentation. [SOURCE 3]

**Posters.** [TESTED] `eps`.

## Structure

[TESTED] The 132-byte sample draws one original triangle. Ghostscript interpreted it with the bbox device and measured the drawing bounds within 0.1 point of the header coordinates.

Run `python3.12 docs/anatomy/research/eps-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 24 | sig | EPSF identification | [TESTED] %!PS-Adobe-3.0 EPSF-3.0. Identifies a text EPS file. |
| 24 | 23 | hdr | Bounding box | [TESTED] 1 1 8 7. Lower-left and upper-right coordinates in points. |
| 47 | 14 | hdr | End of comments | [TESTED] EndComments. Ends the DSC header comment section. |
| 61 | 8 | dat | Start path | [TESTED] newpath. Starts an empty path. |
| 69 | 11 | dat | First point | [TESTED] (1, 1). Moves the current point. |
| 80 | 11 | dat | Second point | [TESTED] (8, 1). Adds the base of the triangle. |
| 91 | 11 | dat | Third point | [TESTED] (4, 7). Adds the second edge. |
| 102 | 10 | dat | Close path | [TESTED] closepath. Returns to the first point. |
| 112 | 5 | dat | Fill | [TESTED] fill. Fills the triangle with the current colour. |
| 117 | 9 | dat | Output page | [TESTED] showpage. Makes the marks available to a standalone interpreter. |
| 126 | 6 | hdr | DSC end marker | [TESTED] %%EOF. Marks the end of the EPS source. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the EPSF identification and the rectangle that bounds the drawing.
2. [TESTED] Follow the three points, close the outline and fill it.
3. [TESTED] Read the DSC end-of-file comment.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] This is the text EPS form. An EPS file can also carry a preview, including within a DOS EPS binary wrapper.
- [SOURCE 3] EPS embeds a PostScript program with constraints that let an importer place it within another document. This fixture uses a path and fill.
- [SOURCE 1] The text EPS identification and bounding comments do not include a content checksum.

## Questions and answers

**How do I recognise this EPS file?** [SOURCE 1] The first line reads `%!PS-Adobe-3.0 EPSF-3.0`.

**What are the four bounding-box values?** [SOURCE 1] Lower-left X and Y, then upper-right X and Y, in PostScript points.

**Where does the picture live?** [TESTED] The body moves to the first point, adds two straight segments, closes the path and fills it.

**Can EPS contain a preview image?** [SOURCE 1] Yes. A preview is useful to applications that place an EPS image without interpreting its PostScript.

**How was the bounding box checked?** [TESTED] The checker derives the extrema of all three vertices and compares them with the declared rectangle and the bounds reported by Ghostscript.

## Web references

- [SOURCE 1] [Library of Congress, Encapsulated PostScript](https://www.loc.gov/preservation/digital/formats/fdd/fdd000246.shtml)
- [SOURCE 2] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
- [SOURCE 3] [Artifex, Using Ghostscript](https://ghostscript.readthedocs.io/en/latest/Use.html)
