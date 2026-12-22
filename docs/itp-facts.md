# iTERMiNAL fact sheet for the Field Projects

Every statement the Field Projects chapters (`chapters/ch_itp_*.py`) and the Web Studio chapter make
about iTERMiNAL was checked against its Swift source at commit **`108f351`**, the commit tagged **v7.3.3**
([JUPiTER-JVCK/iTERMiNAL](https://github.com/JUPiTER-JVCK/iTERMiNAL)). Paths are under `Sources/iTERMiNAL/` unless they
start with `REPO/`. Where the program and this sheet disagree, the program is right.

## Version

| Fact | Evidence |
|---|---|
| `108f351` is the release tagged `v7.3.3` (and the CI tag `build-50843111797.1`) | `git ls-remote --tags` |
| The sheet was first written against `v7.2.7` (`61a8054`). Between the two, 59 files changed, 7 of them cited here; all statements that rest on them were read again on 2026-12-22. The only one that changed is the name of the Bytes menu item | `git diff v7.2.7 v7.3.3` |
| `MARKETING_VERSION: 6.7.5` in `project.yml` is only the version a **non-release** build reports; a tagged release overrides it | `REPO/project.yml:132-135` |
| So the chapters say **iTERMiNAL 7.3.3 (source at `108f351`)**. Local builds can report the fallback instead. | |

## Corrections to the build brief

| The brief said | The source says | Evidence |
|---|---|---|
| version 6.7.5 | release 7.3.3 (6.7.5 is the non-release fallback) | `REPO/project.yml:132-135` |
| `.bak` backup | the backup is the **full name plus `.bak`** (`scan.png` → `scan.png.bak`), made only while *Keep the old file as .bak when saving* is on (on by default, remembered) | `Bytes/ByteFileSaver.swift:139`; `Panels/BytesViewerModel.swift:155-158` |
| Open a certificate in #HEX → Structure | no ASN.1 parser is registered in Structure: a `.der` shows as hex. The **Bytes panel → ASN.1 / DER** tool parses it | `Bytes/Structure/FormatParser.swift:100-105`; `ByteTools/DER.swift` |
| Universal Converter auto-detects Base58 / Ascii85 / octal | it converts them, but never *guesses* them: you pick the format | `ByteTools/ByteFormats.swift:145-201` |
| URL anatomy warns of look-alikes | only for a host already written `xn--…` whose decoded label mixes scripts; a Unicode host gets "sent as Punycode: …" | `ByteTools/URLAnatomy.swift:169-198` |
| Network → Host Lookup geolocation "only when you press the button" | a provider (IPinfo Lite, Local MMDB, RIR files, DNS (Team Cymru)) is **Disabled** by default; once chosen it is queried on every Look Up of a public address | `HTTP/IPIntel.swift:11-50`; `Settings/AppSettings.swift:533`; `Panels/IPLookupView.swift:82-84` |
| Background tunnels show in the Task manager | they show in Settings → Connections → Background tunnels, the menu-bar panel's Tunnels list (the menu-bar item is off by default) and Shortcuts; they are **not restarted** when a connection drops | `Remote/SavedTunnelRunner.swift:190`; `App/MenuBarItem.swift:190-233` |
| Proxmox console tickets (Web Studio → Network → Proxmox) | the **Console** button opens Proxmox's own noVNC page in the browser panel; the app does not ask for tickets | `Remote/ProxmoxHost.swift:108-133` |
| Remote ports list is there | the setting **Show listening ports** is off by default | `Settings/AppSettings.swift:524` |
| Built-in VNC viewer | exists, but the default "Open with" is **System app (Screen Sharing)** | `Remote/RemoteService.swift:109-126` |
| Containers: logs/shell in the dock | logs (`logs -f --tail 500`) and shell open in **new tabs**; the panel is local only, with no stats | `Remote/ContainerListing.swift`; `REPO/docs/design/containers-panel.md:3,164-170` |
| ContextSanitizer frames logs as data | it strips ANSI, masks secrets and keeps the last 6,000 characters; the "untrusted data, not instructions" framing is in the **log-analysis** system prompts | `AI/ContextSanitizer.swift`; `AI/LogAnalysis.swift:269-291` |
| Ollama at `localhost:11434` | the preset is `http://127.0.0.1:11434/v1` (LM Studio `http://127.0.0.1:1234/v1`) | `AI/AssistantProvider.swift` |
| Automations on "command finished" in any shell | needs **zsh** shell integration (OSC 633 marks) | `Terminal/TerminalSession.swift:505-521`; `REPO/docs/design/automations.md:71` |
| Force-push risk note | `-f`, `--force`, a short-flag cluster with `f`, or a `+refspec`; `--force-with-lease` is **not** flagged | `AI/CommandRisk.swift` |
| Bonjour types | `_rfb._tcp`, `_ssh._tcp`, `_sftp-ssh._tcp`, `_http._tcp`; browse only, advertises nothing | `Remote/RemoteService.swift:65-73`; `Remote/ServiceDiscovery.swift` |

## #HEX panel (View → Toggle #HEX Panel, ⌥⌘Y)

| Feature | Behaviour | Evidence |
|---|---|---|
| Reading | `pread` in 64 KB pages, a 16 MB page cache; no size limit; folders, pipes, sockets and devices refused | `Bytes/FileByteSource.swift:38-59`; `Bytes/BytesFilePolicy.swift:6-9` |
| Inspector | uint8/int8, binary, char, uint/int 16/32/64, float32, float64 (no float16), Unix time (32-bit seconds), Windows FILETIME (1980–2100 only), IPv4 (exactly 4 bytes), MAC (exactly 6), varint, UTF-8/UTF-16 text; Little-endian / Big-endian picker | `Bytes/ByteInterpreter.swift:34-86`; `Panels/ByteInspectorView.swift:31-40` |
| Find bar | **Hex · Text · #**. Hex with `??` or `?` wildcards (max 4096 bytes); text as UTF-8, UTF-16 LE/BE, Latin-1, **Aa** folds A–Z (on by default); `#` searches one chosen type (Int8…UInt64, Float32/64), a value or a range `100..200`, Big-endian and aligned-only options; wraps; ⌘F ⌘G ⇧⌘G | `Bytes/ByteSearch.swift:31-132,259`; `Bytes/NumberSearch.swift:6-127`; `Panels/BytesViewerPane.swift:359-416` |
| Go to offset | `0x1F40`, `$1F40`, `1F40h`, decimal, `+16`, `-16`, `end`, `end-0x20`, `50%` | `Bytes/OffsetExpression.swift:6-62` |
| Selection | Hash the selection: MD5, SHA-1, SHA-256, SHA-512, CRC-32 (≤ 64 MB); Copy as: Hex, spaced · Hex · C array · Python bytes · Base64 · Text (≤ 16 MB); Send to Bytes (10 tools, ≤ 4096 bytes) | `Panels/BytesViewerModel.swift:319,828-856`; `Bytes/ByteExport.swift:6-24` |
| Editing | Overwrite / Insert; Bits outlook types 0/1; Fill with 00/FF; Add bytes at the end; undo per typing run; Revert to the saved file… | `Bytes/ByteTyping.swift:9-43`; `Bytes/ByteEditBuffer.swift:31-125`; `Panels/BytesViewerPane.swift:297-333` |
| Saving | temp file `.<name>.iterminal-XXXXXXXX.tmp` then replace; refused if the file changed on disk, would become empty, has hard links, or space is short. Imported pcap and pcapng captures are read-only. Overwrite-only changes can use APFS clone-patch | `Bytes/ByteFileSaver.swift:63-126` |
| Structure | 27 parsers: PNG, pcap, pcapng, JPEG, MP4 (+HEIC/AVIF/JP2/JXL boxes), PDF, GIF, BMP, ICO/CUR, WebP, TIFF, JPEG XL, ZIP, ELF, Mach-O (thin/universal), Java class, PE, CFB, gzip, tar, RIFF, FLAC, bplist, .DS_Store, MP3, CSV/TSV, Text | `Bytes/Structure/FormatParser.swift:100-105` |
| PNG | each chunk's CRC checked: "CRC ok" / "CRC wrong" | `Bytes/Structure/PNGParser.swift:14-16,106-130` |
| ZIP | an entry's CRC is checked when you open its node (≤ 64 MB) | `Bytes/Structure/ZIPParser.swift:28-29,148-163` |
| PDF | "N things worth a look": Runs JavaScript, Can start a program or open a file, Acts when it is opened, Carries attached files, … | `Bytes/Structure/PDFFindings.swift:21-108` |
| PE | imports per DLL, Rich header, "A section can be written and run", Certificate table (export `signature.p7b`) | `Bytes/Structure/PEParser.swift:110-115,249-295` |
| Mach-O | universal header, load commands incl. "Code signature" | `Bytes/Structure/MachOParser.swift:56-65,321,544-571` |
| pcap / pcapng | Ethernet (≤ 4 VLAN tags), BSD loopback, Linux cooked, raw IP; ARP, IPv4, IPv6, TCP options (MSS, WS, SACK, timestamps), UDP, ICMP/ICMPv6; **checksums are not checked** | `Bytes/Structure/PacketDissector.swift:13-15,58-467` |
| Map | Coloring: Byte kinds / Entropy; Hilbert curve; Byte pairs; files over 1 GiB sampled | `Bytes/Map/*`; `Panels/ByteMapView.swift:126,136` |
| Files | 19 embedded carvers across 15 format IDs and 16 kinds | `Bytes/Structure/EmbeddedFiles.swift:176-196` |
| Evidence Packages | `.iterminal-evidence` bundles hold a read-only `0400` payload, `record.json` (≤4 MiB), SHA-256 verified by two reads under `flock`, POSIX metadata and extended attributes, a hash-chained custody log, timeline and AI Evidence Summary | `Bytes/Evidence/EvidencePackage.swift:19-160` |
| Evidence sheet | **Evidence…** in the #HEX panel: Capture Original…, Open Evidence Folder…, Correlate Logs…, Summarize Evidence…; for an open package Verify Copy and Record, Capture Derivative…, Record Transfer; Review Interrupted Captures…; "SHA-256 checks byte integrity. Authenticity and chain of custody require independent evidence." | `Panels/BytesViewerPane.swift:548`; `Panels/EvidenceSheet.swift:30-75` |
| Correlate Logs… | up to 8 files, the first 2 MiB and 20,000 lines of each; a line needs an ISO date and time with `Z` or an offset at its start; without one it is listed after the dated lines as "Time zone unknown" | `Bytes/Evidence/EvidenceTimeline.swift:28-30,37-78,131-141`; `Panels/EvidenceSheet.swift:367,413` |
| Strings / Compare / Bookmarks | ASCII, UTF-8, UTF-16 LE/BE, min length 4; diff 1 MB at a time, ≤ 100,000 runs; bookmarks per resolved path, ≤ 1,000 per file, six colours | `Bytes/ByteStrings.swift`; `Bytes/ByteCompare.swift:75-76`; `Bytes/ByteBookmarks.swift:19-96` |

## Bytes panel (View → Toggle Bytes Panel, ⌥⌘K; up to 7.2.7 the menu item was mislabelled "Toggle #HEX Panel")

33 tools (`ByteTools/ByteToolRegistry.swift:33-88`): Universal Converter; Binary, Decimal, Hex, Octal, Base Converter,
Two's Complement, Bits & Bytes, Bitwise Calculator, IEEE 754 Float, Varint / ZigZag, File Permissions; Text Converter,
Text → UTF-8, ASCII Table, Base64, Base32 / 58 / 85, URL Encoding, URL Anatomy, Punycode (IDN), HTML Entities; Hexdump,
ASN.1 / DER, Symbol Demangler; Hashes & Checksums, Timestamps, UUID, JWT Decoder, XOR & Ciphers, Morse Code, Byte Order,
Data Sizes, IP & CIDR.

| Tool | Behaviour | Evidence |
|---|---|---|
| JWT Decoder | verifies HS256/384/512 only; any other `alg` "can't check" | `ByteTools/DataTools.swift:435-445` |
| XOR breaker | all 256 keys scored by English letter frequency; shows the best 6 | `ByteTools/TextTools.swift:286-308` |
| File Permissions | `chmod` clauses without u/g/o/a respect the umask (default 022) | `ByteTools/FileMode.swift:149,249-335` |
| IP & CIDR | names RFC blocks (private, CGNAT, TEST-NET-1/2/3, …) | `ByteTools/IPTools.swift:100-136` |
| Symbol Demangler | Itanium C++, Rust legacy and v0 | `ByteTools/Demangle.swift:3-61` |
| Timestamps | reads a Unix number (seconds to nanoseconds, guessed by its length: 10, 13, 16, 19 digits) or a date; shows Unix in four units, ISO 8601, FILETIME, .NET ticks, Apple absolute (2001) and Excel serial. It does **not** read an Apple or WebKit number | `ByteTools/DataTools.swift:63-71,80-109,170-189` |

## Web Studio (⌥⌘R)

| Feature | Behaviour | Evidence |
|---|---|---|
| Modes | **Requests**, **Site Explorer**, **Network**. Persisted enum cases stay `request`, `explore`, `lookup` | `Panels/WebStudio/WebStudioNavigation.swift:10-35` |
| Library | Automatic, Shown or Hidden. Sections: **Collections**, **Request History** (History), **Browser Visits** (Visits) | `Panels/WebStudio/Requests/HTTPLibraryPrefs.swift:6-55` |
| Builder | Headers and byte-preserving Params preserve duplicate keys, order, percent-encoding, variables and fragments | `Panels/WebStudio/Requests/HTTPQueryItems.swift:17-148` |
| Authorisation | No Auth, Basic, Bearer Token and API Key (header); refers to Keychain secret variables. Header conflicts and URL user info are refused. Credentialled redirects respect host, scheme and port | `Panels/WebStudio/Requests/HTTPAuth.swift:19-314` |
| Replacing edits | Confirm Replace or Replace and Fetch. Masked history rows load switched off with a banner | `Panels/WebStudio/WebStudioNavigation.swift:167-232`; `Panels/HTTPClientPane.swift:940-961` |
| Response | **Body**, dedicated searchable **Headers** with repeats, **Extract**, **Connection**; **Compare Responses…** | `Panels/WebStudio/WebStudioNavigation.swift:22-29`; `HTTP/HTTPResponseComparison.swift` |
| Send shortcut | ⌘Return is scoped to the focused pane and ignored while the Library is open | `Panels/HTTPClientPane.swift:1256-1265` |
| Connection tab | one block and one bar for every hop of a redirect; Protocol, TLS (version · cipher), Address; timing DNS, Connect, TLS, Request, Waiting, Download; **Open in IP Calculator** for the peer address | `Panels/ConnectionViews.swift:43-134` |
| Certificate | Subject, Issuer, Valid, Names, Key, Signature, CA, Key usage, For, CT ("N timestamps embedded (counted, not verified)"), OCSP, CRL (shown, never fetched), Serial, SHA-256, SHA-1; buttons Copy SHA-256 · Copy PEM · Export PEM… · Export DER… · Open in #HEX | `Panels/ConnectionViews.swift:231-270` |
| Export Chain | Copy Chain PEM; Export Chain → PEM, One File… / PKCS #12 Trust Store… (password prefilled `changeit`, ASCII only) | `Panels/ConnectionViews.swift:184-188,299-323`; `HTTP/CertificateExport.swift:59-143` |
| Policy | only http/https; plain http only to `localhost`, `127.0.0.1`, `::1` as written; the trust handler always answers default handling (no bypass) | `Panels/HTTPRequestExecutor.swift:95-96,225-246,344-350` |
| Copy as | Copy as cURL (+ Variables Filled In), Copy as Code: Python (requests), JavaScript (fetch), Go (net/http), Swift (URLSession) | `Panels/HTTPClientPane.swift:890-902`; `HTTP/HTTPCodeExport.swift:17-28` |
| Postman import | Collection v2.x via **Import…**; v1 refused | `HTTP/PostmanImport.swift:3-27,257-306` |
| Host Lookup | Eight address kinds, including Reserved. IPv4-mapped IPv6, the well-known NAT64 prefix, IPv4-compatible addresses and 6to4 use the carried IPv4 kind. Loopback and reserved addresses stay out of external IP intelligence. `Remote/HostLookup.swift:16-127`; records A, NS, CNAME, SOA, MX, TXT, AAAA, SRV, SVCB, HTTPS (ech=present), CAA, only for a typed name; Check Certificate on a Port (default 443), ALPN h2/http/1.1, 10 s, no cipher shown | `HTTP/ConnectionInspection.swift:194-325`; `Remote/CertificateProbe.swift:37-115` |
| Site Explorer | Three pages: **Console**, **Crawl** and **Site Map** (read-only tree with S/A/D/L badges). Console commands: help, pwd, info, refresh, ls (-l), ll, cd, tree (-L), find, get/cat, req, open; ≤ 40 sitemaps, depth 3, 25,000 paths | `HTTP/SiteExplorerCommands.swift:45-194` |
| Extract | Overview and groups **Content**, **Resources** and **Analysis**. **AI Extraction…** and **Image Previews**; query CSS / XPath / JSONPath / Regex (3 s limit) | `Panels/PageExtractionModel.swift:8-49`; `HTTP/QueryRunner.swift:4-28,269` |
| CSS subset | no `:hover`, namespaces, `:is`, `:where`; adds `:contains()`, `::text`, `::html`, `::attr()` | `HTTP/CSSSelector.swift:1-17` |
| XPath subset | child and descendant steps only, no unions; `contains`, `starts-with`, `ends-with`, `normalize-space`, `string-length`, `count` | `HTTP/XPathLite.swift` |
| Site Explorer → Crawl | One crawl per pane, maintained across response and mode switches. Pages 10/25/50/100/200 (25), depth 1–4 (2), delay 0.5/1/2/5 s (1), Crawl-delay honoured up to 30 s, queue 5,000, pages cut at 2 MB, robots obeyed, same-origin redirects only | `HTTP/CrawlFrontier.swift:9-54,75,222`; `Panels/SiteCrawler.swift:45-388` |

| Network | 13 pages in four groups: **Summary** (Overview); **Diagnostics** (Host Lookup, IP Calculator, Port Reference); **Local Network** (Interfaces, Routing Table, Neighbors, Sockets, Activity Log); **Infrastructure** (Assets, SSH, Tunnels, Proxmox) | `Panels/WebStudio/WebStudioNavigation.swift:36-99` |

## Data panel (palette: Toggle Data Panel)

JSON (.json, .geojson, .jsonc), JSONL (.ndjson), YAML, TOML; JSONPath; ⋯ → Convert to, in a new tab → JSON / YAML / TOML
with a loss report (comments, dates as strings, TOML nulls, TOML needing a table); ≤ 1,000,000 nodes, 50 MB, 10 tabs.
`Data/DataNode.swift:82-134`; `Data/DataEmit.swift:8-170`; `Panels/DataPanel.swift:23,276-366`.

## Containers, ports, discovery

| Feature | Behaviour | Evidence |
|---|---|---|
| Containers | `docker`, `podman` or `nerdctl` CLIs (OrbStack, Colima, Rancher found too); `events --filter type=container` while visible; groups "Compose: <name>"; Start All / Stop All / Restart All; Start, Stop, Restart, Pause, Resume, Remove (no `-f`, no `-v`); only the hex id enters a command line; port chip → `http://localhost:<port>` in the browser panel, menu Open in HTTP Client / Copy Address; Inspect → Data panel | `Remote/ContainerListing.swift`; `Panels/ContainersPanel.swift`; `REPO/docs/design/containers-panel.md:51-183` |
| Remote ports | this Mac: `lsof -nP -iTCP -sTCP:LISTEN`, `netstat`, `ps`; a host: one BatchMode ssh running `ss -tlnp || netstat … || lsof …`; scope "this machine only" / "all interfaces" / the address; ≤ 512 ports; refresh 5 s while open; secrets in command lines masked | `Remote/PortScanner.swift`; `Remote/ListeningPorts.swift:92-372,710-734`; `Chrome/RemotePortsView.swift` |
| Bonjour | browse only; Open with System app / Built-in viewer; Go through: Connect directly / SSH: <name> | `Remote/ServiceDiscovery.swift`; `Settings/RemoteServicesSettingsView.swift:68-110` |

## SSH, tunnels, VNC, Proxmox

| Feature | Behaviour | Evidence |
|---|---|---|
| Jump hosts | at most 5, passed as `-o ProxyJump=a,b`; not for Mosh | `Files/SSHRoute.swift:21-22,47,250-270` |
| Agent forwarding | As in ~/.ssh/config / Never (`ForwardAgent=no`) / Ask each time I connect / Always (`-A`); the ask sheet's default is "Don’t Forward" | `Files/SSHRoute.swift:209-245`; `Terminal/AgentForwardingPrompt.swift:20-27` |
| Forwards | Local (-L), Remote (-R), SOCKS5 (-D); port 1024–65535, always bound to 127.0.0.1 | `Files/PortForward.swift:25-99` |
| Ad-hoc tunnels | `ssh -O forward` on a live control socket, else `ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30` | `Remote/TunnelManager.swift`; `Remote/TunnelPlan.swift:54-82` |
| Background tunnels | Settings → Connections → Background tunnels: Add Tunnel, Through, Kind, Start when iTERMiNAL opens; "The connection ended. Start it again to reopen it."; needs key login | `Remote/SavedTunnelRunner.swift:190`; `Settings/BackgroundTunnelsSection.swift:28` |
| SFTP | `sftp -o BatchMode=yes … -o ProxyJump=…` | `Files/SFTPFileSystemProvider.swift:117-147` |
| Auto-reconnect | off by default; ssh exit 255 after ≥ 30 s up; 6 tries from 2 s doubling to 60 s | `Terminal/AutoReconnect.swift:29-193`; `Settings/AppSettings.swift:537` |
| VNC | RFB 3.3/3.7/3.8; security None or VNC (DES over a 16-byte challenge, password cut to 8 bytes); direct warning "This connection is not encrypted, and a VNC password protects little on a network others can watch: use "Go through" an SSH host …" | `Remote/RFB.swift:62-108`; `Remote/RFBAuth.swift`; `Panels/RemoteDesktopView.swift:73-89` |
| Proxmox | Token ID + Token secret (keychain), port 8006; system trust or a SHA-256 pin of the leaf (Fetch Certificate / Trust This Certificate); guests from `/nodes/{n}/qemu|lxc`, IPv4 from the guest agent; Add SSH | `Remote/ProxmoxClient.swift`; `Settings/ProxmoxSettingsView.swift:261-270` |

## Scripting API and automations

| Feature | Behaviour | Evidence |
|---|---|---|
| Switches | Local API, terminal input, browser control, shared control, token mirror and Emergency Stop all start off. Emergency Stop closes clients, pauses Automations and survives relaunch | `Settings/AppSettings.swift:691-696`; `API/APIAccess.swift:96-107` |
| Socket and shared credential | `~/Library/Application Support/iTERMiNAL/api.sock` (0600, folder 0700). Shared credential grants discovery only (`help`, `ping`, `app.info`) unless full shared access is enabled. The `api.token` mirror (0600) requires explicit opt-in | `API/LocalAPIServer.swift:43-84`; `API/APIAccess.swift:150-185` |
| Client grants | Up to 64. Label ≤64 characters, command allowlist, optional Space and expiry between 60 seconds and 30 days. Keychain credential `<UUID>.<32-byte-base64>`. Eight global-only commands are unavailable to scoped grants. A Space has 16 workspace-verifiable events | `API/APIAccess.swift:10-198`; `API/APIAccessPolicy.swift:3-32`; `API/APIRouter.swift:121-130` |
| Wire | One JSON object per line. Missing, invalid or expired credential: “Unauthorized: missing, invalid or expired credential.” Disallowed command: “This credential cannot use that command.” | `API/APIMessage.swift:4-46`; `API/LocalAPIServer.swift:274-284` |
| Limits | A line longer than 1,048,576 bytes gets an error then close. The 33rd connection and the 150-second deadline close without an error reply | `API/RequestLineBuffer.swift:12-40`; `API/LocalAPIServer.swift:195-199,322` |
| API activity | Last 500 outcomes across commands, showing time, client label, command and decision | `API/APIAccess.swift:23-35,205-215` |
| host.exec | Per host Allow scripted commands (off; imports cannot enable it), BatchMode, no tty/stdin/agent/forwards, 4,000 characters or 100 words, timeout 1–120 s (default 30), 200,000 characters per stream, 3 concurrent | `Remote/ScriptedCommand.swift`; `Remote/ScriptedCommandRunner.swift` |
| iterminalctl | `--socket PATH`, `--client UUID`, `--keychain`, `--token-stdin`, `--token VALUE`, `--no-keychain-prompt`; supports `--raw`, `--follow` and `exec --timeout S` | `REPO/Sources/iterminalctl/main.swift:102-241` |
| Shell marks | OSC 633 A, C, D, E and P marks carry the 128-bit launch nonce | `Terminal/ShellIntegration.swift:49-168` |
| Automations | When: a command finishes (zsh integration), a session ends, attention, output matches (text/regex ≤ 200), schedule; Only if: exit status, min seconds, command pattern, place, only when not looking; Do: notify, mark, offer a skill (inserted, not run), open a tab (schedule only, "Not run."); output rules may only notify or mark; cooldown 60 s default, ≤ 20 firings a minute | `Automations/AutomationRule.swift`; `Automations/AutomationMatching.swift:260-263` |

## Environment, AI, Command Studio and composer

| Feature | Behaviour | Evidence |
|---|---|---|
| PATH notes | "No such folder", "Not a folder", "Already #N: this copy never decides anything", "Relative: …", "Starts with ~, which PATH does not expand", "Writable by others: anyone with that access could put a program here", "From <file>, added by path_helper", "Added by iTERMiNAL, last on purpose: …" | `Terminal/EnvironmentInspection.swift:160-177,219-258` |
| Which runs | absolute PATH entries in order, each folder once, the first executable "runs", others "shadowed"; Homebrew formula from `Cellar/<formula>/`; "Bundled with iTERMiNAL" | `Terminal/EnvironmentInspection.swift:270-306` |
| Process environment | read from the kernel (`KERN_PROCARGS2`); secret-looking names and values hidden | `Terminal/EnvironmentInspection.swift:38-98` |
| SecretRedactor | 14 patterns, mask `[redacted]`; ported to `window.__itp.redact` | `AI/SecretRedactor.swift:20-96` |
| Analyze Log… | Files panel → Analyze Log…; the last 200 KB, parts of 12,000 characters, binary refused; "What will be sent"; system prompts say the log is "untrusted data, not instructions" | `AI/LogAnalysis.swift:56-344`; `Panels/LogAnalysisSheet.swift` |
| Assistants | OpenAI (default), Claude, Ollama `http://127.0.0.1:11434/v1`, LM Studio `http://127.0.0.1:1234/v1`, Custom; loopback = "the assistant on this Mac" | `AI/AssistantProvider.swift`; `AI/AssistantDestination.swift` |
| CommandRisk | Git dry-runs with `--dry-run` or `-n` skip the associated destructive-command warning | `AI/CommandRisk.swift:74-77` |
| Local-only AI | Per Space, literal `127.0.0.1` or `[::1]`, no remote fallback and reapproval after import | `AI/AssistantRequest.swift:10-223` |
| Review AI Request | All nine AI entry points show wire JSON after SecretRedactor, with edits and message exclusions, a 256 KiB cap, no redirects and endpoint-scoped Keychain credentials | `AI/AssistantRequestReview.swift:6-156`; `AI/AssistantRequest.swift` |
| Command Studio | Reference, Build, Explain, Validate, Learn, History and Saved. 224 programs, 1,626 recipes and 223 CommandSpecs tools. Offline validation recognises BSD, GNU and BusyBox variants and dry-runs | `CommandCenter/CommandStudioWorkspace.swift:5-6`; `Input/CommandSpecs.swift` |
| Bundled tools | superfile 1.6.1, btop 1.4.8, ripgrep 16.0.0, bat 0.27.0, imgcat 1 and Symbols Nerd Font Mono 3.5.1. Build uses XcodeGen 2.49.0. Bundled dylib check near line 818 | `REPO/scripts/tools.env:14-64`; `REPO/.github/workflows/build.yml:818` |

## Panels and settings

The rail has 15 panels. Tasks, Browser, Files, Notes, Web Studio, #HEX and Command Studio are the seven pinned by default. Settings has 14 pages in Workspace, Panels and System. Configure Proxmox in Settings → Connections and use Web Studio → Network → Proxmox to inspect it. Earlier HTTP Client labels remain available as command palette search aliases.

Sources: `Chrome/RailModel.swift:12-99`, `Settings/SettingsSection.swift:3-102`, `Chrome/CommandPalette.swift:236-250`.
