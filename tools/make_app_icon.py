#!/usr/bin/env python3
"""Renders the macOS, iOS, and web icons from the two SVG sources.

    python3 tools/make_app_icon.py          (needs Playwright with Chromium, as the browser tests do)

Reads, as the sources:

  apple/AppIcon/CodexIcon-dark.svg, CodexIcon-light.svg

and writes:

  apple/AppIcon.icon/            the Mac app's icon (an Icon Composer file)
  apple/App/Assets.xcassets/AppIcon.appiconset/  the iOS app's icon
  src/favicon.html               the page's icon, as <link> tags that tools/build.py puts in
                                 the <head> of dist/index.html (so also in CODEX_LMS.html);
                                 run tools/chapters.py and tools/build.py after this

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

The page's icon is the same drawing for a browser tab: the tile with its corners
rounded, the folder drawn larger and the lines heavier so that it holds up at 32
and 64 pixels, in a light and a dark version that follow the browser's colour
scheme, plus a 180 pixel square for iOS's "Add to Home Screen". The pictures are
inlined as data: URIs, since the page must make no request (test/offline.py).

Every PNG is tagged as sRGB. The output does not change from run to run.
"""

import base64
import json
import pathlib
import re
import struct
import tempfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "apple" / "AppIcon"
ICON = ROOT / "apple" / "AppIcon.icon"
IOS_ICON = ROOT / "apple" / "App" / "Assets.xcassets" / "AppIcon.appiconset"
FAVICON = ROOT / "src" / "favicon.html"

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


def favicon(svg, px):
    """A master drawn for a tab: lines about one device pixel wide or more, the
    folder 20% larger than on the Mac (the tile's corners stay rounded), the
    second text line dropped at 32 px, and a larger cursor."""
    head = '<g transform="translate(100 100) scale(8.24)">'
    inner = swap(svg, head, "\n").split("\n", 1)[1].rsplit("</g></svg>", 1)[0]
    line = {32: 2.9, 64: 1.7}[px]
    height = {32: 4.6, 64: 3.6}[px]
    # outline, seams and the tile's rim light: stroke width
    inner = re.sub(r'(stroke="#[0-9A-F]{6}" stroke-opacity="[0-9.]+" stroke-width=)"0\.[67]"',
                   lambda m: f'{m.group(1)}"{line}"', inner)
    # the three text lines, each keeping its centre
    inner = re.sub(r'<rect x="(\d+)" y="([\d.]+)" width="(\d+)" height="3" rx="0.8"',
                   lambda m: f'<rect x="{m.group(1)}" y="{float(m.group(2)) + 1.5 - height / 2:.2f}" '
                             f'width="{m.group(3)}" height="{height}" rx="{height / 3:.2f}"', inner)
    if px == 32:
        inner = swap(inner, re.search(r'<rect x="24" y="[\d.]+" width="22"[^>]*></rect>', inner).group(0), "")
    cw, ch = {32: (14, 6.4), 64: (11.5, 4.8)}[px]
    inner = swap(inner, '<rect x="24" y="72" width="10" height="4" rx="1.2"',
                 f'<rect x="24" y="{74 - ch / 2:.2f}" width="{cw}" height="{ch}" rx="{ch / 4:.2f}"')
    folder = inner.index('<path d="M14.3 21.3')
    inner = (inner[:folder] + '<g transform="translate(50 50) scale(1.2) translate(-50 -50)">'
             + inner[folder:] + "</g>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" '
            f'viewBox="0 0 100 100">{inner}</svg>')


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
    sources = {name: (SOURCES / f"CodexIcon-{name}.svg").read_text() for name in ("light", "dark")}
    layers = {name: fullbleed(svg) for name, svg in sources.items()}
    (ICON / "Assets").mkdir(parents=True, exist_ok=True)
    (ICON / "icon.json").write_text(json.dumps(ICON_JSON, indent=2) + "\n")
    jobs = [(svg, ICON / "Assets" / f"{name}.png", 1024) for name, svg in layers.items()]
    IOS_ICON.mkdir(parents=True, exist_ok=True)
    (IOS_ICON / "Contents.json").write_text(json.dumps({
        "images": [{"filename": "AppIcon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
        "info": {"author": "xcode", "version": 1},
    }, indent=2) + "\n")
    jobs.append((layers["light"], IOS_ICON / "AppIcon.png", 1024))
    render(jobs)
    for _, png, _ in jobs:
        tag_srgb(png)

    # The page's icon: tab pictures for each colour scheme, and the iOS one.
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="app-icon-"))
    jobs = [(favicon(sources[name], px), scratch / f"{name}-{px}.png", px)
            for name in ("light", "dark") for px in (32, 64)]
    jobs.append((layers["light"], scratch / "touch-180.png", 180))
    render(jobs)

    def uri(png):
        tag_srgb(png)
        return "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode("ascii")

    links = [f'<link rel="icon" type="image/png" sizes="{px}x{px}" href="{uri(scratch / f"{name}-{px}.png")}" '
             f'media="(prefers-color-scheme: {name})">' for name in ("light", "dark") for px in (32, 64)]
    links.append(f'<link rel="apple-touch-icon" href="{uri(scratch / "touch-180.png")}">')
    FAVICON.write_text("\n".join(links) + "\n")


if __name__ == "__main__":
    main()
