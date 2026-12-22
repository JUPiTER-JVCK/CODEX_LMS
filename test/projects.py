"""The code of the build projects (labs/projects/): its own tests, the file lists of the kits, and one real run of the assembly line.

usage: python3 test/projects.py [project ...] [--strict]
  a test that needs a tool you do not have is skipped and named; --strict turns that into a failure (CI installs everything)
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS = os.path.join(ROOT, 'labs', 'projects')
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')


def run(command, folder):
    r = subprocess.run(command, cwd=folder, env=ENV, capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


def check(name):
    folder, lines, bad = os.path.join(LABS, name), [], 0

    def say(ok, text, more=''):
        nonlocal bad
        lines.append(('ok   ' if ok else 'FAIL ') + name + ': ' + text)
        if not ok:
            bad += 1
            lines.append(more[-3000:])

    kit = json.load(open(os.path.join(folder, 'kit.json'), encoding='utf-8'))
    missing = [f for f in kit if not os.path.exists(os.path.join(folder, f))]
    say(not missing, 'the kit lists %d files, all there %s' % (len(kit), missing))

    names = os.listdir(folder)
    if any(re.fullmatch(r'test_.*\.py', f) for f in names):
        t = time.time()
        code, text = run([sys.executable, '-m', 'unittest', '-v'], folder)
        count, skipped = re.search(r'Ran (\d+) test', text), re.findall(r"skipped ['\"](.*?)['\"]", text)
        say(code == 0 and count and int(count[1]) > 0, '%s Python tests, %.0f s%s' % (count[1] if count else 'no', time.time() - t, '; skipped: ' + ', '.join(sorted(set(skipped))) if skipped else ''), text)
        if skipped and '--strict' in sys.argv:
            say(False, 'nothing may be skipped here')
    if any(f.endswith('.test.js') for f in names):
        code, text = run(['node', '--test'], folder)
        count = re.search(r'^\D*pass (\d+)', text, re.M)
        say(code == 0 and count and int(count[1]) > 0, '%s JavaScript tests' % (count[1] if count else 'no'), text)
    if name == 'ship':
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, 'projects', 'ship')       # it collects pages from its neighbours
            shutil.copytree(LABS, os.path.join(d, 'projects'), ignore=shutil.ignore_patterns('__pycache__', '*.pcap', 'logs'))
            for command in (['build.py'], ['check.py', 'site'], ['smoke.py']):
                code, text = run([sys.executable, *command], copy)
                say(code == 0, ' '.join(command) + ' in a fresh copy', text)
    return bad, '\n'.join(lines)


def main():
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    names = only or sorted(n for n in os.listdir(LABS) if os.path.isdir(os.path.join(LABS, n)))
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check, names))
    for _, text in results:
        print(text)
    bad = sum(b for b, _ in results)
    print('projects: %d, problems: %d' % (len(names), bad))
    sys.exit(1 if bad else 0)


main()
