/* hub   Practice Hub filters and a What next suggestion. The full list is still on the page. */
(function () {
  'use strict';
  var K = window.__core;
  if (!K) return;
  var painting = false;
  var watching = false;

  function pageRoot() { return document.getElementById('page'); }

  function onPractice() {
    var title = document.querySelector('#page h1.ct');
    return !!(title && title.textContent === 'Practice Hub');
  }

  function partOf(title) {
    var chapters = K.CH || [];
    for (var i = 0; i < chapters.length; i++) {
      if (chapters[i].title === title) return chapters[i].part || '';
    }
    return '';
  }

  function partName(id) {
    var parts = window.__PARTS || [];
    for (var i = 0; i < parts.length; i++) {
      if (parts[i][0] === id) return parts[i][1];
    }
    return id;
  }

  function rowDone(row) {
    var cell = row.cells[2];
    var text = cell ? cell.textContent.trim() : '';
    return text.indexOf('✓') !== -1;
  }

  function groups(page) {
    var out = [];
    var heads = page.querySelectorAll('h3.s');
    heads.forEach(function (head) {
      var table = head.nextElementSibling;
      if (!table || !table.querySelector('table')) return;
      out.push({ head: head, table: table, part: partOf(head.textContent.trim()) });
    });
    return out;
  }

  function apply(page) {
    var type = page.querySelector('[data-hub="type"]').value;
    var part = page.querySelector('[data-hub="part"]').value;
    var done = page.querySelector('[data-hub="done"]').value;
    var shown = 0;
    groups(page).forEach(function (group) {
      var any = false;
      group.table.querySelectorAll('tbody tr').forEach(function (row) {
        var kind = row.cells[0] ? row.cells[0].textContent.trim() : '';
        var finished = rowDone(row);
        var ok = (type === 'all' || kind === type) &&
          (part === 'all' || group.part === part) &&
          (done === 'all' || (done === 'done' ? finished : !finished));
        row.hidden = !ok;
        if (ok) { any = true; shown++; }
      });
      group.head.hidden = !any;
      group.table.hidden = !any;
    });
    var count = page.querySelector('[data-hub="count"]');
    if (count) count.textContent = shown + (shown === 1 ? ' item shown.' : ' items shown.');
  }

  function nextItem(page) {
    var due = page.querySelector('#review-hub .rv-item a.rv-link');
    if (due) return { href: due.getAttribute('href'), title: due.textContent.trim(), why: 'This review is due.' };
    var rows = page.querySelectorAll('#all ~ .tw tbody tr, h3.s + .tw tbody tr');
    for (var i = 0; i < rows.length; i++) {
      if (!rowDone(rows[i])) {
        var link = rows[i].querySelector('a');
        if (link) return { href: link.getAttribute('href'), title: link.textContent.trim(), why: 'This is the first practice item that is not done.' };
      }
    }
    return null;
  }

  function controls(page) {
    var parts = [];
    var seen = {};
    groups(page).forEach(function (group) {
      if (group.part && !seen[group.part]) { seen[group.part] = 1; parts.push(group.part); }
    });
    var wrap = document.createElement('section');
    wrap.className = 'hub-filters';
    wrap.id = 'hub-filters';
    var next = nextItem(page);
    wrap.innerHTML = '<h2 class="s" id="what-next">What next?</h2>' +
      (next
        ? '<p class="hub-next">' + K.esc(next.why) + ' ' + K.inl(next.title) + ' <button type="button" class="btn" data-hub-go="' + K.esc(next.href) + '">Open it</button></p>'
        : '<p class="hub-next">Every listed practice item is marked done.</p>') +
      '<div class="hub-row">' +
      '<label>Type <select data-hub="type"><option value="all">All types</option><option>Python</option><option>JavaScript</option><option>Think</option><option>Terminal</option><option>Checkpoint</option><option>Project</option></select></label>' +
      '<label>Part <select data-hub="part"><option value="all">All parts</option>' +
      parts.map(function (id) { return '<option value="' + K.esc(id) + '">' + K.esc(partName(id)) + '</option>'; }).join('') +
      '</select></label>' +
      '<label>Done <select data-hub="done"><option value="all">Done and not done</option><option value="open">Not done</option><option value="done">Done</option></select></label>' +
      '</div><p class="hub-count" data-hub="count"></p>';
    return wrap;
  }

  function paint() {
    var page = pageRoot();
    if (!page || !onPractice() || painting) return;
    if (!page.querySelector('#all')) return;
    painting = true;
    try {
      var old = page.querySelector('#hub-filters');
      if (old) old.remove();
      var anchor = page.querySelector('#all');
      anchor.parentNode.insertBefore(controls(page), anchor);
      page.querySelectorAll('[data-hub]').forEach(function (el) {
        if (el.tagName === 'SELECT') el.addEventListener('change', function () { apply(page); });
      });
      var go = page.querySelector('[data-hub-go]');
      if (go) go.addEventListener('click', function () { location.hash = go.getAttribute('data-hub-go'); });
      apply(page);
    } finally {
      painting = false;
    }
  }

  function watch() {
    if (watching) return;
    var page = pageRoot();
    if (!page) return;
    watching = true;
    var obs = new MutationObserver(function () {
      if (painting) return;
      if (onPractice() && page.querySelector('#all') && !page.querySelector('#hub-filters')) paint();
    });
    obs.observe(page, { childList: true, subtree: false });
    paint();
  }

  var boot = window.__boot;
  if (typeof boot === 'function') {
    window.__boot = function () {
      boot();
      watch();
    };
  } else {
    document.addEventListener('DOMContentLoaded', watch);
  }
})();
