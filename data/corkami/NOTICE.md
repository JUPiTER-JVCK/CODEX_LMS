# Sample files from corkami

Small real files used by the File Formats chapter, the Hash Collisions chapter and the AES-GCM section of
Symmetric Encryption. The chapter sources (`chapters/ch_found_formats.py`, `chapters/ch_sec_03a_collisions.py`,
`chapters/ch_sec_04_symmetric.py`) read them at build time and embed them in the page as base64, so the page still
makes no network request.

| Folder | From | Terms |
|---|---|---|
| `mini/` | [corkami/pocs `mini/`](https://github.com/corkami/pocs/tree/master/mini): the smallest valid file of each type, by Ange Albertini | MIT licence (stated in that folder's README) |
| `coll/md5-1.*`, `coll/md5-2.*` | [corkami/collisions `examples/free/`](https://github.com/corkami/collisions/tree/master/examples/free): MD5-colliding PNG and PDF pairs built with UniColl | described there as "copyright-free, PII-free collision PoCs" |
| `coll/wang*.bin` | the first published MD5 collision (Wang, Feng, Lai and Yu, 2004), as kept in corkami/collisions `examples/` | a 128-byte research test vector |
| `coll/fastcoll-*`, `unicoll-*`, `cpc-*`, `uc-png-*`, `shattered-*`, `shambles-*` | [corkami/collisions `workshop/prefixes/`](https://github.com/corkami/collisions/tree/master/workshop/prefixes): the precomputed prefix pairs of the "CollTris" workshop by Ange Albertini and Marc Stevens | research test vectors, credited in the chapter |
| `gcm/zip-zip.txt` | [corkami/pocs `aes-gcm/`](https://github.com/corkami/pocs/tree/master/aes-gcm): one AES-GCM ciphertext that decrypts under two keys | research test vector, credited in the chapter |

The diagrams in those chapters are redrawn for this book (ASCII on the book's grid, or interactive widgets); they are
inspired by Ange Albertini's posters in [corkami/pics](https://github.com/corkami/pics) (CC BY 4.0) and the explanations in
[corkami/formats](https://github.com/corkami/formats) and [corkami/collisions](https://github.com/corkami/collisions), which
the chapters credit and link to.

Every pair is checked by `test/formatsviz.py`: the two files differ, and their MD5 (or SHA-1) digests are equal.
