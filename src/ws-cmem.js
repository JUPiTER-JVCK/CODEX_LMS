/* C and Memory labs. Every listing, error and report is captured output from clang, objdump or a sanitizer run. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  const COMPILE_SRC = [
    '#include <stdio.h>',
    '',
    'int main(void) {',
    '    int n = 3',
    '    printf("%d\\n", n);',
    '    return 0;',
    '}'
  ];
  const COMPILE_ERR = 'missing.c:4:14: error: expected \';\' at end of declaration\n    4 |     int n = 3\n      |              ^\n      |              ;\n1 error generated.';

  const SWAP_OUT = 'before x=7 y=19\n&x=0x16b30ad98 &y=0x16b30ad94\nafter  x=19 y=7\n&x=0x16b30ad98 &y=0x16b30ad94';
  const SWAP_STEPS = [
    { title: 'Two locals in main', x: 7, y: 19, note: 'x lives at 0x16b30ad98 and y at 0x16b30ad94 in the captured run. The values are 7 and 19.' },
    { title: 'swap receives addresses', x: 7, y: 19, note: 'The call swap(&x, &y) passes those two addresses. Inside swap, a and b are pointers, not copies of the integers.' },
    { title: 'tmp = *a', x: 7, y: 19, note: 'Dereference a: read the integer that lives at the address of x. tmp becomes 7. x itself is still 7.' },
    { title: '*a = *b', x: 19, y: 19, note: 'Write through a: the integer at the address of x becomes 19. Now both locals hold 19.' },
    { title: '*b = tmp', x: 19, y: 7, note: 'Write through b: y becomes 7. The captured run then printed after  x=19 y=7. The addresses did not change.' }
  ];

  const STACK_OUT = 'main   local=1  &local=0x16bc56d98\nouter  n=2 local=3  &n=0x16bc56d6c &local=0x16bc56d68\ninner  n=2 local=20  &n=0x16bc56d2c &local=0x16bc56d28\nouter after inner  local=3\nmain after outer local=1';
  const STACK_STEPS = [
    { frames: [{ name: 'main', lines: ['local = 1', '&local = 0x16bc56d98'] }], note: 'main is running. Its local sits at 0x16bc56d98.' },
    { frames: [{ name: 'main', lines: ['local = 1', '&local = 0x16bc56d98'] }, { name: 'outer', lines: ['n = 2', 'local = 3', '&n = 0x16bc56d6c', '&local = 0x16bc56d68'] }], note: 'outer was called. A second frame appeared. Its addresses are lower than main’s local: the stack grew down in this captured run.' },
    { frames: [{ name: 'main', lines: ['local = 1', '&local = 0x16bc56d98'] }, { name: 'outer', lines: ['n = 2', 'local = 3', '&n = 0x16bc56d6c', '&local = 0x16bc56d68'] }, { name: 'inner', lines: ['n = 2', 'local = 20', '&n = 0x16bc56d2c', '&local = 0x16bc56d28'] }], note: 'inner was called. A third frame appeared, lower again. Each call keeps its own locals.' },
    { frames: [{ name: 'main', lines: ['local = 1', '&local = 0x16bc56d98'] }, { name: 'outer', lines: ['n = 2', 'local = 3'] }], note: 'inner returned. Its frame is gone. outer’s local is still 3, as the captured line outer after inner shows.' },
    { frames: [{ name: 'main', lines: ['local = 1', '&local = 0x16bc56d98'] }], note: 'outer returned. Only main remains. main after outer local=1.' }
  ];

  const BRANCH_OUT = 'larger(4, 9) = 9\nlarger(9, 4) = 9\nsum_to(5) = 15';
  const BRANCH_SRC = 'int larger(int a, int b) {\n    if (a > b)\n        return a;\n    return b;\n}\n\nint sum_to(int n) {\n    int s = 0;\n    for (int i = 1; i <= n; i++)\n        s += i;\n    return s;\n}';

  const HEAP_OUT = 'alpha\nbravo\ncharlie\nallocs=6 frees=6';

  const UAF_REPORT = `=================================================================
==66584==ERROR: AddressSanitizer: heap-use-after-free on address 0x6020000000d0 at pc 0x0001025b88f4 bp 0x00016d846d40 sp 0x00016d846d38
READ of size 4 at 0x6020000000d0 thread T0
    #0 0x0001025b88f0 in main uaf.c:8
    #1 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

0x6020000000d0 is located 0 bytes inside of 4-byte region [0x6020000000d0,0x6020000000d4)
freed by thread T0 here:
    #0 0x000102fa5368 in free+0x7c (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41368)
    #1 0x0001025b88a0 in main uaf.c:7
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

previously allocated by thread T0 here:
    #0 0x000102fa5274 in malloc+0x78 (libclang_rt.asan_osx_dynamic.dylib:arm64e+0x41274)
    #1 0x0001025b8834 in main uaf.c:5
    #2 0x0001859484e0 in start+0x1b4c (dyld:arm64e+0x204e0)

SUMMARY: AddressSanitizer: heap-use-after-free uaf.c:8 in main`;
  const UAF_SRC = [
    '#include <stdio.h>',
    '#include <stdlib.h>',
    '',
    'int main(void) {',
    '    int *p = malloc(sizeof *p);',
    '    *p = 42;',
    '    free(p);',
    '    printf("%d\\n", *p);',
    '    return 0;',
    '}'
  ];

  const DIS_BEFORE = `add.o:\tfile format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000000000 <ltmp0>:
       0: d10043ff     \tsub\tsp, sp, #0x10
       4: b9000fe0     \tstr\tw0, [sp, #0xc]
       8: b9000be1     \tstr\tw1, [sp, #0x8]
       c: b9400fe8     \tldr\tw8, [sp, #0xc]
      10: b9400be9     \tldr\tw9, [sp, #0x8]
      14: 0b090100     \tadd\tw0, w8, w9
      18: 910043ff     \tadd\tsp, sp, #0x10
      1c: d65f03c0     \tret`;
  const DIS_AFTER = `add2.o:\tfile format mach-o arm64

Disassembly of section __TEXT,__text:

0000000000000000 <ltmp0>:
       0: d10043ff     \tsub\tsp, sp, #0x10
       4: b9000fe0     \tstr\tw0, [sp, #0xc]
       8: b9000be1     \tstr\tw1, [sp, #0x8]
       c: b9400fe8     \tldr\tw8, [sp, #0xc]
      10: b9400be9     \tldr\tw9, [sp, #0x8]
      14: 6b090100     \tsubs\tw0, w8, w9
      18: 910043ff     \tadd\tsp, sp, #0x10
      1c: d65f03c0     \tret`;
  const DIS_CHANGED = '14: 6b090100';

  function note(text, kind) {
    return h('p', { class: 'vz-note' + (kind === 'ok' ? ' cmem-note-ok' : kind === 'bad' ? ' cmem-note-bad' : ''), text });
  }

  function sourceList(lines, onPick) {
    const box = h('div', { class: 'cmem-src', role: 'listbox', 'aria-label': 'Source lines' });
    lines.forEach((text, i) => {
      const row = h('div', { class: 'cmem-line', role: 'option', tabindex: '0' }, [
        h('span', { class: 'cmem-num', text: String(i + 1) }),
        h('span', { text: text || ' ' })
      ]);
      const pick = () => onPick(i + 1, row, box);
      row.addEventListener('click', pick);
      row.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
      box.append(row);
    });
    return box;
  }

  W.cmemcompile = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Read a compiler error', a.about || 'The compiler has already run. Click the source line that the error names.');
    const status = note('Click the line you think the compiler rejected. The captured error stays hidden until you choose.');
    const captured = h('pre', { class: 'cmem-out', text: '' });
    captured.hidden = true;
    root.append(sourceList(COMPILE_SRC, (n, row, box) => {
      box.querySelectorAll('.cmem-line').forEach(el => el.classList.remove('pick', 'ok', 'bad'));
      row.classList.add('pick');
      captured.hidden = false;
      captured.textContent = COMPILE_ERR;
      if (n === 4) {
        row.classList.add('ok');
        status.className = 'vz-note cmem-note-ok';
        status.textContent = 'Yes. The captured error says missing.c:4:14: expected \';\' at end of declaration. Line 4 is int n = 3 with no semicolon.';
      } else {
        row.classList.add('bad');
        status.className = 'vz-note cmem-note-bad';
        status.textContent = 'Not that line. Read the file name and the line number in the first line of the error.';
      }
    }));
    root.append(status, captured);
    return root;
  };

  W.cmempointers = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Swap through pointers', a.about || 'Step through a swap that writes through addresses. The numbers and the %p addresses come from one captured run.');
    let i = 0;
    const title = h('h5', { class: 'vz-note' });
    const vals = h('p', { class: 'cmem-out' });
    const explain = note('');
    const draw = () => {
      const s = SWAP_STEPS[i];
      title.textContent = 'Step ' + (i + 1) + ' of ' + SWAP_STEPS.length + ': ' + s.title;
      vals.textContent = 'x = ' + s.x + '    y = ' + s.y + '\n&x = 0x16b30ad98    &y = 0x16b30ad94';
      explain.textContent = s.note;
    };
    const row = h('div', { class: 'vz-row' });
    V.button(row, 'Back', () => { i = Math.max(0, i - 1); draw(); });
    V.button(row, 'Next step', () => { i = Math.min(SWAP_STEPS.length - 1, i + 1); draw(); }, true);
    root.append(row, title, vals, explain, h('p', { class: 'vz-note', text: 'Captured program output:' }), h('pre', { class: 'cmem-out', text: SWAP_OUT }));
    draw();
    return root;
  };

  W.cmemstack = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Frames of nested calls', a.about || 'Step through nested calls. The addresses are from one captured run. Lower addresses sit further down the stack on this machine.');
    let i = 0;
    const stack = h('div', { class: 'cmem-stack' });
    const explain = note('');
    const draw = () => {
      const s = STACK_STEPS[i];
      stack.replaceChildren(...s.frames.map((f, n) => h('div', { class: 'cmem-frame' + (n === s.frames.length - 1 ? ' on' : '') }, [
        h('b', { text: f.name }),
        h('div', { text: f.lines.join(' · ') })
      ])));
      explain.textContent = 'Step ' + (i + 1) + ' of ' + STACK_STEPS.length + '. ' + s.note;
    };
    const row = h('div', { class: 'vz-row' });
    V.button(row, 'Back', () => { i = Math.max(0, i - 1); draw(); });
    V.button(row, 'Next step', () => { i = Math.min(STACK_STEPS.length - 1, i + 1); draw(); }, true);
    root.append(row, stack, explain, h('p', { class: 'vz-note', text: 'Captured program output:' }), h('pre', { class: 'cmem-out', text: STACK_OUT }));
    draw();
    return root;
  };

  W.cmembranch = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'A branch and a counted loop', a.about || 'Read the two functions, predict the printed numbers, then compare with the captured run.');
    const largerA = h('select', {});
    const largerB = h('select', {});
    const sum = h('select', {});
    [largerA, largerB, sum].forEach(sel => sel.append(h('option', { value: '', text: 'choose' })));
    [4, 9].forEach(n => { largerA.append(h('option', { value: String(n), text: String(n) })); largerB.append(h('option', { value: String(n), text: String(n) })); });
    [10, 14, 15, 16].forEach(n => sum.append(h('option', { value: String(n), text: String(n) })));
    const status = note('Choose the results, then check them against the captured output.');
    const row = h('div', { class: 'vz-row' }, [
      h('label', {}, [h('span', { text: 'larger(4, 9)' }), largerA]),
      h('label', {}, [h('span', { text: 'larger(9, 4)' }), largerB]),
      h('label', {}, [h('span', { text: 'sum_to(5)' }), sum])
    ]);
    V.button(row, 'Check against the run', () => {
      const ok = largerA.value === '9' && largerB.value === '9' && sum.value === '15';
      status.className = 'vz-note ' + (ok ? 'cmem-note-ok' : 'cmem-note-bad');
      status.textContent = ok
        ? 'Yes. The captured run printed larger(4, 9) = 9, larger(9, 4) = 9 and sum_to(5) = 15. The if chose a branch; the for repeated while i <= n stayed true.'
        : 'Not yet. Read the if for each pair, then follow the loop from 1 to n.';
    }, true);
    const capturedLabel = h('p', { class: 'vz-note', text: 'Captured program output:' });
    const captured = h('pre', { class: 'cmem-out', text: BRANCH_OUT });
    capturedLabel.hidden = true;
    captured.hidden = true;
    row.querySelector('button').addEventListener('click', () => {
      capturedLabel.hidden = false;
      captured.hidden = false;
    });
    root.append(h('pre', { class: 'cmem-out', text: BRANCH_SRC }), row, status, capturedLabel, captured);
    return root;
  };

  W.cmemheap = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'A list on the heap', a.about || 'Build the same three-line list as the captured program, then free every node. Each node costs two allocations: the node and its line.');
    const words = ['alpha', 'bravo', 'charlie'];
    let next = 0, allocs = 0, frees = 0, nodes = [];
    const list = h('div', { class: 'cmem-heap' });
    const tiles = V.tiles(root, [['allocs', 'Allocations'], ['frees', 'Frees'], ['live', 'Still live']]);
    const status = note('Add the three lines, then free the list.');
    const draw = () => {
      list.replaceChildren(...(nodes.length ? nodes.map(n => h('div', { class: 'cmem-node', text: n })) : [h('div', { class: 'cmem-node', text: '(empty)' })]));
      tiles.set({ allocs: String(allocs), frees: String(frees), live: String(allocs - frees) });
    };
    const row = h('div', { class: 'vz-row' });
    V.button(row, 'Add next line', () => {
      if (next >= words.length) { status.textContent = 'The three lines are already in the list.'; return; }
      nodes.push(words[next++]);
      allocs += 2;
      status.className = 'vz-note';
      status.textContent = 'Added ' + nodes[nodes.length - 1] + '. Two allocations: one for the node, one for the characters.';
      draw();
    }, true);
    V.button(row, 'Free the list', () => {
      if (!nodes.length) { status.textContent = 'The list is already empty.'; return; }
      frees += nodes.length * 2;
      nodes = [];
      next = words.length;
      const ok = allocs === 6 && frees === 6;
      status.className = 'vz-note ' + (ok ? 'cmem-note-ok' : 'cmem-note-bad');
      status.textContent = ok
        ? 'Every allocation has a free. The captured C run printed alpha, bravo, charlie, then allocs=6 frees=6.'
        : 'The counts do not match yet. Add all three lines before you free.';
      draw();
    });
    V.button(row, 'Start again', () => { next = 0; allocs = 0; frees = 0; nodes = []; status.className = 'vz-note'; status.textContent = 'Add the three lines, then free the list.'; draw(); });
    root.append(row, list, status, h('p', { class: 'vz-note', text: 'Captured program output:' }), h('pre', { class: 'cmem-out', text: HEAP_OUT }));
    draw();
    return root;
  };

  W.cmemsanitizer = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Read a sanitizer report', a.about || 'Click the source line named by the first frame of the captured AddressSanitizer report.');
    const status = note('The first frame that names your file is the place to start.');
    root.append(h('pre', { class: 'cmem-out', text: UAF_REPORT }));
    root.append(sourceList(UAF_SRC, (n, row, box) => {
      box.querySelectorAll('.cmem-line').forEach(el => el.classList.remove('pick', 'ok', 'bad'));
      row.classList.add('pick');
      if (n === 8) {
        row.classList.add('ok');
        status.className = 'vz-note cmem-note-ok';
        status.textContent = 'Yes. Frame #0 in the report is main uaf.c:8, the printf that reads *p after free. The free itself is the earlier frame at line 7.';
      } else {
        row.classList.add('bad');
        status.className = 'vz-note cmem-note-bad';
        status.textContent = 'Look at the first frame that names uaf.c. That line is where the bad access happened.';
      }
    }));
    root.append(status);
    return root;
  };

  W.cmemdisasm = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Find the instruction that changed', a.about || 'One line of C changed from addition to subtraction. Click the instruction that differs in the second listing.');
    const status = note('Compare the two listings line by line. Only one instruction changed.');
    function listing(text, clickable) {
      const pre = h('div', { class: 'cmem-dis' });
      text.split('\n').forEach(line => {
        if (!clickable) { pre.append(h('div', { text: line || ' ' })); return; }
        const b = h('button', { type: 'button', text: line || ' ' });
        if (!line.trim()) b.setAttribute('aria-label', 'Blank line in the listing');
        b.addEventListener('click', () => {
          pre.querySelectorAll('button').forEach(el => el.classList.remove('pick', 'ok', 'bad'));
          b.classList.add('pick');
          if (line.indexOf(DIS_CHANGED) !== -1) {
            b.classList.add('ok');
            status.className = 'vz-note cmem-note-ok';
            status.textContent = 'Yes. Offset 14 changed from add to subs. The C line return a + b became return a - b. The surrounding stores, loads and the return stayed the same.';
          } else {
            b.classList.add('bad');
            status.className = 'vz-note cmem-note-bad';
            status.textContent = 'That instruction is the same in both listings. Look for the line whose mnemonic changed.';
          }
        });
        pre.append(b);
      });
      return pre;
    }
    root.append(h('div', { class: 'cmem-pair' }, [
      h('div', {}, [h('p', { class: 'vz-note', text: 'Before: return a + b' }), listing(DIS_BEFORE, false)]),
      h('div', {}, [h('p', { class: 'vz-note', text: 'After: return a - b. Click the changed instruction.' }), listing(DIS_AFTER, true)])
    ]), status);
    return root;
  };
})();
