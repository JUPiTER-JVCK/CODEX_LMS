#!/usr/bin/env python3
"""Renders the Mac app's icon from its two SVG sources.

    python3 tools/make_app_icon.py          (needs Playwright with Chromium, as the browser tests do)

Reads, as the sources:

  apple/AppIcon/CodexIcon-dark.svg, CodexIcon-light.svg

and writes:

  apple/AppIcon.icon/            the app's icon (an Icon Composer file)

The icon is a folder (the course's files) on a graphite (dark) or silver (light)
tile. Its tab and its text block hold the book's title and lines; the lower
part, the lightest, is the live one, with the only coloured mark, a
phosphor-green cursor. Both versions share one flat, inked look: a bold outline
round the folder, solid seam and text lines, and three flat tones. The ink is
black in both, on charcoal greys in the dark icon and on silver greys in the
light one. No layer is pure black, which clips on XDR screens (the dark icon's
ink is #101113). The SVGs are 1024x1024 masters on Apple's classic macOS icon
grid (824pt body, 100pt margin, shadow built in) with no text, so rendering
needs no font.

AppIcon.icon is compiled by Xcode 26 into the app. It holds one full-bleed layer
per appearance (the masters with the margin, the outer shadow and the rounded
corners taken off: macOS cuts the corners and adds its own edge and shadow), so
from macOS 26 the Dock, Finder, Launchpad and the app switcher each show the
light or the dark icon to match the Mac's appearance. Before macOS 26 the app
has one icon, the light one, which Xcode also writes out as an .icns.

Every PNG is tagged as sRGB. The output does not change from run to run.
"""

import json
import pathlib
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "apple" / "AppIcon"
ICON = ROOT / "apple" / "AppIcon.icon"

# AppIcon.icon/icon.json: one group, one layer, whose picture is the light one
# and, under the dark appearance, the dark one. The system's own glass,
# highlight and translucency are off so that the flat artwork stays as drawn.
ICON_JSON = {
    "groups": [
        {
            "layers": [
                {
                    "glass": False,
                    "image-name-specializations": [
                        {"value": "light.png"},
                        {"appearance": "dark", "value": "dark.png"},
                    ],
                    "name": "Folder",
                }
            ],
            "shadow": {"kind": "neutral", "opacity": 0.5},
            "specular": False,
            "translucency": {"enabled": False, "value": 0.5},
        }
    ],
    "supported-platforms": {"squares": ["macOS"]},
}


def swap(text, old, new):
    """str.replace that fails loudly if the master no longer has `old`."""
    if text.count(old) != 1:
        raise SystemExit(f"make_app_icon: expected one {old!r} in the master, "
                         f"found {text.count(old)}; update fullbleed() to match")
    return text.replace(old, new)


def fullbleed(svg):
    """A master as an Icon Composer layer: the tile fills the whole 1024 square.

    The classic master has a 100pt margin round an 824pt tile with rounded
    corners, a rim light and a soft shadow outside it. macOS 26 supplies the
    corners, the edge and the shadow itself, so those come off and the same
    drawing is scaled up from 824 to 1024 (8.24 to 10.24).
    """
    svg = swap(svg, '<defs><filter id="ish" x="-20%" y="-20%" width="140%" height="140%">'
                    '<feGaussianBlur stdDeviation="14"></feGaussianBlur></filter></defs>', "")
    svg = swap(svg, '<rect x="100" y="110" width="824" height="824" rx="185.4" fill="#000000" '
                    'fill-opacity="0.32" filter="url(#ish)"></rect>', "")
    svg = swap(svg, "translate(100 100) scale(8.24)", "scale(10.24)")
    svg = swap(svg, '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="url(#tg)">',
               '<rect x="0" y="0" width="100" height="100" fill="url(#tg)">')
    svg = swap(svg, '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="url(#th)">',
               '<rect x="0" y="0" width="100" height="100" fill="url(#th)">')
    svg = swap(svg, '<rect x="0.4" y="0.4" width="99.2" height="99.2" rx="22.1" fill="none" '
                    'stroke="url(#tr)" stroke-width="0.8"></rect>', "")
    return svg


def render(jobs):
    """jobs: [(svg_text, png_path, pixels)]. One Chromium for all of them."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for svg, png, px in jobs:
            page = browser.new_page(viewport={"width": px, "height": px})
            page.set_content(
                "<style>html,body{margin:0;background:transparent}"
                f"svg{{display:block;width:{px}px;height:{px}px}}</style>" + svg)
            page.screenshot(path=str(png), omit_background=True)
            page.close()
        browser.close()


def tag_srgb(path):
    """Marks a PNG as sRGB (sRGB, gAMA and cHRM chunks) so the colours are not
    left to a guess. Headless Chromium renders in sRGB but writes no profile."""
    data = pathlib.Path(path).read_bytes()
    sig, pos, chunks = data[:8], 8, []
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        chunks.append((data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]))
        pos += 12 + n

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    colour = [
        chunk(b"sRGB", b"\x00"),                                 # perceptual
        chunk(b"gAMA", struct.pack(">I", 45455)),
        chunk(b"cHRM", struct.pack(">8I", 31270, 32900, 64000, 33000, 30000, 60000, 15000, 6000)),
    ]
    out = [sig]
    for kind, body in chunks:
        if kind in (b"sRGB", b"gAMA", b"cHRM", b"iCCP"):
            continue
        out.append(chunk(kind, body))
        if kind == b"IHDR":
            out.extend(colour)
    pathlib.Path(path).write_bytes(b"".join(out))


def main():
    (ICON / "Assets").mkdir(parents=True, exist_ok=True)
    (ICON / "icon.json").write_text(json.dumps(ICON_JSON, indent=2) + "\n")
    jobs = []
    for name in ("light", "dark"):
        svg = fullbleed((SOURCES / f"CodexIcon-{name}.svg").read_text())
        jobs.append((svg, ICON / "Assets" / f"{name}.png", 1024))
    render(jobs)
    for _, png, _ in jobs:
        tag_srgb(png)


if __name__ == "__main__":
    main()
