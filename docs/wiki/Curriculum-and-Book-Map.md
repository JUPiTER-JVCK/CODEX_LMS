# Curriculum and Book Map

The book has 18 parts and 192 chapters. Numbers follow the reading order. The routes in the tables use stable chapter IDs.

To open a chapter, choose it from **Contents** or add its route to the browser address. For example, add `#csv` to the URL for the book. In the Apple and terminal readers, search for the chapter title.

## Suggested reading paths

- **First time at the terminal** · Start with Welcome (`#welcome`), then Setting Up Your Lab (`#setup`), then Computers and the Command Line from How Computers Work (`#computers`).
- **First time writing code** · After the shell part, start with Meet Bit: Your First Program (`#code-hello`) and follow Programming through Classes and Idiomatic Python (`#py-oop`). JavaScript comes later, in Web Development, from JavaScript Fundamentals (`#js-basics`).
- **Working with data** · Start with Working with CSV and Tabular Data (`#csv`) and follow Databases and Data Analysis, then Machine Learning from Machine Learning Fundamentals (`#ml`).
- **Building with AI** · Follow AI Engineering from AI Foundations (`#ai-foundations`). To understand a model, take Inside a Transformer (`#ai-transformer`), Training and Fine-Tuning (`#ai-train`) and Running Models (`#ai-inference`). To use models, continue with `#ai-apis`, `#ai-context`, `#ai-rag` and `#ai-agents`.
- **Learning by building** · Field Projects (`#itp-intro`) ask you to investigate. Build projects start at Projects: Find Yours (`#pr-map`). Each build project names the chapters it needs.
- **Practising networking and security** · Work through Networking, then Cryptography from Cryptography Foundations (`#crypto`), then Defensive Security from Threat Modelling (`#sec-threat`). Wireless chapters that need cryptography are also listed under Networking after that part. Ethical Hacking starts at Rules, Law and Your Lab (`#hack-rules`). Field Projects (`#itp-intro`) are the investigations.
- **Working with radio hardware** · Follow Wireless and Radio from Radio from the Ground Up (`#rf-physics`). Wi-Fi (`#wifi`) comes after the radio and SDR chapters. The exercises use supplied files, so no adapter or receiver is needed.

## Start here

| No. | Chapter | Route |
| ---: | --- | --- |
| 000 | Welcome | `#welcome` |
| 001 | Setting Up Your Lab | `#setup` |

## Computers and the Command Line

| No. | Chapter | Route |
| ---: | --- | --- |
| 002 | How Computers Work | `#computers` |
| 003 | zsh Fundamentals | `#zsh-basics` |
| 004 | Files, Folders & Permissions | `#files` |
| 005 | Streams, Redirection & Pipes | `#pipes` |
| 006 | The Text-Processing Toolkit | `#text` |
| 007 | Shell Scripting in zsh | `#scripting` |
| 008 | System, Processes & macOS Tools | `#system` |

Also listed here, Projects: B01: A Backup You Have Tested (`#pr-backup`).

## Programming

| No. | Chapter | Route |
| ---: | --- | --- |
| 009 | Meet Bit: Your First Program | `#code-hello` |
| 010 | Variables and Values | `#code-vars` |
| 011 | Decisions | `#code-decide` |
| 012 | Loops | `#code-loops` |
| 013 | Functions | `#code-funcs` |
| 014 | Lists | `#code-lists` |
| 015 | Dictionaries | `#code-dicts` |
| 016 | Errors and Debugging | `#code-debug` |
| 017 | Objects and Classes | `#code-objects` |
| 018 | Capstone: Bit’s Delivery Run | `#code-capstone` |
| 019 | Thinking Like a Programmer | `#thinking` |
| 020 | Git and GitHub | `#github` |
| 021 | Getting Started with Python | `#py-start` |
| 022 | Python Basics | `#py-basics` |
| 023 | Python Control Flow | `#py-flow` |
| 024 | Python Data Structures | `#py-data` |
| 025 | Files and Regular Expressions | `#py-files` |
| 026 | Errors, Debugging & Testing | `#py-errors` |
| 027 | Modules and Packages | `#py-modules` |
| 028 | Classes and Idiomatic Python | `#py-oop` |

## Data Representation and Algorithms

| No. | Chapter | Route |
| ---: | --- | --- |
| 029 | Data Structures: Shape Decides Speed | `#structures` |
| 030 | Algorithms: Eight Ideas That Keep Coming Back | `#algorithms` |
| 031 | File Formats | `#formats` |
| 032 | Codes: Shorter, Safer, Repairable | `#codes` |

Also listed here, Projects: P01: What Is Really on This USB Stick? (`#itp-magic`), B04: A Search Engine for Your Notes (`#pr-search`), B12: Draw a File (`#pr-poster`).

## Hardware and Operating Systems

| No. | Chapter | Route |
| ---: | --- | --- |
| 033 | Inside the Machine: From One Switch to a Program | `#machine` |
| 034 | Hardware | `#hardware` |
| 035 | Inside the Operating System | `#os-internals` |
| 036 | C and Memory: Addresses You Must Honour | `#c-memory` |

## Networking

| No. | Chapter | Route |
| ---: | --- | --- |
| 037 | How Networks Work | `#networks` |
| 038 | Addressing & Subnetting | `#addressing` |
| 039 | See Your Own Network | `#net-local` |
| 040 | Reachability, Latency & Path | `#net-reach` |
| 041 | Ports and Sockets | `#ports` |
| 042 | TCP: Reliable on an Unreliable Network | `#tcp` |
| 043 | DNS | `#dns` |
| 044 | HTTP and TLS | `#http` |
| 045 | HTTP/2, QUIC and HTTP/3 | `#webproto` |
| 046 | Packet Capture with tcpdump | `#capture` |
| 047 | Wireshark Packet Analysis | `#wireshark` |
| 048 | Scanning with Nmap | `#nmap` |
| 049 | Remote Access with SSH | `#ssh` |
| 050 | VPNs and Tunnels | `#vpn` |
| 051 | Switching and Routing: How Packets Find the Way | `#routing` |
| 052 | Troubleshooting a Network | `#troubleshoot` |
| 053 | Python for Networking | `#py-net` |

Also listed here, Wireless (after Cryptography): Wi-Fi: 802.11 and Its Security (`#wifi`), Bluetooth and Bluetooth Low Energy (`#ble`), Zigbee, Thread and Matter (`#lowpower`), LoRa and LoRaWAN (`#lora`).

Also listed here, Projects: P03: What Happened on the Wire? (`#itp-pcap`), P07: How Do I Reach the Machine I Cannot Reach? (`#itp-tunnels`), B03: A DNS Server That Says No (`#pr-dns`), Capstone: netkit (`#capstone`).

## Databases and Data Analysis

| No. | Chapter | Route |
| ---: | --- | --- |
| 054 | Working with CSV and Tabular Data | `#csv` |
| 055 | SQL and Relational Databases | `#sql` |
| 056 | SQL for Analysis: Joins, Windows and Time | `#sql-analytics` |
| 057 | Inside a Database: Pages, Indexes and Plans | `#db-engine` |
| 058 | Transactions, Locks and Recovery | `#db-tx` |
| 059 | Data Science and Exploratory Analysis | `#datascience` |
| 060 | Probability and Statistics You Can Watch | `#stats` |
| 061 | Data Mining and Pattern Discovery | `#datamining` |
| 062 | Streams and Sketches: Too Much to Keep | `#data-stream` |

Also listed here, Projects: P12: What Does This Phone Still Remember? (`#itp-phone`), B05: One Question, Real Data (`#pr-climate`), B06: A Database That Survives the Plug (`#pr-kv`).

## Web Development

| No. | Chapter | Route |
| ---: | --- | --- |
| 063 | How the Web Works | `#web-intro` |
| 064 | HTML | `#html` |
| 065 | CSS | `#css` |
| 066 | JavaScript Fundamentals | `#js-basics` |
| 067 | JavaScript Data: Arrays, Objects and JSON | `#js-data` |
| 068 | JavaScript in Depth | `#js-deeper` |
| 069 | Asynchronous JavaScript: Promises and fetch | `#js-async` |
| 070 | Browser DevTools | `#devtools` |
| 071 | The DOM | `#dom` |
| 072 | Cookies, Tracking and Privacy | `#cookies` |
| 073 | XML and Friends | `#xml` |
| 074 | Node.js Fundamentals | `#node` |
| 075 | Building Servers with Node | `#node-servers` |
| 076 | Web APIs | `#apis` |
| 077 | TypeScript: Types, Narrowing & Contracts | `#typescript` |
| 078 | React and JSX: Components, State & Effects | `#react` |

Also listed here, Projects: P08: Make the Terminal Do the Boring Part (`#itp-api`), P09: Get the Data Out of the Page (`#itp-extract`), B02: A Game in the Browser (`#pr-game`), B13: Chat from Scratch (`#pr-chat`), Capstone: a LAN Dashboard (`#web-capstone`).

## Servers and Cloud

| No. | Chapter | Route |
| ---: | --- | --- |
| 079 | Server Basics | `#servers` |
| 080 | Containers and Kubernetes from the Inside | `#containers` |
| 081 | Cloud Computing | `#cloud` |
| 082 | Terraform and OpenTofu: Infrastructure as Code | `#terraform` |
| 083 | Distributed Systems: Agreeing Without a Clock | `#distributed` |
| 084 | Reliability: Keep Small Problems Small | `#reliability` |

Also listed here, Projects: P13: Why Is This Page So Slow? (`#itp-slow`), B09: Watch Your Own Systems (`#pr-watch`), B14: Ship It (`#pr-ship`).

## Machine Learning

| No. | Chapter | Route |
| ---: | --- | --- |
| 085 | Machine Learning Fundamentals | `#ml` |
| 086 | Maths for Machine Learning: Vectors, Matrices and Gradients | `#ml-maths` |
| 087 | Linear Models from Scratch | `#ml-linear` |
| 088 | Trees, Forests and Boosting | `#ml-trees` |
| 089 | Clusters, Components and Links | `#ml-unsup` |
| 090 | Computer Vision with OpenCV | `#opencv` |
| 091 | Neural Networks from Scratch | `#ml-neural` |

Also listed here, Projects: B07: Teach a Page to Read Digits (`#pr-digits`).

## AI Engineering

| No. | Chapter | Route |
| ---: | --- | --- |
| 092 | AI Foundations: Models, Tokens and Weights | `#ai-foundations` |
| 093 | Inside a Transformer | `#ai-transformer` |
| 094 | Training and Fine-Tuning | `#ai-train` |
| 095 | Running Models: Memory, Speed and Cost | `#ai-inference` |
| 096 | Images from Noise: Diffusion and Vision | `#ai-images` |
| 097 | AI APIs: Requests, Streams and Gateways | `#ai-apis` |
| 098 | Prompts, Structured Output and Context | `#ai-context` |
| 099 | Retrieval: Answer from Your Own Documents | `#ai-rag` |
| 100 | AI Agents: Loops, Tools, Memory and Policy | `#ai-agents` |
| 101 | MCP: Give a Model Your Tools | `#ai-mcp` |
| 102 | AI Systems: Runtimes, Harnesses and Traces | `#ai-systems` |
| 103 | Evaluating AI: Is It Good, Is It Better? | `#ai-evals` |
| 104 | Attacking and Defending AI Systems | `#ai-security` |

Also listed here, Projects: B08: An Assistant on a Leash (`#pr-agent`).

## Cryptography

| No. | Chapter | Route |
| ---: | --- | --- |
| 105 | Cryptography Foundations | `#crypto` |
| 106 | Classical Ciphers | `#crypto-classical` |
| 107 | Hashing and MACs | `#crypto-hashing` |
| 108 | Hash Collisions | `#crypto-collisions` |
| 109 | Symmetric Encryption | `#crypto-symmetric` |
| 110 | Asymmetric Cryptography | `#crypto-asymmetric` |
| 111 | Digital Signatures | `#crypto-signatures` |
| 112 | Digital Certificates and PKI | `#crypto-pki` |
| 113 | TLS: Encryption in Transit | `#tls` |
| 114 | IPsec in Depth | `#ipsec` |
| 115 | Private Messages and Hidden Paths | `#sec-privacy` |
| 116 | Modern Cryptography: Post-Quantum, Shares and Proofs | `#crypto-modern` |
| 117 | Blockchain | `#blockchain` |

Also listed here, Projects: P02: Why Does This HTTPS Connection Fail? (`#itp-cert`), B10: Two Services That Trust Nobody (`#pr-ca`).

## Defensive Security

| No. | Chapter | Route |
| ---: | --- | --- |
| 118 | Threat Modelling: Think Before You Build | `#sec-threat` |
| 119 | Network Security Fundamentals | `#netsec` |
| 120 | Authentication: Passwords, Passkeys and Tickets | `#sec-identity` |
| 121 | Authorisation and Sessions | `#sec-access` |
| 122 | The Browser’s Defences | `#sec-web` |
| 123 | Memory Safety: Thirty-Eight Years of One Bug | `#sec-memory` |
| 124 | Sandboxes: Make a Break-In Boring | `#sec-sandbox` |
| 125 | The Software Supply Chain | `#sec-supply` |
| 126 | Strange Files: Polyglots, Mocks and Bombs | `#sec-files` |
| 127 | Detection: Notice in Time | `#sec-detect` |
| 128 | Defending Your Mac and Servers | `#defend` |

Also listed here, Projects: P04: What Will This Program Load and Do? (`#itp-binary`), P06: What Is Listening, and Who Can Reach It? (`#itp-inventory`), P11: Who Changed This Website, and What? (`#itp-site`), B11: A Detective’s Desk (`#pr-siem`).

## Wireless and Radio

| No. | Chapter | Route |
| ---: | --- | --- |
| 129 | Radio from the Ground Up: Waves, Decibels and Link Budgets | `#rf-physics` |
| 130 | SDR Fundamentals: RTL-SDR V3 and IQ Samples | `#sdr-basics` |
| 131 | Signals and Line Codes: From Samples to Bits | `#sdr-signals` |
| 132 | RF Decoding and Spectrum Measurements | `#sdr-decode` |
| 133 | Wi-Fi: 802.11 and Its Security | `#wifi` |
| 134 | Know Your Wi-Fi Adapter: Alfa AWUS036AXML | `#rfdev-alfa` |
| 135 | Firmware, Drivers and the Kernel: From USB Plug to Packet | `#rfdev-stack` |
| 136 | Capture, Monitor Mode and Injection: Capabilities and Limits | `#rfdev-wifimon` |
| 137 | Bluetooth and Bluetooth Low Energy | `#ble` |
| 138 | Zigbee, Thread and Matter | `#lowpower` |
| 139 | LoRa and LoRaWAN | `#lora` |
| 140 | Firmware on the nRF52840 Dongle: Flash, Boot and Sniff | `#rfdev-nrf` |
| 141 | Testing Wireless Security | `#wltest` |
| 142 | RF Capstone: Scope, Evidence and a Wireless Report | `#rf-capstone` |

## Ethical Hacking

| No. | Chapter | Route |
| ---: | --- | --- |
| 143 | Rules, Law and Your Lab | `#hack-rules` |
| 144 | OSINT and Passive Reconnaissance | `#hack-osint` |
| 145 | DNS Through an Attacker's Eyes | `#hack-dns` |
| 146 | Active Reconnaissance | `#hack-enum` |
| 147 | Physical and Local Access | `#hack-physical` |
| 148 | SSH, Attack, Pivot, Defend | `#hack-ssh` |
| 149 | Spoofing and Man-in-the-Middle | `#hack-spoof` |
| 150 | Web and API Attacks | `#hack-web` |
| 151 | Privilege Escalation: Machines, Containers and Cloud | `#hack-priv` |
| 152 | Defence and Reporting | `#hack-blue` |

Also listed here, Wireless: Capture, Monitor Mode and Injection: Capabilities and Limits (`#rfdev-wifimon`), Testing Wireless Security (`#wltest`).

Also listed here, Projects: P05: What Does This Phishing Kit Hide? (`#itp-decode`), P10: Something Is Wrong on This Machine (`#itp-triage`).

## Field Projects (iTERMiNAL)

| No. | Chapter | Route |
| ---: | --- | --- |
| 153 | Field Projects: How They Work | `#itp-intro` |
| 154 | Web Studio: Requests | `#httpclient` |
| 155 | Web Studio: Extract, Site Explorer and Host Lookup | `#httpclient-explore` |
| 156 | P01: What Is Really on This USB Stick? | `#itp-magic` |
| 157 | P02: Why Does This HTTPS Connection Fail? | `#itp-cert` |
| 158 | P03: What Happened on the Wire? | `#itp-pcap` |
| 159 | P04: What Will This Program Load and Do? | `#itp-binary` |
| 160 | P05: What Does This Phishing Kit Hide? | `#itp-decode` |
| 161 | P06: What Is Listening, and Who Can Reach It? | `#itp-inventory` |
| 162 | P07: How Do I Reach the Machine I Cannot Reach? | `#itp-tunnels` |
| 163 | P08: Make the Terminal Do the Boring Part | `#itp-api` |
| 164 | P09: Get the Data Out of the Page | `#itp-extract` |
| 165 | P10: Something Is Wrong on This Machine | `#itp-triage` |
| 166 | P11: Who Changed This Website, and What? | `#itp-site` |
| 167 | P12: What Does This Phone Still Remember? | `#itp-phone` |
| 168 | P13: Why Is This Page So Slow? | `#itp-slow` |

## Build Projects and Capstones

| No. | Chapter | Route |
| ---: | --- | --- |
| 169 | Projects: Find Yours | `#pr-map` |
| 170 | B01: A Backup You Have Tested | `#pr-backup` |
| 171 | B02: A Game in the Browser | `#pr-game` |
| 172 | B03: A DNS Server That Says No | `#pr-dns` |
| 173 | B04: A Search Engine for Your Notes | `#pr-search` |
| 174 | B05: One Question, Real Data | `#pr-climate` |
| 175 | B06: A Database That Survives the Plug | `#pr-kv` |
| 176 | B07: Teach a Page to Read Digits | `#pr-digits` |
| 177 | B08: An Assistant on a Leash | `#pr-agent` |
| 178 | B09: Watch Your Own Systems | `#pr-watch` |
| 179 | B10: Two Services That Trust Nobody | `#pr-ca` |
| 180 | B11: A Detective’s Desk | `#pr-siem` |
| 181 | B12: Draw a File | `#pr-poster` |
| 182 | B13: Chat from Scratch | `#pr-chat` |
| 183 | B14: Ship It | `#pr-ship` |
| 184 | Capstone: netkit | `#capstone` |
| 185 | Capstone: a LAN Dashboard | `#web-capstone` |
| 186 | Where to Go From Here | `#next` |

## Reference

| No. | Chapter | Route |
| ---: | --- | --- |
| 187 | Cheat Sheets | `#cheats` |
| 188 | Cisco IOS Cheat Sheet | `#cisco` |
| 189 | Wireshark Cheat Sheet | `#wireshark-ref` |
| 190 | Poster Gallery: File Formats | `#posters` |
| 191 | Common Mac Errors and Fixes | `#fixes` |
