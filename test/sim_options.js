/* Run from the repository root: node test/sim_options.js */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'src/sim.js'), 'utf8');
const context = vm.createContext({ console });
vm.runInContext(source + '\nthis.SIM = SIM;', context);

const cases = [
  ['nl -ba n.txt', '     1\ta\n     2\t\n     3\tb\n'],
  ["nl -ba -s': ' n.txt", '     1: a\n     2: \n     3: b\n'],
  ['uniq -f 1 u.txt', '1 x\n3 y\n'],
  ['uniq -f 1 -c u.txt', '   2 1 x\n   1 3 y\n'],
  ["grep -rn --include='*.log' timeout d", 'd/service.log:2:timeout\n'],
  ['seq 1 9 | paste - - -', '1\t2\t3\n4\t5\t6\n7\t8\t9\n'],
  ['seq 1 4 | paste - - -', '1\t2\t3\n4\t\t\n'],
  ["name=codex; cat <<EOF\nhello $name\nEOF", 'hello codex\n'],
  ["name=codex; cat <<'EOF'\nhello $name\nEOF", 'hello $name\n'],
  ['setopt NO_CLOBBER; echo one > f.txt; echo two >| f.txt; cat f.txt', 'two\n'],
  ['false | true; echo "st=$? ps=$pipestatus"', 'st=0 ps=1 0\n'],
  ['setopt pipefail; false | true; echo "st=$? ps=$pipestatus"', 'st=1 ps=1 0\n'],
  ['find d -type f -name "*.txt" -print0 | sort -z | xargs -0 -n 1 basename', 'a b.txt\nc.txt\nnotes.txt\n'],
  ['join j1.txt j2.txt', '1 alpha 100\n3 gamma 300\n'],
  ["printf 'abcdefghij\\n' | fold -w 4", 'abcd\nefgh\nij\n'],
  ["printf 'one two three four\\n' | fold -s -w 10", 'one two \nthree four\n'],
  ["printf 'one two three four five six seven eight\\n' | fmt -w 15", 'one two three\nfour five six\nseven eight\n'],
  ["printf 'Hi\\n' | xxd", '00000000: 4869 0a                                  Hi.\n'],
  ["printf 'Hi\\n' | xxd -p", '48690a\n'],
  ["printf 'café ─' | xxd", '00000000: 6361 66c3 a920 e294 80                   caf.. ...\n'],
  ["printf 'café ─' | xxd -p", '636166c3a920e29480\n'],
  ["printf 'café ─' | xxd -p | xxd -r -p", 'café ─'],
  ["printf 'café ─' | xxd | xxd -r", 'café ─'],
  ["printf 'hello' | base64", 'aGVsbG8=\n'],
  ["printf 'aGVsbG8=' | base64 -d", 'hello'],
  ["printf 'café ─' | base64", 'Y2Fmw6kg4pSA\n'],
  ["printf 'Y2Fmw6kg4pSA\\n' | base64 -d", 'café ─'],
  ['false | true | false; echo "$pipestatus[1] ${pipestatus[2]} $pipestatus[3] ${#pipestatus}"', '1 0 1 3\n'],
  ['set -o pipefail; false | true; echo "st=$?"', 'st=1\n'],
  ['set -o noclobber; setopt CLOBBER; echo ok > j1.txt; cat j1.txt', 'ok\n'],
  ['setopt NO_CLOBBER; setopt CLOBBER; echo ok > j1.txt; cat j1.txt', 'ok\n'],
  ["name=codex; cat <<EOF\nhello $name, literal \\$name, tick `echo hi`\nEOF", 'hello codex, literal $name, tick hi\n'],
  ["name=codex; cat <<'EOF'\nhello $name, literal \\$name, tick `echo hi`\nEOF", 'hello $name, literal \\$name, tick `echo hi`\n'],
  ['join -a 1 j1.txt j2.txt', '1 alpha 100\n2 beta\n3 gamma 300\n'],
  ['join -a 2 j1.txt j2.txt', '1 alpha 100\n3 gamma 300\n4 400\n'],
  ['join -a 1 -a 2 j1.txt j2.txt', '1 alpha 100\n2 beta\n3 gamma 300\n4 400\n'],
  ['join -v 1 j1.txt j2.txt', '2 beta\n'],
  ['join -v 2 j1.txt j2.txt', '4 400\n'],
  ['join -a 1 -e MISSING -o 0,1.2,2.2 j1.txt j2.txt', '1 alpha 100\n2 beta MISSING\n3 gamma 300\n'],
  ['join -a 1 -a 2 -e - -o 0,1.2,2.2 j1.txt j2.txt', '1 alpha 100\n2 beta -\n3 gamma 300\n4 - 400\n'],
  ["printf 'café ─\\n' | fold -b -w 4", 'caf\né \n─\n'],
];

for (const [command, expected] of cases) {
  const shell = new context.SIM.Shell({ files: {
    'n.txt': 'a\n\nb\n',
    'u.txt': '1 x\n2 x\n3 y\n',
    'd/service.log': 'ready\ntimeout\n',
    'd/notes.txt': 'timeout\n',
    'd/a b.txt': 'space\n',
    'd/c.txt': 'plain\n',
    'j1.txt': '1 alpha\n2 beta\n3 gamma\n',
    'j2.txt': '1 100\n3 300\n4 400\n',
  } });
  const result = shell.run(command);
  const pass = result.status === 0 && result.out === expected && result.err === '';
  console.log((pass ? 'ok   ' : 'FAIL ') + command);
  if (!pass) {
    console.log('  expected:', JSON.stringify(expected), 'actual:', JSON.stringify(result));
    process.exitCode = 1;
  }
}

/* NO_CLOBBER refuses to overwrite an existing file without >| and continues after ; */
{
  const shell = new context.SIM.Shell({ files: { 'f.txt': 'keep\n' } });
  const r = shell.run('set -o noclobber; echo nope > f.txt; echo after');
  const after = shell.run('cat f.txt').out;
  const pass = r.status === 0 && /file exists/.test(r.err) && r.out === 'after\n' && after === 'keep\n';
  console.log((pass ? 'ok   ' : 'FAIL ') + 'NO_CLOBBER refuses overwrite and continues after ;');
  if (!pass) {
    console.log('  actual:', JSON.stringify({ r, after }));
    process.exitCode = 1;
  }
}

/* set -euo pipefail stops on failing command, failing pipeline, and unset variable */
{
  const s1 = new context.SIM.Shell({ files: {} });
  const r1 = s1.run('set -euo pipefail; false; echo after');
  const p1 = r1.status === 1 && r1.out === '';
  console.log((p1 ? 'ok   ' : 'FAIL ') + 'set -euo pipefail stops on false');
  if (!p1) { console.log('  actual:', JSON.stringify(r1)); process.exitCode = 1; }

  const s2 = new context.SIM.Shell({ files: {} });
  const r2 = s2.run('set -euo pipefail; false | true; echo after');
  const p2 = r2.status === 1 && r2.out === '';
  console.log((p2 ? 'ok   ' : 'FAIL ') + 'set -euo pipefail stops on failing pipeline');
  if (!p2) { console.log('  actual:', JSON.stringify(r2)); process.exitCode = 1; }

  const s3 = new context.SIM.Shell({ files: {} });
  const r3 = s3.run('set -euo pipefail; echo $UNSET_VAR; echo after');
  const p3 = r3.status === 1 && /parameter not set/.test(r3.err) && r3.out === '';
  console.log((p3 ? 'ok   ' : 'FAIL ') + 'set -euo pipefail fails on unset variable');
  if (!p3) { console.log('  actual:', JSON.stringify(r3)); process.exitCode = 1; }
}

/* Unsupported options are reported, never silently ignored */
{
  const shell = new context.SIM.Shell({ files: {} });
  const r = shell.run("printf 'hello\\n' | fmt -p '>'");
  const pass = r.status !== 0 && /not supported in the simulation/.test(r.err);
  console.log((pass ? 'ok   ' : 'FAIL ') + 'fmt -p reports unsupported option');
  if (!pass) { console.log('  actual:', JSON.stringify(r)); process.exitCode = 1; }
}

/* pendingHeredocs detects unfinished << and closes on delimiter */
{
  const fn = context.SIM.util.pendingHeredocs;
  const open = typeof fn === 'function' ? fn('cat <<EOF\n') : null;
  const closed = typeof fn === 'function' ? fn('cat <<EOF\nhello\nEOF\n') : null;
  const pass = Array.isArray(open) && open.length === 1 && open[0].delim === 'EOF' && Array.isArray(closed) && closed.length === 0;
  console.log((pass ? 'ok   ' : 'FAIL ') + 'pendingHeredocs tracks open and closed delimiters');
  if (!pass) { console.log('  actual:', JSON.stringify({ open, closed })); process.exitCode = 1; }
}
