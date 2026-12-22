/* sqlplay: a SQL workbench. The database is real SQLite (sql.js, compiled to WebAssembly), unpacked from the page the first time a query runs.
   args: {title, about, db: 'network'|'events', sql, out: {cols, rows, more} (the result shown before anything runs), tasks: [{ask, answer, hint, ordered}], setup} */
(function () {
  'use strict';
  const K = window.__core, { h, esc } = K;
  let engine;                                  // Promise of the SQL.js module
  const fresh = {};                            // database name -> bytes of a freshly built copy

  function start() {
    return engine || (engine = Promise.all([window.__pack('sqljs'), window.__packBytes('sqlite')]).then(([glue, wasm]) => {
      const s = document.createElement('script');
      s.textContent = glue;
      document.head.append(s);
      s.remove();
      return window.initSqlJs({ wasmBinary: wasm, useOldExtensionFunctions: false });
    }));
  }
  /** A new private copy of a practice database. */
  async function open(name) {
    const SQL = await start();
    if (!fresh[name]) {
      const scripts = JSON.parse(await window.__pack('sqldb'));
      if (!(name in scripts)) throw new Error('no practice database called ' + name);
      const db = new SQL.Database();
      db.run(scripts[name]);
      fresh[name] = db.export();
      db.close();
    }
    const db = new SQL.Database(fresh[name]);
    db.run('PRAGMA foreign_keys = ON');
    return db;
  }
  /** Run a script and return the last result set, how long it took and how many rows it changed. */
  function query(db, sql) {
    const t0 = performance.now(), before = db.exec('SELECT total_changes()')[0].values[0][0];
    const t1 = performance.now(), sets = db.exec(sql), ms = performance.now() - t1;
    const last = sets[sets.length - 1];
    return { cols: last ? last.columns : [], rows: last ? last.values : [], ms, setup: t1 - t0, changed: db.exec('SELECT total_changes()')[0].values[0][0] - before };
  }
  const cell = v => v === null || v === undefined ? 'NULL' : v instanceof Uint8Array ? 'x’' + Array.from(v.slice(0, 16), b => b.toString(16).padStart(2, '0')).join('') + '’' : String(v);
  /** Are two results the same answer? Column names do not matter; row order matters only when the task says so. */
  function same(a, b, ordered) {
    if (a.rows.length !== b.rows.length || (a.rows[0] || []).length !== (b.rows[0] || []).length) return false;
    const key = r => JSON.stringify(r.map(v => typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v));
    const x = a.rows.map(key), y = b.rows.map(key);
    if (!ordered) { x.sort(); y.sort(); }
    return x.every((v, i) => v === y[i]);
  }
  window.__sqllab = { open, query, same, cell };

  const KEYWORDS = /\b(SELECT|FROM|WHERE|GROUP|BY|ORDER|HAVING|LIMIT|OFFSET|JOIN|LEFT|RIGHT|FULL|OUTER|INNER|CROSS|ON|USING|AS|AND|OR|NOT|IN|IS|NULL|LIKE|BETWEEN|CASE|WHEN|THEN|ELSE|END|WITH|RECURSIVE|UNION|ALL|EXCEPT|INTERSECT|DISTINCT|OVER|PARTITION|ROWS|RANGE|PRECEDING|FOLLOWING|CURRENT|ROW|UNBOUNDED|FILTER|WINDOW|CREATE|TABLE|INDEX|VIEW|UNIQUE|PRIMARY|KEY|REFERENCES|CHECK|INSERT|INTO|VALUES|UPDATE|SET|DELETE|DROP|ALTER|BEGIN|COMMIT|ROLLBACK|SAVEPOINT|RELEASE|EXPLAIN|QUERY|PLAN|PRAGMA|ANALYZE|DESC|ASC|EXISTS|RETURNING|CONFLICT|DO|NOTHING|INTEGER|TEXT|REAL|DEFAULT|CAST|TRIGGER)\b/gi;
  function paint(sql) {
    return sql.split(/('(?:[^']|'')*'|--[^\n]*)/).map((part, i) => i % 2
      ? '<span class="' + (part[0] === '-' ? 'q-c' : 'q-s') + '">' + esc(part) + '</span>'
      : esc(part).replace(KEYWORDS, '<span class="q-k">$1</span>').replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="q-n">$1</span>')).join('');
  }
  window.__sqllab.paint = paint;

  function grid(cols, rows, more) {
    if (!cols.length) return h('p', { class: 'q-note', text: 'The statement returned no table.' });
    const numeric = cols.map((_, i) => rows.length > 0 && rows.every(r => r[i] === null || typeof r[i] === 'number'));
    const t = h('table', {});
    t.append(h('thead', {}, [h('tr', {}, cols.map((c, i) => h('th', { scope: 'col', class: numeric[i] ? 'num' : '', text: c })))]));
    t.append(h('tbody', {}, rows.slice(0, 60).map(r => h('tr', {}, r.map((v, i) => h('td', { class: (v === null ? 'q-null ' : '') + (numeric[i] ? 'num' : ''), text: cell(v) }))))));
    const box = h('div', { class: 'q-grid', tabindex: '0', role: 'region', 'aria-label': 'Query result' }, [t]);
    const hidden = more || Math.max(0, rows.length - 60);
    return hidden ? h('div', {}, [box, h('p', { class: 'q-note', text: '… and ' + hidden.toLocaleString('en') + ' more rows' })]) : box;
  }

  window.__widgets.sqlplay = function (args) {
    const a = args || {}, dbName = a.db || 'network', tasks = a.tasks || [];
    let db = null, last = null;
    const root = h('section', { class: 'wg q-lab' + (a.title ? '' : ' q-plain') });
    if (a.title) root.append(h('h4', { text: a.title }));
    if (a.about) root.append(h('p', { class: 'sub', html: K.inl(a.about) }));
    const tables = h('div', { class: 'q-tables' });
    const paper = h('pre', { class: 'q-paint', 'aria-hidden': 'true' });
    const input = h('textarea', { class: 'q-in', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', 'aria-label': 'SQL', rows: '3' });
    input.value = a.sql || '';
    const draw = () => { paper.innerHTML = paint(input.value) + '\n'; input.style.height = 'auto'; input.style.height = input.scrollHeight + 'px'; };
    input.addEventListener('input', draw);
    const editor = h('div', { class: 'q-edit' }, [paper, input]);
    const out = h('div', { class: 'q-out', 'aria-live': 'polite' });
    const status = h('span', { class: 'q-status', role: 'status' });
    const run = h('button', { class: 'btn', type: 'button', text: 'Run' });
    const plan = h('button', { class: 'btn sec', type: 'button', text: 'Explain plan' });
    const reset = h('button', { class: 'btn sec', type: 'button', text: 'Reset' });
    root.append(tables, editor, h('div', { class: 'q-bar' }, [run, plan, reset, status]), out);

    async function ready() {
      if (db) return;
      status.textContent = 'opening the database…';
      db = await open(dbName);
      if (a.setup) db.run(a.setup);
      status.textContent = '';
      schema();
    }
    function schema() {
      const list = db.exec("SELECT name FROM sqlite_master WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' ORDER BY rowid");
      tables.replaceChildren(...(list.length ? list[0].values : []).map(([name]) => {
        const cols = db.exec('SELECT name, type, pk FROM pragma_table_info(\'' + name.replace(/'/g, "''") + '\')')[0].values;
        const d = h('details', { class: 'q-table' }, [h('summary', { text: name }), h('ul', {}, cols.map(([c, type, pk]) => h('li', {}, [h('code', { text: c }), h('span', { text: ' ' + type.toLowerCase() + (pk ? ' · key' : '') })])))]);
        d.addEventListener('toggle', () => { if (d.open) tables.querySelectorAll('details').forEach(o => { if (o !== d) o.open = false; }); });
        return d;
      }));
    }
    function fail(e) {
      last = null;
      out.replaceChildren(h('p', { class: 'q-err', text: String(e.message || e) }));
      status.textContent = '';
    }
    async function go(sql, explain) {
      run.disabled = plan.disabled = true;
      try {
        await ready();
        if (explain) {
          const rows = db.exec('EXPLAIN QUERY PLAN ' + sql.trim().replace(/;\s*$/, ''))[0].values, depth = { 0: 0 };
          out.replaceChildren(h('ul', { class: 'q-plan' }, rows.map(([id, parent, , detail]) => {
            depth[id] = (depth[parent] || 0) + 1;
            const li = h('li', { text: detail, class: /^SCAN/.test(detail) ? 'scan' : /^SEARCH/.test(detail) ? 'search' : '' });
            li.style.setProperty('--depth', depth[id] - 1);
            return li;
          })), h('p', { class: 'q-note', text: 'SCAN reads every row. SEARCH jumps to the matching rows with an index or a key.' }));
          status.textContent = '';
          return;
        }
        const r = query(db, sql);
        last = r;
        out.replaceChildren(r.cols.length ? grid(r.cols, r.rows) : h('p', { class: 'q-note', text: r.changed ? r.changed.toLocaleString('en') + ' row' + (r.changed === 1 ? '' : 's') + ' changed.' : 'Done. No rows to show.' }));
        status.textContent = (r.cols.length ? r.rows.length.toLocaleString('en') + ' row' + (r.rows.length === 1 ? '' : 's') + ' in ' : 'took ') + (r.ms < 10 ? r.ms.toFixed(1) : Math.round(r.ms)) + ' ms';
        if (/\b(create|drop|alter)\b/i.test(sql)) schema();
      } catch (e) { fail(e); } finally { run.disabled = plan.disabled = false; }
    }
    run.addEventListener('click', () => go(input.value, false));
    plan.addEventListener('click', () => go(input.value, true));
    reset.addEventListener('click', () => { if (db) db.close(); db = null; last = null; input.value = a.sql || ''; draw(); tables.replaceChildren(); first(); });
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); go(input.value, false); }
    });
    function first() {
      status.textContent = '';
      if (a.out) { out.replaceChildren(grid(a.out.cols, a.out.rows, a.out.more)); return; }
      out.replaceChildren(h('p', { class: 'q-note', text: tasks.length ? 'Write a query, run it, then check it against a task.' : 'Press Run.' }));
    }
    first();

    if (tasks.length) {
      const list = h('ol', { class: 'q-tasks' }, tasks.map(task => {
        const verdict = h('span', { class: 'q-verdict', role: 'status' });
        const check = h('button', { class: 'btn sec', type: 'button', text: 'Check' });
        const show = h('button', { class: 'btn sec', type: 'button', text: 'Show one answer' });
        const li = h('li', {}, [h('div', { html: K.inl(task.ask) }), h('div', { class: 'q-bar' }, [check, show, verdict])]);
        if (task.hint) li.insertBefore(h('details', {}, [h('summary', { text: 'Hint' }), h('p', { html: K.inl(task.hint) })]), li.lastChild);
        check.addEventListener('click', async () => {
          await go(input.value, false);
          if (!last) { verdict.textContent = 'The query does not run yet.'; li.className = 'miss'; return; }
          const copy = await open(dbName);
          if (a.setup) copy.run(a.setup);
          const right = query(copy, task.answer);
          copy.close();
          const good = same(last, right, task.ordered);
          li.className = good ? 'done' : 'miss';
          verdict.textContent = good ? '✓ Same rows as the answer.' : 'Not yet: the answer has ' + right.rows.length + ' row' + (right.rows.length === 1 ? '' : 's') + ' and ' + right.cols.length + ' column' + (right.cols.length === 1 ? '' : 's') + ', yours has ' + last.rows.length + ' and ' + last.cols.length + '.';
        });
        show.addEventListener('click', () => { input.value = task.answer; draw(); go(task.answer, false); });
        return li;
      }));
      root.append(h('h5', { text: 'Your turn' }), list);
    }
    const watch = new ResizeObserver(draw);
    watch.observe(root);
    window.__onLeave(() => { watch.disconnect(); if (db) db.close(); db = null; });
    return root;
  };
})();
