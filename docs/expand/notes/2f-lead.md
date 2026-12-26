# Task 2F: lead changes for notes and bookmarks

The notes UI lives in `src/ws-0-notes.js` (styles in `src/notes.add.css`). It writes `notes` and `bookmarks` onto `window.__core.S`. Unknown fields already round-trip on load, so a save that already holds these fields still opens. Two places still drop or skip a field once it is treated as known, and the import widget still has to validate the new fields.

Format stays `1`. Both fields are optional. Empty means none. Old saves without them still open.

Saved shape:

```json
{
  "bookmarks": [{ "href": "chapter/section", "title": "..." }],
  "notes": { "chapter/section": { "text": "...", "updated": "YYYY-MM-DD" } }
}
```

A chapter address is the chapter id (`dns`). A section address is `chapter/section` (`dns/practice`).

Merge keeps notes the reader already has, and adds a note from the file only when that address has none. Merge adds bookmarks whose `href` is not already present. Replace writes the file. A bad note or bookmark is refused with the rest of import validation.

Apply every hunk in order. Then rebuild `dist/`. `test/navviz.py` compares the saved object exactly: the `loaded()` below writes empty `notes` and `bookmarks` only when those keys are already on `S`. Leave them off the initial `S` object, and do not write empty objects, so the navviz checks stay as they are.

## 1. `src/engine.js`: `STATE_KNOWN`

Find:

```javascript
  var STATE_KNOWN = { vals: 1, done: 1, completed: 1, theme: 1, last: 1, open: 1 };
```

Replace with:

```javascript
  var STATE_KNOWN = { vals: 1, done: 1, completed: 1, theme: 1, last: 1, open: 1, notes: 1, bookmarks: 1 };
```

If `notes` and `bookmarks` stay off `STATE_KNOWN`, `loaded()` still copies them as unknown fields. Listing them is required so a later known-field path cannot drop them, and so `loaded()` can refuse a value of the wrong type.

## 2. `src/engine.js`: `loaded()`

Find:

```javascript
      S.completed = x.completed && typeof x.completed === 'object' && !Array.isArray(x.completed) ? x.completed : {};
      S.theme = x.theme || ''; S.last = x.last || ''; S.open = Array.isArray(x.open) ? x.open : null;
      Object.keys(S).forEach(function (k) { if (!STATE_KNOWN[k] && !(k in x)) delete S[k]; });
      Object.keys(x).forEach(function (k) { if (!STATE_KNOWN[k]) S[k] = x[k]; });
```

Replace with:

```javascript
      S.completed = x.completed && typeof x.completed === 'object' && !Array.isArray(x.completed) ? x.completed : {};
      if (x.notes && typeof x.notes === 'object' && !Array.isArray(x.notes)) S.notes = x.notes; else delete S.notes;
      if (Array.isArray(x.bookmarks)) S.bookmarks = x.bookmarks; else delete S.bookmarks;
      S.theme = x.theme || ''; S.last = x.last || ''; S.open = Array.isArray(x.open) ? x.open : null;
      Object.keys(S).forEach(function (k) { if (!STATE_KNOWN[k] && !(k in x)) delete S[k]; });
      Object.keys(x).forEach(function (k) { if (!STATE_KNOWN[k]) S[k] = x[k]; });
```

Without those two lines, adding the names to `STATE_KNOWN` stops the unknown-field copy, and notes and bookmarks never reach `S`.

Do not add `notes: {}` or `bookmarks: []` to the initial `S` object.

## 3. `src/ws-0-progress.js`: export `KNOWN`

The widget keeps unknown fields today, so a snapshot still writes `notes` and `bookmarks` if they sit on `S` and are absent from `KNOWN`. Once `KNOWN` lists them, `snapshotState` must copy them explicitly or export drops them.

Find:

```javascript
  var KNOWN = { vals: 1, done: 1, theme: 1, last: 1, open: 1, completed: 1, format: 1 };
```

Replace with:

```javascript
  var KNOWN = { vals: 1, done: 1, theme: 1, last: 1, open: 1, completed: 1, notes: 1, bookmarks: 1, format: 1 };
```

## 4. `src/ws-0-progress.js`: export validation

`src/ws-0-notes.js` wraps `window.__progress.validateProgress` for callers of that helper. The Import button calls the inner `validateProgress`, so this hunk is required.

Find:

```javascript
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
```

Replace with:

```javascript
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
```

## 5. `src/ws-0-progress.js`: `snapshotState`

Find:

```javascript
      completed: clone(S.completed || {}),
      format: FORMAT
    };
    Object.keys(S).forEach(function (k) {
      if (KNOWN[k] || k === 'format') return;
      snap[k] = clone(S[k]);
    });
```

Replace with:

```javascript
      completed: clone(S.completed || {}),
      format: FORMAT
    };
    if (S.notes && typeof S.notes === 'object' && !Array.isArray(S.notes) && Object.keys(S.notes).length) snap.notes = clone(S.notes);
    if (Array.isArray(S.bookmarks) && S.bookmarks.length) snap.bookmarks = clone(S.bookmarks);
    Object.keys(S).forEach(function (k) {
      if (KNOWN[k] || k === 'format') return;
      snap[k] = clone(S[k]);
    });
```

## 6. `src/ws-0-progress.js`: merge

Unknown-field merge copies a field from the file only when the reader does not already have it. That would keep existing notes (good) and would refuse to add bookmarks the reader does not have (wrong). After the known-field merge, apply the notes and bookmarks rules.

Find:

```javascript
    out.format = FORMAT;
    return out;
  }
```

that closes `mergeProgress`, and replace with:

```javascript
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
```

Replace still writes `pending` from `validateProgress`, so a validated file replaces notes and bookmarks with the file.

## 7. Rebuild

```bash
python3.12 tools/chapters.py && python3.12 tools/build.py
```

Then serve `dist/` and run `python3.12 test/notes.py` and `python3.12 test/progress.py`.

`src/ws-0-notes.js` wraps the helpers on `window.__progress` so a rebuilt page can already refuse a bad note through those helpers. The Import control still uses the inner functions until hunks 3 to 6 are applied.
