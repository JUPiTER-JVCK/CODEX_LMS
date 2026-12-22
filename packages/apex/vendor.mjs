// Copy the labs named in selection.json, and only the files they need, out of a checkout of penpalabs/apex.
// usage: node vendor.mjs /path/to/apex      (the checkout is not needed for a normal build; vendor/ is committed)
import { build } from "esbuild";
import postcss from "postcss";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.resolve(process.argv[2] ?? "");
if (!fs.existsSync(path.join(src, "src/web/sections"))) throw new Error("usage: node vendor.mjs /path/to/apex");
const out = path.join(here, "vendor");
const wanted = Object.values(JSON.parse(fs.readFileSync(path.join(here, "selection.json"), "utf8"))).flat();

// 1. Which component file shows each lab, with its title and summary.
const web = path.join(src, "src/web");
const reg = fs.readdirSync(path.join(web, "sections")).filter((f) => f.startsWith("chunk")).map((f) => fs.readFileSync(path.join(web, "sections", f), "utf8")).join("\n");
const comp = Object.fromEntries([...reg.matchAll(/const (\w+) = lazySection\(\(\) => import\('\.\.\/(\w+)'\), '(\w+)'\)/g)].map((m) => [m[1], { file: m[2], name: m[3] }]));
const plain = (s) => s.replace(/<[^>]+>/g, "").replace(/\{' '\}/g, " ").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&(ldquo|rdquo|quot);/g, '"').replace(/&(rsquo|apos);/g, "'").replace(/&mdash;/g, "—").replace(/&nbsp;/g, " ").replace(/&rarr;/g, "→").replace(/&times;/g, "×").replace(/\{"([^"]*)"\}/g, "$1").replace(/\\u([0-9a-f]{4})/gi, (_, h) => String.fromCharCode(parseInt(h, 16))).replace(/\s+/g, " ").trim();
const meta = {};
for (const m of reg.matchAll(/^\s*"?([\w-]+)"?: \{ Component: (\w+), title: <>(.*?)<\/>, sub: <>(.*?)<\/> \},?$/gm)) meta[m[1]] = { ...comp[m[2]], title: plain(m[3]), about: plain(m[4]) };
const labs = {};
for (const id of wanted) { if (!meta[id]?.file) throw new Error("no such section: " + id); labs[id] = meta[id]; }

// 2. The files those components import.
const entry = Object.values(labs).map((l) => `import ${JSON.stringify(path.join(web, l.file))};`).join("\n");
const r = await build({ stdin: { contents: entry, resolveDir: here, loader: "ts" }, bundle: true, write: false, metafile: true, format: "esm", jsx: "automatic", packages: "external", treeShaking: false,
  define: { __SPEC_REFS__: "{}" }, logLevel: "error" });
const files = Object.keys(r.metafile.inputs).map((f) => path.resolve(f)).filter((f) => f.startsWith(src + path.sep)).map((f) => path.relative(src, f));
fs.rmSync(out, { recursive: true, force: true });
const put = (f, text) => { fs.mkdirSync(path.dirname(path.join(out, f)), { recursive: true }); fs.writeFileSync(path.join(out, f), text); };
for (const f of files) put(f, fs.readFileSync(path.join(src, f), "utf8"));

// 3. The tests whose imports are all here.
let tests = 0;
const resolveTs = (from, spec) => [".ts", ".tsx", "/index.ts", ""].map((e) => path.join(path.dirname(from), spec) + e).find((p) => fs.existsSync(p) && fs.statSync(p).isFile());
for (const t of fs.readdirSync(path.join(src, "tests")).filter((f) => /\.test\.tsx?$/.test(f))) {
  const file = path.join(src, "tests", t), code = fs.readFileSync(file, "utf8");
  const deps = [...code.matchAll(/from\s+['"](\.[^'"]+)['"]|import\(\s*['"](\.[^'"]+)['"]/g)].map((m) => resolveTs(file, m[1] ?? m[2]));
  if (!deps.length || /node:fs|child_process|readFileSync/.test(code)) continue;
  if (deps.every((d) => d && files.includes(path.relative(src, d)))) { put(path.join("tests", t), code); tests++; }
}

// 4. The style rules those files can use. A class counts as used when it appears whole in the source, or starts with a prefix built in a template (`kvc-${kind}`).
const source = files.map((f) => fs.readFileSync(path.join(src, f), "utf8")).join("\n");
const tokens = new Set(source.match(/[A-Za-z_][\w-]*/g));
const prefixes = [...new Set([...source.matchAll(/([A-Za-z_][\w-]*-)(?=\$\{|['"`]\s*\+)/g)].map((m) => m[1]))];
const used = (c) => tokens.has(c) || prefixes.some((p) => c.startsWith(p));
const css = postcss.parse(fs.readFileSync(path.join(web, "style.css"), "utf8"));
css.walkComments((c) => c.remove());
css.walkRules((rule) => {
  if (rule.parent.type === "atrule" && /keyframes$/.test(rule.parent.name)) return;
  const keep = rule.selectors.filter((s) => [...s.matchAll(/\.([A-Za-z_][\w-]*)/g)].every((m) => used(m[1])));
  if (!keep.length) rule.remove(); else if (keep.length !== rule.selectors.length) rule.selectors = keep;
});
const names = css.toString();
css.walkAtRules(/keyframes$/, (a) => { if (names.split(a.params).length < 3 && !source.includes(a.params)) a.remove(); });
css.walkAtRules("media", (a) => { if (!a.nodes?.length) a.remove(); });
put("src/web/style.css", css.toString().replace(/\n{2,}/g, "\n"));
put("LICENSE", fs.readFileSync(path.join(src, "LICENSE"), "utf8"));
const commit = execFileSync("git", ["-C", src, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
put("labs.json", JSON.stringify({ source: "https://github.com/penpalabs/apex", commit, labs }, null, 1) + "\n");
console.log(`${wanted.length} labs, ${files.length} source files, ${tests} test files, ${(fs.statSync(path.join(out, "src/web/style.css")).size / 1024) | 0} KB of CSS, commit ${commit.slice(0, 9)}`);
