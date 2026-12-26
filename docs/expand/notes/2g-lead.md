# Task 2G: `src/engine.js` change for the lead

The typo-tolerant matcher lives in `src/ws-0-search.js`. That file is picked up by `tools/build.py` with the other `src/ws-*.js` scripts. It defines `window.__searchRank(IDX, q)` and, after boot, sets the `#q` placeholder from `matchMedia('(max-width: 600px)')`.

The phone placeholder does **not** need an `engine.js` change. After boot the script writes `Search` on a narrow phone and restores `Search commands and topics` on a wider window. The accessible name stays `Search the book (press / to focus)`.

Until the hunk below is applied, the built page still uses the old exact matcher, so a one-letter typo such as `tcpdmp` finds nothing. After the hunk, rebuild `dist/`.

Keep the result limit of 12 and the keyboard behaviour. Only the scoring loop changes.

## Call the matcher from `doSearch`

Find:

```javascript
    var toks = q.split(/\s+/), scored = [];
    IDX.forEach(function (r) {
      var t = r.t.toLowerCase(), s = (r.s + ' ' + r.x).toLowerCase(), sc = 0;
      for (var i = 0; i < toks.length; i++) { var k = toks[i]; if (t === k) sc += 12; else if (t.indexOf(k) === 0) sc += 8; else if (t.indexOf(k) >= 0) sc += 5; else if (s.indexOf(k) >= 0) sc += 1; else { sc = 0; break; } }
      if (sc) scored.push([sc + (r.k === 'Command' ? 2 : r.k === 'Chapter' ? 1 : 0), r]);
    });
    scored.sort(function (a, b) { return b[0] - a[0]; });
```

Replace with:

```javascript
    var toks = q.split(/\s+/), scored = [];
    if (window.__searchRank) scored = window.__searchRank(IDX, q);
    else IDX.forEach(function (r) {
      var t = r.t.toLowerCase(), s = (r.s + ' ' + r.x).toLowerCase(), sc = 0;
      for (var i = 0; i < toks.length; i++) { var k = toks[i]; if (t === k) sc += 12; else if (t.indexOf(k) === 0) sc += 8; else if (t.indexOf(k) >= 0) sc += 5; else if (s.indexOf(k) >= 0) sc += 1; else { sc = 0; break; } }
      if (sc) scored.push([sc + (r.k === 'Command' ? 2 : r.k === 'Chapter' ? 1 : 0), r]);
    });
    scored.sort(function (a, b) { return b[0] - a[0]; });
```

`q` is already trimmed and lowercased on the line above. `window.__searchRank` returns the same `[score, record]` pairs. The fallback keeps the old exact search if the new script is missing.

## Typo rule

Exact matching is unchanged: every query token must still hit the title or the body, as a whole title, a title prefix, a title substring, or a body substring.

If a token misses that exact test, and the indexed word has four or more letters, the token may differ from that word by one missing, extra or substituted letter, or by one swap of two neighbouring letters. A three-letter query can therefore recover a four-letter word that lost one letter, when the leftover is not already a substring. Words shorter than four letters stay exact-only. Queries such as `wireshakr` and `gerp` are swaps of that kind.

A hit that needed a typo scores less than the same kind of exact hit: a title typo scores 4, below an exact title substring at 5. Exact matches of the same kind therefore still rank above typo matches.

## Rebuild

`src/ws-0-search.js` is new, and `doSearch` must call it. Rebuild with `python3.12 tools/chapters.py && python3.12 tools/build.py`, then commit `dist/`. `test/searchtypo.py` needs that rebuilt page.
