# Task 1A: `src/engine.js` changes for the lead

The export and import UI lives in `src/ws-0-progress.js` (widget `progress`). It calls `window.__applyState` and `K.save()` after the reader confirms an import. Without the changes below, `completed` is not loaded or saved, and completion dates are not recorded when an item is marked done.

Apply every hunk in order.

## 1. Initialise `completed` on `S`

Find:

```javascript
  var S = { vals: {}, done: {}, theme: '', last: '', open: null };   // open: the parts that are open in the sidebar, null until a chapter was opened
```

Replace with:

```javascript
  var S = { vals: {}, done: {}, completed: {}, theme: '', last: '', open: null };   // open: the parts that are open in the sidebar, null until a chapter was opened
```

## 2. Load `completed` in `loaded`

Find:

```javascript
  function loaded(x) { if (x && typeof x === 'object') { S.vals = x.vals || {}; S.done = x.done || {}; S.theme = x.theme || ''; S.last = x.last || ''; S.open = Array.isArray(x.open) ? x.open : null; if (S.done['rfdev-layers-ex-ad'] && (S.done['ble-ex-ad'] === undefined || S.done['ble-ex-ad'] === false)) S.done['ble-ex-ad'] = S.done['rfdev-layers-ex-ad']; } }
```

Replace with:

```javascript
  function loaded(x) {
    if (x && typeof x === 'object') {
      S.vals = x.vals || {}; S.done = x.done || {};
      S.completed = x.completed && typeof x.completed === 'object' && !Array.isArray(x.completed) ? x.completed : {};
      S.theme = x.theme || ''; S.last = x.last || ''; S.open = Array.isArray(x.open) ? x.open : null;
      if (S.done['rfdev-layers-ex-ad'] && (S.done['ble-ex-ad'] === undefined || S.done['ble-ex-ad'] === false)) S.done['ble-ex-ad'] = S.done['rfdev-layers-ex-ad'];
    }
  }
```

## 3. `todayISO` and `noteCompleted` after `isDone`

Immediately after:

```javascript
  function isDone(id) { return S.done[id] !== undefined && S.done[id] !== false; }
```

add:

```javascript
  function todayISO() {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function noteCompleted(id) {
    if (!isDone(id)) return;
    if (!S.completed[id]) S.completed[id] = todayISO();
  }
```

## 4. Record completion when a checkbox is ticked

Find:

```javascript
    var dn = t.closest && t.closest('[data-done]'); if (dn && dn.tagName === 'INPUT') { S.done[dn.getAttribute('data-done')] = dn.checked ? 1 : false; if (!dn.checked) delete S.done[dn.getAttribute('data-done')]; save(); updateProgress(); var st = dn.closest('.step'); if (st) st.classList.toggle('done', dn.checked); }
```

Replace with:

```javascript
    var dn = t.closest && t.closest('[data-done]'); if (dn && dn.tagName === 'INPUT') { var did = dn.getAttribute('data-done'); if (dn.checked) { S.done[did] = 1; noteCompleted(did); } else delete S.done[did]; save(); updateProgress(); var st = dn.closest('.step'); if (st) st.classList.toggle('done', dn.checked); }
```

(Unmarking deletes the `done` entry only; any `completed` date stays.)

## 5. Checkpoints

Find:

```javascript
    if (S.done[id] === undefined || S.done[id] === false || ok > S.done[id]) { S.done[id] = ok; save(); updateProgress(); }
```

Replace with:

```javascript
    if (S.done[id] === undefined || S.done[id] === false || ok > S.done[id]) { S.done[id] = ok; noteCompleted(id); save(); updateProgress(); }
```

## 6. Python exercise auto-check

Find:

```javascript
      if (act === 'pycheck' && r.status === 'ok') { K.S.done[exId] = 1; K.save(); var cb = document.querySelector('[data-done="' + exId + '"]'); if (cb) cb.checked = true; K.updateProgress(); }
```

Replace with:

```javascript
      if (act === 'pycheck' && r.status === 'ok') { K.S.done[exId] = 1; if (K.noteCompleted) K.noteCompleted(exId); K.save(); var cb = document.querySelector('[data-done="' + exId + '"]'); if (cb) cb.checked = true; K.updateProgress(); }
```

## 7. Practice terminal missions

Find:

```javascript
        if (ok) { K.S.done['m:' + m.id] = 1; K.save(); K.updateProgress(); drawMissions(); K.toast('Mission complete: ' + m.title); }
```

Replace with:

```javascript
        if (ok) { K.S.done['m:' + m.id] = 1; if (K.noteCompleted) K.noteCompleted('m:' + m.id); K.save(); K.updateProgress(); drawMissions(); K.toast('Mission complete: ' + m.title); }
```

## 8. Terminal exercise check

Find:

```javascript
      if (act === 'check' && r.status === 'pass') { K.S.done[exId] = 1; K.save(); var cb = document.querySelector('[data-done="' + exId + '"]'); if (cb) cb.checked = true; K.updateProgress(); }
```

Replace with:

```javascript
      if (act === 'check' && r.status === 'pass') { K.S.done[exId] = 1; if (K.noteCompleted) K.noteCompleted(exId); K.save(); var cb = document.querySelector('[data-done="' + exId + '"]'); if (cb) cb.checked = true; K.updateProgress(); }
```

## 9. Expose `noteCompleted` on `__core`

Find:

```javascript
  window.__core = { redirect: redirect, $: $, $$: $$, h: h, esc: esc, inl: inl, hlSh: hlSh, hlIos: hlIos, hlPy: hlPy, autoSize: autoSize, hlJs: hlJs, hlMarkup: hlMarkup, hlCss: hlCss, subst: subst, val: val, setVal: setVal, varDef: varDef, VARS: VARS, GROUPS: GROUPS, copyText: copyText, toast: toast, S: S, save: save, chip: chip, refreshChips: refreshChips, allCmds: allCmds, cardHTML: cardHTML, cmdId: cmdId, CH: CH, BYID: BYID, hydrate: hydrate, renderBlocks: renderBlocks, updateProgress: updateProgress, copyBtn: copyBtn, phHTML: phHTML, slug: slug, CATN: CATN, cardDomain: cardDomain, osLabel: osLabel };
```

Replace with:

```javascript
  window.__core = { redirect: redirect, $: $, $$: $$, h: h, esc: esc, inl: inl, hlSh: hlSh, hlIos: hlIos, hlPy: hlPy, autoSize: autoSize, hlJs: hlJs, hlMarkup: hlMarkup, hlCss: hlCss, subst: subst, val: val, setVal: setVal, varDef: varDef, VARS: VARS, GROUPS: GROUPS, copyText: copyText, toast: toast, S: S, save: save, chip: chip, refreshChips: refreshChips, allCmds: allCmds, cardHTML: cardHTML, cmdId: cmdId, CH: CH, BYID: BYID, hydrate: hydrate, renderBlocks: renderBlocks, updateProgress: updateProgress, copyBtn: copyBtn, phHTML: phHTML, slug: slug, CATN: CATN, cardDomain: cardDomain, osLabel: osLabel, noteCompleted: noteCompleted };
```

## 10. Mount the progress widget on My Values

Find:

```javascript
    if (c.id === 'values') return head + '<div class="wmount" data-w="myvalues" data-args="{}"></div>';
```

Replace with:

```javascript
    if (c.id === 'values') return head + '<div class="wmount" data-w="progress" data-args="{}"></div><div class="wmount" data-w="myvalues" data-args="{}"></div>';
```

---

`Store.save(S)` already serialises the whole `S` object, so `completed` and `open` are written once they live on `S`. No change to `flushSave` is required.