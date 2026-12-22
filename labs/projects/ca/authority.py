"""authority.py: a small certificate authority for your own services. Certificates live for an hour and are renewed by the services themselves.

    python3 authority.py init                    once: a root key (put it away) and a key for daily work
    python3 authority.py serve                   answers on https://localhost:8443
    python3 authority.py invite stock            a word that lets the service "stock" in, once, within ten minutes
    python3 authority.py block stock             no more renewals: after an hour at most, "stock" is out
"""
import datetime
import http.server
import json
import pathlib
import secrets
import ssl
import sys
import time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

DOMAIN = "home.arpa"
MINUTE = datetime.timedelta(minutes=1)


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def pem(key):
    return key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())


def named(text):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, text)])


def save(path, data):
    path.touch(mode=0o600)                                           # first the permission, then the secret
    path.write_bytes(data)


def certificate(subject, public_key, issuer, issuer_key, lifetime, ca=None, name=None):
    """One certificate. With ca=n it may sign others, n levels deep. With a name it belongs to a service."""
    builder = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(public_key).serial_number(x509.random_serial_number())
               .not_valid_before(now() - MINUTE).not_valid_after(now() + lifetime)
               .add_extension(x509.BasicConstraints(ca=ca is not None, path_length=ca), critical=True)
               .add_extension(x509.SubjectKeyIdentifier.from_public_key(public_key), critical=False)
               .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()), critical=False)
               .add_extension(x509.KeyUsage(digital_signature=ca is None, key_cert_sign=ca is not None, crl_sign=ca is not None, content_commitment=False, key_encipherment=False,
                                            data_encipherment=False, key_agreement=False, encipher_only=False, decipher_only=False), critical=True))
    if name:
        builder = (builder.add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"), x509.DNSName(f"{name}.{DOMAIN}"), x509.UniformResourceIdentifier(f"spiffe://{DOMAIN}/{name}")]), critical=False)
                   .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH, ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False))
    return builder.sign(issuer_key, hashes.SHA256())


class Authority:
    def __init__(self, folder="ca", lifetime=datetime.timedelta(hours=1)):
        self.folder, self.lifetime = pathlib.Path(folder), lifetime
        self.invited = self.folder / "invited.json"
        self.blocked = self.folder / "blocked"

    def init(self):
        """The root signs only the key for daily work. After that it is not needed for a year: move root.key to a USB stick."""
        self.folder.mkdir(mode=0o700)
        root, daily = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1())
        top = named("Home root")
        root_cert = certificate(top, root.public_key(), top, root, datetime.timedelta(days=3650), ca=1)
        daily_cert = certificate(named("Home daily"), daily.public_key(), top, root, datetime.timedelta(days=365), ca=0)
        for name, key in {"root.key": root, "daily.key": daily}.items():
            save(self.folder / name, pem(key))
        for name, cert in {"root.pem": root_cert, "daily.pem": daily_cert}.items():
            (self.folder / name).write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        save(self.invited, b"{}")
        self.blocked.write_text("")

    def invite(self, name):
        if not name.isalnum() or not name.isascii():
            raise ValueError("letters and digits only")
        word, open_ones = secrets.token_urlsafe(24), json.loads(self.invited.read_text())
        open_ones[word] = [name, time.time() + 600]
        self.invited.write_text(json.dumps(open_ones))
        return word

    def redeem(self, word):
        """Returns the name that was invited, and forgets the invitation."""
        open_ones = json.loads(self.invited.read_text())
        name, until = open_ones.pop(word, (None, 0))
        self.invited.write_text(json.dumps(open_ones))
        return name if time.time() < until else None

    def sign(self, name, request):
        """A certificate for this name. From the request we take the public key and nothing else: what it wishes for is not our concern."""
        request = x509.load_pem_x509_csr(request)
        if not request.is_signature_valid:
            raise PermissionError("the sender does not have the key")
        if name in self.blocked.read_text().split():
            raise PermissionError(name + " is blocked")
        key = serialization.load_pem_private_key((self.folder / "daily.key").read_bytes(), None)
        issuer = x509.load_pem_x509_certificate((self.folder / "daily.pem").read_bytes())
        cert = certificate(named(name), request.public_key(), issuer.subject, key, self.lifetime, name=name)
        return cert.public_bytes(serialization.Encoding.PEM) + (self.folder / "daily.pem").read_bytes()


def peer_name(sock):
    """Who is at the other end? The name from the certificate that TLS has already checked, or None."""
    for kind, value in (sock.getpeercert() or {}).get("subjectAltName", ()):
        if kind == "URI" and value.startswith(f"spiffe://{DOMAIN}/"):
            return value.rsplit("/", 1)[1]
    return None


def server(authority, port=8443):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                body = json.loads(self.rfile.read(min(20_000, int(self.headers["Content-Length"]))))
                name = authority.redeem(body["word"]) if body.get("word") else peer_name(self.connection)     # an invitation, or a valid certificate
                if not name:
                    raise PermissionError("neither invited nor known")
                status, answer = 200, authority.sign(name, body["request"].encode())
                print(f"signed for {name}, {'new' if body.get('word') else 'renewed'}", flush=True)
            except PermissionError as no:
                status, answer = 403, str(no).encode()
            except (ValueError, KeyError, TypeError):
                status, answer = 400, b"not understood"
            self.send_response(status)
            self.send_header("Content-Length", str(len(answer)))
            self.end_headers()
            self.wfile.write(answer)

        def log_message(self, *_):
            pass

    # the authority needs a certificate itself, and issues it to itself
    key = ec.generate_private_key(ec.SECP256R1())
    request = x509.CertificateSigningRequestBuilder().subject_name(named("authority")).sign(key, hashes.SHA256())
    long = Authority(authority.folder, datetime.timedelta(days=30))
    chain = authority.folder / "service.pem"
    save(chain, long.sign("authority", request.public_bytes(serialization.Encoding.PEM)) + pem(key))
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH, cafile=authority.folder / "root.pem")
    context.load_cert_chain(chain)
    context.verify_mode = ssl.CERT_OPTIONAL                          # without a certificate only an invitation helps
    s = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    s.socket = context.wrap_socket(s.socket, server_side=True)
    return s


if __name__ == "__main__":
    a, what = Authority(), sys.argv[1:]
    if what == ["init"]:
        a.init()
        print("done. Give root.pem to every service. Put root.key away.")
    elif what == ["serve"]:
        print("signing on https://localhost:8443", flush=True)
        server(a).serve_forever()
    elif len(what) == 2 and what[0] == "invite":
        print(a.invite(what[1]))
    elif len(what) == 2 and what[0] == "block":
        with open(a.blocked, "a") as f:
            f.write(what[1] + "\n")
    else:
        sys.exit(__doc__)
