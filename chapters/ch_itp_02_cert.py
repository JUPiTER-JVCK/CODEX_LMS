from lib import *
from itp import *

# Field Projects P02. Chapter file 43p-4-itp-02-cert.gm. Files: labs/itp/p02-pki (a private CA, deterministic keys).
# Labs: itpkit, itpder, itpchain, itpfp (src/ws-9-itp-a.js). Facts: docs/itp-facts.md (Web Studio, Bytes panel).
# serve.py's six cases were checked with `openssl s_client -CAfile ca.pem -verify_hostname localhost`: 0, 21, 10, 9, 62, 18.

PJ = 'p02-pki'

blocks = [
    P('''[P01](#itp-magic) read a USB stick from its bytes. A certificate is another file with structure, and here the question is why a client refuses one.
    A developer on your team says: “The staging site works in my browser but the deploy script fails with a certificate error, and a colleague gets a different error from the same server.” Certificate errors are reported in a dozen wordings, by tools that each check in a slightly different order, and the usual fix (turn the check off) is the one fix you must not make.
    This project builds a tiny private **certificate authority** with one good certificate and five broken ones, serves each on `localhost`, and teaches you to say exactly which check fails, why, and what fixes it.'''),
    about('the Web Studio’s Connection tab (certificate details, Copy SHA-256, Export Chain, Open in #HEX)', 'Web Studio → Network → Host Lookup → Check Certificate', 'the Bytes panel’s ASN.1 / DER tool'),
    danger('**Teach inspection, never bypass.** Nothing in this project turns a check off: no `-k`, no `--insecure`, no “Proceed anyway”, no `verify=False`. iTERMiNAL’s Web Studio has no override at all: its trust handler always answers with the system’s default handling. When a check fails you read why; you do not make it pass.',
           'The lab CA’s private keys are published in this book, so they protect nothing. **Never add `ca.pem` to your login keychain or any everyday trust store**: anyone could then impersonate any site to you. Pass it to one command at a time (`--cacert`, `-CAfile`) instead.'),

    kit(PJ, 'A private CA (<code>ca</code>), its issuing CA, and six server certificates in DER and PEM; two keys; and <code>serve.py</code>, which serves any case on <code>https://localhost:8443/</code>.'),
    toolbox([
        ['Read a server’s certificate and chain', 'Web Studio → Connection tab: Subject, Issuer, Valid, Names, Key, CA, Key usage, CT, OCSP, Serial, SHA-256', '`openssl s_client -showcerts`'],
        ['Look at a certificate the system refuses', 'Web Studio → Network → Host Lookup → Check Certificate (port 443 by default): it shows the chain and the system’s reason, and never accepts it', '`openssl s_client`'],
        ['Read the DER structure', 'Bytes → ASN.1 / DER; Open in #HEX for the bytes', '`openssl asn1parse -inform DER`'],
        ['Fingerprint', 'Copy SHA-256 (of the DER)', '`openssl x509 -noout -fingerprint -sha256`'],
        ['Save what the server sent', 'Export PEM… / Export DER…; Export Chain → PEM, One File… or PKCS #12 Trust Store…', '`openssl s_client -showcerts`, then cut'],
        ['Check a chain yourself', '—', '`openssl verify -CAfile ca.pem -untrusted issuing-ca.pem leaf.pem`'],
    ]),

    H2('What a client checks', 'checks'),
    P('''A certificate says: *this public key belongs to this name, for this period, and I, the issuer, vouch for it.* The client believes it only if it can follow the vouching up to a **root** it already trusts. The full account of those checks is in [Digital Certificates and PKI](#crypto-pki/validation). In order, roughly:'''),
    OL('**Build a path.** From the server’s certificate (the **leaf**), find its issuer among the certificates the server sent and the ones the client has, up to a root in the client’s trust store. If a link is missing, stop: **incomplete chain**. If the top is a root nobody trusts, stop: **untrusted** (a lone self-signed certificate is the simplest case).',
       '**Check each signature** on the path with the issuer’s public key.',
       '**Check the dates** of every certificate: not before, not after. **Expired** and **not yet valid** are both date failures, and the second is usually a wrong clock.',
       '**Check the roles**: every issuer must be a CA (`basicConstraints: CA:TRUE`) and allowed to sign certificates.',
       '**Check the name** you asked for against the leaf’s **Subject Alternative Names** (not the Common Name, which modern clients ignore): **wrong host**.'),
    P('''Different tools stop at the first failure and word it differently, which is why two colleagues see two errors. The lab below models the path, date, role and name checks on the real lab certificates. Change one thing at a time.'''),
    WIDGET('itpchain', project=PJ),
    CALLOUT('gotcha', 'It works in my browser',
            'Browsers fill in a missing intermediate from their cache, or fetch it from the address in the leaf’s Authority Information Access field. `curl`, Python, Go and most scripts do not. So an incomplete chain “works in my browser” and fails in the deploy script. The fix is on the **server**: send the intermediate after the leaf (`chain-full.pem`, not `chain-leaf-only.pem`).'),

    H2('Read a certificate as bytes', 'der'),
    P('''A certificate file is ASN.1 written in **DER**: every item is a tag, a length and a value, and a value can hold more items. `.der` is those bytes; `.pem` is the same bytes in Base64 between `-----BEGIN CERTIFICATE-----` lines. Once you can read the tree, nothing on the Connection tab is a mystery: each line there is one node here.'''),
    WIDGET('itpder', project=PJ),
    P('''Find in the leaf: the serial number, the two names (issuer and subject), the validity (two `UTCTime` values), the public key, and the extensions, each an OID with a value wrapped in an `OCTET STRING`. The Subject Alternative Names are under `2.5.29.17`: `localhost`, `127.0.0.1` and `::1` (the IP addresses are stored as 4 and 16 raw bytes). In iTERMiNAL, a `.der` opened in #HEX shows hex: Structure has no ASN.1 parser. Use the Bytes panel’s **ASN.1 / DER** tool for the tree.'''),

    H2('Fingerprints', 'fp'),
    WIDGET('itpfp', project=PJ),
    P('''A fingerprint is how two people agree they are looking at the same certificate without comparing a kilobyte of Base64. It is a hash of the **DER** bytes, and only the DER bytes. Proxmox, a platform that runs virtual machines, lets you pin a server’s leaf by its SHA-256 instead of trusting a CA, and iTERMiNAL’s Proxmox settings do exactly that with Fetch Certificate and Trust This Certificate. Compare the whole value, read aloud or pasted, never the last four characters.'''),

    H2('Serve each case', 'serve'),
    P('''`serve.py` serves one case at a time on `https://localhost:8443/`, bound to `127.0.0.1`. Each case sends what a real server would: the leaf, then the issuing CA, except where the case is about the chain. Run these commands with Homebrew OpenSSL, for example `/opt/homebrew/opt/openssl@3/bin/openssl`, because the openssl that comes with macOS does not accept `-verify_hostname` or `x509 -ext`.'''),
    TABLE(['Case', 'Start it with', '`/opt/homebrew/opt/openssl@3/bin/openssl s_client … -CAfile ca.pem -verify_hostname localhost` says'], [
        ['healthy', '`python3 serve.py`', '`0 (ok)`'],
        ['incomplete chain', '`python3 serve.py leaf-only`', '`21 (unable to verify the first certificate)`'],
        ['expired', '`python3 serve.py expired`', '`10 (certificate has expired)`'],
        ['not yet valid', '`python3 serve.py future`', '`9 (certificate is not yet valid)`'],
        ['wrong host', '`python3 serve.py wronghost`', '`62 (hostname mismatch)`'],
        ['untrusted, self-signed', '`python3 serve.py selfsigned`', '`18 (self-signed certificate)`'],
    ], title='The six cases'),
    SH('cd ~/lab/itp/p02-pki && python3 serve.py expired'),
    SH('echo | /opt/homebrew/opt/openssl@3/bin/openssl s_client -connect 127.0.0.1:8443 -servername localhost -CAfile ca.pem -verify_hostname localhost 2>/dev/null | grep -E "s:|i:|Verify return"'),
    SH('curl --cacert ca.pem https://localhost:8443/'),
    P('''In iTERMiNAL, use **Network → Host Lookup**: type `localhost`, set the port to 8443 and press **Check Certificate**. It shows the chain the server sent and, because your Mac does not trust the lab CA, the system’s refusal and its reason. That is what you want: a tool that looks at a broken certificate and still refuses it. A request in Requests mode to the same address fails, and there is no button to make it succeed.'''),
    CALLOUT('mac', 'Trusting the lab CA for one command only',
            'macOS tools read the keychain; OpenSSL-based tools read a file. For this project, pass `ca.pem` to each command (`curl --cacert`, `openssl -CAfile`, Python’s `ssl.create_default_context(cafile="ca.pem")`). Do not double-click it into your keychain. If you have, open Keychain Access, find “Example Lab Root CA” and delete it.'),
    H2('Practice', 'practice'),

    PROJECT('itp-cert-pr', 'Why does this HTTPS connection fail?', 'intermediate', 90, ['x509', 'chains', 'TLS errors', 'DER', 'fingerprints', 'reporting'],
            H3('1. Question and scope'),
            P('''Question: “For each of the six cases, which check fails, and what is the fix on the server?” Scope: `localhost:8443` only; no check is disabled at any point.'''),
            H3('2. Read the CA'),
            P('''Open `ca.der` and `issuing-ca.der` in the ASN.1 / DER tool (or `openssl x509 -in ca.pem -noout -text`). Write down each one’s subject, issuer, validity, `CA:TRUE` and key identifiers. Show, with the Subject Key Identifier and Authority Key Identifier, which certificate vouches for which.'''),
            H3('3. Verify offline'),
            P('''Run `openssl verify -CAfile ca.pem -untrusted issuing-ca.pem` on each leaf, then on `leaf-localhost.pem` **without** `-untrusted`. Note each result. Use the chain lab to predict them first.'''),
            H3('4. Serve and observe'),
            P('''For each case: start `serve.py`, run the `s_client` line and `curl --cacert ca.pem`, and look at it with Web Studio → Network → Host Lookup → Check Certificate. Record each tool’s exact wording. Stop the server (Ctrl-C) before the next case.'''),
            H3('5. Fingerprint what you saw'),
            P('''For the untrusted lab certificate, use Check Certificate; the Connection tab appears only after a request that the Mac accepts. Copy the leaf’s SHA-256 from Check Certificate or with `openssl x509 -noout -fingerprint -sha256 -in leaf-localhost.pem`, and confirm it matches the DER file’s `shasum -a 256`.'''),
            H3('6. Report'),
            P('''A table with one row per case: what fails, every tool’s wording, the root cause, and the fix on the server. End with one sentence on why “turn verification off” is never the fix.''')),

    EX('itp-cert-ex1', 'Which certificate vouches for which?', 'terminal',
       'Print the subject, issuer, subject key identifier and authority key identifier of the leaf and the issuing CA, so the links are visible side by side.',
       'for f in leaf-localhost.pem issuing-ca.pem ca.pem; do echo "== $f"; /opt/homebrew/opt/openssl@3/bin/openssl x509 -in "$f" -noout -subject -issuer -ext subjectKeyIdentifier,authorityKeyIdentifier; done',
       hints=['`-ext` takes a comma-separated list of extension names.'],
       why='A leaf’s Authority Key Identifier equals its issuer’s Subject Key Identifier. That, plus a matching name and a valid signature, is a link in the chain.'),
    EX('itp-cert-ex2', 'Fingerprint two ways', 'terminal',
       'Show that the certificate fingerprint is the SHA-256 of the DER file and not of the PEM file.',
       'openssl x509 -in leaf-localhost.pem -noout -fingerprint -sha256\nshasum -a 256 leaf-localhost.der leaf-localhost.pem',
       why='The first line and the DER hash agree (one has colons and capitals). The PEM hash is of text and matches nothing.',
       hints=['`openssl x509 -noout -fingerprint -sha256` prints the fingerprint. `shasum -a 256` hashes the file as it is.', 'PEM is the same content in Base64 with two extra lines. Would you expect the same hash?']),

    CHECK('itp-cert-check', 'Check your understanding',
          Q('The site works in Safari but `curl` says it cannot get the local issuer certificate. What is the most likely cause?',
            [('The certificate has expired', False), ('The server does not send its intermediate certificate', True), ('curl is out of date', False), ('The site uses HTTP/2', False)],
            'Browsers often fill in a missing intermediate; curl does not. The server must send the leaf and the intermediate.'),
          Q('A certificate is “not yet valid” on one laptop only. Where do you look first?',
            [('The certificate’s signature', False), ('That laptop’s clock', True), ('The server’s firewall', False), ('The CA’s website', False)],
            'Date checks use the client’s clock. A dead clock battery or a wrong time zone setting makes certificates look as if they start in the future.'),
          Q('Which field does a modern client compare with the name you asked for?',
            [('The Subject’s Common Name', False), ('The Subject Alternative Names', True), ('The Issuer', False), ('The serial number', False)],
            'Clients have ignored the Common Name for host checks for years. If the name is not in the SANs, it does not match.'),
          Q('A deploy script fails with a certificate error on a staging server. What is the right fix?',
            [('Add `verify=False` to the script', False), ('Find which check fails and fix that on the server, or give the script the right CA file', True), ('Use http:// instead', False), ('Add the staging CA to every laptop’s keychain', False)],
            'Turning verification off removes the only thing that stops an impostor. Fix the server, or tell the client exactly which CA to trust for that one connection.'),
          Q('Why is the fingerprint of the PEM file useless?',
            [('PEM is encrypted', False), ('The fingerprint is defined over the DER bytes; PEM is a text wrapping of them', True), ('SHA-256 cannot hash text', False), ('It is not useless: both are the same', False)],
            'Hash the DER. Every tool that shows a fingerprint does.')),


    H2('See it for real: a public test site', 'real'),
    P('''`badssl.com` is a site run so people can see broken certificates on purpose. Look, compare the wording with your lab, and do not override anything.'''),
    SH('curl -sI https://expired.badssl.com/ ; echo "exit $?"'),
    SH('echo | openssl s_client -connect incomplete-chain.badssl.com:443 -servername incomplete-chain.badssl.com 2>/dev/null | grep "Verify return"'),
    SH('echo | /opt/homebrew/opt/openssl@3/bin/openssl s_client -connect wrong.host.badssl.com:443 -servername wrong.host.badssl.com -verify_hostname wrong.host.badssl.com 2>/dev/null | grep "Verify return"'),
    P('''If you have no network, the six lab cases are the same failures. If the public site changes (they do renew their certificates), trust your lab results.'''),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P03: What happened on the wire?](#itp-pcap) goes one layer down, to the packets a connection is made of. To look the theory up again, see [Digital Certificates and PKI](#crypto-pki) and [TLS](#tls).'''),]

terms = [
    ('root certificate', 'a self-signed CA certificate in a client’s trust store: the end of every path'),
    ('intermediate certificate', 'a CA certificate signed by a root (or another intermediate) that signs server certificates; the server must send it'),
    ('leaf certificate', 'the server’s own certificate, at the bottom of the chain'),
    ('certificate chain', 'the path from a leaf through intermediates to a trusted root'),
    ('Subject Alternative Name', 'the extension listing the names and addresses a certificate is valid for'),
    ('DER', 'Distinguished Encoding Rules: the exact binary encoding of ASN.1 used for certificates'),
    ('PEM', 'DER bytes in Base64 between -----BEGIN and -----END lines'),
    ('fingerprint (certificate)', 'a hash (usually SHA-256) of a certificate’s DER bytes, used to identify it'),
    ('AKI / SKI', 'Authority and Subject Key Identifier: extensions that name the key that signed a certificate and the key it holds'),
]

CHAPTER = chapter('itp-cert', 'P02: Why Does This HTTPS Connection Fail?',
                  'Build a private CA, serve one good and five broken certificates on localhost, read them as DER, and say exactly which check fails, why two tools word it differently, and what the fix on the server is; without ever turning a check off',
                  'itp-magic', 90,
                  ['Name the checks a client makes on a certificate chain and the order it usually makes them',
                   'Read a certificate’s DER tree: names, validity, key, SANs, CA flag and key identifiers',
                   'Reproduce and diagnose an incomplete chain, an expired, a future, a wrong-host and an untrusted certificate',
                   'Compute and compare a certificate fingerprint correctly',
                   'Fix certificate failures on the server and explain why disabling verification is never the fix'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-02-cert.gm', section=SECTION,
                  needs=['crypto-pki', 'tls', 'itp-intro'],
                  summary=[
                      'A client believes a certificate only if it can follow the vouching up to a root it already trusts.',
                      'Tools stop at the first failure and word it differently, which is why two colleagues can see two errors from the same server.',
                      'A missing intermediate often works in a browser and fails in a script; the fix is on the server, which must send the intermediate.',
                      'The fingerprint is a hash of the DER bytes. PEM is a text wrapping of those bytes, so a hash of the PEM file matches nothing.',
                      'When a check fails you read why. You do not turn the check off.',
                  ])
