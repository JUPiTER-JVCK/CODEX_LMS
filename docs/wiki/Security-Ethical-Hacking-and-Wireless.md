# Security, Ethical Hacking, and Wireless

Use the [curriculum map](Curriculum-and-Book-Map.md) to find the Security, Ethical Hacking, and Wireless chapters.

- **Security** has four groups. Cryptography runs from classical ciphers to post-quantum methods, shared secrets and proofs. Networks covers TLS and IPsec. Systems and applications covers threat modelling, identity, browsers, memory, sandboxes, supply chains and strange files. Defence covers privacy, detection and hardening. Compare what each mechanism protects and which assumptions its guarantees depend on.
- **File formats** appear three times: in Foundations (`#formats`), as polyglots and bombs in `#sec-files`, and in the poster gallery (`#posters`), which is based on the work of [corkami](https://github.com/corkami/pics).
- **Ethical Hacking** starts with scope and authorization and ends with detection and reporting. Use the bundled lab data or a lab you control. Record the evidence, impact, and mitigation for each finding.
- **Wireless** covers Wi-Fi, Bluetooth LE, Zigbee, Thread, Matter, and LoRaWAN. Inspect the supplied captures in the reader or use Wireshark to compare its decoded fields with the book.
- **RF & Wireless Instruments** starts with radio itself and then takes three receivers apart: a Wi-Fi adapter, an RTL-SDR and an nRF52840 dongle. It covers their hardware, firmware and drivers, and the protocols from the air to the application. The [lab files](../../labs/rf/README.md) are synthetic, and the exercises need no hardware. The chapters give no injection or deauthentication steps. Capture only equipment you own or have written permission to test, or broadcasts meant for the public.

The [Docker lab guide](../../docker/ethical-lab/README.md) describes the isolated companion environment. The [Field Projects](Field-Projects-and-iTERMiNAL.md) provide additional practice files and report prompts.
