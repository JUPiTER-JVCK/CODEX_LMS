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
];

for (const [command, expected] of cases) {
  const shell = new context.SIM.Shell({ files: {
    'n.txt': 'a\n\nb\n',
    'u.txt': '1 x\n2 x\n3 y\n',
    'd/service.log': 'ready\ntimeout\n',
    'd/notes.txt': 'timeout\n',
  } });
  const result = shell.run(command);
  const pass = result.status === 0 && result.out === expected && result.err === '';
  console.log((pass ? 'ok   ' : 'FAIL ') + command);
  if (!pass) {
    console.log('  expected:', JSON.stringify(expected), 'actual:', JSON.stringify(result));
    process.exitCode = 1;
  }
}
