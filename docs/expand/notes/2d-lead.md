# Task 2D: lead changes

The review queue lives in `src/ws-0-review.js` and `src/review.add.css`. The widget wraps `window.__boot`, watches `#page`, and paints the Practice Hub itself. The Practice Hub therefore works without an `engine.js` change.

Keep format `1`. Do not add `reviews` to the known-field list in `src/ws-0-progress.js`. `reviews` already round-trips as an unknown field: load, save, `snapshotState`, `validateProgress` and import all copy fields they do not know. Old saves without `reviews` still open.

`src/engine.js` already keeps unknown fields on `S`, so a `reviews` object written by the widget survives reload.

Rebuild `dist/` after this work is merged. CI compares `dist/index.html` byte for byte. Then run `python3.12 test/review.py` against the rebuilt page. Add `review` to the browser suites in `.github/workflows/ci.yml` if that file should list every hub test.

## Optional: mount the review widget from the Practice Hub HTML

Not required. If you want the hub markup to name the widget, replace the Practice Hub branch in `specialPage`.

Find:

```javascript
    if (c.id === 'practice') {
      var o = head + '<div class="wmount" data-w="sim" data-args="{}"></div><h2 class="s" id="all">All practice items</h2>';
```

Replace with:

```javascript
    if (c.id === 'practice') {
      var o = head + '<div class="wmount" data-w="review" data-args="{}"></div><div class="wmount" data-w="sim" data-args="{}"></div><h2 class="s" id="all">All practice items</h2>';
```

The widget fills that mount when it is present, and still injects the same block when it is absent.

## `src/ws-0-progress.js`

No change. Leave `KNOWN` as it is:

```javascript
  var KNOWN = { vals: 1, done: 1, theme: 1, last: 1, open: 1, completed: 1, format: 1 };
```

If a later task wants export validation to know `reviews`, apply this instead of editing it now. That change is not needed for round-trip.

In `validateProgress`, after the `completed` block, a typed check would look like this:

```javascript
    if (obj.reviews !== undefined) {
      if (typeof obj.reviews !== 'object' || Array.isArray(obj.reviews) || obj.reviews === null) return { ok: false, error: 'The reviews field must be an object when present.' };
      for (var rid in obj.reviews) {
        var rec = obj.reviews[rid];
        if (!rec || typeof rec !== 'object' || Array.isArray(rec)) return { ok: false, error: 'Every reviews entry must be an object (' + rid + ').' };
        if (!isRealCalendarDate(String(rec.last || ''))) return { ok: false, error: 'Every reviews last date must be a real calendar day (YYYY-MM-DD) (' + rid + ').' };
        if (!isRealCalendarDate(String(rec.due || ''))) return { ok: false, error: 'Every reviews due date must be a real calendar day (YYYY-MM-DD) (' + rid + ').' };
        if (typeof rec.count !== 'number' || rec.count % 1 !== 0 || rec.count < 0) return { ok: false, error: 'Every reviews count must be a whole number of 0 or more (' + rid + ').' };
      }
    }
```

Do not apply that unless you also add `reviews` to `KNOWN` and to `snapshotState`. Until then, keep `reviews` as an unknown field.
