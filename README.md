# CODEX_LMS

CODEX_LMS is an offline, hands-on course in computing, from the shell and your first program to networking, security, data, and AI engineering. Read it in a browser, work through it in a terminal, or use the native Apple app.

**18 parts** · **209 chapters** · **914 command cards**

[Read online](https://jupiter-jvck.github.io/CODEX_LMS/) · [Download the latest release](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/latest) · [Newest builds](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases)

[Wiki Home](docs/wiki/Home.md) · [Getting Started](docs/wiki/Getting-Started-and-Downloads.md) · [Curriculum Map](docs/wiki/Curriculum-and-Book-Map.md) · [Interactive Labs](docs/wiki/Learn-to-Code-and-Interactive-Labs.md) · [Protocol & System Labs](docs/wiki/Protocol-and-System-Labs.md) · [Projects](docs/wiki/Projects.md) · [Field Projects](docs/wiki/Field-Projects-and-iTERMiNAL.md) · [Data & ML](docs/wiki/Data-SQL-ML-and-OpenCV.md) · [AI](docs/wiki/AI-Engineering-and-Agents.md) · [Terminal App](docs/wiki/Terminal-App-and-Single-File-Bundle.md) · [Apple App](docs/wiki/Apple-App-macOS-and-iOS.md) · [Build & Testing](docs/wiki/Architecture-Build-and-Testing.md)

| Light mode | Dark mode |
| --- | --- |
| ![Working with CSV and Tabular Data in light mode](docs/screenshots/chapter-light.png) | ![Working with CSV and Tabular Data in dark mode](docs/screenshots/chapter-dark.png) |

The book includes editable Python and JavaScript examples, a real SQLite engine, a simulated zsh terminal, more than 300 protocol and system labs you can step through, a small language model that was trained on the book itself, and practice with automatic checks. Most chapters open with a picture drawn from the thing they teach. Fonts and runtimes ship with the book. Everything works offline.

## Ways to run it

| If you want to… | Open or run |
| --- | --- |
| Read the book online right now | Open [jupiter-jvck.github.io/CODEX_LMS](https://jupiter-jvck.github.io/CODEX_LMS/) in your browser. |
| Read the book and run exercises in your browser | Open `CODEX_LMS.html`. The release file includes Python and works directly from disk. |
| Choose between the browser, terminal, and Mac app | Extract `CODEX_LMS-all.zip` and open `Start CODEX_LMS.command` on macOS. |
| Use the terminal reader | Run `node CODEX_LMS.html`. From a checkout, run `npm run tui:build` and then `node apps/tui/dist/codex-tui.mjs`. Press `?` for keys. |
| Use the native Mac app | Extract `CODEX_LMS-mac.zip` and open `CODEX_LMS.app`. The app supports Apple Silicon and Intel. |
| Preview a source checkout | Run `python3 -m http.server --directory dist 8765`, then open [localhost:8765](http://localhost:8765/). Use the HTTP preview for in-page Python. |

The [download guide](docs/wiki/Getting-Started-and-Downloads.md) covers checksums and the difference between the release HTML and the source preview. The [Apple app guide](docs/wiki/Apple-App-macOS-and-iOS.md) covers Xcode builds for iPhone and iPad.

## The book at a glance

| Part | Chapters | Count | Focus |
| --- | --- | ---: | --- |
| Start here | 000–001 | 2 | The practice loop, the map of the book, and a Mac set up as a lab |
| Computers and the Command Line | 002–008 | 7 | How a computer stores and runs a command, then files, pipes, text tools, zsh scripts, and macOS processes |
| Programming | 009–028 | 20 | Bit the robot in Python and JavaScript, problem solving, Git and GitHub, then Python from values to classes |
| Data Representation and Algorithms | 029–036 | 8 | Data structures, eight recurring algorithms, sound, pictures, video, a reference of 135 file formats, and codes that shorten or repair data |
| Hardware and Operating Systems | 037–044 | 8 | A processor built from one kind of switch, the physical parts of a computer, screens, HDMI, circuits, and the operating system that shares the machine |
| Networking | 045–062 | 18 | Addresses, ports, TCP, DNS, HTTP and TLS, HTTP/2 and QUIC, streaming, packet capture, Wireshark, Nmap, SSH, VPNs, routing, troubleshooting, and Python sockets |
| Databases and Data Analysis | 063–071 | 9 | CSV, SQL on SQLite in the page, pages and indexes, transactions, exploratory analysis, statistics, data mining, and streams |
| Web Development | 072–087 | 16 | HTML, CSS, JavaScript including data and promises, browser tools, the DOM, cookies, XML, Node.js servers, web APIs, TypeScript, and React |
| Servers and Cloud | 088–097 | 10 | A service on your Mac, containers and Kubernetes, cloud, Terraform and OpenTofu, distributed systems, and reliability |
| Machine Learning | 098–104 | 7 | Honest scores, then linear models, trees, clustering, OpenCV, and a neural network written from scratch |
| AI Engineering | 105–118 | 14 | A tiny predictor, a transformer, training, inference, images, APIs, context, retrieval, agents, MCP, evaluation, and attack and defence |
| Cryptography | 119–131 | 13 | Classical ciphers, hashes, encryption, signatures, certificates, TLS, IPsec, private messages, post-quantum methods, and blockchain |
| Defensive Security | 132–145 | 14 | Threat modelling, network protection, authentication, authorisation, browsers, memory, sandboxes, supply chains, strange files, detection, and hardening |
| Wireless and Radio | 146–159 | 14 | Radio physics, software-defined radio, Wi-Fi adapters and captures, Bluetooth, Zigbee, Thread, Matter, LoRa, the nRF dongle, testing, and a wireless report |
| Ethical Hacking | 160–169 | 10 | Rules and a lab of your own, then OSINT, DNS, reconnaissance, physical access, SSH, spoofing, web attacks, privilege, and the report |
| Field Projects (iTERMiNAL) | 170–185 | 16 | How the projects work, Web Studio in two chapters, and thirteen investigations that end in a one-page report |
| Build Projects and Capstones | 186–203 | 18 | A project map, fourteen build projects with tested code, two capstones, and Where to Go From Here |
| Reference | 204–208 | 5 | Cheat sheets, Cisco IOS, Wireshark filters, 129 file-format posters, and common Mac errors with their fixes |

The [curriculum map](docs/wiki/Curriculum-and-Book-Map.md) lists every chapter and includes suggested starting points. The book's **Contents** page takes you directly to a chapter. **Command Atlas** searches the command cards, and **Practice Hub** collects exercises, checkpoints, and projects.

### What to try first

- **Exploring file formats** · Open a sample in File Reference (`#file-reference`) and step through its bytes.
- **New to programming** · After the shell chapters, open Meet Bit: Your First Program (`#code-hello`). Follow Bit through variables, decisions, loops, and functions, run the same examples in Python and JavaScript, then finish Bit’s delivery run (`#code-capstone`).
- **Learning to work with data** · Write SQL against real tables in the page (`#sql-analytics`), look at a test ten times and watch the false alarms multiply (`#stats`), then train three neurons on a ring until they draw a triangle (`#ml-neural`).
- **Curious about AI** · Open a transformer and read its attention (`#ai-transformer`), then watch a stranger’s mail fool an assistant and switch the defences on (`#ai-security`).
- **Learning by building** · Open Projects: Find Yours (`#pr-map`), set how much time you have, and take a build project whose code and tests are already in the book.
- **Learning networking by doing** · Open a capture in Packet Capture with tcpdump (`#capture`) and read one line field by field, or continue in Wireshark Packet Analysis (`#wireshark`). The Field Projects ship with practice files and use [iTERMiNAL v7.3.3](https://github.com/JUPiTER-JVCK/iTERMiNAL/tree/v7.3.3) (`108f351`).

## Build and test

To read the book, download `CODEX_LMS.html` from the [latest release](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/latest).

| Folders | What they hold |
| --- | --- |
| `chapters/` and `data/` | Chapter sources and book data |
| `src/` | Web reader design and interactive labs |
| `packages/` | Parsers, patterns and lab components |
| `labs/` and `docker/` | Files for readers |
| `dist/` | Built book checked by CI |
| `apps/` and `apple/` | Terminal, Mac and iOS readers |
| `tools/` and `test/` | Build tools and tests |
| `docs/` | Wiki, style guide and plans |

The repository's Node requirement is **20.19 or later**. CI uses Node 22 and Python 3.12.

```sh
npm ci
python3 tools/chapters.py
python3 tools/build.py
python3 tools/sync_docs.py
npm test
npm run tui:build
```

The source preview stays in `dist/`. Rebuild `dist/index.html` and `dist/toc.json` after changing chapters or the web engine; `tools/sync_docs.py` then brings the tables in this file and in the wiki up to date. See [Architecture, Build & Testing](docs/wiki/Architecture-Build-and-Testing.md) for placement checks, browser tests, and the CI matrix.

## License

The project uses the [MIT License](LICENSE). The bundled Pyodide runtime uses MPL-2.0, and the bundled fonts use the SIL Open Font License 1.1. The ImHex patterns are GPL-2.0 unless a file names another licence. The MIT licence does not cover these patterns. [NOTICE](NOTICE.md) lists bundled third-party work, including the ImHex patterns, Apex labs, File Anatomy parsers, corkami file-format posters, sql.js and several data sets.
