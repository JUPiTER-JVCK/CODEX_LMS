/* The practice terminal applies redirections left to right, before the command.
   Run from the repository root: node test/sim_redir.js */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const root = path.join(__dirname, '..');
const src = fs.readFileSync(path.join(root, 'src/sim.js'), 'utf8');
const ctx = { console };
vm.createContext(ctx);
vm.runInContext(src + '\nthis.SIM = SIM;', ctx);

function shell(files) {
  return new ctx.SIM.Shell({ files: files || { 'notes.txt': 'keep\n' } });
}
function read(sh, name) {
  const r = sh.run('cat ' + name);
  return r.status === 0 ? r.out : null;
}

const fails = [];
function check(name, ok, detail) {
  if (!ok) fails.push(name + ': ' + detail);
  console.log((ok ? 'ok   ' : 'FAIL ') + name + (ok ? '' : ' ' + detail));
}

{
  const sh = shell();
  const r = sh.run('ls missing > both.txt 2>&1');
  const body = read(sh, 'both.txt') || '';
  check('> file 2>&1 puts the error in the file', body.includes('missing') && r.err === '', JSON.stringify({ err: r.err, body }));
}
{
  const sh = shell();
  const r = sh.run('ls missing 2>&1 > screen.txt');
  const body = read(sh, 'screen.txt') || '';
  check('2>&1 > file leaves the error on the screen', r.err.includes('missing') && !body.includes('missing'), JSON.stringify({ err: r.err, body }));
}
{
  const sh = shell({ 'data.txt': 'b\na\n' });
  sh.run('sort data.txt > data.txt');
  const body = read(sh, 'data.txt');
  check('sort data.txt > data.txt empties the file first', body === '', JSON.stringify(body));
}
{
  const sh = shell();
  sh.run('echo hi > a.txt > b.txt');
  check('> a > b writes the output to b', read(sh, 'a.txt') === '' && read(sh, 'b.txt') === 'hi\n', JSON.stringify({ a: read(sh, 'a.txt'), b: read(sh, 'b.txt') }));
}

if (fails.length) {
  console.log('problems:', fails.length);
  process.exit(1);
}
console.log('problems: 0');
