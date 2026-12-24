"""identity.py: gives a service its name, and keeps it.

    me = Identity("stock", "https://localhost:8443", root="ca/root.pem", word=...)       # the word is needed only the first time
    me.server_context(), me.client_context()        for TLS in both directions; they always use the newest certificate
"""
import http.client
import json
import os
import pathlib
import ssl
import threading
import urllib.parse

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

from authority import named, now, pem, save


class Identity:
    def __init__(self, name, authority, root, word=None, folder=None):
        self.name, self.authority, self.root = name, urllib.parse.urlsplit(authority), str(root)
        self.file = pathlib.Path(folder or f"keys-{name}") / "me.pem"
        self.file.parent.mkdir(mode=0o700, exist_ok=True)
        self.live, self.stopped = [], threading.Event()
        if word or not self.file.exists() or self.left() <= 0:
            self.renew(word)
        threading.Thread(target=self.look_after, daemon=True).start()

    def certificate(self):
        return x509.load_pem_x509_certificate(self.file.read_bytes())

    def left(self):
        """Seconds until the certificate ends."""
        return (self.certificate().not_valid_after_utc - now()).total_seconds()

    def renew(self, word=None):
        """A new key every time. It never leaves this folder: only the request goes to the authority."""
        key = ec.generate_private_key(ec.SECP256R1())
        request = x509.CertificateSigningRequestBuilder().subject_name(named(self.name)).sign(key, hashes.SHA256())
        context = ssl.create_default_context(cafile=self.root)
        if not word:
            context.load_cert_chain(self.file)                       # whoever has a valid certificate gets the next one
        link = http.client.HTTPSConnection(self.authority.hostname, self.authority.port, context=context, timeout=10)
        try:
            link.request("POST", "/", json.dumps({"request": request.public_bytes(serialization.Encoding.PEM).decode(), "word": word}))
            answer = link.getresponse()
            chain = answer.read()
        finally:
            link.close()
        if answer.status != 200:
            raise PermissionError(chain.decode())
        fresh = self.file.with_suffix(".new")
        save(fresh, chain + pem(key))
        os.replace(fresh, self.file)
        for context, make in self.live:                              # new connections use it from now on, open ones are not disturbed
            context.newest = make()

    def look_after(self):
        """Renew when two thirds of the time are over. If the authority does not answer, there is still a third left for trying again."""
        cert = self.certificate()
        life = (cert.not_valid_after_utc - cert.not_valid_before_utc).total_seconds()
        while not self.stopped.wait(max(0.2, self.left() - life / 3)):
            try:
                self.renew()
            except (OSError, PermissionError) as problem:
                print(f"{self.name}: no new certificate ({problem}), {self.left():.0f} s left", flush=True)
                if self.stopped.wait(max(0.5, life / 30)):
                    return

    def server_context(self):
        """For answering: nobody gets in without a certificate from our authority."""
        def make():
            c = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH, cafile=self.root)
            c.verify_mode = ssl.CERT_REQUIRED
            return self.ready(c)
        outer = make()
        outer.sni_callback = lambda connection, name, _: setattr(connection, "context", outer.newest)
        return self.keep(outer, make)

    def client_context(self):
        """For asking: checks the server as usual, and shows our own certificate."""
        def make():
            return self.ready(ssl.create_default_context(cafile=self.root))
        outer = Newest(ssl.PROTOCOL_TLS_CLIENT)
        return self.keep(outer, make)

    def ready(self, context):
        context.minimum_version = ssl.TLSVersion.TLSv1_3
        context.load_cert_chain(self.file)
        return context

    def keep(self, context, make):
        """A context is loaded once. A renewed certificate goes into a new one, so no connection meets a half-loaded context."""
        context.newest = make()
        self.live.append((context, make))
        return context


class Newest(ssl.SSLContext):
    """A client context that opens each connection with the newest one."""

    def wrap_socket(self, sock, *args, **kwargs):
        return self.newest.wrap_socket(sock, *args, **kwargs)

    def wrap_bio(self, *args, **kwargs):
        return self.newest.wrap_bio(*args, **kwargs)
