// Copy the parts of File Anatomy that the book uses into vendor/, unchanged, and record what was copied.
//
// usage: node vendor.mjs PATH_TO_CHECKOUT      (a git checkout of github.com/CycleChain/fileanatomy at the commit in PIN)
//        node vendor.mjs --check               (every vendored file still has the size and SHA-256 in vendor/MANIFEST.json)
//
// The same for the ImHex patterns: node vendor.mjs PATH_TO_CHECKOUT imhex   (github.com/WerWolv/ImHex-Patterns, into imhex/)
//
// Nothing in vendor/ or imhex/ is edited by hand. The Turkish texts, the website, the server, the WebAssembly core, the
// disassembler and the AI features stay behind. build.mjs takes the Turkish half out of each t('English', 'Turkish').
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const FILE_ANATOMY = [
  /^(LICENSE|NOTICE|SPEC\.md)$/,
  /^src\/core\/[\w.-]+\.ts$/,
  /^src\/formats\/(faq\/)?[\w.-]+\.ts$/,
  /^src\/site\/decode\.ts$/,          // heapspak.ts takes adler32 from it
  /^src\/view\/(bits|map|viz|render)\.ts$/,
  /^samples\//,
  /^content\/blog\/[\w-]+\/en\.md$/,
  /^test\/formats\/[\w.-]+\.test\.ts$/,
  /^test\/tour[\w.-]*\.test\.ts$/,
  /^test\/helpers\.ts$/,
];

const SOURCES = {
  vendor: { source: "https://github.com/CycleChain/fileanatomy", pin: "a501cd2a67b1426866a7ee3c9f3131bd85852211", licence: "Apache-2.0", take: FILE_ANATOMY },
  // the test files stay behind: 43 MB, many from games and programs, with no statement of where they come from
  imhex: { source: "https://github.com/WerWolv/ImHex-Patterns", pin: "ec891826aaacb0d5210d12301632a5d96695d264", licence: "GPL-2.0-only unless a file says otherwise", take: [/^LICENSE$/, /^patterns\//, /^includes\//] },
};

const sha = (b) => createHash("sha256").update(b).digest("hex");
const walk = (dir, base = dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
  e.isDirectory() ? walk(path.join(dir, e.name), base) : [path.relative(base, path.join(dir, e.name)).split(path.sep).join("/")]);

function check(name) {
  const vendor = path.join(here, name);
  const { files } = JSON.parse(fs.readFileSync(path.join(vendor, "MANIFEST.json"), "utf8"));
  const bad = [];
  for (const [f, [bytes, hash]] of Object.entries(files)) {
    const p = path.join(vendor, f);
    if (!fs.existsSync(p)) { bad.push("missing: " + f); continue; }
    const b = fs.readFileSync(p);
    if (b.length !== bytes || sha(b) !== hash) bad.push("changed: " + f);
  }
  for (const f of walk(vendor)) if (f !== "MANIFEST.json" && !files[f]) bad.push("not in the manifest: " + f);
  if (bad.length) { console.error(bad.join("\n")); process.exit(1); }
  console.log(Object.keys(files).length + " files in " + name + "/ are unchanged");
}

function copy(from, name) {
  const { source, pin, licence, take } = SOURCES[name], vendor = path.join(here, name);
  const head = execFileSync("git", ["-C", from, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  if (head !== pin) throw new Error(`the checkout is at ${head}, the pin is ${pin}`);
  const listed = execFileSync("git", ["-C", from, "ls-files", "-z"], { encoding: "utf8" }).split("\0").filter((f) => f && take.some((r) => r.test(f))).sort();
  fs.rmSync(vendor, { recursive: true, force: true });
  const files = {};
  for (const f of listed) {
    const b = fs.readFileSync(path.join(from, f));
    fs.mkdirSync(path.dirname(path.join(vendor, f)), { recursive: true });
    fs.writeFileSync(path.join(vendor, f), b);
    files[f] = [b.length, sha(b)];
  }
  fs.writeFileSync(path.join(vendor, "MANIFEST.json"), JSON.stringify({ source, commit: pin, licence, files }, null, 0).replace(/\],"/g, '],\n"') + "\n");
  console.log(`${listed.length} files, ${Math.round(Object.values(files).reduce((n, [b]) => n + b, 0) / 1024)} KB, from ${pin.slice(0, 7)}`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === "--check") Object.keys(SOURCES).forEach(check);
  else if (process.argv[2]) copy(process.argv[2], process.argv[3] ?? "vendor");
  else { console.error("usage: node vendor.mjs PATH_TO_CHECKOUT [imhex] | --check"); process.exit(2); }
}
