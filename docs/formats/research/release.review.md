PASS

Independent learner review of all new and moved sections, read in book order (`formats` -> `codes` -> `images` -> `db-engine` -> `crypto-pki` -> `sec-supply` -> `posters`).

## Summary of checks

1. **Terms used before explained:** No blocking issues. Minor optional polish items noted below.
2. **Repeated passages:** None found. `6,220,800` appears once across all chapters (`chapters/ch_images.py:195`), and no reviewed file contains duplicate glossary terms.
3. **Back and forward references:** All checked against `dist/toc.json` chapter order (`system` #8, `formats` #31, `codes` #32, `sound` #33, `images` #34, `video` #35, `c-memory` #43, `db-engine` #65, `crypto-symmetric` #122, `crypto-pki` #125, `sec-supply` #139, `sec-files` #140, `forensics` #143, `ble` #153, `itp-magic` #172, `itp-cert` #173, `itp-phone` #183, `posters` #206). Every "earlier", "later", and "next chapter" reference is accurate.
4. **Dead or mismatched links:** None in the new or moved sections. All checked anchors exist in `data/new/*.json` or `data/base/*.json` and match what the linking sentence promises:
   - `formats#packages`: `#formats/mac-formats`, `#formats/everyday`, `#formats/anatomy`, `#c-memory/compile`, `#formats/magic` (`d0cf11e0a1b11ae1` confirmed in `src/ws-9-fmt-a.js`), `#system/disks`, `#crypto-symmetric/mac`, `#formats/direction`, `#sec-supply/lock`
   - `formats` pointer: `#images/jpeg`, `#images/heic`
   - `formats#carving`: `#formats/polyglots`, `#formats/magic`, `#formats/metadata`, `#forensics/space`, `#sec-files/defence`, `#itp-magic/polyglot`
   - `images#png`: `#formats/chunks`, `#formats/parse`, `#codes/lz`, `#images/baseline-and-progressive`, `#formats/anatomy`, `#images/which-format`
   - `images#jpeg`: `#codes/huffman`
   - `images#heic`: `#images/jpeg`, `#formats/chunks`, `#formats/metadata`, `#video/codecs`, `#video/containers`
   - `db-engine#page-bytes`: `#itp-phone/practice`, `#codes/framing`, `#itp-phone/deleted`
   - `crypto-pki#x509`: `#itp-cert/der` (verified: `ch_itp_02_cert.py` teaches reading DER bytes for serial, dates, key, extensions)
   - `sec-supply#lock`: `#formats/packages` (verified)
   - `posters#explorer`: `#sound/smaller`, `#formats/magic` (`cafebabe` confirmed in `src/ws-9-fmt-a.js`), `#sound/reference`, `#ble/a2dp`, `#video/containers`, `#codes/real`, `#formats/packages`, `#formats/mac-formats`, `#formats/metadata`, `#images/practice`
5. **Forbidden patterns:** None found across any of the seven files:
   - Em-dash (`—`): 0 hits
   - Turkish characters (`ğĞıİöÖşŞüÜçÇ`): 0 hits
   - `"this site"`: 0 hits
   - `"four-line class"`: 0 hits
   - `8 x 8`: 0 hits (`8 × 8` used consistently in `chapters/ch_images.py`)
   - `"real photo"` for `desk-baseline.jpg`/`photo.jpg`: 0 hits

## Minor optional polish (non-blocking)

- **`chapters/ch_found_03_codes.py` (`codes#lz` DEFLATE table, lines 89-90):** `CMF`, `FLG`, and `Adler-32` appear without a brief inline gloss, and "`78 DA`, divisible by 31" could note "as a 16-bit big-endian integer". Line 90 writes `2^32` instead of `2³²`.
- **`chapters/ch_images.py` (`images#png`, line 272):** `LZW compression` is contrasted with DEFLATE without a short gloss.
- **`chapters/ch_images.py` (`fmt-heic-check` Q3, line 510):** The `0x80` essential bit in `ipma` is taught in the AVIF widget's field note (`src/ws-9-fmt-e.js:410`), not in the `heic` prose. Learners who click through the lab see it, so this is not a blocker.
- **`chapters/ch_ref_posters.py` (`explorer-class`, line 82):** `"when a reader drops a matching file"` is slightly ambiguous (means drags/drops a file into the signature lab).
- **`chapters/ch_ref_posters.py` (`explorer-tiff`, line 95):** Widget subtitle uses ASCII `2x2` instead of `2 × 2` (not `8 x 8`).
- **Pre-existing outside reviewed scope:** `chapters/ch_sec_07_pki.py:80` references `#http/cmd-openssl-s-client` and `#http/cmd-openssl-x509`, which were not present as raw IDs in `data/base/http.json`.
