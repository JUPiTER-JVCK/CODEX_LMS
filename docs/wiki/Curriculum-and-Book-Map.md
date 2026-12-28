# Curriculum and Book Map

The book has 18 parts and 206 chapters. Numbers follow the reading order. The routes in the tables use stable chapter IDs.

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
| 033 | Sound: From Air to Numbers | `#sound` |
| 034 | Digital Images: From Light to Numbers | `#images` |

Also listed here, Projects: P01: What Is Really on This USB Stick? (`#itp-magic`), B04: A Search Engine for Your Notes (`#pr-search`), B12: Draw a File (`#pr-poster`).

## Hardware and Operating Systems

| No. | Chapter | Route |
| ---: | --- | --- |
| 035 | Inside the Machine: From One Switch to a Program | `#machine` |
| 036 | Hardware | `#hardware` |
| 037 | Screens and Touch | `#screens` |
| 038 | TV and HDMI | `#hdmi` |
| 039 | Embedded Hardware: What the Pins Say | `#hw-embedded` |
| 040 | Circuits: What Moves the Current | `#circuits` |
| 041 | Inside the Operating System | `#os-internals` |
| 042 | C and Memory: Addresses You Must Honour | `#c-memory` |

## Networking

| No. | Chapter | Route |
| ---: | --- | --- |
| 043 | How Networks Work | `#networks` |
| 044 | Addressing & Subnetting | `#addressing` |
| 045 | See Your Own Network | `#net-local` |
| 046 | Reachability, Latency & Path | `#net-reach` |
| 047 | Ports and Sockets | `#ports` |
| 048 | TCP: Reliable on an Unreliable Network | `#tcp` |
| 049 | DNS | `#dns` |
| 050 | HTTP and TLS | `#http` |
| 051 | HTTP/2, QUIC and HTTP/3 | `#webproto` |
| 052 | Packet Capture with tcpdump | `#capture` |
| 053 | Wireshark Packet Analysis | `#wireshark` |
| 054 | Scanning with Nmap | `#nmap` |
| 055 | Remote Access with SSH | `#ssh` |
| 056 | VPNs and Tunnels | `#vpn` |
| 057 | Switching and Routing: How Packets Find the Way | `#routing` |
| 058 | Troubleshooting a Network | `#troubleshoot` |
| 059 | Python for Networking | `#py-net` |

Also listed here, Wireless (after Cryptography): Wi-Fi: 802.11 and Its Security (`#wifi`), Bluetooth and Bluetooth Low Energy (`#ble`), Zigbee, Thread and Matter (`#lowpower`), LoRa and LoRaWAN (`#lora`).

Also listed here, Projects: P03: What Happened on the Wire? (`#itp-pcap`), P07: How Do I Reach the Machine I Cannot Reach? (`#itp-tunnels`), B03: A DNS Server That Says No (`#pr-dns`), Capstone: netkit (`#capstone`).

## Databases and Data Analysis

| No. | Chapter | Route |
| ---: | --- | --- |
| 060 | Working with CSV and Tabular Data | `#csv` |
| 061 | SQL and Relational Databases | `#sql` |
| 062 | SQL for Analysis: Joins, Windows and Time | `#sql-analytics` |
| 063 | Inside a Database: Pages, Indexes and Plans | `#db-engine` |
| 064 | Transactions, Locks and Recovery | `#db-tx` |
| 065 | Data Science and Exploratory Analysis | `#datascience` |
| 066 | Probability and Statistics You Can Watch | `#stats` |
| 067 | Data Mining and Pattern Discovery | `#datamining` |
| 068 | Streams and Sketches: Too Much to Keep | `#data-stream` |

Also listed here, Projects: P12: What Does This Phone Still Remember? (`#itp-phone`), B05: One Question, Real Data (`#pr-climate`), B06: A Database That Survives the Plug (`#pr-kv`).

## Web Development

| No. | Chapter | Route |
| ---: | --- | --- |
| 069 | How the Web Works | `#web-intro` |
| 070 | HTML | `#html` |
| 071 | CSS | `#css` |
| 072 | JavaScript Fundamentals | `#js-basics` |
| 073 | JavaScript Data: Arrays, Objects and JSON | `#js-data` |
| 074 | JavaScript in Depth | `#js-deeper` |
| 075 | Asynchronous JavaScript: Promises and fetch | `#js-async` |
| 076 | Browser DevTools | `#devtools` |
| 077 | The DOM | `#dom` |
| 078 | Cookies, Tracking and Privacy | `#cookies` |
| 079 | XML and Friends | `#xml` |
| 080 | Node.js Fundamentals | `#node` |
| 081 | Building Servers with Node | `#node-servers` |
| 082 | Web APIs | `#apis` |
| 083 | TypeScript: Types, Narrowing & Contracts | `#typescript` |
| 084 | React and JSX: Components, State & Effects | `#react` |

Also listed here, Projects: P08: Make the Terminal Do the Boring Part (`#itp-api`), P09: Get the Data Out of the Page (`#itp-extract`), B02: A Game in the Browser (`#pr-game`), B13: Chat from Scratch (`#pr-chat`), Capstone: a LAN Dashboard (`#web-capstone`).

## Servers and Cloud

| No. | Chapter | Route |
| ---: | --- | --- |
| 085 | Server Basics | `#servers` |
| 086 | Containers and Kubernetes from the Inside | `#containers` |
| 087 | Docker in Depth | `#docker` |
| 088 | Cloud Computing | `#cloud` |
| 089 | AWS | `#aws` |
| 090 | Google Cloud | `#gcp` |
| 091 | Cloudflare | `#cloudflare` |
| 092 | Terraform and OpenTofu: Infrastructure as Code | `#terraform` |
| 093 | Distributed Systems: Agreeing Without a Clock | `#distributed` |
| 094 | Reliability: Keep Small Problems Small | `#reliability` |

Also listed here, Projects: P13: Why Is This Page So Slow? (`#itp-slow`), B09: Watch Your Own Systems (`#pr-watch`), B14: Ship It (`#pr-ship`).

## Machine Learning

| No. | Chapter | Route |
| ---: | --- | --- |
| 095 | Machine Learning Fundamentals | `#ml` |
| 096 | Maths for Machine Learning: Vectors, Matrices and Gradients | `#ml-maths` |
| 097 | Linear Models from Scratch | `#ml-linear` |
| 098 | Trees, Forests and Boosting | `#ml-trees` |
| 099 | Clusters, Components and Links | `#ml-unsup` |
| 100 | Computer Vision with OpenCV | `#opencv` |
| 101 | Neural Networks from Scratch | `#ml-neural` |

Also listed here, Projects: B07: Teach a Page to Read Digits (`#pr-digits`).

## AI Engineering

| No. | Chapter | Route |
| ---: | --- | --- |
| 102 | AI Foundations: Models, Tokens and Weights | `#ai-foundations` |
| 103 | Inside a Transformer | `#ai-transformer` |
| 104 | Training and Fine-Tuning | `#ai-train` |
| 105 | Running Models: Memory, Speed and Cost | `#ai-inference` |
| 106 | Images from Noise: Diffusion and Vision | `#ai-images` |
| 107 | AI APIs: Requests, Streams and Gateways | `#ai-apis` |
| 108 | Prompts, Structured Output and Context | `#ai-context` |
| 109 | Retrieval: Answer from Your Own Documents | `#ai-rag` |
| 110 | AI Agents: Loops, Tools, Memory and Policy | `#ai-agents` |
| 111 | MCP: Give a Model Your Tools | `#ai-mcp` |
| 112 | AI Systems: Runtimes, Harnesses and Traces | `#ai-systems` |
| 113 | Evaluating AI: Is It Good, Is It Better? | `#ai-evals` |
| 114 | Microsoft Foundry | `#foundry` |
| 115 | Attacking and Defending AI Systems | `#ai-security` |

Also listed here, Projects: B08: An Assistant on a Leash (`#pr-agent`).

## Cryptography

| No. | Chapter | Route |
| ---: | --- | --- |
| 116 | Cryptography Foundations | `#crypto` |
| 117 | Classical Ciphers | `#crypto-classical` |
| 118 | Hashing and MACs | `#crypto-hashing` |
| 119 | Hash Collisions | `#crypto-collisions` |
| 120 | Symmetric Encryption | `#crypto-symmetric` |
| 121 | Asymmetric Cryptography | `#crypto-asymmetric` |
| 122 | Digital Signatures | `#crypto-signatures` |
| 123 | Digital Certificates and PKI | `#crypto-pki` |
| 124 | TLS: Encryption in Transit | `#tls` |
| 125 | IPsec in Depth | `#ipsec` |
| 126 | Private Messages and Hidden Paths | `#sec-privacy` |
| 127 | Modern Cryptography: Post-Quantum, Shares and Proofs | `#crypto-modern` |
| 128 | Blockchain | `#blockchain` |

Also listed here, Projects: P02: Why Does This HTTPS Connection Fail? (`#itp-cert`), B10: Two Services That Trust Nobody (`#pr-ca`).

## Defensive Security

| No. | Chapter | Route |
| ---: | --- | --- |
| 129 | Threat Modelling: Think Before You Build | `#sec-threat` |
| 130 | Network Security Fundamentals | `#netsec` |
| 131 | Authentication: Passwords, Passkeys and Tickets | `#sec-identity` |
| 132 | Authorisation and Sessions | `#sec-access` |
| 133 | Windows and Active Directory | `#win-ad` |
| 134 | The Browser’s Defences | `#sec-web` |
| 135 | Memory Safety: Thirty-Eight Years of One Bug | `#sec-memory` |
| 136 | Sandboxes: Make a Break-In Boring | `#sec-sandbox` |
| 137 | The Software Supply Chain | `#sec-supply` |
| 138 | Strange Files: Polyglots, Mocks and Bombs | `#sec-files` |
| 139 | Reverse Engineering and Malware Analysis | `#re-malware` |
| 140 | Detection: Notice in Time | `#sec-detect` |
| 141 | Memory and Disk Forensics | `#forensics` |
| 142 | Defending Your Mac and Servers | `#defend` |

Also listed here, Projects: P04: What Will This Program Load and Do? (`#itp-binary`), P06: What Is Listening, and Who Can Reach It? (`#itp-inventory`), P11: Who Changed This Website, and What? (`#itp-site`), B11: A Detective’s Desk (`#pr-siem`).

## Wireless and Radio

| No. | Chapter | Route |
| ---: | --- | --- |
| 143 | Radio from the Ground Up: Waves, Decibels and Link Budgets | `#rf-physics` |
| 144 | SDR Fundamentals: RTL-SDR V3 and IQ Samples | `#sdr-basics` |
| 145 | Signals and Line Codes: From Samples to Bits | `#sdr-signals` |
| 146 | RF Decoding and Spectrum Measurements | `#sdr-decode` |
| 147 | Wi-Fi: 802.11 and Its Security | `#wifi` |
| 148 | Know Your Wi-Fi Adapter: Alfa AWUS036AXML | `#rfdev-alfa` |
| 149 | Firmware, Drivers and the Kernel: From USB Plug to Packet | `#rfdev-stack` |
| 150 | Capture, Monitor Mode and Injection: Capabilities and Limits | `#rfdev-wifimon` |
| 151 | Bluetooth and Bluetooth Low Energy | `#ble` |
| 152 | Zigbee, Thread and Matter | `#lowpower` |
| 153 | LoRa and LoRaWAN | `#lora` |
| 154 | Firmware on the nRF52840 Dongle: Flash, Boot and Sniff | `#rfdev-nrf` |
| 155 | Testing Wireless Security | `#wltest` |
| 156 | RF Capstone: Scope, Evidence and a Wireless Report | `#rf-capstone` |

## Ethical Hacking

| No. | Chapter | Route |
| ---: | --- | --- |
| 157 | Rules, Law and Your Lab | `#hack-rules` |
| 158 | OSINT and Passive Reconnaissance | `#hack-osint` |
| 159 | DNS Through an Attacker's Eyes | `#hack-dns` |
| 160 | Active Reconnaissance | `#hack-enum` |
| 161 | Physical and Local Access | `#hack-physical` |
| 162 | SSH, Attack, Pivot, Defend | `#hack-ssh` |
| 163 | Spoofing and Man-in-the-Middle | `#hack-spoof` |
| 164 | Web and API Attacks | `#hack-web` |
| 165 | Privilege Escalation: Machines, Containers and Cloud | `#hack-priv` |
| 166 | Defence and Reporting | `#hack-blue` |

Also listed here, Wireless: Capture, Monitor Mode and Injection: Capabilities and Limits (`#rfdev-wifimon`), Testing Wireless Security (`#wltest`).

Also listed here, Projects: P05: What Does This Phishing Kit Hide? (`#itp-decode`), P10: Something Is Wrong on This Machine (`#itp-triage`).

## Field Projects (iTERMiNAL)

| No. | Chapter | Route |
| ---: | --- | --- |
| 167 | Field Projects: How They Work | `#itp-intro` |
| 168 | Web Studio: Requests | `#httpclient` |
| 169 | Web Studio: Extract, Site Explorer and Host Lookup | `#httpclient-explore` |
| 170 | P01: What Is Really on This USB Stick? | `#itp-magic` |
| 171 | P02: Why Does This HTTPS Connection Fail? | `#itp-cert` |
| 172 | P03: What Happened on the Wire? | `#itp-pcap` |
| 173 | P04: What Will This Program Load and Do? | `#itp-binary` |
| 174 | P05: What Does This Phishing Kit Hide? | `#itp-decode` |
| 175 | P06: What Is Listening, and Who Can Reach It? | `#itp-inventory` |
| 176 | P07: How Do I Reach the Machine I Cannot Reach? | `#itp-tunnels` |
| 177 | P08: Make the Terminal Do the Boring Part | `#itp-api` |
| 178 | P09: Get the Data Out of the Page | `#itp-extract` |
| 179 | P10: Something Is Wrong on This Machine | `#itp-triage` |
| 180 | P11: Who Changed This Website, and What? | `#itp-site` |
| 181 | P12: What Does This Phone Still Remember? | `#itp-phone` |
| 182 | P13: Why Is This Page So Slow? | `#itp-slow` |

## Build Projects and Capstones

| No. | Chapter | Route |
| ---: | --- | --- |
| 183 | Projects: Find Yours | `#pr-map` |
| 184 | B01: A Backup You Have Tested | `#pr-backup` |
| 185 | B02: A Game in the Browser | `#pr-game` |
| 186 | B03: A DNS Server That Says No | `#pr-dns` |
| 187 | B04: A Search Engine for Your Notes | `#pr-search` |
| 188 | B05: One Question, Real Data | `#pr-climate` |
| 189 | B06: A Database That Survives the Plug | `#pr-kv` |
| 190 | B07: Teach a Page to Read Digits | `#pr-digits` |
| 191 | B08: An Assistant on a Leash | `#pr-agent` |
| 192 | B09: Watch Your Own Systems | `#pr-watch` |
| 193 | B10: Two Services That Trust Nobody | `#pr-ca` |
| 194 | B11: A Detective’s Desk | `#pr-siem` |
| 195 | B12: Draw a File | `#pr-poster` |
| 196 | B13: Chat from Scratch | `#pr-chat` |
| 197 | B14: Ship It | `#pr-ship` |
| 198 | Capstone: netkit | `#capstone` |
| 199 | Capstone: a LAN Dashboard | `#web-capstone` |
| 200 | Where to Go From Here | `#next` |

## Reference

| No. | Chapter | Route |
| ---: | --- | --- |
| 201 | Cheat Sheets | `#cheats` |
| 202 | Cisco IOS Cheat Sheet | `#cisco` |
| 203 | Wireshark Cheat Sheet | `#wireshark-ref` |
| 204 | Poster Gallery: File Formats | `#posters` |
| 205 | Common Mac Errors and Fixes | `#fixes` |
