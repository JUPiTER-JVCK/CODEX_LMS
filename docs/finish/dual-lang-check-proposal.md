# Proposal: In-page Python Check for `code-6-ex-evens`, `code-7-ex-total`, and `code-9-ex-drain`

*Status: proposed only — not built yet, waiting for Gotti's approval.*

## Problem

`code-6-ex-evens`, `code-7-ex-total`, and `code-9-ex-drain` currently have `type: "js"`. Phase 4C added Python starter/check snippets inside each exercise's task prose, so a Python-track reader can solve them externally and tick `done`, but the interactive editor box (`[data-jsex]`) and **Check my answer** button still run JavaScript only.

## Proposed design

1. **Preserve permanent IDs and `state.json` progress:**
   - Keep `id` (`code-6-ex-evens`, `code-7-ex-total`, `code-9-ex-drain`) and `type: "js"` unchanged so existing completion ticks in `state.json` and `restructure.py` IDs stay intact.
   - Add an optional `py` object on `EX(...)` in `chapters/lib.py`:
     `py={'starter': ..., 'check': ..., 'solution': ...}`.
2. **Dual-language toggle inside `exerciseHTML()` (`src/engine.js`, ~25 lines):**
   - When an exercise has `b.py`, render a compact **JavaScript / Python** tab bar inside the exercise card, synced with `window.__code.lang` (`localStorage` key `'codex-lang'` in `src/ws-code-a-core.js`, reusing `window.__code.switcher(root, { noBoth: true })`). **Open on JavaScript unless the reader explicitly chose Python (`'py'`)**, since the default chapter setting is `'both'`.
   - Switching tabs swaps between the `[data-jsex="<id>"]` editor + JavaScript solution and the `[data-pyex="<id>"]` editor + Python solution.
   - Update `findCheck(id, kind)` so `pycheck` reads `b.py.check` when `b.type === 'js' && b.py`, executes it in the existing in-page Python runner (`window.__pyAct`), and marks the **same** `S.done[id] = 1` completion tick on pass.
   - **Terminal reader compatibility:** keep the Python task/solution text accessible for the terminal reader, or teach `apps/tui` to render `b.py` (starter and solution) before removing any inline Python text.
3. **Automated verification & restructure tracking:**
   - **`tools/restructure.py`:** update the exercise snapshot/hashing logic so it tracks the new `py` field alongside `starter`, `check`, and `solution`.
   - **`test/blocks.py` (~12 lines):** when an exercise defines `b.py`, verify both tracks automatically (JS starter fails / JS solution passes, AND Python starter fails / Python solution passes).
   - **Browser test:** add a Playwright test covering the language tab toggle (defaulting to JavaScript when `'both'`, opening on Python when `'py'`), pressing **Check my answer** on the Python tab, and verifying that the exercise's `done` tick and progress count update under the original ID.
   - Add 3 rows to `docs/restructure/ledger.csv` recording the schema addition on those 3 exercises.

## Proposed Python starters and checks

### 1. `code-6-ex-evens` (`chapters/ch_code_06_lists.py`)
- **Starter:** `def evens(numbers):\n    # return a new list\n    ...\n`
- **Check:**
  ```python
  inp = [1, 2, 3, 4, 6, 7]
  assert evens(inp) == [2, 4, 6], f"expected [2, 4, 6], got {evens(inp)}"
  assert inp == [1, 2, 3, 4, 6, 7], "Do not change the original list."
  assert evens([]) == [], "An empty list gives an empty list."
  assert evens([1, 3, 5]) == [], "All odd numbers give an empty list."
  ```

### 2. `code-7-ex-total` (`chapters/ch_code_07_dicts.py`)
- **Starter:** `def total_value(stock, prices):\n    # return the total value\n    ...\n`
- **Check:**
  ```python
  assert total_value({"battery": 3, "parcel": 5}, {"battery": 4, "parcel": 2}) == 22, "3*4 + 5*2 = 22"
  assert total_value({"parcel": 5, "battery": 3}, {"battery": 4, "parcel": 2}) == 22, "key order must not matter"
  assert total_value({}, {"battery": 4}) == 0, "empty stock is worth 0"
  ```

### 3. `code-9-ex-drain` (`chapters/ch_code_09_objects.py`)
- **Starter:** `class Robot:\n    # __init__(self, energy) and drain(self, n)\n    ...\n`
- **Check:**
  ```python
  r = Robot(10)
  assert r.drain(3) == 7, "10 minus 3 is 7"
  assert r.energy == 7, "the object should remember 7"
  assert r.drain(20) == 0, "energy must stop at 0"
  assert r.energy == 0, "energy must stay 0 after clamping"
  assert Robot(5).energy == 5, "__init__ sets the energy"
  ```
