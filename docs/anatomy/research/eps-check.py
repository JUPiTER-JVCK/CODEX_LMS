"""Map an original, single triangular drawing in an EPSF 3.0 file."""

import re
import shutil
import subprocess
import sys

from research_model import Sample, require


def make_sample():
    s = Sample("sample.eps", "eps")
    s.group("DSC header")
    s.add("sig", "EPSF identification", "%!PS-Adobe-3.0 EPSF-3.0", "Identifies a text EPS file.", b"%!PS-Adobe-3.0 EPSF-3.0\n")
    s.add("hdr", "Bounding box", "1 1 8 7", "Lower-left and upper-right coordinates in points.", b"%%BoundingBox: 1 1 8 7\n")
    s.add("hdr", "End of comments", "EndComments", "Ends the DSC header comment section.", b"%%EndComments\n")
    s.group("Drawing")
    for name, val, desc, line in [
        ("Start path", "newpath", "Starts an empty path.", b"newpath\n"),
        ("First point", "(1, 1)", "Moves the current point.", b"1 1 moveto\n"),
        ("Second point", "(8, 1)", "Adds the base of the triangle.", b"8 1 lineto\n"),
        ("Third point", "(4, 7)", "Adds the second edge.", b"4 7 lineto\n"),
        ("Close path", "closepath", "Returns to the first point.", b"closepath\n"),
        ("Fill", "fill", "Fills the triangle with the current colour.", b"fill\n"),
        ("Output page", "showpage", "Makes the marks available to a standalone interpreter.", b"showpage\n"),
    ]:
        s.add("dat", name, val, desc, line)
    s.group("End comment")
    s.add("hdr", "DSC end marker", "%%EOF", "Marks the end of the EPS source.", b"%%EOF\n")
    s.step("DSC header", "Read the EPSF identification and the rectangle that bounds the drawing.")
    s.step("Drawing", "Follow the three points, close the outline and fill it.")
    s.step("End comment", "Read the DSC end-of-file comment.")
    return s


def verify(s):
    bbox = re.search(rb"^%%BoundingBox: (.+)$", s.data, re.M)
    points = [(int(x), int(y)) for x, y in re.findall(rb"^(\d+) (\d+) (?:move|line)to$", s.data, re.M)]
    xs, ys = zip(*points)
    declared = tuple(map(int, bbox[1].split()))
    require(declared == (min(xs), min(ys), max(xs), max(ys)) and s.data.endswith(b"%%EOF\n"),
            "Wrong EPS bounds or ending")
    if shutil.which("gs") is None:
        print("SKIP gs: command not installed", file=sys.stderr)
        return
    result = subprocess.run(["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=bbox", "-"],
                            input=bytes(s.data), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            timeout=20, check=True).stdout
    actual = re.search(rb"^%%HiResBoundingBox: (.+)$", result, re.M)
    require(actual is not None, "Ghostscript did not report painted bounds")
    values = tuple(map(float, actual[1].split()))
    require(len(values) == 4 and all(abs(a - b) < 0.1 for a, b in zip(values, declared)),
            f"Ghostscript measured different painted bounds: {values}")
    print("PASS Ghostscript bbox", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
