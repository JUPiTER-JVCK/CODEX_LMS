# Curriculum and Book Map

The book has 18 parts and 207 chapters. Numbers follow the reading order. The routes in the tables use stable chapter IDs.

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
| 035 | Video: Frames and Codecs | `#video` |

Also listed here, Projects: P01: What Is Really on This USB Stick? (`#itp-magic`), B04: A Search Engine for Your Notes (`#pr-search`), B12: Draw a File (`#pr-poster`).

## Hardware and Operating Systems

| No. | Chapter | Route |
| ---: | --- | --- |
| 036 | Inside the Machine: From One Switch to a Program | `#machine` |
| 037 | Hardware | `#hardware` |
| 038 | Screens and Touch | `#screens` |
| 039 | TV and HDMI | `#hdmi` |
| 040 | Embedded Hardware: What the Pins Say | `#hw-embedded` |
| 041 | Circuits: What Moves the Current | `#circuits` |
| 042 | Inside the Operating System | `#os-internals` |
| 043 | C and Memory: Addresses You Must Honour | `#c-memory` |

## Networking

| No. | Chapter | Route |
| ---: | --- | --- |
| 044 | How Networks Work | `#networks` |
| 045 | Addressing & Subnetting | `#addressing` |
| 046 | See Your Own Network | `#net-local` |
| 047 | Reachability, Latency & Path | `#net-reach` |
| 048 | Ports and Sockets | `#ports` |
| 049 | TCP: Reliable on an Unreliable Network | `#tcp` |
| 050 | DNS | `#dns` |
| 051 | HTTP and TLS | `#http` |
| 052 | HTTP/2, QUIC and HTTP/3 | `#webproto` |
| 053 | Packet Capture with tcpdump | `#capture` |
| 054 | Wireshark Packet Analysis | `#wireshark` |
| 055 | Scanning with Nmap | `#nmap` |
| 056 | Remote Access with SSH | `#ssh` |
| 057 | VPNs and Tunnels | `#vpn` |
| 058 | Switching and Routing: How Packets Find the Way | `#routing` |
| 059 | Troubleshooting a Network | `#troubleshoot` |
| 060 | Python for Networking | `#py-net` |

Also listed here, Wireless (after Cryptography): Wi-Fi: 802.11 and Its Security (`#wifi`), Bluetooth and Bluetooth Low Energy (`#ble`), Zigbee, Thread and Matter (`#lowpower`), LoRa and LoRaWAN (`#lora`).

Also listed here, Projects: P03: What Happened on the Wire? (`#itp-pcap`), P07: How Do I Reach the Machine I Cannot Reach? (`#itp-tunnels`), B03: A DNS Server That Says No (`#pr-dns`), Capstone: netkit (`#capstone`).

## Databases and Data Analysis

| No. | Chapter | Route |
| ---: | --- | --- |
| 061 | Working with CSV and Tabular Data | `#csv` |
| 062 | SQL and Relational Databases | `#sql` |
| 063 | SQL for Analysis: Joins, Windows and Time | `#sql-analytics` |
| 064 | Inside a Database: Pages, Indexes and Plans | `#db-engine` |
| 065 | Transactions, Locks and Recovery | `#db-tx` |
| 066 | Data Science and Exploratory Analysis | `#datascience` |
| 067 | Probability and Statistics You Can Watch | `#stats` |
| 068 | Data Mining and Pattern Discovery | `#datamining` |
| 069 | Streams and Sketches: Too Much to Keep | `#data-stream` |

Also listed here, Projects: P12: What Does This Phone Still Remember? (`#itp-phone`), B05: One Question, Real Data (`#pr-climate`), B06: A Database That Survives the Plug (`#pr-kv`).

## Web Development

| No. | Chapter | Route |
| ---: | --- | --- |
| 070 | How the Web Works | `#web-intro` |
| 071 | HTML | `#html` |
| 072 | CSS | `#css` |
| 073 | JavaScript Fundamentals | `#js-basics` |
| 074 | JavaScript Data: Arrays, Objects and JSON | `#js-data` |
| 075 | JavaScript in Depth | `#js-deeper` |
| 076 | Asynchronous JavaScript: Promises and fetch | `#js-async` |
| 077 | Browser DevTools | `#devtools` |
| 078 | The DOM | `#dom` |
| 079 | Cookies, Tracking and Privacy | `#cookies` |
| 080 | XML and Friends | `#xml` |
| 081 | Node.js Fundamentals | `#node` |
| 082 | Building Servers with Node | `#node-servers` |
| 083 | Web APIs | `#apis` |
| 084 | TypeScript: Types, Narrowing & Contracts | `#typescript` |
| 085 | React and JSX: Components, State & Effects | `#react` |

Also listed here, Projects: P08: Make the Terminal Do the Boring Part (`#itp-api`), P09: Get the Data Out of the Page (`#itp-extract`), B02: A Game in the Browser (`#pr-game`), B13: Chat from Scratch (`#pr-chat`), Capstone: a LAN Dashboard (`#web-capstone`).

## Servers and Cloud

| No. | Chapter | Route |
| ---: | --- | --- |
| 086 | Server Basics | `#servers` |
| 087 | Containers and Kubernetes from the Inside | `#containers` |
| 088 | Docker in Depth | `#docker` |
| 089 | Cloud Computing | `#cloud` |
| 090 | AWS | `#aws` |
| 091 | Google Cloud | `#gcp` |
| 092 | Cloudflare | `#cloudflare` |
| 093 | Terraform and OpenTofu: Infrastructure as Code | `#terraform` |
| 094 | Distributed Systems: Agreeing Without a Clock | `#distributed` |
| 095 | Reliability: Keep Small Problems Small | `#reliability` |

Also listed here, Projects: P13: Why Is This Page So Slow? (`#itp-slow`), B09: Watch Your Own Systems (`#pr-watch`), B14: Ship It (`#pr-ship`).

## Machine Learning

| No. | Chapter | Route |
| ---: | --- | --- |
| 096 | Machine Learning Fundamentals | `#ml` |
| 097 | Maths for Machine Learning: Vectors, Matrices and Gradients | `#ml-maths` |
| 098 | Linear Models from Scratch | `#ml-linear` |
| 099 | Trees, Forests and Boosting | `#ml-trees` |
| 100 | Clusters, Components and Links | `#ml-unsup` |
| 101 | Computer Vision with OpenCV | `#opencv` |
| 102 | Neural Networks from Scratch | `#ml-neural` |

Also listed here, Projects: B07: Teach a Page to Read Digits (`#pr-digits`).

## AI Engineering

| No. | Chapter | Route |
| ---: | --- | --- |
| 103 | AI Foundations: Models, Tokens and Weights | `#ai-foundations` |
| 104 | Inside a Transformer | `#ai-transformer` |
| 105 | Training and Fine-Tuning | `#ai-train` |
| 106 | Running Models: Memory, Speed and Cost | `#ai-inference` |
| 107 | Images from Noise: Diffusion and Vision | `#ai-images` |
| 108 | AI APIs: Requests, Streams and Gateways | `#ai-apis` |
| 109 | Prompts, Structured Output and Context | `#ai-context` |
| 110 | Retrieval: Answer from Your Own Documents | `#ai-rag` |
| 111 | AI Agents: Loops, Tools, Memory and Policy | `#ai-agents` |
| 112 | MCP: Give a Model Your Tools | `#ai-mcp` |
| 113 | AI Systems: Runtimes, Harnesses and Traces | `#ai-systems` |
| 114 | Evaluating AI: Is It Good, Is It Better? | `#ai-evals` |
| 115 | Microsoft Foundry | `#foundry` |
| 116 | Attacking and Defending AI Systems | `#ai-security` |

Also listed here, Projects: B08: An Assistant on a Leash (`#pr-agent`).

## Cryptography

| No. | Chapter | Route |
| ---: | --- | --- |
| 117 | Cryptography Foundations | `#crypto` |
| 118 | Classical Ciphers | `#crypto-classical` |
| 119 | Hashing and MACs | `#crypto-hashing` |
| 120 | Hash Collisions | `#crypto-collisions` |
| 121 | Symmetric Encryption | `#crypto-symmetric` |
| 122 | Asymmetric Cryptography | `#crypto-asymmetric` |
| 123 | Digital Signatures | `#crypto-signatures` |
| 124 | Digital Certificates and PKI | `#crypto-pki` |
| 125 | TLS: Encryption in Transit | `#tls` |
| 126 | IPsec in Depth | `#ipsec` |
| 127 | Private Messages and Hidden Paths | `#sec-privacy` |
| 128 | Modern Cryptography: Post-Quantum, Shares and Proofs | `#crypto-modern` |
| 129 | Blockchain | `#blockchain` |

Also listed here, Projects: P02: Why Does This HTTPS Connection Fail? (`#itp-cert`), B10: Two Services That Trust Nobody (`#pr-ca`).

## Defensive Security

| No. | Chapter | Route |
| ---: | --- | --- |
| 130 | Threat Modelling: Think Before You Build | `#sec-threat` |
| 131 | Network Security Fundamentals | `#netsec` |
| 132 | Authentication: Passwords, Passkeys and Tickets | `#sec-identity` |
| 133 | Authorisation and Sessions | `#sec-access` |
| 134 | Windows and Active Directory | `#win-ad` |
| 135 | The Browser’s Defences | `#sec-web` |
| 136 | Memory Safety: Thirty-Eight Years of One Bug | `#sec-memory` |
| 137 | Sandboxes: Make a Break-In Boring | `#sec-sandbox` |
| 138 | The Software Supply Chain | `#sec-supply` |
| 139 | Strange Files: Polyglots, Mocks and Bombs | `#sec-files` |
| 140 | Reverse Engineering and Malware Analysis | `#re-malware` |
| 141 | Detection: Notice in Time | `#sec-detect` |
| 142 | Memory and Disk Forensics | `#forensics` |
| 143 | Defending Your Mac and Servers | `#defend` |

Also listed here, Projects: P04: What Will This Program Load and Do? (`#itp-binary`), P06: What Is Listening, and Who Can Reach It? (`#itp-inventory`), P11: Who Changed This Website, and What? (`#itp-site`), B11: A Detective’s Desk (`#pr-siem`).

## Wireless and Radio

| No. | Chapter | Route |
| ---: | --- | --- |
| 144 | Radio from the Ground Up: Waves, Decibels and Link Budgets | `#rf-physics` |
| 145 | SDR Fundamentals: RTL-SDR V3 and IQ Samples | `#sdr-basics` |
| 146 | Signals and Line Codes: From Samples to Bits | `#sdr-signals` |
| 147 | RF Decoding and Spectrum Measurements | `#sdr-decode` |
| 148 | Wi-Fi: 802.11 and Its Security | `#wifi` |
| 149 | Know Your Wi-Fi Adapter: Alfa AWUS036AXML | `#rfdev-alfa` |
| 150 | Firmware, Drivers and the Kernel: From USB Plug to Packet | `#rfdev-stack` |
| 151 | Capture, Monitor Mode and Injection: Capabilities and Limits | `#rfdev-wifimon` |
| 152 | Bluetooth and Bluetooth Low Energy | `#ble` |
| 153 | Zigbee, Thread and Matter | `#lowpower` |
| 154 | LoRa and LoRaWAN | `#lora` |
| 155 | Firmware on the nRF52840 Dongle: Flash, Boot and Sniff | `#rfdev-nrf` |
| 156 | Testing Wireless Security | `#wltest` |
| 157 | RF Capstone: Scope, Evidence and a Wireless Report | `#rf-capstone` |

## Ethical Hacking

| No. | Chapter | Route |
| ---: | --- | --- |
| 158 | Rules, Law and Your Lab | `#hack-rules` |
| 159 | OSINT and Passive Reconnaissance | `#hack-osint` |
| 160 | DNS Through an Attacker's Eyes | `#hack-dns` |
| 161 | Active Reconnaissance | `#hack-enum` |
| 162 | Physical and Local Access | `#hack-physical` |
| 163 | SSH, Attack, Pivot, Defend | `#hack-ssh` |
| 164 | Spoofing and Man-in-the-Middle | `#hack-spoof` |
| 165 | Web and API Attacks | `#hack-web` |
| 166 | Privilege Escalation: Machines, Containers and Cloud | `#hack-priv` |
| 167 | Defence and Reporting | `#hack-blue` |

Also listed here, Wireless: Capture, Monitor Mode and Injection: Capabilities and Limits (`#rfdev-wifimon`), Testing Wireless Security (`#wltest`).

Also listed here, Projects: P05: What Does This Phishing Kit Hide? (`#itp-decode`), P10: Something Is Wrong on This Machine (`#itp-triage`).

## Field Projects (iTERMiNAL)

| No. | Chapter | Route |
| ---: | --- | --- |
| 168 | Field Projects: How They Work | `#itp-intro` |
| 169 | Web Studio: Requests | `#httpclient` |
| 170 | Web Studio: Extract, Site Explorer and Host Lookup | `#httpclient-explore` |
| 171 | P01: What Is Really on This USB Stick? | `#itp-magic` |
| 172 | P02: Why Does This HTTPS Connection Fail? | `#itp-cert` |
| 173 | P03: What Happened on the Wire? | `#itp-pcap` |
| 174 | P04: What Will This Program Load and Do? | `#itp-binary` |
| 175 | P05: What Does This Phishing Kit Hide? | `#itp-decode` |
| 176 | P06: What Is Listening, and Who Can Reach It? | `#itp-inventory` |
| 177 | P07: How Do I Reach the Machine I Cannot Reach? | `#itp-tunnels` |
| 178 | P08: Make the Terminal Do the Boring Part | `#itp-api` |
| 179 | P09: Get the Data Out of the Page | `#itp-extract` |
| 180 | P10: Something Is Wrong on This Machine | `#itp-triage` |
| 181 | P11: Who Changed This Website, and What? | `#itp-site` |
| 182 | P12: What Does This Phone Still Remember? | `#itp-phone` |
| 183 | P13: Why Is This Page So Slow? | `#itp-slow` |

## Build Projects and Capstones

| No. | Chapter | Route |
| ---: | --- | --- |
| 184 | Projects: Find Yours | `#pr-map` |
| 185 | B01: A Backup You Have Tested | `#pr-backup` |
| 186 | B02: A Game in the Browser | `#pr-game` |
| 187 | B03: A DNS Server That Says No | `#pr-dns` |
| 188 | B04: A Search Engine for Your Notes | `#pr-search` |
| 189 | B05: One Question, Real Data | `#pr-climate` |
| 190 | B06: A Database That Survives the Plug | `#pr-kv` |
| 191 | B07: Teach a Page to Read Digits | `#pr-digits` |
| 192 | B08: An Assistant on a Leash | `#pr-agent` |
| 193 | B09: Watch Your Own Systems | `#pr-watch` |
| 194 | B10: Two Services That Trust Nobody | `#pr-ca` |
| 195 | B11: A Detective’s Desk | `#pr-siem` |
| 196 | B12: Draw a File | `#pr-poster` |
| 197 | B13: Chat from Scratch | `#pr-chat` |
| 198 | B14: Ship It | `#pr-ship` |
| 199 | Capstone: netkit | `#capstone` |
| 200 | Capstone: a LAN Dashboard | `#web-capstone` |
| 201 | Where to Go From Here | `#next` |

## Reference

| No. | Chapter | Route |
| ---: | --- | --- |
| 202 | Cheat Sheets | `#cheats` |
| 203 | Cisco IOS Cheat Sheet | `#cisco` |
| 204 | Wireshark Cheat Sheet | `#wireshark-ref` |
| 205 | Poster Gallery: File Formats | `#posters` |
| 206 | Common Mac Errors and Fixes | `#fixes` |
