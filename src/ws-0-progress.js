/* progress   export and import of saved progress (validate, preview, confirm before write) */
(function () {
  'use strict';
  var K = window.__core;
  if (!K) return;
  var h = K.h, esc = K.esc, W = window.__widgets = window.__widgets || {};
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  var FORMAT = 1;
  var KNOWN = { vals: 1, done: 1, theme: 1, last: 1, open: 1, completed: 1, notes: 1, bookmarks: 1, format: 1 };

  /** True when s is YYYY-MM-DD and names a real calendar day (rejects 2025-02-30 and 2025-13-40). */
  function isRealCalendarDate(s) {
    if (!DATE_RE.test(s)) return false;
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

  function clone(v) {
    return v === undefined ? undefined : JSON.parse(JSON.stringify(v));
  }

  function isMarked(v) { return v !== undefined && v !== false && v !== null; }

  function doneCount(done) {
    var n = 0;
    Object.keys(done || {}).forEach(function (k) { if (isMarked(done[k])) n++; });
    return n;
  }

  function markedIds(done) {
    return Object.keys(done || {}).filter(function (k) { return isMarked(done[k]); }).sort();
  }

  function validateProgress(obj) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return { ok: false, error: 'The file must be a single JSON object.' };
    if (obj.format !== undefined) {
      if (typeof obj.format !== 'number' || obj.format % 1 !== 0 || obj.format < 1) {
        return { ok: false, error: 'The format field must be a whole number of 1 or more.' };
      }
      if (obj.format > FORMAT) {
        return { ok: false, error: 'This file uses progress format ' + obj.format + '. This reader understands format ' + FORMAT + ' and files with no format number. Update the book, then import the file again.' };
      }
    }
    if (obj.vals !== undefined && (typeof obj.vals !== 'object' || Array.isArray(obj.vals) || obj.vals === null)) return { ok: false, error: 'The vals field must be an object when present.' };
    if (obj.done !== undefined && (typeof obj.done !== 'object' || Array.isArray(obj.done) || obj.done === null)) return { ok: false, error: 'The done field must be an object when present.' };
    if (obj.theme !== undefined && typeof obj.theme !== 'string') return { ok: false, error: 'The theme field must be a string when present.' };
    if (obj.last !== undefined && typeof obj.last !== 'string') return { ok: false, error: 'The last field must be a string when present.' };
    if (obj.open !== undefined && obj.open !== null && !Array.isArray(obj.open)) return { ok: false, error: 'The open field must be an array or null when present.' };
    if (obj.completed !== undefined) {
      if (typeof obj.completed !== 'object' || Array.isArray(obj.completed) || obj.completed === null) return { ok: false, error: 'The completed field must be an object when present.' };
      for (var id in obj.completed) {
        var ds = String(obj.completed[id]);
        if (!isRealCalendarDate(ds)) return { ok: false, error: 'Every completed date must be a real calendar day (YYYY-MM-DD) (' + id + ': ' + ds + ').' };
      }
    }
    var hrefOk = /^[A-Za-z0-9][A-Za-z0-9._-]*(\/[A-Za-z0-9][A-Za-z0-9._-]*)?$/;
    if (obj.bookmarks !== undefined) {
      if (!Array.isArray(obj.bookmarks)) return { ok: false, error: 'The bookmarks field must be an array when present.' };
      for (var bi = 0; bi < obj.bookmarks.length; bi++) {
        var bm = obj.bookmarks[bi];
        if (!bm || typeof bm !== 'object' || Array.isArray(bm)) return { ok: false, error: 'Every bookmark must be an object with href and title.' };
        if (typeof bm.href !== 'string' || !hrefOk.test(bm.href)) return { ok: false, error: 'Every bookmark href must be a chapter or section address (' + String(bm.href) + ').' };
        if (typeof bm.title !== 'string') return { ok: false, error: 'Every bookmark title must be a string (' + bm.href + ').' };
      }
    }
    if (obj.notes !== undefined) {
      if (typeof obj.notes !== 'object' || Array.isArray(obj.notes) || obj.notes === null) return { ok: false, error: 'The notes field must be an object when present.' };
      for (var nh in obj.notes) {
        if (!Object.prototype.hasOwnProperty.call(obj.notes, nh)) continue;
        if (!hrefOk.test(nh)) return { ok: false, error: 'Every notes key must be a chapter or section address (' + nh + ').' };
        var nt = obj.notes[nh];
        if (!nt || typeof nt !== 'object' || Array.isArray(nt)) return { ok: false, error: 'Every note must be an object with text and updated (' + nh + ').' };
        if (typeof nt.text !== 'string') return { ok: false, error: 'Every note text must be a string (' + nh + ').' };
        if (typeof nt.updated !== 'string' || !isRealCalendarDate(nt.updated)) return { ok: false, error: 'Every note updated date must be a real calendar day (YYYY-MM-DD) (' + nh + ': ' + nt.updated + ').' };
      }
    }
    var data = {
      vals: obj.vals && typeof obj.vals === 'object' ? obj.vals : {},
      done: obj.done && typeof obj.done === 'object' ? obj.done : {},
      theme: typeof obj.theme === 'string' ? obj.theme : '',
      last: typeof obj.last === 'string' ? obj.last : '',
      open: Array.isArray(obj.open) ? obj.open : null,
      completed: obj.completed && typeof obj.completed === 'object' ? obj.completed : {}
    };
    if (obj.notes && typeof obj.notes === 'object' && !Array.isArray(obj.notes)) data.notes = obj.notes;
    if (Array.isArray(obj.bookmarks)) data.bookmarks = obj.bookmarks;
    if (obj.format !== undefined) data.format = obj.format;
    Object.keys(obj).forEach(function (k) {
      if (KNOWN[k]) return;
      data[k] = obj[k];
    });
    return { ok: true, data: data };
  }

  function snapshotState(S) {
    S = S || {};
    var snap = {
      vals: clone(S.vals || {}),
      done: clone(S.done || {}),
      theme: S.theme || '',
      last: S.last || '',
      open: Array.isArray(S.open) ? S.open.slice() : (S.open === undefined ? null : S.open),
      completed: clone(S.completed || {}),
      format: FORMAT
    };
    if (S.notes && typeof S.notes === 'object' && !Array.isArray(S.notes) && Object.keys(S.notes).length) snap.notes = clone(S.notes);
    if (Array.isArray(S.bookmarks) && S.bookmarks.length) snap.bookmarks = clone(S.bookmarks);
    Object.keys(S).forEach(function (k) {
      if (KNOWN[k] || k === 'format') return;
      snap[k] = clone(S[k]);
    });
    var checked = validateProgress(snap);
    return checked.ok ? checked.data : snap;
  }

  /** Merge keeps every item that is already done. It never invents a completion date. */
  function mergeProgress(current, incoming) {
    current = current || {};
    incoming = incoming || {};
    var out = snapshotState(current);
    out.vals = clone(current.vals || {});
    Object.keys(incoming.vals || {}).forEach(function (k) {
      if (out.vals[k] === undefined || out.vals[k] === '') out.vals[k] = incoming.vals[k];
    });
    out.done = clone(current.done || {});
    Object.keys(incoming.done || {}).forEach(function (id) {
      if (!isMarked(out.done[id]) && isMarked(incoming.done[id])) out.done[id] = incoming.done[id];
    });
    out.completed = clone(current.completed || {});
    Object.keys(incoming.completed || {}).forEach(function (id) {
      if (!out.completed[id] && incoming.completed[id]) out.completed[id] = incoming.completed[id];
    });
    out.theme = current.theme || '';
    out.last = current.last || '';
    out.open = Array.isArray(current.open) ? current.open.slice() : (current.open == null ? null : current.open);
    Object.keys(incoming).forEach(function (k) {
      if (KNOWN[k]) return;
      if (out[k] === undefined) out[k] = clone(incoming[k]);
    });
    out.notes = clone(current.notes && typeof current.notes === 'object' && !Array.isArray(current.notes) ? current.notes : {});
    Object.keys(incoming.notes && typeof incoming.notes === 'object' && !Array.isArray(incoming.notes) ? incoming.notes : {}).forEach(function (href) {
      if (!out.notes[href]) out.notes[href] = clone(incoming.notes[href]);
    });
    if (!Object.keys(out.notes).length) delete out.notes;
    out.bookmarks = Array.isArray(current.bookmarks) ? clone(current.bookmarks) : [];
    var seenBm = {};
    out.bookmarks.forEach(function (b) { if (b && b.href) seenBm[b.href] = 1; });
    (Array.isArray(incoming.bookmarks) ? incoming.bookmarks : []).forEach(function (b) {
      if (!b || !b.href || seenBm[b.href]) return;
      seenBm[b.href] = 1;
      out.bookmarks.push(clone(b));
    });
    if (!out.bookmarks.length) delete out.bookmarks;
    out.format = FORMAT;
    return out;
  }

  function previewLine(label, value) {
    return '<tr><td>' + esc(label) + '</td><td>' + esc(value) + '</td></tr>';
  }

  function idList(ids) {
    if (!ids.length) return 'none';
    if (ids.length <= 8) return ids.join(', ');
    return ids.slice(0, 8).join(', ') + ' and ' + (ids.length - 8) + ' more';
  }

  function changedIds(beforeDone, afterDone, wantMarked) {
    var ids = {};
    Object.keys(beforeDone || {}).forEach(function (k) { ids[k] = 1; });
    Object.keys(afterDone || {}).forEach(function (k) { ids[k] = 1; });
    return Object.keys(ids).filter(function (id) {
      var was = isMarked((beforeDone || {})[id]);
      var now = isMarked((afterDone || {})[id]);
      return wantMarked ? (!was && now) : (was && !now);
    }).sort();
  }

  function addedValKeys(before, after) {
    return Object.keys(after.vals || {}).filter(function (k) {
      return (before.vals || {})[k] !== after.vals[k];
    }).sort();
  }

  function previewHtml(data, current) {
    current = snapshotState(current || {});
    var merged = mergeProgress(current, data);
    var mergeAdd = changedIds(current.done, merged.done, true);
    var mergeDrop = changedIds(current.done, merged.done, false);
    var replaceAdd = changedIds(current.done, data.done, true);
    var replaceDrop = changedIds(current.done, data.done, false);
    var theme = data.theme || 'system';
    if (theme !== 'light' && theme !== 'dark') theme = 'system';
    var last = data.last || '(none)';
    var ch = data.last && K.BYID && K.BYID[data.last] ? K.BYID[data.last].title : '';
    if (ch) last += ' — ' + ch;
    var rows = previewLine('Practice items marked done in the file', String(doneCount(data.done))) +
      previewLine('Placeholder values in the file', String(Object.keys(data.vals || {}).length)) +
      previewLine('Completion dates in the file', String(Object.keys(data.completed || {}).length)) +
      previewLine('Theme in the file', theme) +
      previewLine('Last chapter in the file', last) +
      previewLine('Merge would mark', idList(mergeAdd)) +
      previewLine('Merge would unmark', idList(mergeDrop)) +
      previewLine('Merge would change values', idList(addedValKeys(current, merged))) +
      previewLine('Replace would mark', idList(replaceAdd)) +
      previewLine('Replace would unmark', idList(replaceDrop)) +
      previewLine('Replace would change values', idList(addedValKeys(current, data)));
    return '<div class="pg-preview co co-warn"><div class="ch">Preview import</div>' +
      '<p>Nothing changes until you choose <strong>Merge</strong> or <strong>Replace my progress</strong>. A bad file never reaches this step.</p>' +
      '<p>Merge keeps every item you have already finished and adds finished items from the file. It keeps the values, theme and last chapter you have now, and fills in only what is still empty. Replace writes the file over your current progress.</p>' +
      '<table class="pg-sum"><tbody>' + rows + '</tbody></table>' +
      '<div class="pg-actions"><button type="button" class="btn" data-pg="merge">Merge</button><button type="button" class="btn" data-pg="confirm">Replace my progress</button><button type="button" class="btn sec" data-pg="cancel">Cancel</button></div></div>';
  }

  function downloadJson(obj) {
    var name = 'codex-progress.json';
    var text = JSON.stringify(obj, null, 2);
    var blob = new Blob([text], { type: 'application/json' });
    try {
      if (window.showSaveFilePicker) {
        return window.showSaveFilePicker({ suggestedName: name, types: [{ description: 'JSON', accept: { 'application/json': ['.json'] } }] })
          .then(function (hnd) { return hnd.createWritable(); })
          .then(function (w) { return w.write(blob).then(function () { return w.close(); }); })
          .catch(function (e) {
            if (e && e.name === 'AbortError') return Promise.reject(e);
            fallbackDl(name, text);
          });
      }
    } catch (e) { /* offline or unsupported */ }
    fallbackDl(name, text);
    return Promise.resolve();
  }

  function fallbackDl(name, text) {
    var a = document.createElement('a');
    a.href = 'data:application/json;charset=utf-8,' + encodeURIComponent(text);
    a.download = name;
    a.click();
  }

  function applyImported(state, message) {
    window.__applyState(state);
    K.save();
    K.updateProgress();
    K.refreshChips();
    var live = document.querySelector('[data-pg="msg"]');
    if (live) {
      live.hidden = false;
      live.textContent = message;
      live.className = 'pg-msg sub pg-ok';
    }
    K.toast(message);
  }

  W.progress = function () {
    var root = h('div', { class: 'pg-wrap' });
    root.innerHTML = '<h4 class="s">Export and import</h4><p>Download a copy of your saved progress, or restore one from a file. Import shows a preview of merge and replace, and changes nothing until you choose one.</p>' +
      '<div class="pg-row"><button type="button" class="btn" data-pg="export">Export progress</button>' +
      '<button type="button" class="btn sec" data-pg="pick">Import progress</button>' +
      '<input type="file" accept="application/json,.json" hidden data-pg="file"></div>' +
      '<p class="pg-msg sub" data-pg="msg" hidden></p><div data-pg="slot"></div>';
    var slot = root.querySelector('[data-pg="slot"]');
    var msg = root.querySelector('[data-pg="msg"]');
    var fileIn = root.querySelector('[data-pg="file"]');
    var pending = null;

    function setMsg(text, bad) {
      if (!text) { msg.hidden = true; msg.textContent = ''; msg.className = 'pg-msg sub'; return; }
      msg.hidden = false;
      msg.textContent = text;
      msg.className = 'pg-msg sub' + (bad ? ' pg-bad' : ' pg-ok');
    }

    function clearPending() {
      pending = null;
      slot.innerHTML = '';
    }

    root.addEventListener('click', function (e) {
      var b = e.target.closest('[data-pg]');
      if (!b || !root.contains(b)) return;
      var act = b.getAttribute('data-pg');
      if (act === 'export') {
        clearPending();
        setMsg('');
        downloadJson(snapshotState(K.S)).then(function () { K.toast('Progress exported'); }, function () { /* picker cancelled */ });
        return;
      }
      if (act === 'pick') { fileIn.value = ''; fileIn.click(); return; }
      if (act === 'cancel') { clearPending(); setMsg('Import cancelled.'); return; }
      if (act === 'merge' && pending) {
        applyImported(mergeProgress(snapshotState(K.S), pending), 'Progress merged.');
        return;
      }
      if (act === 'confirm' && pending) {
        applyImported(pending, 'Progress imported.');
        return;
      }
    });

    fileIn.addEventListener('change', function () {
      clearPending();
      setMsg('');
      var f = fileIn.files && fileIn.files[0];
      if (!f) return;
      var reader = new FileReader();
      reader.onload = function () {
        var parsed;
        try { parsed = JSON.parse(String(reader.result || '')); } catch (err) {
          setMsg('This file is not valid JSON.', true);
          fileIn.value = '';
          return;
        }
        var v = validateProgress(parsed);
        if (!v.ok) { setMsg(v.error, true); fileIn.value = ''; return; }
        pending = v.data;
        slot.innerHTML = previewHtml(v.data, K.S);
        fileIn.value = '';
      };
      reader.onerror = function () { setMsg('This file could not be read.', true); fileIn.value = ''; };
      reader.readAsText(f);
    });

    return root;
  };

  window.__progress = {
    FORMAT: FORMAT,
    validateProgress: validateProgress,
    isRealCalendarDate: isRealCalendarDate,
    snapshotState: snapshotState,
    mergeProgress: mergeProgress,
    downloadJson: downloadJson,
    todayISO: todayISO,
    doneCount: doneCount,
    previewHtml: previewHtml
  };
})();
