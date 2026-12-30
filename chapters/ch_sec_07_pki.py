from lib import *

# Cryptography part, section "Protocols". Digital certificates and public-key infrastructure.
# The "your own certificate authority" lab, the `openssl req` command card, "Secrets in daily work", the "pick the right tool" exercise
# and the vault project (same ids) moved here from the old single crypto chapter.

blocks = [
    P('''[Digital Signatures](#crypto-signatures) ended with the question this chapter answers: trusting the key. Everything so far assumed you *have* the right public key. Public-key cryptography proves that a message came from the holder of a private key, but a bare public key is just a number: nothing in it says it belongs to your bank. A **digital certificate** closes that gap by binding a public key to a name, with a signature from someone you trust. The system of authorities,
    rules, software and procedures that makes this work at the scale of the internet is the **public-key infrastructure (PKI)**. This chapter takes a certificate apart field by field, follows the chain of trust from your browser's root store to a web server, builds a certificate authority of your own, covers how certificates are issued, renewed and *revoked*, looks at how the system has failed and how it is being guarded, and ends with how the **keys** themselves are stored and managed:
    hardware modules, escrow, rotation and secrets in daily work.'''),

    P('[How Networks Work](#networks/web) showed certificates and the chain of trust in short. This chapter gives the long version.'),
    H2('The problem PKI solves: whose key is this?', 'trust'),
    P('''Suppose you are about to connect to `bank.example`, and a server hands you a public key. Three things could convince you it is the bank\'s, and each is a **trust model**:'''),
    TABLE(['Trust model', 'How you come to trust a key', 'Scales?', 'Where it is used'], [
        ['**Direct trust**', 'you verified it yourself, once, and remember it', 'no: one by one', 'SSH `known_hosts` (trust on first use, then alarm on change), pinned keys in an app, a VPN peer\'s key in WireGuard'],
        ['**Web of trust**', 'people you trust vouch for other people\'s keys by signing them', 'poorly: hard to explain and to revoke', 'PGP and GnuPG'],
        ['**Hierarchical PKI**', 'a **certificate authority** you already trust signs a statement "this key belongs to this name"', '**yes**', 'TLS and HTTPS, code signing, S/MIME email, 802.1X, IPsec and VPNs, Apple and Microsoft platform trust'],
        ['**No identity at all**', 'the key *is* the identity; there is no name to bind (an older Bitcoin address is a hash of the key; a Taproot address contains the public key)', 'n/a', 'blockchain accounts (see [the blockchain chapter](#blockchain))'],
    ], 'Four ways to trust a key'),
    P('''The hierarchical model has one great strength and one great weakness. The strength is that you only have to trust a **few dozen root authorities** (shipped inside your operating system and browser) in order to verify an unlimited number of sites you have never seen. The weakness is the same fact turned around: any one of those authorities can vouch for *any* name, so one compromised or careless CA can undermine everybody. Much of the engineering in this chapter is about containing that risk.'''),

    H2('Anatomy of an X.509 certificate', 'x509'),
    P('''A certificate is a small, structured, signed document (the format is **X.509 v3**, encoded in ASN.1 DER and usually shown as base64 **PEM** text). Its job is one sentence: *the issuer says that this public key belongs to this subject for this period, for these purposes.* Here are the pieces, in the order you meet them:'''),
    ANAT('A certificate, field by field', [
        ('Subject: CN=lab.localhost', 'who the certificate is for. For websites the browser ignores this and uses the **subjectAltName** below'),
        ('Issuer: CN=Lab Root CA', 'who signed it. A **self-signed** certificate has the same subject and issuer'),
        ('Serial Number: 75:97:…', 'a unique number per issuer, used to name the certificate when it is revoked'),
        ('Not Before / Not After', 'the validity period. Outside it, the certificate is invalid. Public TLS certificates are limited to months, and shrinking'),
        ('Subject Public Key Info', 'the public key itself, and its algorithm (RSA, `id-ecPublicKey` P-256, Ed25519)'),
        ('Subject Alternative Name', 'the **names and addresses** the certificate is valid for: `DNS:lab.localhost, DNS:*.example.com, IP:127.0.0.1`. Clients check *only* this'),
        ('Basic Constraints: CA:FALSE', 'whether the holder may itself issue certificates. `CA:TRUE` makes a CA; `pathlen` limits how many levels below it may go'),
        ('Key Usage / Extended Key Usage', 'what the key may do: `digitalSignature`, `keyCertSign`, `serverAuth`, `clientAuth`, `codeSigning`. A server certificate cannot sign code'),
        ('Subject / Authority Key Identifier', 'short fingerprints of this key and of the issuer\'s key, which let a client find the right parent certificate'),
        ('CRL Distribution Points, Authority Information Access', 'where to find the revocation list, the OCSP responder, and the issuer\'s certificate to build the chain'),
        ('Signed Certificate Timestamps', 'proof that the certificate was logged in public Certificate Transparency logs'),
        ('Signature Algorithm and Value', 'the issuer\'s signature over everything above, made with the issuer\'s **private** key'),
    ]),
    P('''Print one with OpenSSL. Until the certificate-authority lab below sets up `ossl`, the alias for Homebrew's OpenSSL 3, type `openssl`; any recent `openssl` shows the same fields. This is the certificate that lab produces, so the transcript uses `ossl`:'''),
    TERM('''
    $ ossl x509 -in server.crt -noout -text
    Certificate:
        Data:
            Version: 3 (0x2)
            Serial Number:
                75:97:18:00:8a:41:...
            Signature Algorithm: ecdsa-with-SHA256
            Issuer: CN=Lab Root CA
            Validity
                Not Before: Dec 22 07:50:25 2026 GMT
                Not After : Jan 21 07:50:25 2027 GMT
            Subject: CN=lab.localhost
            Subject Public Key Info:
                Public Key Algorithm: id-ecPublicKey
                    Public-Key: (256 bit)
                    NIST CURVE: P-256
            X509v3 extensions:
                X509v3 Subject Alternative Name:
                    DNS:lab.localhost, DNS:localhost, IP Address:127.0.0.1
                X509v3 Extended Key Usage:
                    TLS Web Server Authentication
                X509v3 Key Usage: critical
                    Digital Signature
                X509v3 Basic Constraints:
                    CA:FALSE
        Signature Algorithm: ecdsa-with-SHA256
        Signature Value:
            30:45:02:20:51:0f:...
    '''),
    P('''A certificate is **public**: the server sends it to every client, and it is logged for anyone to read. What must stay private is the **private key** that matches it. A certificate for a key the attacker holds is as good as no certificate. Because the same certificate can be stored in different encodings, you will meet several file formats:'''),
    TABLE(['Format', 'What it is', 'Convert with'], [
        ['**PEM** (`.pem`, `.crt`, `.cer`, `.key`)', 'base64 text between `-----BEGIN CERTIFICATE-----` lines; may hold one or several certificates or a key', 'the default for OpenSSL, nginx, Apache'],
        ['**DER** (`.der`, `.cer`)', 'the same data in raw binary', '`openssl x509 -in c.pem -outform der -out c.der`'],
        ['**PKCS#12** (`.p12`, `.pfx`)', 'a password-protected bundle of a private key and its certificate chain: how a key travels between machines', '`openssl pkcs12 -export -in c.pem -inkey k.pem -out bundle.p12`'],
        ['**PKCS#7** (`.p7b`)', 'a chain of certificates with no private key', '`openssl pkcs7 -print_certs -in chain.p7b`'],
    ], 'Certificate file formats'),
    P('A DER certificate is a tree of ASN.1 tags, lengths and values, while PEM wraps those same bytes in Base64 text. Later, [P02: Read a certificate as bytes](#itp-cert/der) opens real certificates byte by byte so you can inspect the serial number, dates, public key and extensions directly.'),

    H2('See it for real: live certificates and your own files', 'real'),
    P('''Every field in the table above can be read from a real certificate, with two commands whose cards stand in [HTTP and TLS](#http): [`openssl s_client`](#http/cmd-openssl-s-client) and [`openssl x509`](#http/cmd-openssl-x509). Fetch one from a public site (a handful of requests is harmless) and save it as a PEM file:'''),
    SH('openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -out ~/example.pem'),
    P('''Print all of it with `openssl x509 -in ~/example.pem -noout -text`, or one field at a time by adding a flag after `-noout`:'''),
    TABLE(['Field in the anatomy', 'Add after `openssl x509 -in ~/example.pem -noout`'], [
        ['Subject', '`-subject`'],
        ['Issuer', '`-issuer`'],
        ['Serial Number', '`-serial`'],
        ['Not Before / Not After', '`-dates`'],
        ['Subject Alternative Name', '`-text | grep -A1 "Alternative Name"`'],
        ['Basic Constraints', '`-text | grep -A1 "Basic Constraints"`'],
        ['Key Usage / Extended Key Usage', '`-text | grep -A1 "Key Usage"`'],
        ['Signature Algorithm', '`-text | grep -m1 "Signature Algorithm"`'],
        ['A fingerprint to compare with a browser', '`-fingerprint -sha256`'],
    ], 'One flag per field'),
    P('''To see the chain a server sends, add `-showcerts` and read the `Certificate chain` block at the top:'''),
    SH('openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null'),
    P('''Each entry has an `s:` (subject) and an `i:` (issuer). A certificate's issuer is the subject of the next one, up to a root your Mac already trusts. Your Mac's trusted roots are in the system keychain, so you can read one the same way:'''),
    SH('security find-certificate -a -c "ISRG Root X1" -p /System/Library/Keychains/SystemRootCertificates.keychain | openssl x509 -noout -subject -dates'),
    P('''Prefer a window? Open **Keychain Access**, choose **System Roots** and double-click a certificate; a browser shows the same fields, and [HTTP and TLS](#http/in-a-browser) has the clicks for Chrome, Safari and Firefox. To see every certificate ever issued for a name, including ones its owner did not ask for, search for the domain on **crt.sh**, a public search of the Certificate Transparency logs described later in this chapter.'''),
    CALLOUT('warn', 'Certificates are public, keys are not', '''`openssl x509` reads only a certificate, which is safe to share. Never paste, upload or email a `.key` file or the contents of a `-----BEGIN PRIVATE KEY-----` block.'''),

    H2('The parts of a PKI', 'components'),
    TABLE(['Role', 'What it does', 'Example'], [
        ['**Root CA**', 'the trust anchor: a self-signed certificate that clients ship with. Its private key is kept **offline** in a hardware module and used rarely', 'ISRG Root X1 (Let\'s Encrypt), DigiCert Global Root G2, Apple Root CA'],
        ['**Intermediate (issuing) CA**', 'signed by the root, it does the day-to-day signing, so the root key stays offline. If an intermediate is compromised it can be revoked without replacing the root', 'Let\'s Encrypt YR1 and YE1; your company\'s "Issuing CA"'],
        ['**Registration authority (RA)**', 'checks the applicant\'s identity or domain control before the CA signs', 'the ACME server\'s validation; a company\'s HR-linked enrolment'],
        ['**Subscriber / end entity**', 'the owner of a certificate: a website, a person, a device or a program', 'your server, your laptop'],
        ['**Relying party**', 'the one who checks a certificate and decides to trust it', 'a browser, `curl`, an API client'],
        ['**Repository, CRL and OCSP services**', 'publish certificates and say which are revoked', 'a CA\'s revocation lists'],
        ['**Policies (CP / CPS)**', 'the written rules for how the CA operates and what its certificates mean; audited (WebTrust, ETSI)', 'what a root program inspects before admitting a CA'],
    ], 'Who is who'),
    ASCII('''
      ⟪w:root CA⟫  (self-signed; in your Mac's trust store; its key is offline; valid for decades)
         │ signs
      ⟪w:intermediate CA⟫  (online, does the daily signing; valid for years)
         │ signs
      ⟪b:app.lab.example⟫  public key + names + notBefore / notAfter   ◀── sent by the server in the TLS handshake
         └── the server proves it holds the matching private key by signing the handshake (CertificateVerify)

      ⟪d:the client already has the root; the server must send the intermediate(s); a missing intermediate is the most common chain error⟫
    '''),
    P('''Your devices decide which roots to trust from a **trust store**. macOS, iOS, Windows, Firefox and Chrome each run a **root program** with its own audited list (Apple, Microsoft, Mozilla and the Chrome Root Store), so a CA can be trusted by one platform and removed from another. A company can add its own private root to its devices' stores, which is how internal sites and
    corporate TLS inspection work: whoever controls what is in the trust store controls what is trusted. You can read your Mac's:'''),
    TERM('''
    $ security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain | grep -c "BEGIN CERTIFICATE"
    150
    $ security find-certificate -a -c "ISRG Root X1" -p /System/Library/Keychains/SystemRootCertificates.keychain | ossl x509 -noout -subject -dates
    subject=C = US, O = Internet Security Research Group, CN = ISRG Root X1
    notBefore=Jun  4 11:04:38 2015 GMT
    notAfter=Jun  4 11:04:38 2035 GMT
    $ security dump-trust-settings | head -3
    No Trust Settings were found.
    '''),
    P('''The last line is the important one: nothing has been added or distrusted by hand on this Mac. `security dump-trust-settings` (user) and `-d` (admin) list changes. The first thing malware, a corporate proxy or a lab like the one below does when it wants to intercept HTTPS is to add a root there.'''),

    H2('How a client validates a certificate chain', 'validation'),
    P('''When a server presents `leaf → intermediate`, the client does not just look at the leaf. It runs a fixed procedure and any step that fails ends the connection:'''),
    OL('**Build the path** from the leaf up through the issuers (using the certificates the server sent, and any it can fetch from the *Authority Information Access* URL) until it reaches a certificate in its trust store.',
       '**Check every signature** along the path: the leaf is signed by the intermediate\'s key, the intermediate by the root\'s.',
       '**Check validity dates** of every certificate against the clock. (A badly set clock fails a chain that is perfectly fine.)',
       '**Check constraints:** every non-leaf certificate must be a CA (`CA:TRUE`) with `keyCertSign`; the path length and any name constraints must allow it; the leaf\'s extended key usage must include `serverAuth`.',
       '**Check the name:** the host you asked for must match one entry of the leaf\'s **subjectAltName**. A wildcard `*.example.com` matches exactly one label (`www.example.com`, not `a.b.example.com` and not `example.com`).',
       '**Check revocation** (CRL, OCSP, or a browser\'s own pushed list) for each certificate that supports it.',
       '**Check transparency:** browsers require proof (SCTs) that the certificate was logged.'),
    P('''Step through it. Pick a scenario in the lab, or build your own, and watch which step fails, with the error each tool would report:'''),
    WIDGET('pkichain'),
    TABLE(['What went wrong', 'curl / OpenSSL says', 'A browser says', 'Usual cause'], [
        ['unknown issuer or missing intermediate', 'error 60: `unable to get local issuer certificate`', '`NET::ERR_CERT_AUTHORITY_INVALID`', 'the server did not send the intermediate; or a private CA your device does not trust'],
        ['expired or not yet valid', '`certificate has expired` (verify error 10)', '`NET::ERR_CERT_DATE_INVALID`', 'a renewal was missed; or the client clock is wrong'],
        ['wrong name', '`no alternative certificate subject name matches target host name`', '`NET::ERR_CERT_COMMON_NAME_INVALID`', 'the name is not in the SAN; wildcard does not cover that depth'],
        ['self-signed', '`self-signed certificate` (verify error 18/19)', '`NET::ERR_CERT_AUTHORITY_INVALID`', 'a development certificate; or an attacker\'s'],
        ['revoked', '`certificate revoked`', '`NET::ERR_CERT_REVOKED`', 'the key was compromised or the certificate mis-issued'],
    ], 'Chain errors in the field'),

    H2('Kinds of certificates', 'types'),
    TABLE(['Dimension', 'The options', 'What to know'], [
        ['**How much is checked**', '**DV** (domain validated): you control the domain. **OV** (organisation validated): the company is also checked. **EV** (extended validation): a more thorough check', 'all give the same encryption. Browsers no longer show EV differently, so DV is now the norm and is free (Let\'s Encrypt)'],
        ['**Which names**', 'one name, several names in the **SAN**, or a **wildcard** `*.example.com`', 'a wildcard covers one label, exposes more if its key leaks, and must be validated by DNS. Prefer separate certificates per service'],
        ['**Who signed it**', 'a **public CA** (browsers trust it), a **private or enterprise CA** (only your devices trust it), or **self-signed** (nobody trusts it unless told to)', 'use a public CA for anything the outside world reaches, a private CA for internal and device-to-device, never self-signed in production'],
        ['**What it is for**', 'TLS server, TLS **client** (mutual TLS), code signing, S/MIME email, document signing, timestamping', 'enforced by Extended Key Usage; a server certificate cannot sign code'],
        ['**Its level**', 'root, intermediate, leaf', 'only roots are in trust stores; you install and rotate the leaf'],
    ], 'Certificate types'),
    P('''**Mutual TLS (mTLS)** uses certificates in *both* directions: the server proves who it is, and the client presents a certificate too, so a service can authenticate every caller by a key that never crosses the wire. It is common between internal services, for VPNs, and for devices (a managed laptop that presents a certificate to join Wi-Fi with 802.1X).'''),

    H2('Getting, renewing and replacing certificates', 'lifecycle'),
    P('''Issuing a certificate follows the same five steps whether a person or a program asks for it. The **CSR** (certificate signing request) is a small signed file containing your public key and the names you want; the signature proves you hold the private key, which never leaves your machine:'''),
    ASCII('''
      ⟪b:1. generate⟫  a key pair, on the server (the private key stays here)
      ⟪b:2. request⟫   a CSR: public key + names + a signature made with the private key (proof of possession)
      ⟪b:3. validate⟫  the CA checks you control the names: an HTTP file (HTTP-01), a DNS record (DNS-01) or a TLS challenge (TLS-ALPN-01) via ACME
      ⟪g:4. issue⟫     the CA signs the certificate and (with ACME) the server downloads it, with the intermediate(s)
      ⟪b:5. renew⟫     before it expires, automatically, with a fresh request (and ideally a fresh key)
    '''),
    P('''Public CAs automate steps 3 to 5 with **ACME** (RFC 8555) through `certbot`, `acme.sh`, Caddy or your cloud's certificate manager, and the clock is accelerating.'''),
    P('''The whole issuance, as a conversation between your server and the CA:'''),
    WIDGET('cryptoseq', name='acme'),
    P('''Certificates are getting shorter-lived so that a stolen key or a mistake expires quickly. Under rules adopted by the CA/Browser
    Forum, publicly trusted certificates issued since 15 March 2026 are valid for at most 200 days; the limit drops to 100 days on 15 March 2027
    and 47 days on 15 March 2029. Let's Encrypt is ahead of the rule: 90 days until now, 64 from February 2027, 45 during 2028, and six-day certificates for those who ask. The practical consequence: renewal must be automatic
    (certbot, Caddy, your cloud's certificate manager), because nobody remembers to do it by hand eight times a year.'''),
    H2('Lab: build your own certificate authority', 'calab'),
    P('''The best way to understand chains is to build one. You will create a private root CA, issue a certificate for `localhost` and
    `127.0.0.1`, serve HTTPS with Python, and watch curl reject it until you tell curl to trust your CA. Everything stays in `~/lab/ca`.
    macOS's own `openssl` is LibreSSL; use Homebrew's OpenSSL 3 for this lab so the commands and output match:'''),
    SH('''
    brew install openssl@3
    alias ossl="$(brew --prefix openssl@3)/bin/openssl"
    mkdir -p ~/lab/ca && cd ~/lab/ca
    ossl version
    '''),
    P('''Create the root CA: a P-256 key and a self-signed certificate valid for ten years. The two `-addext` options mark it as a CA that
    may sign certificates. Python 3.13 and later verify strictly and reject a CA certificate without a `keyUsage` extension, with the error
    "CA cert does not include key usage extension".'''),
    SH('''
    ossl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ca.key
    ossl req -x509 -new -key ca.key -sha256 -days 3650 -subj "/CN=Lab Root CA" \\
      -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt
    '''),
    P('Create the server key and a certificate signing request, then sign it with the CA. The extension file lists the names the certificate is valid for: browsers ignore the CN and check only the subjectAltName.'),
    SH('''
    ossl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out server.key
    printf 'subjectAltName=DNS:lab.localhost,DNS:localhost,IP:127.0.0.1\\nextendedKeyUsage=serverAuth\\nkeyUsage=critical,digitalSignature\\nbasicConstraints=CA:FALSE\\n' > server.ext
    ossl req -new -key server.key -subj "/CN=lab.localhost" -out server.csr
    ossl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -sha256 -extfile server.ext -out server.crt
    '''),
    P('Inspect and verify what you made. This output is from OpenSSL 3.5; older versions print names with spaces around `=`:'),
    TERM('''
    $ ossl x509 -in server.crt -noout -subject -issuer -dates -ext subjectAltName
    subject=CN=lab.localhost
    issuer=CN=Lab Root CA
    notBefore=Dec 22 07:50:25 2026 GMT
    notAfter=Jan 21 07:50:25 2027 GMT
    X509v3 Subject Alternative Name:
        DNS:lab.localhost, DNS:localhost, IP Address:127.0.0.1
    $ ossl verify -CAfile ca.crt server.crt
    server.crt: OK
    $ ossl verify server.crt
    CN=lab.localhost
    error 20 at 0 depth lookup: unable to get local issuer certificate
    error server.crt: verification failed
    '''),
    P('Serve HTTPS with the new certificate. Save this next to the keys and run it in its own tab:'),
    FILE('tls_server.py', '''
    import http.server, ssl

    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain("server.crt", "server.key")
    srv = http.server.HTTPServer(("127.0.0.1", 8443), http.server.SimpleHTTPRequestHandler)
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    print("Serving https://localhost:8443/", flush=True)
    srv.serve_forever()
    '''),
    P('Since Python 3.14 the built-in server can do the same without a program: `python3 -m http.server 8443 --bind 127.0.0.1 --tls-cert server.crt --tls-key server.key`.'),
    P('Then connect from a second tab. curl refuses until you give it the CA, exactly as a browser would refuse an unknown issuer:'),
    TERM('''
    $ echo 'hello over TLS' > index.html
    $ curl -sS https://localhost:8443/
    curl: (60) SSL certificate problem: unable to get local issuer certificate
    More details here: https://curl.se/docs/sslcerts.html

    curl failed to verify the legitimacy of the server and therefore could not
    establish a secure connection to it. To learn more about this situation and
    how to fix it, please visit the webpage mentioned above.
    $ curl -sS --cacert ca.crt https://localhost:8443/
    hello over TLS
    $ echo | ossl s_client -connect localhost:8443 -servername localhost -CAfile ca.crt -brief
    CONNECTION ESTABLISHED
    Protocol version: TLSv1.3
    Ciphersuite: TLS_AES_256_GCM_SHA384
    Peer certificate: CN=lab.localhost
    Hash used: SHA256
    Signature type: ecdsa_secp256r1_sha256
    Verification: OK
    Negotiated TLS1.3 group: X25519MLKEM768
    '''),
    UL('**`Negotiated TLS1.3 group: X25519MLKEM768`** is the key exchange, made for this connection only: steal the server key next year and you still cannot decrypt today\'s recording. That property is **forward secrecy**, and TLS 1.3 always has it. The group is the hybrid from [Asymmetric Cryptography](#crypto-asymmetric/pqc), an elliptic curve and a post-quantum lattice together. OpenSSL has chosen it by itself since version 3.5; older versions print `Server Temp Key: X25519`.',
       '**`Signature type: ecdsa_secp256r1_sha256`** is the server proving it holds the private key of the certificate. That signature is the CertificateVerify step of the handshake, which the next chapter shows; the chain widget on this page checks the certificate.',
       '**Exit code 60** is curl\'s "certificate problem" code. Scripts should treat it as fatal, never retry with `-k`.',
       'A last line `unexpected eof while reading` is harmless here. Python\'s small server hangs up without the closing message that TLS asks for.'),
    CALLOUT('danger', 'Keep the CA key off everything that matters', '''Anyone with `ca.key` can mint a certificate for any name. If you add `ca.crt` to your Mac's System keychain as trusted (Keychain
    Access, or `sudo security add-trusted-cert`), a stolen `ca.key` could impersonate your bank to your own browser. For local development,
    `mkcert` (`brew install mkcert`) automates this lab with name constraints and sensible defaults; delete lab CAs from the keychain when you
    are done.'''),
    CMD('openssl req', 'sec-crypto', 'brew:openssl@3', 'Create keys, certificate signing requests and self-signed or CA-signed certificates.',
        'openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out KEY\nopenssl req -new|-x509 -key KEY -subj "/CN=NAME" -out FILE\nopenssl x509 -req -in CSR -CA CA.crt -CAkey CA.key -extfile EXT -out CRT',
        ['`genpkey` makes a private key. `req -new` wraps the public half and your requested names into a **certificate signing request** (CSR), signed with the private key to prove you hold it. `req -x509` skips the CA and signs the certificate with the same key: a **self-signed** certificate, which is what a root CA is.',
         '`x509 -req` is the CA side: it reads a CSR and signs a certificate with the CA key. The extensions file decides what the certificate is good for: `subjectAltName` lists the DNS names and IPs (clients check only this, not the CN), `basicConstraints=CA:FALSE` stops the certificate from signing others, `keyUsage` says which key operations are allowed, and `extendedKeyUsage=serverAuth` limits it to TLS servers. A CA certificate needs `basicConstraints=critical,CA:TRUE` and `keyUsage=critical,keyCertSign,cRLSign`; strict verifiers, including Python 3.13 and later, reject a CA without them.',
         'Public CAs such as Let\'s Encrypt run this same process automatically through the ACME protocol, after proving you control the domain.'],
        flags=[('genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256', 'a P-256 key; `-algorithm ed25519` also works for many uses'), ('req -new -subj "/CN=…"', 'make a CSR without the interactive questions'),
               ('req -x509 -days N', 'make a self-signed certificate valid for N days'), ('x509 -req -CA … -CAkey … -CAcreateserial', 'sign a CSR as a CA'),
               ('-extfile FILE', 'add extensions such as subjectAltName'), ('x509 -noout -text', 'print every field of a certificate')],
        examples=[('ex', 'A throwaway self-signed certificate for localhost', 'openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout key.pem -out cert.pem -days 7 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"'),
                  ('pipe', 'Show the names a certificate is valid for', 'openssl x509 -in server.crt -noout -ext subjectAltName')],
        gotchas=['A certificate without subjectAltName is rejected by browsers and modern curl even when the CN matches.',
                 'Private keys written by these commands are unencrypted unless you ask otherwise. Keep them out of Git and readable only by you (`chmod 600`).'],
        see=['openssl s_client', 'openssl x509', 'curl'], tags=['tls', 'certificates']),

    H2('Revocation: taking a certificate back', 'revocation'),
    P('''A certificate is valid until it expires, but sometimes it must stop being trusted *sooner*: the private key leaked, the CA issued it by mistake, or the owner lost control of the domain. **Revocation** is the problem of telling every client, quickly, that a particular certificate is no longer good, and it is the weakest part of PKI:'''),
    TABLE(['Mechanism', 'How it works', 'Problem'], [
        ['**CRL** (certificate revocation list)', 'the CA publishes a signed list of revoked serial numbers; clients download it', 'lists grow large and go stale between updates; clients often skip the download'],
        ['**OCSP** (Online Certificate Status Protocol)', 'the client asks the CA\'s responder "is serial N still good?" and gets a signed yes or no', 'an extra round trip; the CA learns which sites you visit (a **privacy** leak); most clients **soft-fail** (treat "no answer" as "good"), so an attacker who blocks the responder wins'],
        ['**OCSP stapling**', 'the *server* fetches a fresh signed OCSP response and attaches it to the handshake', 'solves the privacy and latency problems; `Must-Staple` makes it mandatory, but support has been patchy'],
        ['**Pushed lists** (CRLite, Chrome\'s CRLSets)', 'the browser vendor compresses and ships revocation data inside browser updates', 'fast and private, but covers only part of the web and updates at the vendor\'s pace'],
        ['**Short-lived certificates**', 'certificates that live for days or weeks and are simply not renewed; no revocation needed', 'requires fully automatic renewal; the direction the industry is moving'],
    ], 'Revocation mechanisms'),
    P('''The industry is moving away from OCSP. Let's Encrypt stopped adding OCSP URLs to new certificates in May 2025 and turned its responders off in August 2025, relying on CRLs, short lifetimes and pushed lists instead. The practical lesson: **revocation is a backstop, not a plan.** Design for shorter lifetimes and automated renewal, and for the case where a client never learns a certificate was revoked.'''),
    P('''Stapling is the one revocation mechanism that fixes the privacy and latency problems, and it is easiest to understand as a picture of who talks to whom:'''),
    WIDGET('cryptoseq', name='stapling'),

    H2('When trust fails: Certificate Transparency and CAA', 'transparency'),
    P('''Because any trusted CA can issue a certificate for any name, a single failure has global reach. History is a list of exactly that:'''),
    TABLE(['Year', 'Event', 'What went wrong', 'Result'], [
        ['2008', '**RapidSSL, MD5**', 'researchers used an MD5 chosen-prefix collision to turn a certificate the CA signed into a rogue intermediate CA certificate ([Hash Collisions](#crypto-collisions))', 'CAs stopped signing with MD5; the attack is why serial numbers must be random'],
        ['2011', '**DigiNotar**', 'an intruder issued hundreds of rogue certificates, including for `*.google.com`, used to intercept Gmail in Iran', 'removed from every trust store; the company went bankrupt'],
        ['2011', '**Comodo** registration partner', 'an RA account was compromised and rogue certificates were issued for major sites', 'revoked; stricter controls on RAs'],
        ['2012', '**Flame** malware', 'a Microsoft licensing CA still signed with MD5; an MD5 collision produced a code-signing certificate Windows trusted', 'Microsoft revoked the CAs and retired MD5 from its certificate services'],
        ['2015–2018', '**Symantec**', 'repeated mis-issuance, including test certificates for domains it did not own', 'distrusted in phases by Chrome, Firefox and Apple; its business sold to DigiCert'],
        ['2022', '**TrustCor**', 'concerns about ownership and links to a surveillance business', 'removed from Mozilla, Apple and Microsoft stores'],
        ['2024', '**Entrust**', 'a pattern of compliance failures and slow incident response', 'distrusted by Chrome for new certificates'],
    ], 'When a CA fails'),
    P('''The ecosystem answered with controls that make a mis-issued certificate **visible** and, where possible, **impossible**:'''),
    UL('**Certificate Transparency (CT).** Every publicly trusted certificate must be written to public, append-only **logs** before browsers accept it. Those logs are **Merkle trees**: hash the entries in pairs, then hash those hashes, until one root remains, so a log can prove that one certificate was recorded. It is the same structure you will build in [the blockchain chapter](#blockchain). The log returns a signed **SCT** that the certificate carries. Domain owners watch the logs (`crt.sh`, or a monitor) and see any certificate issued for their names within minutes. This is also a goldmine for reconnaissance, which [the OSINT chapter](#hack-osint) exploits.',
       '**CAA records.** A DNS record such as `example.com. CAA 0 issue "letsencrypt.org"` tells CAs which of them may issue for the domain; CAs must check it and refuse otherwise.',
       '**Short lifetimes and automation**, so a mistake or a stolen key ages out quickly.',
       '**Name constraints** on private or constrained CAs: an enterprise intermediate that can only issue for `*.corp.example` cannot be abused for anything else.',
       '**Pinning.** An app can accept only specific keys or certificates for its own backend, defeating a rogue CA. Browsers dropped HTTP public-key pinning (HPKP) because mistakes locked sites out; mobile apps still use it, carefully, with backup pins.',
       '**DANE.** Publishing a certificate or key hash in DNS (TLSA records), protected by DNSSEC, as an alternative to trusting CAs. Little browser support, but used for SMTP.'),

    H2('Protecting the keys: TPM, HSM, Secure Enclave and smart cards', 'hardware'),
    P('''A certificate is only as trustworthy as the secrecy of its private key, so the strongest protection is to make the key **impossible to copy**: keep it inside a device that performs signatures but never reveals it. The key never appears in memory the operating system or an attacker can read; if the computer is stolen or breached, the attacker can *use* the key while they have access but cannot take it away.'''),
    TABLE(['Device', 'What it is', 'What it protects', 'Where you meet it'], [
        ['**TPM** (trusted platform module)', 'a small secure chip (or firmware) on a PC motherboard', 'disk-encryption keys, boot measurements, device certificates', 'BitLocker, Windows Hello, measured boot (a record of what started), attestation (a signed report of those measurements)'],
        ['**Secure Enclave**', 'a separate secure processor on Apple SoCs, with its own memory and a hardware random generator', 'Touch ID and Face ID data, FileVault keys, keys you create with `kSecAttrTokenIDSecureEnclave`', 'iPhone, Mac with Apple silicon, passkeys (a login key pair; a synced passkey is copied, encrypted, to the person\'s other devices)'],
        ['**HSM** (hardware security module)', 'a tamper-resistant appliance or cloud service (FIPS 140-3 certified) that holds and uses keys', 'a CA\'s root and issuing keys, payment keys, code-signing keys', 'CAs, banks, AWS CloudHSM, a cloud **KMS** backed by HSMs'],
        ['**Smart card / security key**', 'a card or USB token (YubiKey) with a small secure element', 'a person\'s login, SSH or signing key; FIDO2 (the standard behind passkeys and security keys) and passkeys', 'PIV smart cards, `ssh-keygen -t ed25519-sk`'],
    ], 'Hardware that guards keys'),
    P('''A **key management system (KMS)** wraps this in a service: applications ask it to encrypt, decrypt or sign, and it never hands out the master key (the envelope-encryption pattern from [the symmetric chapter](#crypto-symmetric)). The master keys live in HSMs; you control *who may use them* with policies, and every use is logged.'''),
    H3('The key lifecycle, and escrow', 'lifecycle-keys'),
    TABLE(['Stage', 'What to do', 'Typical mistake'], [
        ['**Generate**', 'with a CSPRNG, on the device that will use it (ideally inside the HSM, TPM or Enclave)', 'a weak seed; generating on one machine and copying everywhere'],
        ['**Store**', 'in hardware, a keychain or a secret manager; encrypted at rest; least-privilege access', 'a private key in the repository or an unprotected backup'],
        ['**Distribute**', 'wrap it with another key, or generate it where it is used; never email it', 'a key sent in chat'],
        ['**Use**', 'one key per purpose; log use; limit what it can do (key usage, policy)', 'one key for signing, encrypting and logging in'],
        ['**Rotate**', 'on a schedule and after any suspicion; support overlapping old and new keys', 'a key unchanged for ten years because nobody knows what uses it'],
        ['**Revoke / retire**', 'revoke the certificate; stop trusting the key; remove it from every store', 'revoking the certificate but leaving the old key valid for decryption'],
        ['**Destroy**', 'securely erase it. Destroying the only key to an encrypted store is **crypto-shredding**: the data is gone for good', 'keeping copies "just in case"'],
    ]),
    P('''**Key escrow** is the deliberate storing of a copy of a key with a trusted party so data can be recovered if the owner loses it: your FileVault recovery key escrowed to your organisation's MDM (mobile device management: the service that configures and recovers an organisation's devices), or an enterprise holding copies of S/MIME decryption keys. The trade-off is plain: escrow protects against loss and against a departed employee, and creates a second place where the key can be stolen or compelled. Good escrow
    splits the key so that **no single person** can use it. The classic way is **Shamir's secret sharing**: split a secret into *n* shares so that any *k* of them recover it, and any *k − 1* reveal nothing at all. [Modern Cryptography](#crypto-modern/sharing) shows how it works.'''),
    P('''A CA ceremony protects a root key in this way: the HSM's activation secret is split among several officers, and no one of them can sign anything alone. The same *dual control and split knowledge* idea protects cryptocurrency keys (multisignature wallets) and the recovery of cloud KMS root keys.'''),
    CMD('security', 'sec-crypto', 'mac', 'Read and change the macOS keychain: certificates, trust settings and stored secrets.',
        'security find-certificate -a [-c NAME] [-p] [KEYCHAIN]\nsecurity verify-cert -c FILE [-p ssl] [-s HOST]\nsecurity add-trusted-cert -d -r trustRoot -k KEYCHAIN FILE\nsecurity add-generic-password -a ACCOUNT -s SERVICE -w\nsecurity find-generic-password -a ACCOUNT -s SERVICE -w',
        ['`security` is the command-line door to the same Keychain that Keychain Access shows. Its certificate commands list what is trusted (`find-certificate`, `dump-trust-settings`), test a chain the way macOS would (`verify-cert`), and change trust (`add-trusted-cert`, which needs administrator rights and is how a lab CA, or malware, becomes trusted).',
         'The password commands store and read secrets the safe way, in the Keychain and not in a file: `add-generic-password -a me -s netkit -w` prompts for the value, and `find-generic-password -a me -s netkit -w` prints it (and may ask you to allow access).'],
        flags=[('find-certificate -a -c NAME -p', 'print every certificate whose name contains NAME, as PEM'), ('verify-cert -c FILE -p ssl -s HOST', 'verify a certificate for TLS to HOST using the system trust store'), ('add-trusted-cert -d -r trustRoot -k KEY FILE', 'trust a root certificate for all users (administrator)'), ('dump-trust-settings [-d]', 'list user (or admin) trust overrides'), ('delete-certificate -c NAME', 'remove a certificate from a keychain')],
        examples=[('ex', 'How many roots does this Mac trust?', 'security find-certificate -a -p /System/Library/Keychains/SystemRootCertificates.keychain | grep -c "BEGIN CERTIFICATE"'),
                  ('ex', 'Would macOS accept this certificate for a host?', 'security verify-cert -c server.crt -p ssl -s lab.localhost')],
        gotchas=['`add-trusted-cert` makes a certificate authority trusted for *everything* it signs. Use it only for a CA you made and control, and remove it afterwards.',
                 'Passing a secret on the command line (`-w VALUE`) can leave it in your shell history and in `ps`; prefer the prompt form.'],
        see=['openssl req', 'openssl x509', 'codesign'], tags=['keychain', 'certificates', 'trust']),

    H2('Secrets in daily work', 'secrets'),
    UL('**Passwords**: a password manager and a unique generated password per site. Apple\'s Passwords app is enough. Reuse is the attack that actually happens.',
       '**API keys and tokens**: in the Keychain (`security add-generic-password`), a secret manager, or environment variables loaded from a file that `.gitignore` excludes. Never in code, never in a URL.',
       '**SSH and signing keys**: Ed25519, with a passphrase, one key per device so you can revoke one without the others.',
       '**Random values**: `secrets.token_urlsafe(32)` in Python or `crypto.getRandomValues` in JavaScript. Never `random` or `Math.random()` for anything security-related; they are predictable.',
       '**When something leaks**: revoke and rotate first, investigate second. Deleting a commit does not un-leak a key that was pushed.'),

    ]

blocks += [
    H2('Practice', 'practice'),
    EX('crypto-ex-validate-chain', 'Validate a certificate chain', 'py',
       '''Certificates are dicts with `subject`, `issuer`, `key` (its own key id), `signed_with` (the id of the key that signed it), `not_before`, `not_after` (ISO dates, which compare correctly as strings), `ca` (True or False) and `san` (a list of names). Write `validate_chain(chain, trusted, host, today)` for a chain given leaf first, and return a **list of error strings** (empty means valid).
       Check, in this order: each certificate is within its dates; each non-leaf certificate is a CA; each certificate was signed by the next one in the chain (matching issuer name and `signed_with` equal to the next certificate\'s `key`); the last certificate\'s key is in `trusted`; and `host` matches a name in the leaf\'s `san` (a leading `*.` matches exactly one label).''',
       '''
       def name_matches(pattern, host):
           p, h = pattern.lower().split("."), host.lower().split(".")
           return len(p) == len(h) and all(a == b or (i == 0 and a == "*") for i, (a, b) in enumerate(zip(p, h)))

       def validate_chain(chain, trusted, host, today):
           errors = []
           for i, c in enumerate(chain):
               if not (c["not_before"] <= today <= c["not_after"]):
                   errors.append(c["subject"] + ": expired or not yet valid")
               if i > 0 and not c["ca"]:
                   errors.append(c["subject"] + ": not a CA")
               if i + 1 < len(chain):
                   parent = chain[i + 1]
                   if c["issuer"] != parent["subject"] or c["signed_with"] != parent["key"]:
                       errors.append(c["subject"] + ": not signed by " + parent["subject"])
           if chain[-1]["key"] not in trusted:
               errors.append(chain[-1]["subject"] + ": root is not trusted")
           if not any(name_matches(n, host) for n in chain[0]["san"]):
               errors.append(host + ": not in the certificate's names")
           return errors

       root = {"subject": "Lab Root CA", "issuer": "Lab Root CA", "key": "R", "signed_with": "R", "not_before": "2026-01-01", "not_after": "2036-01-01", "ca": True, "san": []}
       inter = {"subject": "Lab Issuing CA", "issuer": "Lab Root CA", "key": "I", "signed_with": "R", "not_before": "2026-01-01", "not_after": "2031-01-01", "ca": True, "san": []}
       leaf = {"subject": "app.lab.example", "issuer": "Lab Issuing CA", "key": "L", "signed_with": "I", "not_before": "2026-11-01", "not_after": "2027-01-30", "ca": False, "san": ["app.lab.example", "*.apps.lab.example"]}
       print(validate_chain([leaf, inter, root], {"R"}, "app.lab.example", "2026-11-29"))
       print(validate_chain([leaf, root], {"R"}, "app.lab.example", "2026-11-29"))
       ''',
       hints=['Loop over the chain with `enumerate`. The leaf is index 0 and is not required to be a CA; every later certificate must be.', 'A wildcard matches one label only: split both names on `.`, require the same number of labels, and let only the first label be `*`.'],
       why='''This is a simplified version of what every TLS client runs. Real validators also verify the signatures cryptographically, check revocation and key usage, and try several paths, but the shape is the same: a single failed step means the chain is not trusted, and the error tells you which one. A list of *all* errors, instead of stopping at the first, is how tools such as `openssl verify` and SSL Labs report.''',
       starter='''
       def validate_chain(chain, trusted, host, today):
           return []

       root = {"subject": "Lab Root CA", "issuer": "Lab Root CA", "key": "R", "signed_with": "R", "not_before": "2026-01-01", "not_after": "2036-01-01", "ca": True, "san": []}
       inter = {"subject": "Lab Issuing CA", "issuer": "Lab Root CA", "key": "I", "signed_with": "R", "not_before": "2026-01-01", "not_after": "2031-01-01", "ca": True, "san": []}
       leaf = {"subject": "app.lab.example", "issuer": "Lab Issuing CA", "key": "L", "signed_with": "I", "not_before": "2026-11-01", "not_after": "2027-01-30", "ca": False, "san": ["app.lab.example", "*.apps.lab.example"]}
       ''',
       check='''
       ok = validate_chain([leaf, inter, root], {"R"}, "app.lab.example", "2026-11-29")
       assert ok == [], "A good chain must give no errors. Got " + repr(ok)
       assert validate_chain([leaf, inter, root], {"R"}, "x.apps.lab.example", "2026-11-29") == [], "*.apps.lab.example covers x.apps.lab.example"
       assert validate_chain([leaf, inter, root], {"R"}, "a.b.apps.lab.example", "2026-11-29"), "A wildcard matches only one label"
       assert validate_chain([leaf, inter, root], {"R"}, "apps.lab.example", "2026-11-29"), "A wildcard does not match the bare domain"
       assert any("signed" in e for e in validate_chain([leaf, root], {"R"}, "app.lab.example", "2026-11-29")), "A missing intermediate means the leaf is not signed by the next certificate"
       assert any("expired" in e for e in validate_chain([leaf, inter, root], {"R"}, "app.lab.example", "2027-03-01")), "Past not_after the chain is expired"
       assert any("expired" in e for e in validate_chain([leaf, inter, root], {"R"}, "app.lab.example", "2026-10-01")), "Before not_before it is not yet valid"
       assert any("trusted" in e for e in validate_chain([leaf, inter, root], set(), "app.lab.example", "2026-11-29")), "An unknown root is not trusted"
       leaf2 = dict(leaf, ca=True); inter2 = dict(inter, ca=False)
       assert any("not a CA" in e for e in validate_chain([leaf2, inter2, root], {"R"}, "app.lab.example", "2026-11-29")), "An intermediate that is not a CA cannot issue"
       '''),

    EX('crypto-ex-pick-the-primitive', 'Pick the right tool', 'think',
       '''For each job, name the tool (encoding, hash, slow password hash, MAC, authenticated encryption, signature, or TLS) and one concrete
       algorithm: (a) store user passwords for a web app; (b) prove a downloaded installer is unmodified, given a checksum on a signed release
       page; (c) let a provider prove a webhook came from them, using a secret you both know; (d) publish a file that anyone can verify came
       from you, without sharing any secret; (e) keep a backup file private on a cloud drive; (f) put binary data inside a JSON string.''',
       '''(a) slow password hash: Argon2id (or scrypt, bcrypt) with a per-user salt
(b) hash: SHA-256, compared with the published checksum
(c) MAC: HMAC-SHA256 over the raw body
(d) signature: Ed25519 (for example ssh-keygen -Y sign, or minisign)
(e) authenticated encryption: AES-256-GCM or ChaCha20-Poly1305, for example with age
(f) encoding: base64 (no security at all, and that is fine for this job)''',
       hints=['Ask two questions: does anyone need to read it back, and does the verifier share a secret with the producer?'],
       why='''Each tool answers one question. Passwords need to be checked, never read back, and must resist guessing: slow hash. Integrity
       with a shared secret is a MAC; integrity without one is a signature. Privacy needs encryption, and only authenticated encryption also
       detects tampering. Base64 is for transport, not protection.'''),

    CHECK('crypto-ch-pki-checkpoint', 'Certificates and PKI checkpoint',
          Q('What does a certificate add to a public key?', [('Encryption', False), ('A signed statement by a trusted authority that the key belongs to a name, for a period and purposes', True), ('A password', False), ('Forward secrecy', False)],
            'A public key is just a number. A certificate is the CA\'s signature over "this key belongs to this subject", which is what lets a stranger\'s key be trusted.'),
          Q('Your `curl` fails with exit code 60 against your own lab server. The right fix?', [('Add `-k` to the command', False), ('Give curl the CA that signed the server certificate with `--cacert`', True), ('Switch to http', False), ('Restart the server', False)],
            '`-k` turns off the check that makes HTTPS meaningful. Trust the specific CA instead.'),
          Q('A browser reports an unknown-issuer error, but the same certificate works on another server. What is the most likely cause?', [('The private key is too short', False), ('The server did not send the intermediate certificate, so the client cannot build a path to a trusted root', True), ('The certificate has no subject', False), ('The root is too old', False)],
            'Servers must send the leaf and every intermediate. Clients ship with roots, not intermediates, so a missing intermediate breaks the chain on some clients.'),
          Q('Which host names does the certificate for `*.example.com` cover?', [('`example.com` and every depth below it', False), ('`www.example.com` and `api.example.com` but not `example.com` or `a.b.example.com`', True), ('Only `www.example.com`', False), ('Any name ending in `.com`', False)],
            'A wildcard stands for exactly one label, in the left-most position, and does not cover the bare domain.'),
          Q('Why is OCSP "soft-fail" a weakness?', [('OCSP is too fast', False), ('If the responder cannot be reached the browser accepts the certificate, so an attacker can block the check', True), ('It encrypts the certificate', False), ('It only works for root CAs', False)],
            'Browsers cannot refuse every site when a responder is down, so they continue. That is why the industry moved to stapling, pushed revocation lists and short-lived certificates.'),
          Q('What is Certificate Transparency for?', [('Hiding certificates', False), ('Making every publicly trusted certificate visible in public append-only logs, so mis-issuance is noticed', True), ('Speeding up TLS', False), ('Encrypting the CA key', False)],
            'CT does not stop a CA from misbehaving, but it makes the evidence public. Domain owners can monitor the logs and browsers require SCTs.')),

    PROJECT('crypto-pr-vault-an-encrypted-notes-file', 'vault: an encrypted, signed notes file', 'intermediate', 50,
            ['scrypt', 'AES-GCM', 'Ed25519', 'file formats'],
            P('''Write `vault.py`, a small command-line tool that keeps a notes file encrypted at rest with a password, detects tampering, and can
            publish a signed copy. It uses the `cryptography` package (`python3 -m pip install cryptography` in your project\'s virtual
            environment), which wraps OpenSSL with safe, high-level APIs.'''),
            H3('1. The file format'),
            P('''Write one line of JSON: `{"v": 1, "kdf": "scrypt", "n": 131072, "r": 8, "p": 1, "salt": "…", "nonce": "…", "ct": "…"}` with base64
            values. Putting the parameters in the file means you can raise them later without breaking old vaults.'''),
            H3('2. Encrypt and decrypt'),
            P('''Derive a 32-byte key with `hashlib.scrypt` (with `n=131072` also pass `maxmem=256 * 1024 * 1024`, because the default memory limit is too small), then seal the notes with `cryptography.hazmat.primitives.ciphers.aead.AESGCM` and a fresh
            `os.urandom(12)` nonce on every save. Pass the JSON header (without `ct`) as **associated data**, so changing the parameters is detected
            too. `vault.py edit` decrypts to a temporary file, opens `$EDITOR`, and re-encrypts on exit.'''),
            H3('3. Prove tampering is caught'),
            P('Flip one character in the `ct` field with a text editor and confirm `vault.py show` reports an authentication failure (`InvalidTag`) and prints nothing else.'),
            H3('4. Publish a signed export'),
            P('''`vault.py export notes.txt` writes the plaintext and signs it with your SSH key via `ssh-keygen -Y sign -n file` (call it with
            `subprocess`). `vault.py verify notes.txt` runs `ssh-keygen -Y verify` against an `allowed_signers` file. Commit the public key so
            others can verify your exports.'''),
            H3('5. Stretch goals'),
            UL('Support changing the password without re-encrypting the notes: encrypt a random data key with the password-derived key (this is **envelope encryption**, exactly how cloud key services work).',
               'Store the password in the Keychain with `security` so `vault.py` can run unattended, and discuss what that changes about your threat model.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now read an X.509 certificate field by field; follow and validate a chain from a leaf to a trusted root; build a certificate authority and serve HTTPS with a certificate it issued; compare CRL, OCSP, stapling and short-lived certificates and explain Certificate Transparency and CAA; and protect keys with hardware, escrow and a managed lifecycle."),
    P('''To debug real chains, see [P02: Why Does This HTTPS Connection Fail?](#itp-cert). It builds six servers from one lab CA, each failing in a different way, and you diagnose each one from what the client reports.'''),
    P("A certificate tells you whose key you hold. It does not encrypt anything yet. Next: [TLS: Encryption in Transit](#tls) follows the conversation in which that certificate is shown, whenever your browser meets a server for the first time. Later, [Blockchain](#blockchain) gives a different answer to the trust question: instead of an authority vouching for a key, many parties agree on a shared history that none of them can quietly rewrite."),
]

terms = [
    ('PKI', 'public-key infrastructure: the CAs, rules, software and procedures that bind public keys to identities and manage the keys'),
    ('certificate', 'a signed statement binding a public key to names, valid for a period, issued by a certificate authority'),
    ('X.509', 'the standard format for public-key certificates, used in TLS, code signing and S/MIME'),
    ('certificate authority (CA)', 'an issuer whose signature on a certificate clients trust, to vouch for names and for other certificates'),
    ('root CA', 'a self-signed certificate authority shipped in a trust store; the anchor of a chain'),
    ('intermediate CA', 'a CA certified by a root (or another intermediate) that issues the end certificates'),
    ('chain of trust', 'the path of signatures from a leaf certificate through intermediates to a trusted root'),
    ('trust store', 'the list of root certificates an operating system or browser trusts'),
    ('subjectAltName (SAN)', 'the extension listing the DNS names and IP addresses a certificate is valid for; the field clients actually check'),
    ('wildcard certificate', 'a certificate for *.example.com that matches exactly one label in the left-most position'),
    ('certificate signing request (CSR)', 'a file with your public key and requested names, signed with your private key, that asks a CA for a certificate'),
    ('ACME', 'the protocol (RFC 8555) that automates domain validation and issuance, used by Let\'s Encrypt'),
    ('mutual TLS (mTLS)', 'TLS in which the client also presents a certificate and the server verifies it'),
    ('CRL', 'certificate revocation list: a signed list of revoked certificate serial numbers'),
    ('OCSP', 'Online Certificate Status Protocol: a live query asking a CA whether a certificate is still good'),
    ('OCSP stapling', 'the server attaches a fresh signed OCSP response to the TLS handshake'),
    ('Certificate Transparency', 'public append-only logs of issued certificates, with signed timestamps (SCTs) that browsers require'),
    ('CAA', 'a DNS record naming which CAs may issue certificates for a domain'),
    ('HSM', 'hardware security module: a tamper-resistant device that holds keys and performs operations without revealing them'),
    ('TPM', 'trusted platform module: a secure chip that stores keys and measures the boot process'),
    ('Secure Enclave', 'the secure processor on Apple devices that holds keys and biometric data'),
    ('key escrow', 'storing a copy of a key with a trusted party so data can be recovered'),
    ('crypto-shredding', 'destroying the only key to encrypted data so the data is unrecoverable'),
]

CHAPTER = chapter('crypto-pki', 'Digital Certificates and PKI',
                  'Binding keys to names: the anatomy of an X.509 certificate, chains of trust, trust stores, issuing and revoking certificates, how the system has failed and how it is guarded, key storage in hardware, and a private CA of your own',
                  'crypto-signatures', 95,
                  ['Read an X.509 certificate field by field, and say what each extension is for',
                   'Follow a chain from a leaf to a trusted root, name the roles in a PKI, and validate a chain step by step',
                   'Build your own certificate authority, issue a certificate with the right names and serve HTTPS with it',
                   'Compare CRL, OCSP, stapling and short-lived certificates, and explain Certificate Transparency and CAA',
                   'Protect keys with hardware and escrow, manage their lifecycle, and choose the right tool for each cryptographic job'],
                  blocks, terms, part='sec', file='41.07-pki.gm',
                  needs=['crypto-signatures', 'crypto-asymmetric', 'http'],
                  summary=[
                      'A digital certificate binds a public key to a name, with a signature from someone you already trust.',
                      'A client follows a chain from a leaf to a root in its trust store, and checks names, dates, signatures and revocation.',
                      'You can build a small certificate authority, issue a certificate with the right names, and serve HTTPS with it.',
                      'Certificate Transparency logs are Merkle trees: hashes of pairs, then of those hashes, until one root remains, so a wrongly issued certificate can be seen.',
                      'Hardware keeps a private key from being copied. Escrow stores a copy so the key can be recovered, and good escrow splits it so that no single person can use it.',
                  ])
