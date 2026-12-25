# Security, Ethical Hacking, and Wireless

Use the [curriculum map](Curriculum-and-Book-Map.md) to find the parts Cryptography, Defensive Security, Wireless and Radio, and Ethical Hacking.

- **Cryptography** runs from classical ciphers through hashes, signatures and certificates to TLS, IPsec and encrypted messengers. It ends with post-quantum methods, shared secrets, proofs and blockchain. Compare what each mechanism protects and which assumptions its guarantees depend on.
- **Defensive Security** has three groups. Planning covers threat modelling, network protection, authentication, and authorisation and sessions. Systems and applications covers browsers, memory, sandboxes, supply chains and strange files. Watching and responding covers detection and hardening.
- **File formats** appear three times: in Data Representation and Algorithms (`#formats`), as polyglots and bombs in `#sec-files`, and in the poster gallery (`#posters`), which is based on the work of [corkami](https://github.com/corkami/pics).
- **Wireless and Radio** starts with radio itself and an RTL-SDR receiver. It goes on to Wi-Fi with a real adapter, then to Bluetooth LE, Zigbee, Thread, Matter and LoRaWAN with an nRF52840 dongle, and ends with testing and a report. Inspect the supplied captures in the reader or use Wireshark to compare its decoded fields with the book. The [lab files](../../labs/rf/README.md) are synthetic, and the exercises need no hardware. The chapters give no injection or deauthentication steps. Capture only equipment you own or have written permission to test, or broadcasts meant for the public.
- **Ethical Hacking** starts with scope and authorization and ends with detection and reporting. Use the bundled lab data or a lab you control. Record the evidence, impact, and mitigation for each finding.

The [Docker lab guide](../../docker/ethical-lab/README.md) describes the isolated companion environment. The [Field Projects](Field-Projects-and-iTERMiNAL.md) provide additional practice files and report prompts.
