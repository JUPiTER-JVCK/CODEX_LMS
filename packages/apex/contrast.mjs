// Make the vendored stylesheet's fixed colours readable on the book's light and dark panels.
// Text keeps its hue; only its lightness moves, and only as far as a 4.6:1 contrast needs.
const lin = (v) => ((v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const lum = ([r, g, b]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
export const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)]; return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
export function hsl2rgb(h, s, l) { s /= 100; l /= 100; const f = (n) => { const k = (n + h / 30) % 12; return 255 * (l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1))); }; return [f(0), f(8), f(4)]; }
function rgb2hsl([r, g, b]) { r /= 255; g /= 255; b /= 255; const x = Math.max(r, g, b), n = Math.min(r, g, b), l = (x + n) / 2, d = x - n; if (!d) return [0, 0, l * 100]; const s = d / (1 - Math.abs(2 * l - 1)); const h = x === r ? ((g - b) / d + 6) % 6 : x === g ? (b - r) / d + 2 : (r - g) / d + 4; return [h * 60, s * 100, l * 100]; }
/** {h,s,l,a} of a literal colour, or null for var(), gradients and names. */
export function parse(v) {
  v = v.trim();
  if (/^white$/i.test(v)) v = "#fff"; if (/^black$/i.test(v)) v = "#000";
  let m = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(v);
  if (m) { const x = m[1].length === 3 ? [...m[1]].map((c) => c + c).join("") : m[1]; const [h, s, l] = rgb2hsl([0, 2, 4].map((i) => parseInt(x.slice(i, i + 2), 16))); return { h, s, l, a: 1 }; }
  m = /^hsla?\(\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%\s*(?:[/,]\s*([\d.]+)(%?))?\s*\)$/i.exec(v);
  if (m) return { h: +m[1], s: +m[2], l: +m[3], a: m[4] === undefined ? 1 : +m[4] / (m[5] ? 100 : 1) };
  m = /^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)\s*(?:[/,]\s*([\d.]+))?\s*\)$/i.exec(v);
  if (m) { const [h, s, l] = rgb2hsl([+m[1], +m[2], +m[3]]); return { h, s, l, a: m[4] === undefined ? 1 : +m[4] }; }
  return null;
}
const rgb = (c) => hsl2rgb(c.h, c.s, c.l);
const str = (c) => `hsl(${Math.round(c.h)} ${Math.round(c.s)}% ${Math.round(c.l)}%${c.a < 1 ? ` / ${c.a}` : ""})`;
function move(c, against, dir, want) { let l = c.l; while (ratio(hsl2rgb(c.h, c.s, l), against) < want && l > 4 && l < 97) l += dir; return { ...c, l }; }
const PANEL = { light: [240, 240, 243], dark: [30, 30, 34] };   // the panel with the faint tint labs often put behind text
const isWhite = (c) => c && c.l > 96;

/** Returns extra declarations for the dark theme, after editing the rule in place for the light one. */
export function fix(rule) {
  const get = (p) => rule.nodes.filter((d) => d.type === "decl" && p.test(d.prop)).pop();
  const col = get(/^color$/), bg = get(/^background(-color)?$/);
  const text = get(/^fill$/) && get(/^(font|font-size|font-weight|font-family|letter-spacing)$/) ? get(/^fill$/) : null;
  const dark = [];
  const c = col && parse(col.value), b = bg && parse(bg.value);
  const solid = b && b.a >= 0.85;
  if (col && isWhite(c) && bg && /^var\(--accent\)$/.test(bg.value.trim())) col.value = "var(--accent-ink)";
  else if (col && isWhite(c) && solid) { if (ratio(rgb(b), [255, 255, 255]) < 4.6) bg.value = str(move({ ...b, a: 1 }, [255, 255, 255], -1, 4.6)); }
  else if (c && solid && !isWhite(c)) { if (ratio(rgb(c), rgb(b)) < 4.6) col.value = str(move(c, rgb(b), b.l > 45 ? -1 : 1, 4.6)); }
  else if (c && !isWhite(c)) theme(col, c);
  if (text) { const t = parse(text.value); if (t && !isWhite(t) && t.l > 6) theme(text, t); }
  function theme(decl, was) {
    const full = { ...was, a: 1 };
    const light = move(full, PANEL.light, -1, 4.6), night = move(full, PANEL.dark, 1, 4.6);
    decl.value = str(light);
    if (Math.round(light.l) !== Math.round(night.l)) dark.push([decl.prop, str(night)]);
  }
  return dark;
}
