# Task 2E: `src/engine.js` and EXTRA-list changes for the lead

The learning-path data and the page UI live in `src/ws-0-paths.js` (widget `paths`) and `src/paths.add.css`. The widget reads `window.__core` (`BYID`, `S.done`) and draws the routes. Saved `done` is only a hint for the next unfinished chapter. Every chapter link stays open.

Without the engine changes below, `#paths` is not a known page, so the reader falls through to the first chapter. The widget is never mounted. `test/paths.py` is written for the page at `#paths`; it cannot pass until these edits are applied and the book is rebuilt.

Apply every hunk in order. Do not change `src/style.css`.

## 1. Add Learning Paths to `EXTRA`

`src/engine.js` owns the page list. Insert the new page after Contents so it appears under Start here in the sidebar (`front` is omitted, so `buildNav` lists it).

Find:

```javascript
  var EXTRA = [{ id: 'contents', title: 'Contents', part: 'start', special: 1, front: 1, sub: 'Every chapter of the book, part by part' }, { id: 'atlas', title: 'Command Atlas', part: 'ref', special: 1, sub: 'Every command in the book, searchable' }, { id: 'practice', title: 'Practice Hub', part: 'ref', special: 1, sub: 'Exercises, checkpoints, projects and the practice terminal' }, { id: 'glossary', title: 'Glossary', part: 'ref', special: 1, sub: 'Every term, one line each' }, { id: 'values', title: 'My Values', part: 'ref', special: 1, sub: 'Fill the yellow placeholders once' }];
```

Replace with:

```javascript
  var EXTRA = [{ id: 'contents', title: 'Contents', part: 'start', special: 1, front: 1, sub: 'Every chapter of the book, part by part' }, { id: 'paths', title: 'Learning Paths', part: 'start', special: 1, sub: 'Named routes through chapters of the book' }, { id: 'atlas', title: 'Command Atlas', part: 'ref', special: 1, sub: 'Every command in the book, searchable' }, { id: 'practice', title: 'Practice Hub', part: 'ref', special: 1, sub: 'Exercises, checkpoints, projects and the practice terminal' }, { id: 'glossary', title: 'Glossary', part: 'ref', special: 1, sub: 'Every term, one line each' }, { id: 'values', title: 'My Values', part: 'ref', special: 1, sub: 'Fill the yellow placeholders once' }];
```

## 2. Mount the paths widget on its own special page

`specialPage` currently treats every page except Contents as Reference. Learning Paths belongs with Start here, so give it its own header and mount the widget.

Find:

```javascript
    if (c.id === 'contents') return contentsPage();
    var head = '<header class="chead dom-ref"><div class="eyebrow">Reference</div><h1 class="ct">' + esc(c.title) + '</h1><p class="csub">' + esc(c.sub) + '</p></header>';
```

Replace with:

```javascript
    if (c.id === 'contents') return contentsPage();
    if (c.id === 'paths') {
      var phead = '<header class="chead dom-start"><div class="eyebrow">Start here</div><h1 class="ct">' + esc(c.title) + '</h1><p class="csub">' + esc(c.sub) + '</p></header>';
      return phead + '<div class="wmount" data-w="paths" data-args="{}"></div>';
    }
    var head = '<header class="chead dom-ref"><div class="eyebrow">Reference</div><h1 class="ct">' + esc(c.title) + '</h1><p class="csub">' + esc(c.sub) + '</p></header>';
```

## 3. Link to Learning Paths from the Contents page

Find:

```javascript
      '<div class="toc-go">' + (last && last !== first ? '<a class="btn" href="#' + last.id + '">Continue: ' + esc(last.title) + '</a><a class="btn sec" href="#' + first.id + '">Start from the beginning</a>' : '<a class="btn" href="#' + first.id + '">Start with ' + esc(first.title) + '</a>') + '<a class="btn sec" href="#atlas">Command Atlas</a><a class="btn sec" href="#practice">Practice Hub</a></div>' +
```

Replace with:

```javascript
      '<div class="toc-go">' + (last && last !== first ? '<a class="btn" href="#' + last.id + '">Continue: ' + esc(last.title) + '</a><a class="btn sec" href="#' + first.id + '">Start from the beginning</a>' : '<a class="btn" href="#' + first.id + '">Start with ' + esc(first.title) + '</a>') + '<a class="btn sec" href="#paths">Learning Paths</a><a class="btn sec" href="#atlas">Command Atlas</a><a class="btn sec" href="#practice">Practice Hub</a></div>' +
```

## 4. Link to Learning Paths from the top bar

The top bar is written in `boot()`. Add a Paths button beside Atlas so the page can be opened without the sidebar.

Find:

```javascript
    document.body.innerHTML = '<button class="skip" id="skip">Skip to content</button><div id="app"><nav id="side" aria-label="Contents"></nav><div id="main"><div id="top"><button class="tb" id="menu" aria-label="Contents" aria-controls="side" aria-expanded="false">☰ Contents</button><input id="q" type="search" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="results" placeholder="Search commands and topics" aria-label="Search the book (press / to focus)"><kbd class="qk" aria-hidden="true">/</kbd><span class="sp"></span><a class="tb hide-s" href="#atlas">Atlas</a><a class="tb hide-s" href="#practice">Practice</a><a class="tb hide-s" href="#values" title="Your placeholder values">My Values</a><button class="tb" id="theme" aria-label="Theme: system. Click to change (system, light, dark)."><svg class="ti" aria-hidden="true" width="14" height="14" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.75a6.25 6.25 0 0 1 0 12.5z" fill="currentColor"/></svg><span class="tl">System</span></button></div><div id="results" role="listbox" aria-label="Search results" hidden></div><main id="page" tabindex="-1"></main></div><div id="scrim"></div></div><div id="toast" role="status" aria-live="polite" aria-atomic="true"></div>';
```

Replace with:

```javascript
    document.body.innerHTML = '<button class="skip" id="skip">Skip to content</button><div id="app"><nav id="side" aria-label="Contents"></nav><div id="main"><div id="top"><button class="tb" id="menu" aria-label="Contents" aria-controls="side" aria-expanded="false">☰ Contents</button><input id="q" type="search" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="results" placeholder="Search commands and topics" aria-label="Search the book (press / to focus)"><kbd class="qk" aria-hidden="true">/</kbd><span class="sp"></span><a class="tb hide-s" href="#paths">Paths</a><a class="tb hide-s" href="#atlas">Atlas</a><a class="tb hide-s" href="#practice">Practice</a><a class="tb hide-s" href="#values" title="Your placeholder values">My Values</a><button class="tb" id="theme" aria-label="Theme: system. Click to change (system, light, dark)."><svg class="ti" aria-hidden="true" width="14" height="14" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.75a6.25 6.25 0 0 1 0 12.5z" fill="currentColor"/></svg><span class="tl">System</span></button></div><div id="results" role="listbox" aria-label="Search results" hidden></div><main id="page" tabindex="-1"></main></div><div id="scrim"></div></div><div id="toast" role="status" aria-live="polite" aria-atomic="true"></div>';
```

## 5. Keep `tools/build.py` SPECIAL in sync

`tools/build.py` does not have a list named `EXTRA`. It has `SPECIAL`, and the comment says it is the same list as `EXTRA` in `src/engine.js`. **Yes: `SPECIAL` must stay in sync** with the `EXTRA` change in section 1. `dist/toc.json`, `test/links.py`, `tools/consistency.py` and the Apple table of contents read that list. The terminal reader also hard-codes its own special-page list in `apps/tui/src/specials.ts`; that file is outside this task.

Find:

```python
SPECIAL = [{'id': 'contents', 'title': 'Contents', 'sub': 'Every chapter of the book, part by part'},
           {'id': 'atlas', 'title': 'Command Atlas', 'sub': 'Every command in the book, searchable'},
           {'id': 'practice', 'title': 'Practice Hub', 'sub': 'Exercises, checkpoints, projects and the practice terminal'},
           {'id': 'glossary', 'title': 'Glossary', 'sub': 'Every term, one line each'},
           {'id': 'values', 'title': 'My Values', 'sub': 'Fill the yellow placeholders once'}]
```

Replace with:

```python
SPECIAL = [{'id': 'contents', 'title': 'Contents', 'sub': 'Every chapter of the book, part by part'},
           {'id': 'paths', 'title': 'Learning Paths', 'sub': 'Named routes through chapters of the book'},
           {'id': 'atlas', 'title': 'Command Atlas', 'sub': 'Every command in the book, searchable'},
           {'id': 'practice', 'title': 'Practice Hub', 'sub': 'Exercises, checkpoints, projects and the practice terminal'},
           {'id': 'glossary', 'title': 'Glossary', 'sub': 'Every term, one line each'},
           {'id': 'values', 'title': 'My Values', 'sub': 'Fill the yellow placeholders once'}]
```

After these edits, rebuild with `python3.12 tools/chapters.py && python3.12 tools/build.py` and commit `dist/`. Then `python3.12 test/paths.py` can open `#paths`.

## Follow-up, not applied here

- `apps/tui/src/specials.ts` lists `practice`, `atlas`, `glossary` and `values` by hand. Learning Paths will not appear in the terminal reader until that list and `buildSpecial` know `paths`.
- The Apple sidebar puts every `toc.special` page under Reference (`apple/App/ContentView.swift`). After `SPECIAL` is updated, Learning Paths will show there rather than under Start here.
- `.github/workflows/ci.yml` does not yet run `test/paths.py`. Add `paths` to a browser suite when the page is live.
