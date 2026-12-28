# CODEX_LMS UI Style Guide

One-page reference for the visual rules the book already follows in `src/style.css` and `src/*.add.css`. New styles must use these tokens and scales; `python3 tools/ui_style.py --check` enforces them in CI so new code cannot add more off-style values.

## 1. Colour tokens

Define all colours in `:root` (dark default, plus `@media (prefers-color-scheme: light)` and `:root[data-theme="light"|"dark"]`). Never write raw hex, `rgb()`, or `hsl()` values in component rules outside `:root`.

| Role | Tokens | Dark | Light | Use |
| --- | --- | --- | --- | --- |
| Surfaces | `--bg`, `--panel`, `--panel2`, `--code-bg` | `#09090b`, `#111113`, `#18181b`, `#0c0c0e` | `#fafafa`, `#ffffff`, `#f4f4f5`, `#f6f6f7` | Page background, cards, raised headers, code/inputs |
| Borders | `--line` | `#27272a` | `#e4e4e7` | 1 px dividers, card and input outlines |
| Ink | `--fg`, `--mute`, `--dim`, `--code-fg` | `#ececee`, `#a1a1aa`, `#888893`, `#e4e4e7` | `#18181b`, `#52525b`, `#6b6b74`, `#27272a` | Body text, secondary text, captions, code |
| Action | `--accent`, `--accent-ink` | `#8da2ff`, `#09090b` | `#3a4fd7`, `#ffffff` | Links, primary buttons, focus rings, active nav |
| Status | `--ok`, `--warn`, `--bad` | `#5fbf8a`, `#e0b05f`, `#ee7078` | `#177444`, `#8f5b00`, `#b8302a` | Pass/fail feedback, callouts, security severity |
| Placeholders | `--ph`, `--ph-bg` | `#e8c776`, `#2a2412` | `#7a5200`, `#fdf1cc` | Editable `{{var}}` chips and search highlights |
| Part & syntax | `--c-*`, `--sh-*`, `--an1`..`--an8` | See `src/style.css` | See `src/style.css` | Part markers, syntax highlighting, anatomy tokens |

**Contrast rule:** every readable text node must reach at least **4.5:1** against its effective background in both light and dark modes. Avoid placing `--ok`, `--warn`, or `--bad` text on a heavy `color-mix()` tint (above ~12%) of the same token: use `--fg` for the text there and let the tint carry the colour. `test/uipolish.py` measures the chapters of `docs/ui/REVIEW.md` in both themes.

## 2. Typography

- **Families:** `--font-body` / `--font-ui` (`Inter`, system sans-serif); `--font-mono` (`JetBrains Mono`, system monospace). Code, inputs, terminals, and tables of bytes disable ligatures (`font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0`).
- **Canonical scale:**
  - Page title (`h1.ct`): `clamp(25px, 3.4vw, 32px)` bold (`25px` on phone)
  - Section headings: `h2.s` `21px` (`19px` on phone), `h3.s` `16.5px`
  - Subtitle (`.csub`): `16px`
  - Body prose: `15px/1.62`
  - UI controls, tables, lists, callouts: `13px`, `13.5px`, `14px`, `14.5px`
  - Code and practice terminal: `12.75px/1.5` (`12.5px/1.2` for ASCII art)
  - Compact UI / buttons / badges: `12px`, `12.5px`, `11.5px`
  - Eyebrows and section labels: `10.5px` or `11px`, uppercase, `letter-spacing: .1em`–`.12em`, `font-weight: 700`
- **Touch inputs:** `@media (pointer: coarse)` keeps text fields at `>= 16px` so iOS Safari does not auto-zoom on focus.

## 3. Corners (`border-radius`)

Use only the canonical corner tokens and values:

- `var(--r)` (`8px`): cards, callouts, code blocks, tables (`.tw`), widgets (`.wg`), practice boxes, note boxes, RFC box.
- `var(--r-sm)` (`6px`): buttons (`.btn`, `.tb`), inputs, quiz options, sidebar links, small inner tiles.
- `4px`: inline `<code>`, compact badges (`.badge`), focus outlines.
- `20px` or `999px`: pill chips (`.chip`, `.meta span`, status pills).
- `50%`: circular status dots and markers.
- `0`: joined or flush edges.

## 4. Layout and breakpoints

- **Shell:** `#app` uses a `264px` sticky sidebar (`#side`) beside the reading column (`#main`). `#page` is centred at `max-width: 856px` with `padding: 24px 28px 80px` (`20px 16px 70px` below `900px`).
- **Canonical breakpoints:**
  - `900px` (`@media (max-width: 900px)`): sidebar becomes a slide-over drawer with `#scrim`; `#menu` appears.
  - `700px` (`@media (max-width: 700px)`): multi-column grids collapse to one column; `.tw > table` scrolls sideways inside its wrapper.
  - `600px` (`@media (max-width: 600px)`): phone top bar hides secondary labels (`.tb .tl`, `.qk`) and compacts heading sizes.
- **No sideways page scroll:** wide tables, code blocks, and SVGs scroll inside their own `overflow-x: auto` wrapper, never pushing `documentElement.scrollWidth` past `window.innerWidth`.

## 5. Buttons, focus rings, and motion

- **Buttons:** primary actions use `.btn` (`background: var(--accent); color: var(--accent-ink)`). Secondary actions use `.btn.sec`, `.tb`, or `.cp` (`border: 1px solid var(--line)`). Do not invent new button classes where these fit.
- **Focus rings:** every interactive control inherits `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 4px }`. Any rule that sets `outline: none` or `outline: 0` must draw an equally clear `:focus-visible` or `:focus-within` ring (at least 2 px solid `var(--accent)` or an SVG stroke).
- **Motion:** respect `@media (prefers-reduced-motion: reduce)` by disabling animations and transitions.
