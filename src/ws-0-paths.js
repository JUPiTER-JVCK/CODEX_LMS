/* paths   named routes through existing chapters. Saved `done` is a hint only: nothing is locked. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};

  /* Unwritten chapters stay out of every route, even if a later book lists them. */
  var SKIP = { hardware: 1 };

  var PATHS = [
    {
      id: 'first',
      name: 'First steps',
      purpose: 'Set up the lab, see how a computer works, and get comfortable at the command line.',
      chapters: ['welcome', 'setup', 'computers', 'zsh-basics', 'files', 'pipes', 'text', 'scripting', 'system']
    },
    {
      id: 'programming',
      name: 'Programming',
      purpose: 'Start with small programs, then write Python and keep the work in Git.',
      chapters: ['code-hello', 'code-vars', 'code-decide', 'code-loops', 'code-funcs', 'code-lists', 'code-dicts', 'code-debug', 'code-objects', 'code-capstone', 'thinking', 'py-start', 'py-basics', 'py-flow', 'py-data', 'py-files', 'py-errors', 'py-modules', 'py-oop', 'github']
    },
    {
      id: 'networks',
      name: 'Networks',
      purpose: 'See how machines find each other, then capture traffic and repair a network.',
      chapters: ['os-internals', 'networks', 'addressing', 'net-local', 'net-reach', 'ports', 'tcp', 'dns', 'http', 'webproto', 'streaming', 'capture', 'wireshark', 'nmap', 'ssh', 'vpn', 'routing', 'troubleshoot', 'py-net']
    },
    {
      id: 'data',
      name: 'Data and machine learning',
      purpose: 'Read tables, then use the maths and the models that learn from them.',
      chapters: ['csv', 'sql', 'sql-analytics', 'datascience', 'stats', 'ml', 'ml-maths', 'ml-linear', 'ml-trees', 'ml-unsup', 'ml-neural']
    },
    {
      id: 'systems',
      name: 'Systems and hardware',
      purpose: 'See the machine, the pins, the parts round the chip, the operating system, and the addresses a C program uses.',
      chapters: ['machine', 'hw-embedded', 'circuits', 'os-internals', 'c-memory']
    },
    {
      id: 'servers',
      name: 'Servers and cloud',
      purpose: 'Run a service, then place it in containers, the cloud, and a design that stays up.',
      chapters: ['servers', 'containers', 'cloud', 'terraform', 'distributed', 'reliability']
    },
    {
      id: 'security',
      name: 'Security',
      purpose: 'Think about threats first, then practise defensive skills on identity, the web and your own machines.',
      chapters: ['sec-threat', 'crypto', 'http', 'tls', 'netsec', 'sec-identity', 'sec-access', 'sec-web', 'sec-memory', 'sec-sandbox', 'sec-supply', 'sec-detect', 'defend', 'hack-rules', 'hack-blue']
    }
  ];

  function isMarked(v) { return v !== undefined && v !== false && v !== null; }

  function projectStepIds(project) {
    var n = 0;
    (project.blocks || []).forEach(function (b) { if (b.t === 'h' && b.level === 3) n++; });
    var ids = [];
    for (var i = 0; i < n; i++) ids.push(project.id + '#' + i);
    return ids;
  }

  function itemIds(chapter) {
    var ids = [];
    (function walk(blocks) {
      (blocks || []).forEach(function (b) {
        if (b.t === 'exercise' || b.t === 'checkpoint') ids.push(b.id);
        if (b.t === 'project') ids.push.apply(ids, projectStepIds(b));
        if (b.blocks) walk(b.blocks);
      });
    })(chapter && chapter.blocks);
    return ids;
  }

  function knownChapters(path) {
    return path.chapters.filter(function (id) { return K.BYID[id] && !SKIP[id]; });
  }

  /** True when every practice item of the chapter is marked done. A hint, not a lock. */
  function hintedDone(id) {
    var chapter = K.BYID[id];
    if (!chapter) return false;
    var ids = itemIds(chapter);
    if (!ids.length) return false;
    var done = K.S && K.S.done || {};
    return ids.every(function (item) { return isMarked(done[item]); });
  }

  /** First chapter on the path whose practice is not all marked done, or null if every one looks done. */
  function nextUnfinished(path) {
    var list = knownChapters(path);
    for (var i = 0; i < list.length; i++) {
      if (!hintedDone(list[i])) return list[i];
    }
    return null;
  }

  function chapterTitle(id) {
    return K.BYID[id] ? K.BYID[id].title : id;
  }

  function renderPath(path) {
    var ids = knownChapters(path);
    var next = nextUnfinished(path);
    var doneN = ids.filter(hintedDone).length;
    var go = next || ids[0];
    var goLabel = next ? 'Continue: ' + chapterTitle(next) : (ids.length ? 'Open again: ' + chapterTitle(ids[0]) : '');
    var o = '<article class="lp-card" data-path="' + esc(path.id) + '">';
    o += '<header class="lp-head"><h2 class="lp-name">' + esc(path.name) + '</h2>';
    o += '<p class="lp-purpose">' + esc(path.purpose) + '</p>';
    o += '<p class="lp-hint">' + doneN + ' of ' + ids.length + ' chapters look finished from saved practice. That is a hint only.</p></header>';
    if (go) {
      o += '<p class="lp-go"><a class="btn" data-paths-go="' + esc(path.id) + '" href="#' + esc(go) + '">' + esc(goLabel) + '</a></p>';
    }
    o += '<ol class="lp-ol">';
    ids.forEach(function (id, i) {
      var c = K.BYID[id];
      var hint = hintedDone(id) ? 'looks finished' : (id === next ? 'next unfinished' : 'still open');
      o += '<li class="lp-li' + (id === next ? ' lp-next' : '') + (hintedDone(id) ? ' lp-done' : '') + '">';
      o += '<a href="#' + esc(id) + '"><span class="lp-n">' + String(i + 1) + '</span>';
      o += '<span class="lp-t"><b>' + esc(c.title) + '</b>' + (c.sub ? '<em>' + esc(c.sub) + '</em>' : '') + '</span>';
      o += '<span class="lp-m">' + esc(hint) + '</span></a></li>';
    });
    o += '</ol></article>';
    return o;
  }

  W.paths = function () {
    var root = h('div', { class: 'lp-wrap' });
    var html = '<p class="lp-intro">Each route is an ordered list of chapters that already exist. Open any chapter at any time. Saved practice only suggests where to continue.</p>';
    PATHS.forEach(function (path) { html += renderPath(path); });
    html += '<p class="lp-foot">You can leave a route and open any other chapter from <a href="#contents">Contents</a>. Nothing on this page is blocked.</p>';
    root.innerHTML = html;
    return root;
  };

  window.__paths = {
    PATHS: PATHS,
    SKIP: SKIP,
    itemIds: itemIds,
    hintedDone: hintedDone,
    nextUnfinished: nextUnfinished,
    knownChapters: knownChapters
  };
})();
