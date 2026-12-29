// Bundle the labs the book uses: src/ws-apex.js (the card, always loaded) and src/packs/apex.js.gz (the labs, unpacked on first use).
// Which labs: used.json, written by tools/apex_labs.py from the chapters. A lab nobody placed costs the page nothing.
import { build } from "esbuild";
import postcss from "postcss";
import { fix } from "./contrast.mjs";
import fs from "node:fs";
import { gzipSync, gunzipSync } from "node:zlib";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const web = path.join(here, "vendor/src/web");
const read = (f) => fs.readFileSync(path.join(here, f), "utf8");
const { labs } = JSON.parse(read("vendor/labs.json"));
const used = process.env.APEX_ALL ? Object.keys(labs) : JSON.parse(read("used.json"));
for (const id of used) if (!labs[id]) throw new Error("used.json names an unknown lab: " + id);

function css() {
  const source = [...new Set(kept)].map((f) => fs.readFileSync(f, "utf8")).join("\n");
  const tokens = new Set(source.match(/[A-Za-z_][\w-]*/g));
  const prefixes = [...new Set([...source.matchAll(/([A-Za-z_][\w-]*-)(?=\$\{|['"`]\s*\+)/g)].map((m) => m[1]))];
  const has = (c) => tokens.has(c) || prefixes.some((p) => c.startsWith(p));
  const root = postcss.parse(read("vendor/src/web/style.css"));
  root.walkRules((r) => {
    if (r.parent.type === "atrule" && /keyframes$/.test(r.parent.name)) return;
    if (/^(:root|\*|body)/.test(r.selector) || r.selector === ".app") { r.remove(); return; }   // the tokens and reset are in theme.css; .app is Apex's own page frame
    r.selectors = r.selectors.filter((s) => [...s.matchAll(/\.([A-Za-z_][\w-]*)/g)].every((m) => has(m[1])))
      .map((s) => s.replace(/^:root(?=\[)/, "").replace(/^\[data-theme="?dark"?\]\s*/, ":host(.dark) ").replace(/^\[data-theme="?light"?\]\s*/, ":host(:not(.dark)) "));
    if (!r.selectors.length || r.selector === "") r.remove();
  });
  // A lab is as wide as the reading column, not the window, so width queries ask the container.
  root.walkAtRules("media", (a) => { if (/width/.test(a.params)) a.name = "container"; if (!a.nodes?.length) a.remove(); });
  root.walkDecls((d) => { d.value = d.value.replace(/min\(\d+px,\s*95vw\)/g, "100%"); });
  const night = [];
  root.walkRules((r) => {
    if (r.parent.type === "atrule" && /keyframes$/.test(r.parent.name) || /:host/.test(r.selector)) return;
    const extra = fix(r);
    if (extra.length) night.push([r, extra]);
  });
  for (const [r, extra] of night) r.after(postcss.rule({ selectors: r.selectors.map((s) => ":host(.dark) " + s), nodes: extra.map(([prop, value]) => postcss.decl({ prop, value })) }));
  const text = read("src/theme.css") + root.toString() + read("src/after.css");
  const frames = postcss.parse(text);
  const all = source + text;
  frames.walkAtRules(/keyframes$/, (a) => { if (all.split(new RegExp("\\b" + a.params + "\\b")).length < 3) a.remove(); });
  frames.walkAtRules("container", (a) => { if (!a.nodes?.length) a.remove(); });
  frames.walkComments((c) => c.remove());
  return frames.toString().replace(/\s*\n\s*/g, "").replace(/\s*([{};,])\s*/g, "$1");
}

const kept = [];
const NEW_OBJECT = "A new object has no match, so a real encoder stores those blocks on their own inside the P-frame. At a cut it usually writes a fresh I-frame.";
const plugin = {
  name: "book",
  setup(b) {
    b.onResolve({ filter: /^virtual:/ }, (a) => ({ path: a.path, namespace: "v" }));
    b.onResolve({ filter: /\/GuidedStory$/ }, () => ({ path: path.join(here, "src/GuidedStory.tsx") }));
    // JSX drops a line break beside a tag, so "<strong>TCP</strong>\n builds" would read "TCPbuilds". Put the space back.
    const tag = "(?:strong|em|code|b|i|sub|sup)";
    b.onLoad({ filter: /vendor.src.web.\w+\.tsx$/ }, (a) => ({ loader: "tsx", contents: fs.readFileSync(a.path, "utf8")
      .replace(new RegExp(`(</${tag}>)[ \\t]*\\n(?=[ \\t]*[A-Za-z(“‘])`, "g"), "$1{' '}\n")
      .replace(new RegExp(`([a-z0-9.])[ \\t]*\\n(?=[ \\t]*<${tag}>)`, "g"), "$1{' '}\n")
      // three colour swatches are buttons with nothing in them; a screen reader needs the colour's name
      .replace("<button key={c} style={{ background: c }}", "<button key={c} aria-label={c} style={{ background: c }}")
      // the motion lab: a real encoder does not write a new I-frame for every new object
      .replace("It breaks on scene cuts and new objects: no block matches, the residual explodes, and the encoder codes a fresh full I-frame instead.", NEW_OBJECT)
      .replace("It breaks at scene cuts and new objects: no block matches, the residual explodes, and the encoder gives up and codes a fresh I-frame.", NEW_OBJECT)
      .replace("That spike is when the encoder reaches for an I-frame.", "A real encoder stores such blocks on their own, inside the P-frame.")
      .replace("a block with no good match (new object or cut) → the encoder codes a fresh I-frame", "no good match: a real encoder stores this block on its own, inside the P-frame") }));
    b.onLoad({ filter: /labs$/, namespace: "v" }, () => ({ loader: "ts", resolveDir: web,
      contents: used.map((id, i) => `import { ${labs[id].name} as L${i} } from "./${labs[id].file}";`).join("\n") + `\nexport default { ${used.map((id, i) => `${JSON.stringify(id)}: L${i}`).join(", ")} };` }));
    b.onLoad({ filter: /ids$/, namespace: "v" }, () => ({ contents: JSON.stringify(used), loader: "json" }));
    b.onLoad({ filter: /css$/, namespace: "v" }, () => ({ contents: "/*CSS*/", loader: "text" }));
  },
};
const options = {
  bundle: true, write: false, metafile: true, format: "iife", target: "es2020", minify: true, legalComments: "none", plugins: [plugin],
  jsx: "automatic", jsxImportSource: "preact", alias: { react: "preact/compat", "react-dom": "preact/compat" },
  define: { "import.meta.env.BASE_URL": '"/"' }, charset: "utf8", logLevel: "error",
};
const NOTE = "/* GENERATED by packages/apex (npm run apex). Labs from https://github.com/penpalabs/apex, MIT licence, Copyright (c) 2026 pen-pal and Apex contributors; full text in packages/apex/vendor/LICENSE. */\n";
const r = await build({ ...options, entryPoints: [path.join(here, "src/index.tsx")] });
kept.push(...Object.entries(Object.values(r.metafile.outputs)[0].inputs).filter(([f, v]) => v.bytesInOutput > 0 && /\.tsx?$/.test(f) && !f.includes("node_modules")).map(([f]) => path.resolve(f)).filter((f) => fs.existsSync(f)));
const sheet = css();
const js = NOTE + r.outputFiles[0].text.replace(/(["'`])\/\*CSS\*\/\1/, () => JSON.stringify(sheet));
const card = NOTE + (await build({ ...options, entryPoints: [path.join(here, "src/card.ts")] })).outputFiles[0].text;

// Compressed bytes differ between zlib versions, so the pack is rewritten only when what is inside it changed.
const out = process.env.APEX_OUT ?? path.join(here, "../../src");
const pack = path.join(out, "packs/apex.js.gz");
fs.mkdirSync(path.dirname(pack), { recursive: true });
const same = fs.existsSync(pack) && gunzipSync(fs.readFileSync(pack)).toString("utf8") === js;
if (!same) fs.writeFileSync(pack, gzipSync(js, { level: 9 }));
fs.writeFileSync(path.join(out, "ws-apex.js"), card);
console.log(`${used.length} labs: ${(js.length / 1024) | 0} KB, of which ${(sheet.length / 1024) | 0} KB is CSS; packed ${(fs.statSync(pack).size / 1024) | 0} KB${same ? " (unchanged)" : ""}`);
