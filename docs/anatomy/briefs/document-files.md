# Brief: Documents and Data Files, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `document-files` |
| Subtitle | Pages, tables, packets, keys and models: files that keep facts. |
| Placement | part `algo`, `file='0346-document-files.gm'`, `after='archive-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy` |
| Level and time | intermediate, about 125 minutes by the formula (each sheet counts 5) |
| Sheets | 13 |

## Opening situation

A contract as PDF, a table as XLSX, a database, a capture, a key and a language model. Which of the six is another format in disguise?

## Sections and their IDs

1. `pages`: `pdf`
2. `office`: `docx`, `xlsx`, `pptx`: one ZIP, three meanings
3. `tables`: `sqlite`, `dbf`, `parquet`, `tsm`
4. `words`: `mo`
5. `packets`: `pcap`
6. `keys`: `x509`
7. `models`: `gguf`, `safetensors`
8. `compare`: by row or by column, and where the schema stands
9. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Read the page size and the text encoding from an SQLite header
- List the tensors of a safetensors file from its JSON header
- Read a DBF field list and one record
- Follow `startxref` in a PDF with two updates

The builder gives them new IDs that begin with `document-files-`. An answer may not be readable from the sheet.

## Careful

Homes: `db-engine` for pages and column stores, `crypto-pki#x509` for certificates, `wireshark` for captures, `ai-inference#gguf` for models. The sample private keys are made for File Anatomy: say so beside them.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| PDF | `pdf` | 5 | 8 | `formats#direction`, `formats#anatomy` | `pdf101` |
| DOCX | `docx` | 4 | 4 | `formats#everyday`, `xml#compare` | `docx`, `wordml` |
| XLSX | `xlsx` | 4 | 4 | new | – |
| PPTX | `pptx` | 3 | 4 | new | – |
| SQLite | `sqlite` | 5 | 12 | `db-engine`, `sql#real` | – |
| dBASE DBF | `dbf` | 4 | 5 | new | – |
| Parquet | `parquet` | 5 | 8 | `db-engine#columns` | – |
| InfluxDB TSM | `tsm` | 3 | 5 | new | – |
| gettext MO | `mo` | 4 | 6 | new | – |
| PCAP / pcapng | `pcap` | 5 | 8 | `formats#anatomy`, `wireshark#lab` | – |
| X.509 / PEM | `x509` | 5 | 7 | `crypto-pki#x509` | `asn1` |
| GGUF | `gguf` | 5 | 7 | `ai-inference#gguf` | – |
| Safetensors | `safetensors` | 5 | 7 | `ai-train#lora`, `ai-security#supply` | – |

### What each sheet shows, and where to check it

**PDF** · `pdf` · .pdf. PDF document: header and binary marker, indirect objects with dictionaries and streams, cross-reference table entries checked against object offsets, trailer, startxref and %%EOF.

- Specification: [ISO 32000-2 (PDF 2.0)](https://pdfa.org/resource/iso-32000-pdf/), [ISO 32000-1 (PDF 1.7)](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf)
- Samples: Classic xref table (822 bytes); Object and xref streams (862 bytes); Linearized (fast web view) (1,442 bytes); AES-256 encrypted (1,746 bytes); Incremental update (1,025 bytes)
- Articles: `compression-inside-files`, `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`, `file-signatures-guide`, `smallest-valid-files`

**DOCX** · `docx` · .docx, .docm, .dotx. Word document (Office Open XML): a ZIP package of XML parts. Each local header, name and compressed part is mapped and named: [Content_Types].xml, the relationships, word/document.xml with the body, styles, settings, theme and the core and app properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/), [ZIP APPNOTE](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
- Samples: Document with theme and properties (3,531 bytes); Minimal (3 parts) (996 bytes); Stored (no compression) (1,497 bytes); With a review comment (1,656 bytes)
- Articles: `compression-inside-files`, `file-metadata-and-privacy`, `office-files-and-apks-are-zip-packages`

**XLSX** · `xlsx` · .xlsx, .xlsm, .xltx. Excel workbook (Office Open XML): a ZIP package of XML parts. The map names each part: the workbook with its sheet list, one XML part per worksheet, shared strings, styles, theme, relationships and properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
- Samples: Workbook with styles and theme (4,889 bytes); Minimal, inline strings (1,637 bytes); Shared strings (1,908 bytes); Two sheets (1,962 bytes)
- Articles: `office-files-and-apks-are-zip-packages`

**PPTX** · `pptx` · .pptx, .pptm, .potx. PowerPoint presentation (Office Open XML): a ZIP package of XML parts. The map names each part: presentation.xml with the slide list, every slide, layout and master, the theme, media, relationships and properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
- Samples: Saved by PowerPoint (28,201 bytes); Minimal, one slide (4,425 bytes); Three slides (6,134 bytes)
- Articles: `office-files-and-apks-are-zip-packages`

**SQLite** · `sqlite` · .sqlite, .sqlite3, .db. SQLite 3 database: 100-byte header, b-tree pages with cell pointers, cells, records and column values, overflow chains, freelist trunk and leaf pages, pointer-map pages.

- Specification: [Database File Format](https://www.sqlite.org/fileformat.html)
- Samples: Tables with a freelist (4,096 bytes); WAL mode (1,024 bytes); Auto-vacuum (pointer map) (2,048 bytes); UTF-16LE text (1,024 bytes); Index and overflow pages (3,072 bytes)
- Articles: `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`, `smallest-valid-files`

**dBASE DBF** · `dbf` · .dbf. dBASE and FoxPro DBF table: a 32-byte header with the version, last update date, record count, header and record lengths and language driver, 32-byte column descriptors ended by 0x0D, the Visual FoxPro database backlink, then fixed-length records that each start with a deletion flag and hold typed column values.

- Specification: [dBASE III PLUS / dBASE IV table file structure (Xbase file format description)](https://www.clicketyclick.dk/databases/xbase/format/dbf.html), [Microsoft Visual FoxPro: Table File Structure (.dbc, .dbf, .frx, .lbx, .mnx, .pjx, .scx, .vcx)](https://learn.microsoft.com/en-us/previous-versions/visualstudio/foxpro/st4a0s68(v=vs.80), [Microsoft Visual FoxPro: RECCOUNT( ) Function](https://learn.microsoft.com/en-us/previous-versions/ctf3dt6d(v=vs.90)
- Samples: dBASE III, 3 records (202 bytes); Visual FoxPro (479 bytes); dBASE IV with memo (252 bytes); Empty table (98 bytes)
- Articles: `inside-dbf-mo-and-tsm-files`

**Parquet** · `parquet` · .parquet. Apache Parquet file (.parquet): a table stored column by column, with row groups, compressed pages and a Thrift footer at the end that holds the schema. Every field of the footer, the page headers, column and offset indexes and Bloom filters is named, page checksums are compared, and values are shown for pages that are not compressed. Files with an encrypted footer (PARE) are read as far as they can be without the key.

- Specification: [Apache Parquet format](https://github.com/apache/parquet-format), [parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift), [Encodings](https://github.com/apache/parquet-format/blob/master/Encodings.md), [Modular encryption](https://github.com/apache/parquet-format/blob/master/Encryption.md), [Thrift compact protocol](https://github.com/apache/thrift/blob/master/doc/specs/thrift-compact-protocol.md)
- Samples: Eight orders (1,667 bytes); Lists, maps and types (3,085 bytes); Encrypted (2,272 bytes); One changed byte (1,667 bytes); Cut short (380 bytes)
- Articles: `inside-a-parquet-file`

**InfluxDB TSM** · `tsm` · .tsm. InfluxDB TSM storage file: magic and version, data blocks with a checked CRC-32, block type and the encoding of each timestamp and value section, the key index with time ranges, and the footer.

- Specification: [InfluxDB storage engine and the Time-Structured Merge Tree](https://docs.influxdata.com/influxdb/v1/concepts/storage_engine/), [tsm1 source (writer.go, encoding.go)](https://github.com/influxdata/influxdb/tree/1.8/tsdb/engine/tsm1)
- Samples: Float + integer series (185 bytes); Boolean + string series (176 bytes); Two blocks, uncompressed (190 bytes)
- Articles: `inside-dbf-mo-and-tsm-files`

**gettext MO** · `mo` · .mo, .gmo. GNU gettext compiled message catalog: a 28-byte header with the magic in either byte order, the string count and the table offsets, two tables of length and offset pairs, a hash table of string indexes, then the NUL-terminated msgids and translations, the PO header among them.

- Specification: [The Format of GNU MO Files](https://www.gnu.org/software/gettext/manual/html_node/MO-Files.html), [msgfmt Invocation](https://www.gnu.org/software/gettext/manual/html_node/msgfmt-Invocation.html)
- Samples: English to Turkish, little-endian (342 bytes); Big-endian (342 bytes); Plural forms (360 bytes); No hash table (322 bytes)
- Articles: `inside-dbf-mo-and-tsm-files`

**PCAP / pcapng** · `pcap` · .pcap, .pcapng, .cap. A PCAP file is a recording of network packets, as tcpdump and Wireshark save it: a 24-byte header, then each packet with its time and size. The newer pcapng format is a chain of blocks that also holds interfaces, comments and host names. Both are read here, with the Ethernet, IPv4, IPv6, TCP, UDP, ICMP, ARP and DNS headers inside the packets.

- Specification: [PCAP Capture File Format (draft-ietf-opsawg-pcap)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcap/), [pcapng (draft-ietf-opsawg-pcapng)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/), [link types (draft-ietf-opsawg-pcaplinktype)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcaplinktype/), [tcpdump.org link types](https://www.tcpdump.org/linktypes.html)
- Samples: A web request (1,081 bytes); pcapng, IPv6 (1,000 bytes); Nanoseconds, big-endian (348 bytes); SnapLen 60 (936 bytes); Cut short (700 bytes)
- Articles: `inside-a-pcap-file`

**X.509 / PEM** · `x509` · .crt, .cer, .pem, .der, .key, .csr, .p8. X.509 certificates and PEM keys: the PEM armour, then every ASN.1 DER element mapped back to its base64 characters; version, serial, issuer, validity, subject, public key, extensions and signature, with the key type and size, the curve, the signature hash and the encryption of private keys (PBES2 or legacy DEK-Info) named.

- Specification: [RFC 5280 – X.509 certificate profile](https://www.rfc-editor.org/rfc/rfc5280), [RFC 7468 – PEM textual encodings](https://www.rfc-editor.org/rfc/rfc7468), [ITU-T X.690 – DER](https://www.itu.int/rec/T-REC-X.690), [RFC 5958 – PKCS#8 private keys](https://www.rfc-editor.org/rfc/rfc5958), [RFC 8017 – PKCS#1 RSAPrivateKey](https://www.rfc-editor.org/rfc/rfc8017)
- Samples: EC certificate (PEM) (802 bytes); RSA certificate (DER) (885 bytes); Chain: leaf and CA (1,376 bytes); Certificate request (CSR) (485 bytes); Ed25519 private key (119 bytes)
- Articles: `inside-an-x509-certificate`

**GGUF** · `gguf` · .gguf. GGUF model file (.gguf): the format of llama.cpp, Ollama and LM Studio, with the metadata, the tensor list and the weights, usually quantized, in one file. The page lists every metadata key, names the type of each tensor, such as Q4_K or Q8_0, and checks that its size and offset fit. Versions 1 to 3 and big-endian files are read.

- Specification: [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md), [gguf.cpp](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/gguf.cpp), [ggml.h](https://github.com/ggml-org/llama.cpp/blob/master/ggml/include/ggml.h), [ggml-common.h](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-common.h), [llama.h](https://github.com/ggml-org/llama.cpp/blob/master/include/llama.h)
- Samples: Tiny llama model (3,936 bytes); All value types (1,088 bytes); Big-endian (288 bytes); Version 1 (256 bytes); Without the weights (1,216 bytes)
- Articles: `inside-gguf-and-safetensors-files`

**Safetensors** · `safetensors` · .safetensors. Safetensors file (.safetensors): the weights of an AI model as named tensors, with a JSON header that gives the type, shape and offsets of each one. Language models, Stable Diffusion checkpoints and LoRA files use it. The page lists every tensor and the metadata, and checks that sizes match and no bytes are left over.

- Specification: [Safetensors, Format](https://github.com/huggingface/safetensors#format), [tensor.rs](https://github.com/huggingface/safetensors/blob/main/safetensors/src/tensor.rs)
- Samples: Four tensors (1,488 bytes); LoRA names (586 bytes); Other types (436 bytes); Hidden bytes (216 bytes); Cut short (1,000 bytes)
- Articles: `inside-gguf-and-safetensors-files`
