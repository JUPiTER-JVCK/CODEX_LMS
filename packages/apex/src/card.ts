// The book's `apex` widget: {"t":"widget","name":"apex","args":{"id":"attention", "title": ..., "about": ...}}.
// This is only the card around a lab. The labs themselves (index.tsx) are a compressed pack in the page, opened when the first card comes near the viewport.
import IDS from "virtual:ids";

type Args = { id?: string; title?: string; about?: string };
const w = window as unknown as { __widgets: Record<string, unknown>; __apex?: { mount(host: HTMLElement, id: string): void }; __pack(name: string): Promise<string> };

let labs: Promise<void> | undefined;
/** Unpack and run the labs once. An inline script element keeps this working under a policy that forbids eval. */
function load() {
  return (labs ??= w.__pack("apex").then((js) => { const s = document.createElement("script"); s.textContent = js; document.head.append(s); s.remove(); if (!w.__apex) throw new Error("the lab bundle did not start"); }));
}
function show(host: HTMLElement) {
  load().then(() => { if (host.isConnected) w.__apex!.mount(host, host.dataset.id!); }, (e) => { host.style.minHeight = ""; host.textContent = "This lab could not start: " + (e as Error).message + ". It needs a browser from 2023 or later."; });
}

const near = "IntersectionObserver" in window ? new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { near!.unobserve(e.target); show(e.target as HTMLElement); } }), { rootMargin: "700px 0px" }) : null;

function el(tag: string, cls: string, text = "") { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

(w.__widgets = w.__widgets || {}).apex = (args: Args) => {
  const id = args.id ?? "";
  if (!IDS.includes(id)) throw new Error("no Apex lab called " + id);
  const card = el("section", "wg apx-card"); card.dataset.lab = id;
  const head = el("div", "apx-head");
  const title = el("h4", "", args.title ?? id); title.id = "apx-" + id;
  card.setAttribute("aria-labelledby", title.id);
  const full = el("button", "apx-full-btn", "Expand") as HTMLButtonElement;
  full.type = "button"; full.setAttribute("aria-pressed", "false");
  const set = (on: boolean) => {
    card.classList.toggle("apx-full", on); document.documentElement.classList.toggle("apx-lock", on);
    full.textContent = on ? "Close" : "Expand"; full.setAttribute("aria-pressed", String(on)); full.focus();
  };
  full.addEventListener("click", () => set(!card.classList.contains("apx-full")));
  card.addEventListener("keydown", (e) => { if ((e as KeyboardEvent).key === "Escape" && card.classList.contains("apx-full")) { e.stopPropagation(); set(false); } });
  head.append(title, full);
  const host = el("div", "apx-host"); host.dataset.id = id; host.style.minHeight = "340px";
  const foot = el("p", "apx-foot");
  const a = el("a", "", "Apex") as HTMLAnchorElement; a.href = "https://github.com/penpalabs/apex"; a.target = "_blank"; a.rel = "noopener";
  foot.append("Lab from ", a, " (MIT). It runs in this page and sends nothing.");
  card.append(head);
  if (args.about) card.append(el("p", "sub", args.about));
  card.append(host, foot);
  if (near) near.observe(host); else setTimeout(() => show(host), 0);
  return card;
};
addEventListener("hashchange", () => document.documentElement.classList.remove("apx-lock"));
addEventListener("beforeprint", () => document.querySelectorAll<HTMLElement>(".apx-host").forEach(show));
