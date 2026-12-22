# CODEX_LMS

CODEX_LMS is an offline, hands-on course in computing, from the shell and your first program to networking, security, data, and AI engineering. Read it in a browser, work through it in a terminal, or use the native Apple app.

**15 parts** · **187 chapters** · **916 command cards**

[Download the latest release](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases/latest) · [Newest builds](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases)

[Wiki Home](docs/wiki/Home.md) · [Getting Started](docs/wiki/Getting-Started-and-Downloads.md) · [Curriculum Map](docs/wiki/Curriculum-and-Book-Map.md) · [Interactive Labs](docs/wiki/Learn-to-Code-and-Interactive-Labs.md) · [Protocol & System Labs](docs/wiki/Protocol-and-System-Labs.md) · [Projects](docs/wiki/Projects.md) · [Field Projects](docs/wiki/Field-Projects-and-iTERMiNAL.md) · [Data & ML](docs/wiki/Data-SQL-ML-and-OpenCV.md) · [AI](docs/wiki/AI-Engineering-and-Agents.md) · [Terminal App](docs/wiki/Terminal-App-and-Single-File-Bundle.md) · [Apple App](docs/wiki/Apple-App-macOS-and-iOS.md) · [Build & Testing](docs/wiki/Architecture-Build-and-Testing.md)

| Light mode | Dark mode |
| --- | --- |
| ![Working with CSV and Tabular Data in light mode](docs/screenshots/chapter-light.png) | ![Working with CSV and Tabular Data in dark mode](docs/screenshots/chapter-dark.png) |

The book includes editable Python and JavaScript examples, a real SQLite engine, a simulated zsh terminal, more than 300 protocol and system labs you can step through, a small language model that was trained on the book itself, and practice with automatic checks. Every chapter opens with something to look at, drawn from the thing it teaches. Fonts and runtimes ship with the book. Everything works offline.

## Ways to run it

| If you want to… | Open or run |
| --- | --- |
| Read the book and run exercises in your browser | Open `CODEX_LMS.html`. The release file includes Python and works directly from disk. |
| Choose between the browser, terminal, and Mac app | Extract `CODEX_LMS-all.zip` and open `Start CODEX_LMS.command` on macOS. |
| Use the terminal reader | Run `node CODEX_LMS.html`. From a checkout, run `npm run tui:build` and then `node apps/tui/dist/codex-tui.mjs`. Press `?` for keys. |
| Use the native Mac app | Extract `CODEX_LMS-mac.zip` and open `CODEX_LMS.app`. The app supports Apple Silicon and Intel. |
| Preview a source checkout | Run `python3 -m http.server --directory dist 8765`, then open [localhost:8765](http://localhost:8765/). Use the HTTP preview for in-page Python. |

The [download guide](docs/wiki/Getting-Started-and-Downloads.md) covers checksums and the difference between the release HTML and the source preview. The [Apple app guide](docs/wiki/Apple-App-macOS-and-iOS.md) covers Xcode builds for iPhone and iPad.

## The book at a glance

| Part | Chapters | Count | Focus |
| --- | --- | ---: | --- |
| Start here | 000–001 | 2 | Course orientation and lab setup |
| Foundations | 002–009 | 8 | A computer from the first switch up, files, codes, networks, addresses, problem-solving, and GitHub |
| The shell (zsh) | 010–015 | 6 | Navigation, permissions, pipes, scripts, and macOS tools |
| Learn to Code | 016–025 | 10 | Program Bit the robot in Python and JavaScript |
| Networking | 026–044 | 19 | DNS, HTTP, TCP, QUIC, routing, packet capture, Wireshark, Nmap, SSH, VPNs, and wireless |
| Python | 045–055 | 11 | Python basics, files, testing, data structures, algorithms, and networking |
| Data, SQL & Machine Learning | 056–070 | 15 | CSV, SQL on a real engine in the page, the inside of a database, statistics, data mining, streams, models from scratch, and OpenCV |
| Web development | 071–084 | 14 | HTML, CSS, JavaScript, browser tools, cookies, Node.js, Web Studio, TypeScript, and React |
| Servers & Cloud | 085–091 | 7 | Servers, the inside of an operating system, cloud, containers and Kubernetes, Terraform, distributed systems, and reliability |
| AI Engineering & Agents | 092–104 | 13 | Transformers, inference, APIs, context, retrieval, agents, MCP, evaluation, attack and defence, training, and images |
| Security | 105–127 | 23 | Cryptography up to post-quantum, network protection, threat modelling, identity, browsers, memory, sandboxes, supply chains, strange files, detection, and hardening |
| RF & Wireless Instruments | 128–137 | 10 | Radio physics, Wi-Fi adapters, firmware and drivers, software-defined radio, BLE and 802.15.4 sniffers, protocols layer by layer, and evidence-based reports |
| Ethical Hacking | 138–149 | 12 | Authorized lab work, detection, mitigation, and reporting |
| Projects | 150–181 | 32 | Fourteen build projects with tested code, thirteen Field Projects, and two capstones |
| Reference | 182–186 | 5 | Cheat sheets from the shell to SQL, servers, certificates, and AI; references for Cisco IOS and Wireshark; a gallery of file-format posters; and troubleshooting |

The [curriculum map](docs/wiki/Curriculum-and-Book-Map.md) lists every chapter and includes suggested starting points. The book's **Contents** page takes you directly to a chapter. **Command Atlas** searches the command cards, and **Practice Hub** collects exercises, checkpoints, and projects.

### What to try first

- **New to programming** · Follow Bit through variables, decisions, loops, and functions. Run the same examples in Python and JavaScript, then write your own delivery route.
- **Learning to work with data** · Write SQL against real tables in the page (`#sql-analytics`), watch chance at work (`#stats`), and train a network that draws its own boundary (`#ml-neural`).
- **Curious about AI** · Open a transformer and read its attention (`#ai-transformer`), then try to talk an assistant into a mistake and stop it (`#ai-security`).
- **Learning by building** · Open the project map (`#pr-map`), say how much time you have, and take a tested starting point home.
- **Learning networking by doing** · Open a packet capture in the book and inspect its fields, or export it to Wireshark. The Field Projects ship with practice files and use [iTERMiNAL v7.3.3](https://github.com/JUPiTER-JVCK/iTERMiNAL/tree/v7.3.3) (`108f351`).

## Build and test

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

The project uses the [MIT License](LICENSE). The bundled Pyodide runtime uses MPL-2.0, and the bundled fonts use the SIL Open Font License 1.1. [NOTICE](NOTICE.md) lists the work of others that is part of the book: the Apex labs, the corkami file-format posters, sql.js and several data sets.
