# Protocol and System Labs

The book contains 313 labs from [Apex](https://github.com/penpalabs/apex) by Manish Khadka (MIT License), fitted to the reader and placed in the chapters that explain them. Each one lets you step through a mechanism, change something and see what follows: a handshake, a cache, a scheduler, an attack and its defence.

They run offline like everything else in the book. The source is in [packages/apex](../../packages/apex), the placement in [data/placements.json](../../data/placements.json), and `python3 tools/apex_labs.py` checks that every lab has a place.

## Computers and the Command Line

| Lab | Chapter |
| --- | --- |
| How a computer stores a fraction | `#computers` |
| How a syscall enters the kernel | `#computers` |
| Finite automata (DFA) | `#text` |

## Programming

| Lab | Chapter |
| --- | --- |
| How Git stores your code | `#thinking` |
| How diff works (git diff, code review) | `#github` |

## Data Representation and Algorithms

| Lab | Chapter |
| --- | --- |
| Hash table collisions | `#structures` |
| AVL tree | `#structures` |
| Trie (prefix tree) | `#structures` |
| Binary heap | `#structures` |
| Union-Find (Disjoint Set Union) | `#structures` |
| Sorting algorithms | `#structures` |
| The sort in your standard library (Timsort) | `#structures` |
| KMP string matching | `#structures` |
| Shuffle bias — Fisher–Yates vs the naive shuffle | `#structures` |
| Topological sort | `#algorithms` |
| A* pathfinding | `#algorithms` |
| Floyd-Warshall all-pairs shortest paths | `#algorithms` |
| Minimum spanning tree | `#algorithms` |
| Max-flow / min-cut | `#algorithms` |
| 0/1 Knapsack (dynamic programming) | `#algorithms` |
| Edit distance | `#algorithms` |
| How game AI searches (alpha-beta) | `#algorithms` |
| Huffman coding | `#codes` |
| Arithmetic coding | `#codes` |
| LZ77 sliding-window compression | `#codes` |
| Burrows-Wheeler Transform | `#codes` |
| How JPEG compresses an image | `#codes` |
| How video inter-frame compression works | `#codes` |
| How a barcode works (UPC check digit) | `#codes` |
| CRC-32 shift-register walk | `#codes` |
| Hamming(7,4) — error correction that points at the mistake | `#codes` |
| Reed-Solomon erasure coding | `#codes` |
| How a QR code is built (Reed-Solomon + masking) | `#codes` |
| Varint & zigzag encoding | `#codes` |
| COBS — Consistent Overhead Byte Stuffing | `#codes` |

## Hardware and Operating Systems

| Lab | Chapter |
| --- | --- |
| Transistors → logic gates | `#machine` |
| The binary adder — how gates do arithmetic | `#machine` |
| The ALU — how a CPU computes | `#machine` |
| The flip-flop — how a circuit remembers a bit | `#machine` |
| How a CPU runs one instruction | `#machine` |
| Address decoding & the memory bus | `#machine` |
| Polling, interrupts & DMA — how the CPU talks to devices | `#machine` |
| How a keystroke reaches the screen | `#machine` |
| Memory, up close — a guided tour | `#machine` |
| How RAM works — DRAM, rows & the row buffer | `#machine` |
| The CPU cache — sets, ways & the address split | `#machine` |
| Pipeline hazards & forwarding | `#machine` |
| Branch prediction | `#machine` |
| Out-of-order execution | `#machine` |
| How an SSD works — flash & the FTL | `#machine` |
| GPU / SIMT — how parallel compute wins or stalls | `#machine` |
| CPU scheduling | `#os-internals` |
| Linux CFS scheduler | `#os-internals` |
| futex — the fast userspace mutex | `#os-internals` |
| Priority inversion — the Mars Pathfinder bug | `#os-internals` |
| Page-table walk | `#os-internals` |
| The TLB (translation lookaside buffer) | `#os-internals` |
| How a page fault brings in memory | `#os-internals` |
| Copy-on-write fork | `#os-internals` |
| How garbage collection works | `#os-internals` |
| inode & indirect blocks | `#os-internals` |
| epoll & the C10k problem | `#os-internals` |
| io_uring — async I/O without the syscalls | `#os-internals` |
| How a debugger breakpoint works | `#os-internals` |

## Networking

| Lab | Chapter |
| --- | --- |
| Network | `#networks` |
| Ethernet switch (L2) | `#networks` |
| DHCP — DORA & the lease | `#networks` |
| ARP resolution | `#networks` |
| NAT / PAT | `#networks` |
| IPv6 SLAAC & address types | `#addressing` |
| IPv4 vs IPv6 headers | `#addressing` |
| ICMP messages | `#net-reach` |
| TTL & header-checksum recompute | `#net-reach` |
| Traceroute | `#net-reach` |
| IP fragmentation & MTU | `#net-reach` |
| Path MTU Discovery | `#net-reach` |
| TIME_WAIT & ephemeral-port exhaustion | `#ports` |
| TCP handshake & teardown | `#tcp` |
| ARQ — Go-Back-N vs Selective Repeat | `#tcp` |
| TCP Selective ACK (SACK) | `#tcp` |
| RTO & Karn's algorithm | `#tcp` |
| TCP flow control | `#tcp` |
| Bandwidth-Delay Product | `#tcp` |
| TCP congestion control | `#tcp` |
| Bufferbloat & AQM | `#tcp` |
| TCP BBR | `#tcp` |
| Nagle & delayed ACK | `#tcp` |
| Happy Eyeballs | `#tcp` |
| DNS journey | `#dns` |
| mDNS & DNS-SD | `#dns` |
| DNSSEC chain of trust | `#dns` |
| Encrypted DNS | `#dns` |
| Conditional & range requests | `#http` |
| HTTP/2 multiplexing | `#webproto` |
| HTTP/2 & QUIC flow control | `#webproto` |
| QUIC vs TCP + TLS | `#webproto` |
| QUIC connection migration | `#webproto` |
| 0-RTT resumption & the replay problem | `#webproto` |
| HTTP/3 & QPACK | `#webproto` |
| WebSocket | `#webproto` |
| gRPC & protobuf | `#webproto` |
| WireGuard — cryptokey routing | `#vpn` |
| NAT traversal (STUN / TURN / ICE) | `#vpn` |
| Spanning Tree Protocol | `#routing` |
| 802.1Q VLAN tagging | `#routing` |
| Multicast & IGMP | `#routing` |
| VRRP redundancy | `#routing` |
| How a router forwards a packet | `#routing` |
| ECMP load spreading | `#routing` |
| Distance-vector routing | `#routing` |
| OSPF link-state routing | `#routing` |
| BGP best-path selection | `#routing` |
| BGP route propagation & hijacking | `#routing` |
| RPKI — route origin validation | `#routing` |
| IP Anycast | `#routing` |
| MPLS label switching | `#routing` |
| VXLAN overlay | `#routing` |
| NTP clock sync | `#routing` |

## Databases and Data Analysis

| Lab | Chapter |
| --- | --- |
| B+tree index | `#db-engine` |
| Cost-based query planner | `#db-engine` |
| Join algorithms | `#db-engine` |
| How to join tables bigger than RAM (grace hash join) | `#db-engine` |
| Page replacement | `#db-engine` |
| LSM-tree | `#db-engine` |
| The RUM conjecture | `#db-engine` |
| Columnar storage — dictionary + RLE encoding | `#db-engine` |
| Bitmap index | `#db-engine` |
| Roaring bitmaps — the compressed index | `#db-engine` |
| How a hash index grows (extendible hashing) | `#db-engine` |
| Geohashing | `#db-engine` |
| k-d tree — nearest-neighbor search | `#db-engine` |
| Write-Ahead Logging | `#db-tx` |
| MVCC & snapshot isolation | `#db-tx` |
| Locking & deadlock | `#db-tx` |
| When is an interleaving safe? (conflict serializability) | `#db-tx` |
| Two-phase commit | `#db-tx` |
| Estimating π by throwing darts (Monte Carlo) | `#stats` |
| Fitting a line through 50% outliers (RANSAC) | `#stats` |
| How a Kalman filter tracks | `#stats` |
| A Kafka-style partitioned log with consumer groups | `#data-stream` |
| Stream watermarks & late events | `#data-stream` |
| Bloom filter | `#data-stream` |
| Cuckoo filter | `#data-stream` |
| HyperLogLog | `#data-stream` |
| Count-Min Sketch | `#data-stream` |
| DDSketch — relative-error quantiles | `#data-stream` |
| MinHash — set similarity by sketch | `#data-stream` |
| Reservoir sampling | `#data-stream` |
| Gorilla — time-series compression | `#data-stream` |
| Publishing data without leaking you (differential privacy) | `#data-stream` |

## Web Development

| Lab | Chapter |
| --- | --- |
| The JavaScript event loop: tasks, microtasks and await | `#js-deeper` |
| Service Worker caching strategies | `#dom` |
| HTTP cookies & sessions | `#cookies` |
| Idempotency keys | `#apis` |
| Retry & circuit breaker | `#apis` |

## Servers and Cloud

| Lab | Chapter |
| --- | --- |
| Load balancing | `#servers` |
| How a container isolates a process | `#containers` |
| OverlayFS — container image layers & copy-up | `#containers` |
| cgroups — capping what a process can use | `#containers` |
| Container bridge networking (veth + bridge + NAT) | `#containers` |
| Kubernetes pod scheduling | `#containers` |
| Liveness vs readiness probes | `#containers` |
| Horizontal autoscaling (HPA) | `#containers` |
| Deployment strategies | `#containers` |
| Graceful shutdown & connection draining | `#containers` |
| Lamport logical clocks | `#distributed` |
| Vector clocks | `#distributed` |
| Snowflake IDs | `#distributed` |
| Replication & the WAL | `#distributed` |
| Tunable quorum consistency | `#distributed` |
| CAP theorem | `#distributed` |
| Consistency models | `#distributed` |
| Raft leader election | `#distributed` |
| Raft log replication | `#distributed` |
| Consistent hashing | `#distributed` |
| Gossip / epidemic spread | `#distributed` |
| SWIM failure detection | `#distributed` |
| CRDTs | `#distributed` |
| The Saga pattern | `#distributed` |
| SLOs & error budgets | `#reliability` |
| Tail latency & percentiles | `#reliability` |
| Load shedding & backpressure | `#reliability` |
| Rate limiting (token bucket) | `#reliability` |
| Bulkhead isolation | `#reliability` |
| Request coalescing (singleflight) | `#reliability` |
| CDN & caching | `#reliability` |
| Distributed tracing | `#reliability` |
| Feature flags | `#reliability` |
| Chaos engineering | `#reliability` |

## Machine Learning

| Lab | Chapter |
| --- | --- |
| The first neural net (perceptron & XOR) | `#ml-linear` |
| From a hard line to a probability (logistic regression) | `#ml-linear` |
| Newton's method | `#ml-linear` |
| The widest street between classes (SVM) | `#ml-linear` |
| How a decision tree splits data (Gini) | `#ml-trees` |
| Why a forest beats one tree (bagging) | `#ml-trees` |
| Learning from residuals (gradient boosting) | `#ml-trees` |
| How k-means finds clusters (unsupervised) | `#ml-unsup` |
| Clustering any shape + finding outliers (DBSCAN) | `#ml-unsup` |
| Soft clustering with Gaussians (GMM / EM) | `#ml-unsup` |
| How PCA compresses data (principal components) | `#ml-unsup` |
| How SVD compresses an image (low rank) | `#ml-unsup` |
| How Google first ranked the web (PageRank) | `#ml-unsup` |
| How a neural network learns (backprop) | `#ml-neural` |

## AI Engineering

| Lab | Chapter |
| --- | --- |
| How word embeddings work (word2vec) | `#ai-transformer` |
| How attention works (transformers) | `#ai-transformer` |
| Mixture of Experts (MoE) | `#ai-transformer` |
| KV cache & PagedAttention | `#ai-inference` |
| Weight quantization — int4/int8 & the outlier problem | `#ai-inference` |
| Speculative decoding | `#ai-inference` |
| How a TPU multiplies matrices (systolic array) | `#ai-inference` |
| How vector search finds nearest embeddings (HNSW) | `#ai-rag` |

## Cryptography

| Lab | Chapter |
| --- | --- |
| One-time pad | `#crypto-classical` |
| SHA-256 internals | `#crypto-hashing` |
| Password hashing | `#crypto-hashing` |
| The length-extension attack | `#crypto-hashing` |
| HMAC — keyed message authentication | `#crypto-hashing` |
| Feistel networks (DES) | `#crypto-symmetric` |
| AES internals | `#crypto-symmetric` |
| Block-cipher modes & the ECB penguin | `#crypto-symmetric` |
| The padding-oracle attack | `#crypto-symmetric` |
| ChaCha20 | `#crypto-symmetric` |
| CTR, nonce reuse & AEAD | `#crypto-symmetric` |
| RSA | `#crypto-asymmetric` |
| Diffie–Hellman key agreement | `#crypto-asymmetric` |
| DH man-in-the-middle | `#crypto-asymmetric` |
| Elliptic curves & ECDH | `#crypto-asymmetric` |
| Envelope encryption (KMS) | `#crypto-asymmetric` |
| ECDSA & nonce reuse | `#crypto-signatures` |
| Certificates & PKI | `#crypto-pki` |
| Revocation & Certificate Transparency | `#crypto-pki` |
| Certificate Transparency | `#crypto-pki` |
| How HTTPS secures a connection | `#tls` |
| TLS downgrade | `#tls` |
| IPsec ESP (VPN) | `#ipsec` |
| X3DH key agreement | `#sec-privacy` |
| Double Ratchet | `#sec-privacy` |
| MLS / TreeKEM — group key agreement | `#sec-privacy` |
| ECH — Encrypted Client Hello | `#sec-privacy` |
| Tor & onion routing | `#sec-privacy` |
| Onion services (.onion) | `#sec-privacy` |
| Traffic correlation attack | `#sec-privacy` |
| Mix networks | `#sec-privacy` |
| Censorship circumvention | `#sec-privacy` |
| Shor's algorithm: factoring by finding a period | `#crypto-modern` |
| Harvest now, decrypt later: Mosca's inequality | `#crypto-modern` |
| Post-quantum (LWE) | `#crypto-modern` |
| ML-KEM: post-quantum key exchange (FIPS 203) | `#crypto-modern` |
| Quantum key distribution (BB84) | `#crypto-modern` |
| Shamir Secret Sharing | `#crypto-modern` |
| Threshold signatures | `#crypto-modern` |
| Zero-knowledge proof (Schnorr) | `#crypto-modern` |
| Paillier homomorphic encryption | `#crypto-modern` |
| Oblivious transfer | `#crypto-modern` |
| Compute on secrets (Yao garbled circuits) | `#crypto-modern` |
| Fetching a record privately (PIR) | `#crypto-modern` |
| Verifiable random function | `#crypto-modern` |
| Hash chain | `#blockchain` |
| Merkle tree | `#blockchain` |
| Proof of Work | `#blockchain` |

## Defensive Security

| Lab | Chapter |
| --- | --- |
| Attacks, made visible | `#netsec` |
| How your 2FA code works (TOTP) | `#sec-identity` |
| Passkeys (WebAuthn / FIDO2) | `#sec-identity` |
| Kerberos | `#sec-identity` |
| JWT & the alg=none attack | `#sec-identity` |
| SSH transport | `#sec-identity` |
| Injection — SQLi & XSS | `#sec-web` |
| Content-Security-Policy | `#sec-web` |
| CORS & the Same-Origin Policy | `#sec-web` |
| CSRF & SameSite | `#sec-web` |
| Clickjacking | `#sec-web` |
| HSTS & SSL stripping | `#sec-web` |
| Subresource Integrity | `#sec-web` |
| Open redirect & URL-parsing tricks | `#sec-web` |
| XXE — XML external entity injection | `#sec-web` |
| Prototype pollution | `#sec-web` |
| ReDoS — catastrophic regex backtracking | `#sec-web` |
| Hash flooding & algorithmic-complexity DoS | `#sec-web` |
| Site isolation | `#sec-web` |
| How a process is laid out in memory | `#sec-memory` |
| How a buffer overflow hijacks a program | `#sec-memory` |
| How NX / DEP stops your shellcode | `#sec-memory` |
| How ROP bypasses NX | `#sec-memory` |
| How ASLR randomizes the addresses | `#sec-memory` |
| How a stack canary catches the overflow | `#sec-memory` |
| How CFI and shadow stacks kill ROP | `#sec-memory` |
| How Rust ownership prevents memory bugs | `#sec-memory` |
| Spectre — leaking secrets through speculation | `#sec-memory` |
| How Meltdown reads kernel memory (transient execution) | `#sec-memory` |
| How Rowhammer flips bits in DRAM (fault injection) | `#sec-memory` |
| Linux capabilities — least privilege vs the exploit | `#sec-sandbox` |
| seccomp (syscall sandbox) | `#sec-sandbox` |
| eBPF & the verifier — safe kernel programs | `#sec-sandbox` |
| Sigstore — keyless software signing | `#sec-supply` |
| Remote attestation — trusting a machine you don’t control | `#sec-supply` |
| Firewall rules (iptables) | `#sec-detect` |
| IDS / IPS detection | `#sec-detect` |
| SIEM log correlation | `#sec-detect` |
| Honeypot & honeytokens | `#sec-detect` |
| Port knocking | `#sec-detect` |

## Wireless and Radio

| Lab | Chapter |
| --- | --- |
| The Fast Fourier Transform | `#sdr-basics` |
| Line coding | `#sdr-signals` |
| WPA2 4-way handshake | `#wifi` |
| 802.1X / EAPOL | `#wifi` |

## Ethical Hacking

| Lab | Chapter |
| --- | --- |
| The kill chain & defense-in-depth (attacker’s lens) | `#hack-rules` |
| Subdomain takeover | `#hack-dns` |
| DNS tunneling (C2 & exfil) | `#hack-dns` |
| DNS cache poisoning & the Kaminsky attack | `#hack-dns` |
| DNS rebinding | `#hack-dns` |
| Email authentication (SPF · DKIM · DMARC) | `#hack-dns` |
| ARP spoofing (LAN MITM) | `#hack-spoof` |
| SSRF — server-side request forgery | `#hack-web` |
| HTTP request smuggling | `#hack-web` |
| Identity & Auth | `#hack-modern` |
