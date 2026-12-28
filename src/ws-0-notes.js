/* notes   bookmarks and notes on a chapter or a section, kept in saved progress */
(function () {
  'use strict';
  var K = window.__core;
  if (!K) return;
  var h = K.h, esc = K.esc;
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  var HREF_RE = /^[A-Za-z0-9][A-Za-z0-9._-]*(\/[A-Za-z0-9][A-Za-z0-9._-]*)?$/;
  var listOpen = false;

  function todayISO(d) {
    d = d || new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  function isRealCalendarDate(s) {
    if (!DATE_RE.test(s)) return false;
    var p = s.split('-');
    var y = +p[0], m = +p[1], d = +p[2];
    if (m < 1 || m > 12 || d < 1) return false;
    var dt = new Date(Date.UTC(y, m - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
  }

  function isHref(s) { return typeof s === 'string' && HREF_RE.test(s); }

  function clone(v) { return v === undefined ? undefined : JSON.parse(JSON.stringify(v)); }

  function notesOf(S) {
    S = S || K.S;
    return S.notes && typeof S.notes === 'object' && !Array.isArray(S.notes) ? S.notes : {};
  }

  function bookmarksOf(S) {
    S = S || K.S;
    return Array.isArray(S.bookmarks) ? S.bookmarks : [];
  }

  function ensureNotes() {
    if (!K.S.notes || typeof K.S.notes !== 'object' || Array.isArray(K.S.notes)) K.S.notes = {};
    return K.S.notes;
  }

  function ensureBookmarks() {
    if (!Array.isArray(K.S.bookmarks)) K.S.bookmarks = [];
    return K.S.bookmarks;
  }

  function persist() {
    var notes = notesOf();
    var marks = bookmarksOf();
    if (!Object.keys(notes).length) delete K.S.notes; else K.S.notes = notes;
    if (!marks.length) delete K.S.bookmarks; else K.S.bookmarks = marks;
    K.save();
  }

  /** True when obj.notes / obj.bookmarks are absent or well formed. */
  function validateNotesFields(obj) {
    if (!obj || typeof obj !== 'object') return { ok: true };
    if (obj.bookmarks !== undefined) {
      if (!Array.isArray(obj.bookmarks)) return { ok: false, error: 'The bookmarks field must be an array when present.' };
      for (var i = 0; i < obj.bookmarks.length; i++) {
        var b = obj.bookmarks[i];
        if (!b || typeof b !== 'object' || Array.isArray(b)) return { ok: false, error: 'Every bookmark must be an object with href and title.' };
        if (!isHref(b.href)) return { ok: false, error: 'Every bookmark href must be a chapter or section address (' + String(b.href) + ').' };
        if (typeof b.title !== 'string') return { ok: false, error: 'Every bookmark title must be a string (' + b.href + ').' };
      }
    }
    if (obj.notes !== undefined) {
      if (typeof obj.notes !== 'object' || Array.isArray(obj.notes) || obj.notes === null) return { ok: false, error: 'The notes field must be an object when present.' };
      for (var href in obj.notes) {
        if (!Object.prototype.hasOwnProperty.call(obj.notes, href)) continue;
        if (!isHref(href)) return { ok: false, error: 'Every notes key must be a chapter or section address (' + href + ').' };
        var n = obj.notes[href];
        if (!n || typeof n !== 'object' || Array.isArray(n)) return { ok: false, error: 'Every note must be an object with text and updated (' + href + ').' };
        if (typeof n.text !== 'string') return { ok: false, error: 'Every note text must be a string (' + href + ').' };
        if (typeof n.updated !== 'string' || !isRealCalendarDate(n.updated)) return { ok: false, error: 'Every note updated date must be a real calendar day (YYYY-MM-DD) (' + href + ': ' + n.updated + ').' };
      }
    }
    return { ok: true };
  }

  function mergeNotes(current, incoming) {
    var out = clone(current && typeof current === 'object' && !Array.isArray(current) ? current : {}) || {};
    var src = incoming && typeof incoming === 'object' && !Array.isArray(incoming) ? incoming : {};
    Object.keys(src).forEach(function (href) {
      if (!out[href]) out[href] = clone(src[href]);
    });
    return out;
  }

  function mergeBookmarks(current, incoming) {
    var out = Array.isArray(current) ? clone(current) : [];
    var seen = {};
    out.forEach(function (b) { if (b && b.href) seen[b.href] = 1; });
    (Array.isArray(incoming) ? incoming : []).forEach(function (b) {
      if (!b || !b.href || seen[b.href]) return;
      seen[b.href] = 1;
      out.push(clone(b));
    });
    return out;
  }

  function wrapProgress() {
    var P = window.__progress;
    if (!P || P._notes) return;
    var origValidate = P.validateProgress;
    var origSnap = P.snapshotState;
    var origMerge = P.mergeProgress;
    var origPreview = P.previewHtml;

    P.validateProgress = function (obj) {
      var v = origValidate(obj);
      if (!v.ok) return v;
      var extra = validateNotesFields(obj);
      if (!extra.ok) return extra;
      if (obj && obj.notes !== undefined) v.data.notes = clone(obj.notes);
      if (obj && obj.bookmarks !== undefined) v.data.bookmarks = clone(obj.bookmarks);
      return v;
    };

    P.snapshotState = function (S) {
      var snap = origSnap(S);
      S = S || {};
      if (S.notes && typeof S.notes === 'object' && !Array.isArray(S.notes) && Object.keys(S.notes).length) snap.notes = clone(S.notes);
      else delete snap.notes;
      if (Array.isArray(S.bookmarks) && S.bookmarks.length) snap.bookmarks = clone(S.bookmarks);
      else delete snap.bookmarks;
      return snap;
    };

    P.mergeProgress = function (current, incoming) {
      current = current || {};
      incoming = incoming || {};
      var out = origMerge(current, incoming);
      var notes = mergeNotes(current.notes, incoming.notes);
      var marks = mergeBookmarks(current.bookmarks, incoming.bookmarks);
      if (Object.keys(notes).length) out.notes = notes; else delete out.notes;
      if (marks.length) out.bookmarks = marks; else delete out.bookmarks;
      return out;
    };

    P.previewHtml = function (data, current) {
      var html = origPreview(data, current);
      current = current || {};
      var nIn = Object.keys((data && data.notes) || {}).length;
      var bIn = ((data && data.bookmarks) || []).length;
      var merged = P.mergeProgress(origSnap(current), data);
      var nMerge = Object.keys(merged.notes || {}).length;
      var bMerge = (merged.bookmarks || []).length;
      var extra = '<table class="pg-sum notes-pg"><tbody>' +
        '<tr><td>Notes in the file</td><td>' + esc(String(nIn)) + '</td></tr>' +
        '<tr><td>Bookmarks in the file</td><td>' + esc(String(bIn)) + '</td></tr>' +
        '<tr><td>Merge would keep notes</td><td>' + esc(String(Object.keys(notesOf(current)).length)) + ' already saved, ' + esc(String(nMerge)) + ' after merge</td></tr>' +
        '<tr><td>Merge would keep bookmarks</td><td>' + esc(String(bMerge)) + ' after merge</td></tr>' +
        '</tbody></table>';
      return html.replace('<div class="pg-actions">', extra + '<div class="pg-actions">');
    };

    P.validateNotesFields = validateNotesFields;
    P.mergeNotes = mergeNotes;
    P.mergeBookmarks = mergeBookmarks;
    P._notes = 1;
  }

  function pageKind() {
    var asked = decodeURIComponent((location.hash || '').replace(/^#\/?/, ''));
    var hs = K.redirect ? K.redirect(asked) : asked;
    var parts = hs.split('/');
    var id = parts[0] || '';
    var c = K.BYID && K.BYID[id];
    if (!c || c.special) return null;
    return { id: id, sec: parts.slice(1).join('/'), chapter: c };
  }

  function sectionTitle(ch, sec) {
    var blocks = ch.blocks || [];
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i];
      if (b.t === 'h' && (b.id === sec || K.slug(b.text) === sec)) return b.text;
    }
    return sec;
  }

  function currentPlace() {
    var p = pageKind();
    if (!p) return null;
    if (p.sec) return { href: p.id + '/' + p.sec, title: sectionTitle(p.chapter, p.sec), kind: 'section' };
    var vis = visibleSection(p.chapter);
    if (vis) return vis;
    return { href: p.id, title: p.chapter.title, kind: 'chapter' };
  }

  function visibleSection(ch) {
    var blocks = ch.blocks || [];
    var best = null, bestTop = -1e9;
    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i];
      if (b.t !== 'h' || b.level !== 2) continue;
      var el = document.getElementById(ch.id + '/' + b.id) || document.getElementById(b.id);
      if (!el) continue;
      var top = el.getBoundingClientRect().top;
      if (top <= 120 && top >= bestTop) { bestTop = top; best = { href: ch.id + '/' + b.id, title: b.text, kind: 'section' }; }
    }
    return best;
  }

  function chapterPlace() {
    var p = pageKind();
    if (!p) return null;
    return { href: p.id, title: p.chapter.title, kind: 'chapter' };
  }

  function isMarked(href) {
    return bookmarksOf().some(function (b) { return b && b.href === href; });
  }

  function toggleBookmark(place) {
    if (!place) return;
    var list = ensureBookmarks();
    var i = list.findIndex(function (b) { return b && b.href === place.href; });
    if (i >= 0) list.splice(i, 1);
    else list.push({ href: place.href, title: place.title });
    persist();
    K.toast(i >= 0 ? 'Bookmark removed' : 'Bookmark saved');
    draw();
  }

  function saveNote(place, text) {
    if (!place) return;
    var notes = ensureNotes();
    text = String(text || '');
    if (!text.trim()) delete notes[place.href];
    else notes[place.href] = { text: text, updated: todayISO() };
    persist();
    K.toast(text.trim() ? 'Note saved' : 'Note deleted');
    draw();
  }

  function removeBookmark(href) {
    K.S.bookmarks = bookmarksOf().filter(function (b) { return !b || b.href !== href; });
    persist();
    draw();
  }

  function placeLabel(place) {
    return place.kind === 'section' ? 'this section' : 'this chapter';
  }

  function barHtml(place) {
    var note = notesOf()[place.href];
    var marked = isMarked(place.href);
    var chap = chapterPlace();
    var showChap = place.kind === 'section' && chap;
    return '<div class="notes-bar" data-notes="bar">' +
      '<div class="notes-bar-row">' +
      '<span class="notes-where">' + esc(place.kind === 'section' ? 'Section' : 'Chapter') + ': ' + esc(place.title) + '</span><span class="notes-acts">' +
      '<button type="button" class="btn' + (marked ? '' : ' sec') + '" data-notes="mark">' + (marked ? 'Remove bookmark' : 'Bookmark ' + placeLabel(place)) + '</button>' +
      (showChap ? '<button type="button" class="btn sec" data-notes="mark-ch">' + (isMarked(chap.href) ? 'Remove chapter bookmark' : 'Bookmark this chapter') + '</button>' : '') +
      '<button type="button" class="btn sec" data-notes="list">Notes and bookmarks</button></span>' +
      '</div>' +
      '<label class="notes-lab" for="notes-text">Note on ' + esc(placeLabel(place)) + '</label>' +
      '<textarea id="notes-text" class="notes-text" data-notes="text" rows="3" placeholder="Write a note for yourself">' + esc(note ? note.text : '') + '</textarea>' +
      '<div class="notes-bar-row">' +
      '<button type="button" class="btn" data-notes="save">Save note</button>' +
      (note ? '<button type="button" class="btn sec" data-notes="drop">Delete note</button>' : '') +
      (note ? '<span class="notes-when">Updated ' + esc(note.updated) + '</span>' : '') +
      '</div></div>';
  }

  function listHtml() {
    var marks = bookmarksOf();
    var notes = notesOf();
    var hrefs = Object.keys(notes).sort();
    var o = '<div class="notes-list" data-notes="panel" role="dialog" aria-label="Notes and bookmarks">' +
      '<div class="notes-list-head"><h2>Notes and bookmarks</h2><button type="button" class="btn sec" data-notes="close">Close</button></div>';
    o += '<h3>Bookmarks</h3>';
    if (!marks.length) o += '<p class="notes-empty">No bookmarks yet.</p>';
    else {
      o += '<ul class="notes-ul">';
      marks.forEach(function (b) {
        o += '<li><a href="#' + esc(b.href) + '">' + esc(b.title || b.href) + '</a> <small>' + esc(b.href) + '</small> ' +
          '<button type="button" class="btn sec" data-notes="unmark" data-href="' + esc(b.href) + '">Remove</button></li>';
      });
      o += '</ul>';
    }
    o += '<h3>Notes</h3>';
    if (!hrefs.length) o += '<p class="notes-empty">No notes yet.</p>';
    else {
      o += '<ul class="notes-ul">';
      hrefs.forEach(function (href) {
        var n = notes[href];
        o += '<li><a href="#' + esc(href) + '">' + esc(href) + '</a> <small>Updated ' + esc(n.updated) + '</small>' +
          '<p class="notes-body">' + esc(n.text) + '</p></li>';
      });
      o += '</ul>';
    }
    return o + '</div>';
  }

  function ensureChrome() {
    var top = document.getElementById('top');
    if (top && !top.querySelector('[data-notes="open"]')) {
      var btn = h('button', { class: 'tb hide-s', type: 'button', 'data-notes': 'open', title: 'Notes and bookmarks' });
      btn.textContent = 'Notes';
      var theme = document.getElementById('theme');
      if (theme) top.insertBefore(btn, theme); else top.appendChild(btn);
    }
    var host = document.getElementById('notes-host');
    if (!host) {
      host = h('div', { id: 'notes-host' });
      document.body.appendChild(host);
    }
    var side = document.getElementById('side');
    if (side && !side.querySelector('[data-notes="menu"]')) {
      var link = h('button', { type: 'button', class: 'navl notes-menu', 'data-notes': 'menu' });
      link.textContent = 'Notes and bookmarks';
      var label = document.getElementById('plabel');
      if (label && label.parentNode === side) label.after(link);
      else side.insertBefore(link, side.firstChild);
    }
    return host;
  }

  function draw() {
    wrapProgress();
    var host = ensureChrome();
    var page = document.getElementById('page');
    var place = currentPlace();
    var bar = page && page.querySelector('[data-notes="bar"]');
    if (bar) bar.remove();
    if (page && place) {
      var wrap = h('div', { html: barHtml(place) });
      var node = wrap.firstChild;
      var head = page.querySelector('.chead');
      if (head && head.parentNode === page) head.after(node);
      else page.insertBefore(node, page.firstChild);
    }
    host.innerHTML = listOpen ? listHtml() : '';
    host.hidden = !listOpen;
  }

  function onClick(e) {
    var t = e.target.closest && e.target.closest('[data-notes]');
    if (!t) return;
    var act = t.getAttribute('data-notes');
    if (act === 'open' || act === 'list' || act === 'menu') { listOpen = true; draw(); return; }
    if (act === 'close') { listOpen = false; draw(); return; }
    if (act === 'mark') { toggleBookmark(currentPlace()); return; }
    if (act === 'mark-ch') { toggleBookmark(chapterPlace()); return; }
    if (act === 'save') {
      var ta = document.querySelector('[data-notes="text"]');
      saveNote(currentPlace(), ta ? ta.value : '');
      return;
    }
    if (act === 'drop') { saveNote(currentPlace(), ''); return; }
    if (act === 'unmark') { removeBookmark(t.getAttribute('data-href')); return; }
  }

  function start() {
    wrapProgress();
    document.addEventListener('click', onClick);
    window.addEventListener('hashchange', function () { setTimeout(draw, 0); });
    var side = document.getElementById('side');
    if (side) {
      var sideWatch = new MutationObserver(function () { ensureChrome(); });
      sideWatch.observe(side, { childList: true });
    }
    var apply = window.__applyState;
    if (apply) {
      window.__applyState = function (x) { apply(x); draw(); };
    }
    draw();
  }

  var boot = window.__boot;
  window.__boot = function () {
    if (boot) boot();
    start();
  };

  window.__notes = {
    todayISO: todayISO,
    isRealCalendarDate: isRealCalendarDate,
    isHref: isHref,
    validateNotesFields: validateNotesFields,
    mergeNotes: mergeNotes,
    mergeBookmarks: mergeBookmarks,
    notesOf: notesOf,
    bookmarksOf: bookmarksOf,
    currentPlace: currentPlace
  };
})();
