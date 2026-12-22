# CODEX_LMS

CODEX_LMS is an offline, hands-on course in computing, from the shell and your first program to networking, security, data, and AI engineering. Read it in a browser, work through it in a terminal, or use the native Apple app.

**v3.0.0** · **15 parts** · **129 chapters** · **914 command cards**

[Download from GitHub Releases](https://github.com/JUPiTER-JVCK/CODEX_LMS/releases)

[Wiki Home](docs/wiki/Home.md) · [Getting Started](docs/wiki/Getting-Started-and-Downloads.md) · [Curriculum Map](docs/wiki/Curriculum-and-Book-Map.md) · [Interactive Labs](docs/wiki/Learn-to-Code-and-Interactive-Labs.md) · [Field Projects](docs/wiki/Field-Projects-and-iTERMiNAL.md) · [Data, ML & AI](docs/wiki/AI-Engineering-and-Agents.md) · [Terminal App](docs/wiki/Terminal-App-and-Single-File-Bundle.md) · [Apple App](docs/wiki/Apple-App-macOS-and-iOS.md) · [Build & Testing](docs/wiki/Architecture-Build-and-Testing.md)

| Light mode | Dark mode |
| --- | --- |
| ![Working with CSV and Tabular Data in light mode](docs/screenshots/chapter-light.png) | ![Working with CSV and Tabular Data in dark mode](docs/screenshots/chapter-dark.png) |

The book includes editable Python and JavaScript examples, a simulated zsh terminal, interactive labs, and practice with automatic checks. Fonts and runtimes ship with the book. The browser and Apple editions run the embedded Python exercises offline.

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
| Foundations | 002–007 | 6 | Computers, files, addresses, problem-solving, and GitHub |
| The shell (zsh) | 008–013 | 6 | Navigation, permissions, pipes, scripts, and macOS tools |
| Learn to Code | 014–023 | 10 | Program Bit the robot in Python and JavaScript |
| Networking | 024–037 | 14 | DNS, HTTP, routing, packet capture, tunnels, and wireless |
| Python | 038–046 | 9 | Python basics, data structures, files, testing, and networking |
| Data, SQL & Machine Learning | 047–052 | 6 | CSV, SQL, data science, data mining, OpenCV, and ML |
| Web development | 053–065 | 13 | HTML, CSS, JavaScript, browser tools, Node.js, TypeScript, and React |
| Servers & Cloud | 066–068 | 3 | Server administration, cloud computing, and Terraform |
| AI Engineering & Agents | 069–072 | 4 | Model fundamentals, APIs, tools, agents, and evaluation |
| Security | 073–084 | 12 | Cryptography, certificates, blockchain, TLS, and IPsec |
| RF & Wireless Instruments | 085–094 | 10 | Radio physics, Wi-Fi adapters, firmware and drivers, software-defined radio, BLE and 802.15.4 sniffers, protocols layer by layer, and evidence-based reports |
| Ethical Hacking | 095–106 | 12 | Authorized lab work, detection, mitigation, and reporting |
| Projects | 107–124 | 18 | Wireshark, Web Studio, hardening, Field Projects, and capstones |
| Reference | 125–128 | 4 | Command references for the shell, Cisco IOS, and Wireshark, plus troubleshooting |

The [curriculum map](docs/wiki/Curriculum-and-Book-Map.md) lists every chapter and includes suggested starting points. The book's **Contents** page takes you directly to a chapter. **Command Atlas** searches the command cards, and **Practice Hub** collects exercises, checkpoints, and projects.

### What to try first

- **New to programming** · Follow Bit through variables, decisions, loops, and functions. Run the same examples in Python and JavaScript, then write your own delivery route.
- **Learning to work with data** · Follow a dataset from CSV through SQL, visualization, and a first model. Use the local Python examples for tools that need packages such as pandas or OpenCV.
- **Learning networking by doing** · Open a packet capture in the book and inspect its fields, or export it to Wireshark. The Field Projects ship with practice files and use [iTERMiNAL v7.3.3](https://github.com/JUPiTER-JVCK/iTERMiNAL/tree/v7.3.3) (`108f351`).

## Build and test

The repository's Node requirement is **20.19 or later**. CI uses Node 22 and Python 3.12.

```sh
npm ci
python3 tools/chapters.py
python3 tools/build.py
npm test
npm run tui:build
```

The source preview stays in `dist/`. Rebuild `dist/index.html` and `dist/toc.json` after changing chapters or the web engine. See [Architecture, Build & Testing](docs/wiki/Architecture-Build-and-Testing.md) for placement checks, browser tests, and the CI matrix.

## License

The project uses the [MIT License](LICENSE). The bundled Pyodide runtime uses MPL-2.0, and the bundled fonts use the SIL Open Font License 1.1.
