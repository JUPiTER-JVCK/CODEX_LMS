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
  ["printf 'hello' | base64", 'aGVsbG8=\n'],
  ["printf 'aGVsbG8=' | base64 -d", 'hello'],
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

/* NO_CLOBBER refuses to overwrite an existing file without >| */
{
  const shell = new context.SIM.Shell({ files: { 'f.txt': 'keep\n' } });
  const r = shell.run('setopt NO_CLOBBER; echo nope > f.txt');
  const after = shell.run('cat f.txt').out;
  const pass = r.status === 1 && /file exists/.test(r.err) && after === 'keep\n';
  console.log((pass ? 'ok   ' : 'FAIL ') + 'NO_CLOBBER refuses overwrite');
  if (!pass) {
    console.log('  actual:', JSON.stringify({ r, after }));
    process.exitCode = 1;
  }
}
