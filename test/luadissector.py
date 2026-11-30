"""Check the Lua dissector section of the Wireshark chapter against a real tshark.

Every FILE block and every terminal transcript in that section is taken from the chapter itself:
the files are written to a scratch folder, each `$ command` is run there, and its output must equal
what the chapter shows. The exercise solution is applied to labp.lua and must flag packet 5 only.

usage: python3 test/luadissector.py        (needs tshark and python3; skips if tshark is missing)
Lua is switched off when Wireshark runs as root, so as root the commands run as user nobody.
"""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
if not shutil.which('tshark'):
    print('skip: tshark not installed'); sys.exit(0)
import importlib.util
spec = importlib.util.spec_from_file_location('ch', os.path.join(ROOT, 'chapters', 'ch_5_wireshark.py'))
ch = importlib.util.module_from_spec(spec); spec.loader.exec_module(ch)

start = next(i for i, b in enumerate(ch.blocks) if b['t'] == 'h' and b.get('id') == 'lua-dissector')
end = next(i for i, b in enumerate(ch.blocks) if i > start and (b['t'] in ('exercise', 'checkpoint', 'project') or (b['t'] == 'h' and b['level'] == 2)))
sec = ch.blocks[start:end]
files = {b['attrs']['name']: b['code'] for b in sec if b['t'] == 'code' and b['lang'] == 'file'}
terms = [b['code'] for b in sec if b['t'] == 'code' and b['lang'] == 'term']
assert {'make_labp.py', 'skeleton.lua', 'labp.lua'} <= set(files), files.keys()

work = tempfile.mkdtemp(prefix='labp-')
os.chmod(work, 0o777)
for n, c in files.items():
    open(os.path.join(work, n), 'w').write(c + '\n')
# the "no bounds check" variant that the chapter shows the output of
s = files['labp.lua']
a, b = s.index('    local have'), s.index('    local kind')
open(os.path.join(work, 'nocheck.lua'), 'w').write(s[:a] + '    t:add(f.label, buffer(HEADER, n))\n\n' + s[b:])
for n in os.listdir(work):
    os.chmod(os.path.join(work, n), 0o644)

prefix = ['setpriv', '--reuid=65534', '--regid=65534', '--clear-groups'] if os.geteuid() == 0 else []
def run(cmd):
    r = subprocess.run(prefix + ['env', 'HOME=' + work, 'bash', '-c', cmd], cwd=work, capture_output=True, text=True)
    out = [l.rstrip() for l in (r.stdout + r.stderr).split('\n')]
    while out and not out[-1]: out.pop()
    return out

bad = 0
n_cmds = 0
for t in terms:
    cmds, cur = [], None
    for line in t.split('\n'):
        if line.startswith('$ '):
            cur = [line[2:], []]; cmds.append(cur)
        else:
            cur[1].append(line.rstrip())
    for cmd, want in cmds:
        while want and not want[-1]: want.pop()
        got = run(cmd); n_cmds += 1
        if got != want:
            bad += 1
            print('FAIL:', cmd); print('  chapter :', want); print('  tshark  :', got)

# exercise: apply the printed solution and check it flags packet 5 and only packet 5
ex = next(b for b in ch.blocks if b.get('t') == 'exercise' and b['id'] == 'wireshark-ex-lua-freezer-warning')
sol = ex['solution']
snippet = sol[sol.index('    local celsius'):sol.index('    end\n') + len('    end\n')]
src = files['labp.lua']
assert '    pinfo.cols.info =' in src
open(os.path.join(work, 'solution.lua'), 'w').write(src.replace('    pinfo.cols.info =', snippet + '\n    pinfo.cols.info =', 1))
os.chmod(os.path.join(work, 'solution.lua'), 0o644)
got = run("tshark -r labp.pcap -X lua_script:solution.lua -Y '_ws.expert.severity == \"Warning\"' -T fields -e frame.number")
n_cmds += 1
if got != ['5']:
    bad += 1; print('FAIL: exercise solution flags', got, 'expected [5]')

shutil.rmtree(work, ignore_errors=True)
print('%d commands checked, %d failed' % (n_cmds, bad))
sys.exit(1 if bad else 0)
