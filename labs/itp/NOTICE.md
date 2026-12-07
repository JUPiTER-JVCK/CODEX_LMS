# About these lab files

Everything under `labs/itp/` was made for the Field Projects section of this book by `tools/make_itp_samples.py`. The script gives the same bytes on every run, and the chapters quote numbers read from `manifest.json`.

- **No real people, companies, hosts or credentials.** Names use the reserved `.test` and `.example` domains, the `10.78.0.0/24` and `10.79.0.0/24` lab networks, and the documentation ranges `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24`.
- **The certificates in `p02-pki` come from a throwaway lab CA.** Never add it to a trust store.
- **The indicators in `p05-phish` are fake and defanged.** The message is a sample to read, not to open in a mail client, and its links lead nowhere.
- **The binaries in `p04-bin` are headers and tables with no working code.** They are for static analysis only.
- **`p10-incident` changes the `PATH` of one shell only.** The `sudo` shim prints a warning and records nothing. `teardown.sh` puts everything back. `auth.log` is synthetic.
- **`p08-api` talks only to iTERMiNAL's local socket.** `itpctl.py` refuses to run if the token file is readable by anyone but you.
- **The `p09-shop` site is meant to be served on `127.0.0.1`.** The chapter names books.toscrape.com, a site built for scraping practice, as the optional public alternative.

You may copy and change these files for your own learning.
