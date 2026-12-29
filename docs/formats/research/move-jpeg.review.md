PASS

# Independent learner review: move of JPEG and HEIC from `formats` to `images`

## Second check, 29 December 2026

Verified all three edits on branch `expand/formats`:

- `chapters/ch_found_formats.py:587` (`fmt-checkpoint` Q7): `'The quantisation table'` replaced with `'The `FF D9` end marker'`. Confirmed `quantis` no longer appears anywhere in `chapters/ch_found_formats.py` or in the `formats` chapter inside `dist/index.html`. Q7 remains accurate and unambiguous, and `FF D9` is introduced earlier in `formats` (`ch_found_formats.py:124, 294, 296`).
- `chapters/ch_found_formats.py:615` (`glossary-and-next-steps`): updated to `"opens JPEG compression and the HEIC and AVIF box container"` (accurate; no em-dash).
- `chapters/ch_images.py:284` (`which-format` table): updated to `'PNG (or lossless WebP); SVG for drawings kept as vector'` / `'lossless: sharp edges and flat colours stay exact; SVG scales cleanly at any size'` (ties back cleanly to `raster-vector` at line 228; British spelling; no em-dash).
- Verified rebuilt `dist/index.html` contains all three updates.
- Checks run directly:
  - `python3.12 test/links.py --static`: `problems: 0` (3115 internal links resolve, 17 repo links exist, outside links use https).
  - `python3.12 tools/study_times.py --check`: `study times: up to date`.
  - `python3.12 tools/consistency.py`: `problems: 0`.

One pre-existing minor style nit remains (non-blocking): `chapters/ch_found_formats.py:605` writes all-caps `EXIF` rather than `Exif`.

## First check, 29 December 2026: FIX

Reviewed on 29 December 2026 on branch `expand/formats` (working-tree diff against `9593862`). Read `chapters/ch_found_formats.py` (including `data/blocks/formats-mac.json` and `data/blocks/formats-struct.json`) and `chapters/ch_images.py` end to end as a learner, plus the touched lines in `chapters/ch_found_03_codes.py`, `chapters/ch_video.py`, `data/redirects.json`, and `data/placements.json`.

### Findings (resolved in second check)

1. **Unintroduced term in `fmt-checkpoint` Q7 (`chapters/ch_found_formats.py:587`).**
   The distractor `'The quantisation table'` was left over from when JPEG compression lived in `formats`. In book order (`formats` = 0320 → `codes` = 0330 → `sound` = 0332 → `images` = 0334), `quantisation table` appeared nowhere else in `ch_found_formats.py` and was not introduced until `images#jpeg` (`chapters/ch_images.py:238`).
   *Resolved:* replaced with `'The `FF D9` end marker'` and rebuilt `dist/`.

### Non-blocking notes (resolved in second check except `EXIF` casing)

- `chapters/ch_found_formats.py:615`: `"opens JPEG, HEIC and AVIF compression"` was slightly imprecise for HEIC/AVIF containers. *Resolved.*
- `chapters/ch_images.py:284`: `which-format` row for logos/diagrams did not echo SVG/vector from `raster-vector` (`chapters/ch_images.py:228`). *Resolved.*
- `chapters/ch_found_formats.py:605`: pre-existing all-caps `EXIF` (versus `Exif` elsewhere in both chapters). *Left as non-blocking.*

### What checks out

- **Book order and directional references** (`formats` = 0320 → `codes` = 0330 → `sound` = 0332 → `images` = 0334 → `video` = 0336):
  - `chapters/ch_found_03_codes.py:109` (`codes#lossy`): links to `[Digital Images](#images/jpeg)`.
  - `chapters/ch_video.py:41, 60, 123`: updated to `#images/jpeg`.
  - `chapters/ch_images.py:242` (`images#jpeg`): links to `[Huffman coding](#codes/huffman)` as `"an earlier chapter"`.
  - `chapters/ch_images.py:251` (`images#heic`): links to `[ISO Base Media File Format boxes](#formats/chunks)` and `"an earlier chapter's [metadata section](#formats/metadata)"`. Both targets contain the facts cited (`MP4, MOV, HEIC` big-endian boxes at `ch_found_formats.py:111`; HEIC `Exif` item at `ch_found_formats.py:228`).
  - `chapters/ch_images.py:256` (`images#heic`): `"The next chapter"` links to `[Video](#video/codecs)` and `[containers](#video/containers)`, both of which exist (`ch_video.py:95, 111`) and cover H.265/HEVC, AV1, patent statements, `hvc1`, and `av01`.
  - `chapters/ch_images.py:175` (`images#raw`): links to `[HEIF](#images/heic)` and `[JPEG](#images/jpeg)` without a wrong direction word.
  - `chapters/ch_found_formats.py:220`: pointer between `packages` (ends line 218) and `metadata` (starts line 222) is 2 sentences plus links to `#images/jpeg` and `#images/heic`.
  - `formats#anatomy`, `formats#metadata`, and `formats#carving`: `FF DA` / `FF D9` are introduced in `anatomy` (`ch_found_formats.py:124`); `APP1`, `IFDs`, and the `Exif` thumbnail are introduced in `metadata` (`ch_found_formats.py:223-228`); `carving` (`ch_found_formats.py:294, 296`) only uses concepts already introduced earlier in `formats`. No `YCbCr`, `DCT`, `progressive`, or `quantisation` appears in `formats`.
  - `formats#packages` directional references (`above`, `below`, `earlier` for `system`, `later` for `c-memory`, `crypto-symmetric`, `sec-supply`) all match book order.
- **No duplication:**
  - Zero overlap in glossary term keys (34 in `formats`, 32 in `images`), zero overlap in practice/check/project IDs, zero overlapping headings (besides standard `practice`, `real`, `glossary-and-next-steps`), and zero duplicated long sentences.
  - `images#jpeg` flows naturally right after `raster-vector` computes `6,220,800 bytes` for an uncompressed 1920 × 1080 image (`ch_images.py:195, 231`).
- **Links, redirects, and poster placement:**
  - No links in `chapters/`, `data/blocks/`, `data/base/`, `data/book.json`, `data/part_openers.json`, or `data/parts.json` point to `#formats/jpeg`, `#formats/baseline-and-progressive`, `#formats/heic`, or `#formats/lab-jpeg-image`.
  - `data/redirects.json:376-379` maps all four old IDs to `images/*` (`formats/lab-jpeg-image` matches the slug of the poster widget title `'JPEG image'` via `tools/restructure.py:108`).
  - `data/placements.json:2117-2124` places poster `jpg` under `images.jpeg` (verified in built `dist/index.html` immediately after `jpegscans` and before `heic`).
- **Practice, glossary, metadata, and style:**
  - `fmt-heic-check` is in `chapters/ch_images.py:416-428`, titled `'JPEG, HEIC and AVIF check'`, with 4 questions and the JPEG lossy-step question last (Q4).
  - `fmt-checkpoint` (`chapters/ch_found_formats.py:574-590`) keeps 8 questions, with the new Exif-thumbnail carving question in Q6 (`ch_found_formats.py:585-586`). Q6 is grounded in `formats` and has balanced option lengths.
  - All 11 moved terms (`YCbCr`, `chroma subsampling`, `DCT`, `quantisation (JPEG)`, `progressive JPEG`, `HEIF`, `HEIC`, `AVIF`, `ISOBMFF`, `primary item`, `item location`) appear only in `images` (`ch_images.py:575-585`); `box`, `Exif`, and `IFD` stay in `formats` (`ch_found_formats.py:638, 640-641`).
  - `formats` goal (`ch_found_formats.py:663`) reads `'Explain how WAV, MP3, MP4, tar and .docx are built'` (JPEG removed).
  - `which-format` has its own H2 heading (`ch_images.py:280`) after `heic` and before `mistakes`, with 2 sentences before the table (`ch_images.py:281`).
  - Both chapters' subtitles, goals, summaries, closing sentences, and study times (`160` min each) match their current contents.
  - No em-dashes (`—` / `\u2014`) or US spellings in the added/edited diff lines across `chapters/`.
