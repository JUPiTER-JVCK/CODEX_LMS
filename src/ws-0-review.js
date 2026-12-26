/* review   Practice Hub review queue, due items, and saved-progress export and import */
(function () {
  'use strict';
  var K = window.__core;
  if (!K) return;
  var h = K.h, esc = K.esc, W = window.__widgets = window.__widgets || {};
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  /* First review 1 day after completion, then 3, 7, 14 and 30 days after each later review. */
  var GAPS = [1, 3, 7, 14, 30];
  var RULE = 'A finished item is due for review one day after its completion date, then 3, 7, 14 and 30 days after each later review.';
  var painting = false;
  var watching = false;

  function isRealCalendarDate(s) {
    if (typeof s !== 'string' || !DATE_RE.test(s)) return false;
    var p = s.split('-');
    var y = +p[0], m = +p[1], d = +p[2];
    if (m < 1 || m > 12 || d < 1) return false;
    var dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }

  function todayISO(d) {
    d = d || new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  function addDays(iso, n) {
    var p = iso.split('-');
    var d = new Date(+p[0], +p[1] - 1, +p[2]);
    d.setDate(d.getDate() + n);
    return todayISO(d);
  }

  function isMarked(v) { return v !== undefined && v !== false && v !== null; }

  function reviewsOf(S) {
    S = S || K.S;
    return S.reviews && typeof S.reviews === 'object' && !Array.isArray(S.reviews) ? S.reviews : {};
  }

  function completedOf(id, S) {
    S = S || K.S;
    var c = S.completed && S.completed[id];
    return isRealCalendarDate(c) ? c : '';
  }

  function recOf(id, S) {
    var rec = reviewsOf(S)[id];
    if (!rec || typeof rec !== 'object' || Array.isArray(rec)) return null;
    var count = typeof rec.count === 'number' && rec.count % 1 === 0 && rec.count >= 0 ? rec.count : 0;
    return {
      last: isRealCalendarDate(rec.last) ? rec.last : '',
      due: isRealCalendarDate(rec.due) ? rec.due : '',
      count: count
    };
  }

  function gapAfter(count) {
    if (count < 1) return GAPS[0];
    return GAPS[Math.min(count, GAPS.length - 1)];
  }

  /** Due date, or '' when the item is not scheduled. Does not invent a completion date. */
  function dueDate(id, S) {
    S = S || K.S;
    var rec = recOf(id, S);
    if (rec && rec.due) return rec.due;
    if (rec && rec.last && rec.count > 0) return addDays(rec.last, gapAfter(rec.count));
    var doneAt = completedOf(id, S);
    if (doneAt) return addDays(doneAt, 1);
    return '';
  }

  function isDue(id, today, S) {
    today = today || todayISO();
    var due = dueDate(id, S);
    return !!due && due <= today;
  }

  function walkBlocks(blocks, fn) {
    (blocks || []).forEach(function (b) {
      fn(b);
      if (b.blocks) walkBlocks(b.blocks, fn);
    });
  }

  function catalog() {
    var items = [];
    var seen = {};
    function add(item) {
      if (!item.id || seen[item.id]) return;
      seen[item.id] = 1;
      items.push(item);
    }
    (K.CH || []).forEach(function (c) {
      walkBlocks(c.blocks, function (b) {
        if (b.t === 'exercise' || b.t === 'checkpoint') {
          add({ id: b.id, title: b.title || b.id, href: '#' + c.id + '/' + b.id, chapter: c.title, kind: b.t });
        }
        if (b.t === 'project') {
          var steps = (b.blocks || []).filter(function (x) { return x.t === 'h' && x.level === 3; });
          steps.forEach(function (s, i) {
            add({
              id: b.id + '#' + i,
              title: (b.title || b.id) + ': ' + (s.text || ('step ' + (i + 1))),
              href: '#' + c.id + '/' + b.id,
              chapter: c.title,
              kind: 'project'
            });
          });
        }
      });
    });
    ((window.__BOOK && window.__BOOK.missions) || []).forEach(function (m) {
      add({
        id: 'm:' + m.id,
        title: m.title || m.id,
        href: m.ch ? '#' + m.ch : '#practice',
        chapter: 'Practice terminal',
        kind: 'mission'
      });
    });
    return items;
  }

  function lookup(id) {
    var items = catalog();
    for (var i = 0; i < items.length; i++) if (items[i].id === id) return items[i];
    return { id: id, title: id, href: '#practice', chapter: '', kind: '' };
  }

  function dueItems(S) {
    S = S || K.S;
    var today = todayISO();
    return catalog().filter(function (item) {
      return isMarked((S.done || {})[item.id]) && isDue(item.id, today, S);
    });
  }

  function waitingItems(S) {
    S = S || K.S;
    return catalog().filter(function (item) {
      return isMarked((S.done || {})[item.id]) && !dueDate(item.id, S);
    });
  }

  function recordReview(id) {
    if (!id) return null;
    var prev = recOf(id) || { last: '', due: '', count: 0 };
    var count = prev.count + 1;
    var last = todayISO();
    var rec = { last: last, due: addDays(last, gapAfter(count)), count: count };
    if (!K.S.reviews || typeof K.S.reviews !== 'object' || Array.isArray(K.S.reviews)) K.S.reviews = {};
    K.S.reviews[id] = rec;
    K.save();
    return rec;
  }

  function itemRow(item, due) {
    var href = item.href || '#practice';
    var meta = item.chapter ? '<span class="rv-ch">' + esc(item.chapter) + '</span>' : '';
    var dueBit = due ? '<span class="rv-due">due ' + esc(due) + '</span>' : '';
    return '<li class="rv-item" data-rv-id="' + esc(item.id) + '">' +
      '<a class="rv-link" href="' + esc(href) + '" data-rv-open="' + esc(item.id) + '">' + K.inl(item.title) + '</a>' +
      meta + dueBit +
      '<button type="button" class="btn sec rv-mark" data-rv-done="' + esc(item.id) + '">Record review</button></li>';
  }

  function listHtml(items, empty) {
    if (!items.length) return '<p class="rv-empty">' + empty + '</p>';
    return '<ul class="rv-list">' + items.map(function (item) {
      return itemRow(item, dueDate(item.id));
    }).join('') + '</ul>';
  }

  function hubHtml() {
    var due = dueItems();
    var waiting = waitingItems();
    var html = '<section class="rv-hub" id="review-hub">' +
      '<h2 class="s" id="review">Due for review</h2>' +
      '<p class="rv-rule">' + esc(RULE) + ' An item finished before a date was stored is not scheduled until you mark it done again, or open it from this list and record a review.</p>' +
      listHtml(due, 'Nothing is due for review.') +
      (waiting.length
        ? '<h3 class="s" id="review-wait">Finished, not yet scheduled</h3>' +
          '<p>These items were marked done before completion dates were stored. Open one from this list and record a review, or mark it done again, to start the schedule.</p>' +
          listHtml(waiting, '')
        : '') +
      '<p class="rv-progress"><a href="#values">Export and import of saved progress</a></p>' +
      '<div class="rv-pg" data-rv-progress></div></section>';
    return html;
  }

  function mountProgress(root) {
    var slot = root.querySelector('[data-rv-progress]');
    if (!slot || !W.progress) return;
    slot.innerHTML = '';
    try { slot.appendChild(W.progress()); } catch (e) { /* My Values still has the controls */ }
  }

  function bind(root) {
    if (root.getAttribute('data-rv-bound')) return;
    root.setAttribute('data-rv-bound', '1');
    root.addEventListener('click', function (e) {
      var mark = e.target.closest && e.target.closest('[data-rv-done]');
      if (mark && root.contains(mark)) {
        e.preventDefault();
        recordReview(mark.getAttribute('data-rv-done'));
        paint();
        K.toast('Review recorded');
        return;
      }
      var open = e.target.closest && e.target.closest('[data-rv-open]');
      if (open && root.contains(open)) {
        recordReview(open.getAttribute('data-rv-open'));
      }
    });
  }

  function pageRoot() { return document.getElementById('page'); }

  function onPractice() {
    var title = document.querySelector('#page h1.ct');
    return !!(title && title.textContent === 'Practice Hub');
  }

  function paint() {
    var page = pageRoot();
    if (!page || !onPractice()) return;
    if (painting) return;
    painting = true;
    try {
      var mount = page.querySelector('.wmount[data-w="review"]');
      var existing = page.querySelector('#review-hub');
      var host;
      if (mount) {
        host = mount;
        mount.innerHTML = hubHtml();
        bind(mount);
        mountProgress(mount);
      } else {
        if (existing) existing.remove();
        host = h('div', { html: hubHtml() }).firstChild;
        var head = page.querySelector('header.chead');
        if (head && head.nextSibling) page.insertBefore(host, head.nextSibling);
        else page.insertBefore(host, page.firstChild);
        bind(host);
        mountProgress(host);
      }
    } finally {
      painting = false;
    }
  }

  W.review = function () {
    var root = h('div', { class: 'rv-mount' });
    root.innerHTML = hubHtml();
    bind(root);
    mountProgress(root);
    return root;
  };

  function watch() {
    if (watching) return;
    var page = pageRoot();
    if (!page) return;
    watching = true;
    var obs = new MutationObserver(function () {
      if (painting) return;
      if (onPractice() && !page.querySelector('#review-hub')) paint();
    });
    obs.observe(page, { childList: true, subtree: false });
    paint();
  }

  window.__review = {
    RULE: RULE,
    GAPS: GAPS.slice(),
    todayISO: todayISO,
    addDays: addDays,
    dueDate: dueDate,
    isDue: isDue,
    dueItems: dueItems,
    waitingItems: waitingItems,
    recordReview: recordReview,
    catalog: catalog,
    lookup: lookup
  };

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
