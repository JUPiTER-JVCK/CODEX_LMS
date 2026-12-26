/* progress   export and import of saved progress (validate, preview, confirm before write) */
(function () {
  'use strict';
  var K = window.__core;
  if (!K) return;
  var h = K.h, esc = K.esc, W = window.__widgets = window.__widgets || {};
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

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

  function doneCount(done) {
    var n = 0;
    Object.keys(done || {}).forEach(function (k) { if (done[k] !== undefined && done[k] !== false) n++; });
    return n;
  }

  function validateProgress(obj) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return { ok: false, error: 'The file must be a single JSON object.' };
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
    var data = {
      vals: obj.vals && typeof obj.vals === 'object' ? obj.vals : {},
      done: obj.done && typeof obj.done === 'object' ? obj.done : {},
      theme: typeof obj.theme === 'string' ? obj.theme : '',
      last: typeof obj.last === 'string' ? obj.last : '',
      open: Array.isArray(obj.open) ? obj.open : null,
      completed: obj.completed && typeof obj.completed === 'object' ? obj.completed : {}
    };
    Object.keys(obj).forEach(function (k) {
      if (k === 'vals' || k === 'done' || k === 'theme' || k === 'last' || k === 'open' || k === 'completed') return;
      data[k] = obj[k];
    });
    return { ok: true, data: data };
  }

  function snapshotState(S) {
    var base = {};
    try {
      if (window.__store && window.__store.load) base = window.__store.load() || {};
      else base = JSON.parse(localStorage.getItem('ppp-v1') || '{}') || {};
    } catch (e) { base = {}; }
    if (!base || typeof base !== 'object' || Array.isArray(base)) base = {};
    var snap = Object.assign({}, base, {
      vals: JSON.parse(JSON.stringify(S.vals || {})),
      done: JSON.parse(JSON.stringify(S.done || {})),
      theme: S.theme || '',
      last: S.last || '',
      open: Array.isArray(S.open) ? S.open.slice() : S.open,
      completed: JSON.parse(JSON.stringify(S.completed || {}))
    });
    return validateProgress(snap).data;
  }

  function previewLine(label, value) {
    return '<tr><td>' + esc(label) + '</td><td>' + esc(value) + '</td></tr>';
  }

  function previewHtml(data, current) {
    var theme = data.theme || 'system';
    if (theme !== 'light' && theme !== 'dark') theme = 'system';
    var last = data.last || '(none)';
    var ch = data.last && K.BYID && K.BYID[data.last] ? K.BYID[data.last].title : '';
    if (ch) last += ' — ' + ch;
    var rows = previewLine('Practice items marked done', String(doneCount(data.done))) +
      previewLine('Placeholder values set', String(Object.keys(data.vals || {}).length)) +
      previewLine('Completion dates recorded', String(Object.keys(data.completed || {}).length)) +
      previewLine('Theme', theme) +
      previewLine('Last chapter', last);
  if (current) {
      rows += previewLine('Would replace', doneCount(current.done) + ' done now → ' + doneCount(data.done) + ' in the file');
    }
    return '<div class="pg-preview co co-warn"><div class="ch">Preview import</div><p>Nothing changes until you press <strong>Replace my progress</strong>. A bad file never reaches this step.</p><table class="pg-sum"><tbody>' + rows + '</tbody></table><div class="pg-actions"><button type="button" class="btn" data-pg="confirm">Replace my progress</button><button type="button" class="btn sec" data-pg="cancel">Cancel</button></div></div>';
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

  W.progress = function () {
    var root = h('div', { class: 'pg-wrap' });
    root.innerHTML = '<h4 class="s">Export and import</h4><p>Download a copy of your saved progress, or restore one from a file. Import shows a preview first and changes nothing until you confirm.</p>' +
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
      if (act === 'confirm' && pending) {
        window.__applyState(pending);
        K.save();
        K.updateProgress();
        K.refreshChips();
        var live = document.querySelector('[data-pg="msg"]');
        if (live) {
          live.hidden = false;
          live.textContent = 'Progress imported.';
          live.className = 'pg-msg sub pg-ok';
        }
        K.toast('Progress imported');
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
    validateProgress: validateProgress,
    isRealCalendarDate: isRealCalendarDate,
    snapshotState: snapshotState,
    downloadJson: downloadJson,
    todayISO: todayISO,
    doneCount: doneCount,
    previewHtml: previewHtml
  };
})();