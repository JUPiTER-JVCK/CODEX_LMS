"""Shared helpers for the Field Projects (iTERMiNAL) chapters, chapters/ch_itp_*.py.

Every chapter pins the tool version in one "About the tool" callout, warns in one "Use it on what is yours" callout,
lists its features in a Toolbox table, and carries its project files in an `itpkit` widget. The files come from
labs/itp/<project>/ (written by tools/make_itp_samples.py); each is stored raw-deflated with its CRC-32 and sizes, so the
page can assemble a real ZIP without decompressing and can still save a single file. Numbers quoted in prose are read
from the same files here, at build time, so the text cannot drift from the samples."""
import base64, hashlib, json, os, zlib
from lib import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'itp')
VERSION, COMMIT = '7.3.3', '108f351'
SECTION = 'Field Projects (iTERMiNAL)'
REPO = 'https://github.com/JUPiTER-JVCK/iTERMiNAL'

with open(os.path.join(LABS, 'manifest.json'), encoding='utf-8') as _f:
    MANIFEST = json.load(_f)


def raw(project, name):
    with open(os.path.join(LABS, project, name), 'rb') as f:
        return f.read()


def text(project, name):
    return raw(project, name).decode('utf-8')


def meta(project, name):
    for e in MANIFEST[project]:
        if e['name'] == name:
            return e
    raise KeyError(project + '/' + name)


def files(project):
    """Every file of a project, folders included (p09-shop is a small site), in a stable order."""
    base, out = os.path.join(LABS, project), []
    for dp, dn, fn in os.walk(base):
        dn.sort()
        for n in sorted(fn):
            out.append(os.path.relpath(os.path.join(dp, n), base).replace(os.sep, '/'))
    return out


def about(*features):
    """The one place a chapter names the tool and its version."""
    return CALLOUT('note', 'About the tool',
                   'This project uses **iTERMiNAL ' + VERSION + '**, a macOS terminal app ([source](' + REPO + '), described here as of commit `' + COMMIT + '`). '
                   'The features it uses: ' + '; '.join(features) + '. '
                   'Every feature is set beside the ordinary command that does the same job, so the project works without the app too, and the labs on this page are models that run here and send nothing. '
                   'Where the program and this chapter ever disagree, the program is right and the chapter is out of date.')


def danger(*rules):
    return CALLOUT('danger', 'Use it on what is yours',
                   *(['Work only on files, machines and networks you own or have written permission to test. The rules in [Rules, Law and Your Lab](#hack-rules) apply to every step. '
                      'Every name and address in this project is reserved for examples or documentation (`.test`, `.example`, `example.com`, `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) or belongs to the lab you build yourself.']
                     + list(rules)))


def weak(*body):
    return CALLOUT('warn', 'What this lab deliberately makes weak', *body)


def toolbox(rows):
    """rows: (what you do, in iTERMiNAL, without it)."""
    return TABLE(['What you do', 'In iTERMiNAL', 'Without it'], rows, title='Toolbox')


def packed(name, b, what=''):
    """One file for the itpkit widget: raw-deflated, with everything a ZIP entry needs."""
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(b) + c.flush()
    return {'name': name, 'size': len(b), 'crc': zlib.crc32(b) & 0xffffffff, 'sha256': hashlib.sha256(b).hexdigest(),
            'z': base64.b64encode(z).decode('ascii'), 'zsize': len(z), 'what': what}


def kit(project, intro, title=None):
    out = []
    for n in files(project):
        try:
            what = meta(project, n)['what']
        except KeyError:
            what = ''
        out.append(packed(n, raw(project, n), what))
    return WIDGET('itpkit', project=project, title=title or project, intro=intro, files=out)


def fmt_bytes(n):
    return '{:,} bytes'.format(n)
