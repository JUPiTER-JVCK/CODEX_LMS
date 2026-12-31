"""Shared generator and validator for book-authored anatomy sheets (packages/anatomy/own/KEY.json)."""

import argparse
import base64
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
RESEARCH_DIR = ROOT / "docs/anatomy/research"
OWN_DIR = ROOT / "packages/anatomy/own"
IMHEX_JSON = ROOT / "packages/anatomy/imhex.json"

BAD_PHRASES = re.compile(r"\[TESTED\]|\[SOURCE\b|\bresearch\b", re.IGNORECASE)
GOOD_KINDS = {"sig", "hdr", "len", "dat", "chk", "str", "gap"}


def load_research_checker(key):
    """Import docs/anatomy/research/<key>-check.py without modifying Codex's files."""
    if str(RESEARCH_DIR) not in sys.path:
        sys.path.insert(0, str(RESEARCH_DIR))
    path = RESEARCH_DIR / f"{key}-check.py"
    spec = importlib.util.spec_from_file_location(f"research_{key}_check", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_imhex(topic):
    if not topic:
        return []
    imhex = json.loads(IMHEX_JSON.read_text(encoding="utf-8"))
    return list(imhex.get(topic, []))


def site_of(url):
    host = urlparse(url).hostname or ""
    return host[4:] if host.startswith("www.") else host


def balanced_url(url):
    if not url.startswith(("http://", "https://")):
        return False
    depth = 0
    for ch in url:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def check_text_strings(value, where):
    if isinstance(value, str):
        m = BAD_PHRASES.search(value)
        if m:
            raise ValueError(f"{where} contains forbidden wording {m.group(0)!r}: {value[:120]}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            check_text_strings(item, f"{where}[{i}]")
    elif isinstance(value, dict):
        for k, item in value.items():
            if k in ("b64", "url"):
                continue
            check_text_strings(item, f"{where}.{k}")


def validate_model(data, model, name):
    fields = model["fields"]
    groups = model["groups"]
    tour = model["tour"]
    end = 0
    for f in fields:
        if f["o"] != end or f["n"] <= 0:
            raise ValueError(f"{name}: bad field offset/size at {end}: {f}")
        if f["k"] not in GOOD_KINDS:
            raise ValueError(f"{name}: unknown kind {f['k']!r}")
        if not isinstance(f["val"], str) or not f["val"].strip():
            raise ValueError(f"{name}: empty val in {f['name']}")
        end += f["n"]
        used = 0
        for p in f.get("bits", ()):
            at, width = p["at"], p["w"]
            if at < 0 or width <= 0 or at + width > 8 * f["n"]:
                raise ValueError(f"{name}: bit out of bounds in {f['name']}")
            mask = ((1 << width) - 1) << at
            if used & mask:
                raise ValueError(f"{name}: overlapping bits in {f['name']}")
            used |= mask
    if end != len(data):
        raise ValueError(f"{name}: fields end at {end}, sample length is {len(data)}")
    covered = []
    end = 0
    for gi, g in enumerate(groups):
        if g["o"] != end or g["n"] <= 0 or not g["fs"]:
            raise ValueError(f"{name}: bad group {g}")
        for fi in g["fs"]:
            f = fields[fi]
            if f["gi"] != gi or f["o"] != end:
                raise ValueError(f"{name}: wrong group membership in {f['name']}")
            covered.append(fi)
            end += f["n"]
        if end != g["o"] + g["n"]:
            raise ValueError(f"{name}: group size mismatch in {g['name']}")
    if covered != list(range(len(fields))) or end != len(data):
        raise ValueError(f"{name}: groups do not cover all fields once")
    if not tour:
        raise ValueError(f"{name}: missing tour")
    for step in tour:
        if step["o"] < 0 or step["n"] <= 0 or step["o"] + step["n"] > len(data):
            raise ValueError(f"{name}: tour step out of bounds: {step}")


# Short exception list for specification field/tag names used in spec.mapped prose
# that do not appear verbatim in the sample bytes or model labels.
MAPPED_CODE_EXCEPTIONS = {
    ("ttf", "checkSumAdjustment"): "OpenType head table specification field name",
    ("ttf", "indexToLocFormat"): "OpenType head table specification field name",
    ("otf", "checkSumAdjustment"): "OpenType head table specification field name",
    ("rpm", "FILERDEVS"): "RPM specification tag name for tag 1033",
    ("rpm", "FILEDEVICES"): "RPM specification tag name for tag 1095",
}


def check_mapped_codes(key, entry):
    parts = []
    raw_blobs = []
    for s in entry["samples"]:
        raw = base64.b64decode(s["b64"])
        raw_blobs.append(raw)
        parts.append(raw.decode("latin-1"))
        parts.append(raw.decode("utf-16-le", errors="ignore"))
        parts.append(raw[1:].decode("utf-16-le", errors="ignore"))
        parts.append(raw.decode("utf-16-be", errors="ignore"))
        parts.append(raw[1:].decode("utf-16-be", errors="ignore"))
        parts.append(raw.hex())
        parts.append(raw.hex(" "))
        m = s["model"]
        parts.append(m.get("fmt", ""))
        for g in m["groups"]:
            parts.append(g["name"])
        for f in m["fields"]:
            parts.extend([f["name"], f["val"]])
            for b in f.get("bits", ()):
                parts.extend([b["name"], *b.get("vals", {}).values()])
    hay = "\n".join(parts).lower()
    bit_hex = [f"{int.from_bytes(b, 'big'):0{len(b) * 8}b}" for b in raw_blobs]
    for line in entry["spec"]["mapped"]:
        for tok in re.findall(r"`([^`]+)`", line):
            if (key, tok) in MAPPED_CODE_EXCEPTIONS:
                continue
            low = tok.lower()
            if low in hay:
                continue
            unesc = tok.replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t").replace("\\0", "\x00").replace("\\\\", "\\")
            if unesc.lower() in hay:
                continue
            m_hex = re.fullmatch(r"0[xX]([0-9a-fA-F]+)", tok)
            if m_hex:
                digits = m_hex.group(1).lower()
                bits = bin(int(digits, 16))[2:].zfill(len(digits) * 4)
                if any(digits in b.hex() or bits in bh for b, bh in zip(raw_blobs, bit_hex)):
                    continue
            raise ValueError(f"{key}: spec.mapped code token {tok!r} not found in sample bytes or model")


def validate_entry(key, entry):
    required = {"name", "category", "exts", "mime", "summary", "sampleNote", "own",
                "samples", "spec", "faq", "articles", "links", "imhex", "posters", "home"}
    missing = required - set(entry)
    if missing:
        raise ValueError(f"{key}: missing keys {sorted(missing)}")
    if entry["own"] is not True:
        raise ValueError(f"{key}: own must be True")
    if not entry["samples"] or entry["samples"][0]["id"] != "sample":
        raise ValueError(f"{key}: first sample must have id 'sample'")
    if len(entry["faq"]) < 4:
        raise ValueError(f"{key}: expected at least 4 FAQ entries")
    if not entry["spec"]["intro"] or not entry["spec"]["links"]:
        raise ValueError(f"{key}: spec must have intro and links")
    for s in entry["samples"]:
        raw = base64.b64decode(s["b64"])
        if len(raw) != s["bytes"]:
            raise ValueError(f"{key}: sample byte length mismatch")
        validate_model(raw, s["model"], f"{key}/{s['id']}")
    seen = set()
    for title, url, site in entry["links"]:
        if not title or not site or not balanced_url(url):
            raise ValueError(f"{key}: bad web reference {(title, url, site)}")
        if site != site_of(url):
            raise ValueError(f"{key}: site mismatch {site!r} != {site_of(url)!r} for {url}")
        norm = url.split("#", 1)[0].rstrip("/")
        if norm in seen:
            raise ValueError(f"{key}: duplicate link destination {norm}")
        seen.add(norm)
    for title, url in entry["spec"]["links"]:
        if not title or not balanced_url(url):
            raise ValueError(f"{key}: bad spec link {(title, url)}")
    check_mapped_codes(key, entry)
    check_text_strings(entry, key)


def run_research_checker(key):
    """Run docs/anatomy/research/<key>-check.py and return its verified JSON payload."""
    import subprocess
    script = RESEARCH_DIR / f"{key}-check.py"
    res = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
        timeout=30,
    )
    return json.loads(res.stdout)


def normalize_samples(payload):
    """Accept only the frozen {'samples': [...]} JSON shape."""
    if not isinstance(payload, dict) or "samples" not in payload:
        raise ValueError("research checker must return a JSON object with a 'samples' list")
    samples = payload["samples"]
    if not isinstance(samples, list) or not samples:
        raise ValueError("research checker returned empty or invalid 'samples' list")
    return samples


def write_sheet(key, *, name, category, exts, mime, summary, sample_note,
                sample_label, sample_desc=None, sample_meta=None, spec_intro,
                spec_mapped, spec_limits, spec_links, faq, links,
                imhex_topic=None, posters=(), home=(), argv=None):
    parser = argparse.ArgumentParser(description=f"Generate packages/anatomy/own/{key}.json")
    parser.add_argument("--check", action="store_true", help="Exit 1 if the JSON is out of date")
    args = parser.parse_args(argv)

    payload = run_research_checker(key)
    raw_samples = normalize_samples(payload)
    meta = sample_meta or {}
    built_samples = []
    total_bytes = 0
    total_fields = 0
    for idx, item in enumerate(raw_samples):
        raw = bytes.fromhex(item["hex"])
        if len(raw) != item["size"]:
            raise ValueError(f"{key}: checker size mismatch {len(raw)} != {item['size']}")
        model = item["model"]
        raw_id = item.get("id") or Path(item["file"]).stem
        sample_id = "sample" if idx == 0 else raw_id
        if raw_id in meta:
            label, desc = meta[raw_id]
        elif idx == 0:
            label, desc = sample_label, sample_desc
        else:
            raise ValueError(f"{key}: missing readable label/note in sample_meta for sample {raw_id!r}")
        built_samples.append({
            "id": sample_id,
            "file": item["file"],
            "label": label,
            **({"note": desc} if desc else {}),
            "bytes": len(raw),
            "b64": base64.b64encode(raw).decode("ascii"),
            "model": model,
        })
        total_bytes += len(raw)
        total_fields += len(model["fields"])
    entry = {
        "name": name,
        "category": category,
        "exts": list(exts),
        "mime": mime,
        "summary": summary,
        "sampleNote": sample_note,
        "own": True,
        "samples": built_samples,
        "spec": {
            "intro": list(spec_intro),
            "mapped": list(spec_mapped),
            "limits": list(spec_limits),
            "links": [[label, url] for label, url in spec_links],
        },
        "faq": [{"q": q, "a": a} for q, a in faq],
        "articles": [],
        "links": [[label, url, site_of(url)] for label, url in links],
        "imhex": load_imhex(imhex_topic),
        "posters": list(posters),
        "home": list(home),
    }
    validate_entry(key, entry)
    OWN_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OWN_DIR / f"{key}.json"
    text = json.dumps(entry, indent=1, ensure_ascii=False) + "\n"
    old = out_path.read_text(encoding="utf-8") if out_path.exists() else ""
    if args.check:
        if old != text:
            print(f"{out_path.relative_to(ROOT)} is out of date: run python3.12 tools/anatomy_own/{key}.py", file=sys.stderr)
            sys.exit(1)
        print(f"{key}: ok ({total_bytes} bytes, {total_fields} fields)")
    else:
        out_path.write_text(text, encoding="utf-8")
        print(f"wrote {out_path.relative_to(ROOT)} ({total_bytes} bytes, {total_fields} fields)")
