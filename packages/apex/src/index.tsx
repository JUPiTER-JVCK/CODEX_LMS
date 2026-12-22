// The vendored Apex labs. Bundled into src/packs/apex.js.gz and only unpacked and run when a reader reaches the first lab (card.ts).
// Each lab lives in a shadow root, so its stylesheet and the book's cannot affect each other; the theme's custom properties
// still reach it because they inherit. A lab is torn down when its chapter closes.
import { render, Component, type ComponentType, type ComponentChildren } from "preact";
import LABS from "virtual:labs";
import CSS from "virtual:css";

type Args = { id?: string };
const w = window as unknown as { __apex: { mount: typeof mount }; __BOOK: { chapters: { id: string; blocks: { t: string; name?: string; args?: Args }[] }[] } };

class Guard extends Component<{ children: ComponentChildren }, { msg?: string }> {
  state: { msg?: string } = {};
  static getDerivedStateFromError(e: Error) { return { msg: e.message || "unknown error" }; }
  render() { return this.state.msg ? <p class="apx-err" role="alert">This lab stopped: {this.state.msg}. Reload the page to start it again.</p> : this.props.children; }
}

let sheet: CSSStyleSheet | undefined;
function style(root: ShadowRoot) {
  if ("adoptedStyleSheets" in root && "replaceSync" in CSSStyleSheet.prototype) {
    if (!sheet) { sheet = new CSSStyleSheet(); sheet.replaceSync(CSS); }
    root.adoptedStyleSheets = [sheet];
  } else { const s = document.createElement("style"); s.textContent = CSS; root.append(s); }
}

const live = new Map<HTMLElement, HTMLElement>();   // shadow host -> mounted container
const light = matchMedia("(prefers-color-scheme: light)");
const dark = () => { const t = document.documentElement.getAttribute("data-theme"); return t ? t === "dark" : !light.matches; };
const paint = () => { const d = dark(); live.forEach((box, host) => { host.classList.toggle("dark", d); legible(box); }); };
light.addEventListener("change", paint);
new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

/** A few labs colour a bar or cell from data, so no stylesheet can know the text on it is unreadable. Give that text black or white, whichever reads better. */
const nums = (c: string) => (c.match(/[\d.]+/g) || []).map(Number);
const lum = (v: number[]) => { const f = (x: number) => ((x /= 255) <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
const cr = (a: number, b: number) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
function legible(box: HTMLElement) {
  const base = nums(getComputedStyle(document.body).backgroundColor);
  box.querySelectorAll<HTMLElement>("[data-ink]").forEach((e) => { e.style.color = ""; e.removeAttribute("data-ink"); });
  for (const e of Array.from(box.querySelectorAll<HTMLElement>("*"))) {
    if (e instanceof SVGElement || !Array.from(e.childNodes).some((n) => n.nodeType === 3 && (n as Text).data.trim())) continue;
    const layers: number[][] = [];
    for (let p: HTMLElement | null = e; p; p = p === box ? null : p.parentElement) { const c = nums(getComputedStyle(p).backgroundColor); const a = c[3] ?? 1; if (a > 0) layers.push(c); if (a >= 1) break; }
    let bg = base;
    for (const c of layers.reverse()) { const a = c[3] ?? 1; bg = [0, 1, 2].map((k) => c[k] * a + bg[k] * (1 - a)); }
    const t = nums(getComputedStyle(e).color), a = t[3] ?? 1, b = lum(bg);
    if (cr(lum([0, 1, 2].map((k) => t[k] * a + bg[k] * (1 - a))), b) < 3.4) { e.style.color = cr(1, b) > cr(0, b) ? "#fff" : "#111"; e.setAttribute("data-ink", ""); }
  }
}
function keepLegible(box: HTMLElement) {
  let due = 0;
  const run = () => { due = 0; mo.disconnect(); if (box.isConnected) legible(box); mo.takeRecords(); mo.observe(box, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["class", "style"] }); };
  const mo = new MutationObserver(() => { if (!due) due = window.setTimeout(run, 160); });
  run();
}

/** Chapters are replaced, not hidden: stop the timers of any lab that has left the document. */
let sweeping = false;
function sweep() {
  sweeping = false;
  live.forEach((box, host) => { if (!host.isConnected) { render(null, box); live.delete(host); } });
}
new MutationObserver(() => { if (!sweeping && live.size) { sweeping = true; setTimeout(sweep, 0); } }).observe(document.documentElement, { childList: true, subtree: true });

/** Some labs link to a related one. Follow the link only when the book has that lab. */
function open(id: string) {
  const c = w.__BOOK.chapters.find((ch) => ch.blocks.some((b) => b.t === "widget" && b.name === "apex" && b.args?.id === id));
  if (!c) return;
  const show = () => document.querySelector(`.apx-card[data-lab="${id}"]`)?.scrollIntoView({ block: "start" });
  if (location.hash.slice(1).split("/")[0] === c.id) show(); else { location.hash = "#" + c.id; setTimeout(show, 120); }
}

function mount(host: HTMLElement, id: string) {
  if (live.has(host)) return;
  const Lab = (LABS as Record<string, ComponentType<{ onOpen: (id: string) => void }>>)[id];
  const root = host.shadowRoot ?? host.attachShadow({ mode: "open" });
  style(root);
  const box = document.createElement("div");
  box.className = "apx";
  root.append(box);
  live.set(host, box);
  host.classList.toggle("dark", dark());
  host.style.minHeight = "";
  render(<Guard><Lab onOpen={open} /></Guard>, box);
  keepLegible(box);
}

w.__apex = { mount };
