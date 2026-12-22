"""Shared helpers for the build projects, chapters/ch_pr_*.py.

The files of a project live in labs/projects/<name>/ and are tested there (test/projects.py). A chapter shows them with
SRC, offers them for saving with KIT, and plays a web project in the page with PLAY, so text and code cannot drift apart.
kit.json in a project folder says in a few words what each file is; files it does not name are left out of the kit.
"""
import base64
import json
import os
import re

from itp import packed
from more import *          # noqa: F401,F403
from more import FILE, WIDGET, _ln

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'projects')
SECTION = 'Build projects'
REPO = 'https://github.com/JUPiTER-JVCK/CODEX_LMS/tree/main/labs/projects/'


def read(project, name):
    with open(os.path.join(LABS, project, name), encoding='utf-8') as f:
        return f.read()


def SRC(project, name, first=None, last=None, title=None):
    """A file of the project, or the part from the line that contains `first` up to and including the line that contains `last`."""
    lines = read(project, name).rstrip('\n').split('\n')
    if first is not None:
        at = [i for i, line in enumerate(lines) if first in line]
        assert len(at) >= 1, f'{project}/{name}: no line with {first!r}'
        lines = lines[at[0]:]
    if last is not None:
        at = [i for i, line in enumerate(lines) if last in line]
        assert at, f'{project}/{name}: no line with {last!r} after the start'
        lines = lines[:at[0] + 1]
    indent = min((len(x) - len(x.lstrip()) for x in lines if x.strip()), default=0)
    return FILE(title or (name if first is None and last is None else name + ' (part)'), '\n'.join(x[indent:] for x in lines))


def KIT(project, intro, title):
    what = json.loads(read(project, 'kit.json'))
    files = []
    for name, text in what.items():
        with open(os.path.join(LABS, project, name), 'rb') as f:
            files.append(packed(name, f.read(), text))
    return WIDGET('itpkit', project=project, title=title, intro=intro, files=files, into='~/lab/projects/',
                  made=f'The files are in <a href="{REPO}{project}">labs/projects/{project}</a> of the book’s repository, where they are tested with every change.')


def PLAY(project, scripts, title, height, page='index.html', style='style.css'):
    """A web project running in the page, with its real files in the editors. scripts: modules, joined in this order."""
    body = re.search(r'<body>\n?(.*?)</body>', read(project, page), re.S).group(1).rstrip()
    body = '\n'.join(line[2:] if line.startswith('  ') else line for line in body.split('\n'))
    js = '\n'.join(re.sub(r'^import .*\n', '', re.sub(r'^export ', '', read(project, s), flags=re.M), flags=re.M).strip('\n') + '\n' for s in scripts)
    code = f'---html\n{body}\n---css\n{read(project, style)}\n---js\n{js}'
    return {'t': 'code', 'lang': 'webplay', 'attrs': {'title': title, 'height': height, 'auto': 'off', 'tabs': 'js,css,html', 'devtools': 'console,elements'}, 'code': code, 'line': _ln()}


def SHOT(project, name, w, h, alt, caption=''):
    """A screenshot of the finished project, stored next to its code."""
    with open(os.path.join(LABS, project, name), 'rb') as f:
        data = base64.b64encode(f.read()).decode()
    return WIDGET('shot', src=f'data:image/{name.rsplit(".", 1)[1]};base64,{data}', w=w, h=h, alt=alt, caption=caption or alt)
