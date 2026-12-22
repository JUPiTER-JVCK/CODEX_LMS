#!/usr/bin/env python3
"""Turn Ange Albertini's file-format posters (github.com/corkami/pics) into the small pictures embedded in the book.

usage: python3 -I tools/posters.py PICS_CHECKOUT      needs Pillow 11.3 or later (AVIF); not part of the build or CI

Reads data/posters/list.txt and writes data/posters/<id>.avif and data/posters/index.json. Only posters that carry a
CC BY notice are in the list; the originals are larger, and every card in the book links to them.
"""
import io, json, os, sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data/posters')
WIDE = {'pe101': 2000, 'pe102': 2000, 'elf101': 1900, 'macho101': 1900, 'class101': 1900, 'com101': 1700, 'pdf101': 1700, 'wav101': 1700, 'crypto-modes': 1500, 'x86': 1257, 'x64': 1257}


def one(job):
    ident, path = job
    im = Image.open(path).convert('RGB')
    width = min(im.width, WIDE.get(ident, 1100))
    if width < im.width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS, reducing_gap=3.0)
    b = io.BytesIO()
    im.save(b, 'AVIF', quality=32, speed=6, subsampling='4:4:4')
    with open(os.path.join(OUT, ident + '.avif'), 'wb') as f:
        f.write(b.getvalue())
    return ident, im.size, len(b.getvalue())


def main():
    src, rows = sys.argv[1], []
    for line in open(os.path.join(OUT, 'list.txt'), encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            rows.append(line.rstrip('\n').split('|'))
    with ProcessPoolExecutor() as pool:
        done = {i: (size, n) for i, size, n in pool.map(one, [(r[0], os.path.join(src, r[1])) for r in rows])}
    index = [{'id': i, 'title': title, 'group': group, 'about': about, 'src': path, 'w': done[i][0][0], 'h': done[i][0][1]} for i, path, title, group, about in rows]
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in index) + '\n]\n')
    for name in os.listdir(OUT):
        if name.endswith('.avif') and name[:-5] not in done:
            os.remove(os.path.join(OUT, name))
    print(len(index), 'posters,', sum(n for _, n in done.values()) // 1024, 'KB; largest', sorted(((n // 1024, i) for i, (_, n) in done.items()), reverse=True)[:6])


if __name__ == '__main__':
    main()
