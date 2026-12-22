#!/usr/bin/env python3
"""Make the small files that the `polybuild` lab combines (data/polylab/*). Run by hand; the results are committed.

usage: python3 tools/polylab.py      needs Pillow for the four pictures; everything else is written byte by byte here
"""
import io, os, struct, zlib

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data/polylab')


def picture(word, colour):
    im = Image.new('RGB', (64, 40), colour)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 60, 36), outline='white')
    d.text((14 if len(word) > 3 else 21, 14), word, fill='white')
    return im


def save(name, data):
    with open(os.path.join(OUT, name), 'wb') as f:
        f.write(data)
    print(name, len(data))


def pil(im, fmt, **kw):
    b = io.BytesIO()
    im.save(b, fmt, **kw)
    return b.getvalue()


def zip_file(name, text):
    raw = text.encode()
    crc, n, size = zlib.crc32(raw), name.encode(), len(raw)
    local = struct.pack('<4s5H3I2H', b'PK\3\4', 10, 0, 0, 0, 0x5C21, crc, size, size, len(n), 0) + n + raw
    central = struct.pack('<4s6H3I5H2I', b'PK\1\2', 20, 10, 0, 0, 0, 0x5C21, crc, size, size, len(n), 0, 0, 0, 0, 0, 0) + n
    return local + central + struct.pack('<4s4H2IH', b'PK\5\6', 0, 0, 1, 1, len(central), len(local), 0)


def pdf_file(text):
    stream = b'BT /F1 18 Tf 20 40 Td (' + text.encode() + b') Tj ET'
    objects = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R]/Count 1>>',
               b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 220 100]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>',
               b'<</Length %d>>\nstream\n%s\nendstream' % (len(stream), stream), b'<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>']
    out, at = b'%PDF-1.4\n', []
    for i, o in enumerate(objects):
        at.append(len(out))
        out += b'%d 0 obj\n%s\nendobj\n' % (i + 1, o)
    xref = len(out)
    out += b'xref\n0 6\n0000000000 65535 f \n' + b''.join(b'%010d 00000 n \n' % a for a in at)
    return out + b'trailer\n<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % xref


def main():
    os.makedirs(OUT, exist_ok=True)
    save('png.png', pil(picture('PNG', '#257de0'), 'PNG', optimize=True))
    save('gif.gif', pil(picture('GIF', '#00875f').quantize(8), 'GIF'))
    save('jpg.jpg', pil(picture('JPEG', '#c2410c'), 'JPEG', quality=45, optimize=True))
    save('bmp.bmp', pil(picture('BMP', '#6a4ce2').quantize(16), 'BMP'))
    gz = zlib.compressobj(9, zlib.DEFLATED, -15)
    text = b'Hello from inside the gzip file.\n'
    body = gz.compress(text) + gz.flush()
    save('gz.gz', b'\x1f\x8b\x08\0\0\0\0\0\2\xff' + body + struct.pack('<II', zlib.crc32(text), len(text)))
    save('wasm.wasm', bytes.fromhex('0061736d01000000010501600001 7f030201000707010361646400000a06010400412a0b'.replace(' ', '')))
    save('zip.zip', zip_file('hello.txt', 'Hello from inside the ZIP file.\n'))
    save('pdf.pdf', pdf_file('Hello from the PDF'))
    save('html.html', b'<!doctype html><meta charset=utf-8><title>HTML</title><body style="font:20px sans-serif">Hello from the HTML page</body>\n')


if __name__ == '__main__':
    main()
