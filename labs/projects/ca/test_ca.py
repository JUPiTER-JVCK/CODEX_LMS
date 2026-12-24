"""python3 -m unittest: an authority whose certificates live for three seconds, so that a whole life can be watched. Needs cryptography."""
import contextlib
import datetime
import io
import json
import os
import pathlib
import shutil
import ssl
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

try:
    import authority
    import identity
    import stock
except ImportError:
    authority = None

SHORT = datetime.timedelta(seconds=3)


@unittest.skipIf(authority is None, "cryptography is not installed")
class Trust(unittest.TestCase):
    def setUp(self):
        self.dir = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.quiet = contextlib.redirect_stdout(io.StringIO())
        self.quiet.__enter__()
        self.addCleanup(self.quiet.__exit__, None, None, None)
        self.a = self.make("ca")
        self.port = self.start(self.a)
        self.stock = self.enrol("stock")
        self.shelf = stock.serve(self.stock, 0)
        self.run_server(self.shelf)

    def make(self, name, lifetime=datetime.timedelta(minutes=5)):
        a = authority.Authority(self.dir / name, lifetime)
        a.init()
        return a

    def run_server(self, s):
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        return s.server_address[1]

    def start(self, a):
        return self.run_server(authority.server(a, 0))

    def enrol(self, name, word=True, port=None, root=None):
        me = identity.Identity(name, f"https://localhost:{port or self.port}", root or self.a.folder / "root.pem", self.a.invite(name) if word is True else word, self.dir / f"keys-{name}")
        self.addCleanup(me.stopped.set)
        return me

    def ask(self, context, method="GET", data=None):
        request = urllib.request.Request(f"https://localhost:{self.shelf.server_address[1]}/apples", data, method=method)
        try:
            with urllib.request.urlopen(request, context=context, timeout=5) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)

    def test_the_shop_may_read_and_not_write(self):
        shop = self.enrol("shop").client_context()
        self.assertEqual(self.ask(shop), (200, {"apples": 120, "asked by": "shop"}))
        self.assertEqual(self.ask(shop, "PUT", b"0")[0], 403)
        self.assertEqual(self.ask(self.enrol("visitor").client_context()), (403, "visitor may not GET"))

    def test_no_certificate_no_answer(self):
        plain = ssl.create_default_context(cafile=self.a.folder / "root.pem")
        with self.assertRaises(OSError):
            self.ask(plain)

    def test_a_certificate_from_somebody_else(self):
        other = self.make("other")
        forged = identity.Identity("shop", f"https://localhost:{self.start(other)}", other.folder / "root.pem", other.invite("shop"), self.dir / "forged")
        self.addCleanup(forged.stopped.set)
        context = forged.client_context()
        with self.assertRaisesRegex(OSError, "CERTIFICATE_VERIFY_FAILED"):
            self.ask(context)                                        # the forger does not believe the stock ...
        context.newest.load_verify_locations(self.a.folder / "root.pem")
        with self.assertRaises(OSError) as refused:
            self.ask(context)                                        # ... and the stock does not believe the forger
        # an alert or a closed connection, but never our own distrust of the stock
        self.assertNotIn("CERTIFICATE_VERIFY_FAILED", str(refused.exception))

    def test_an_invitation_works_once_and_not_for_ever(self):
        word = self.a.invite("shop")
        self.enrol("shop", word)
        with self.assertRaises(PermissionError):
            self.enrol("shop", word)
        word = self.a.invite("late")
        ones = json.loads(self.a.invited.read_text())
        ones[word][1] -= 601
        self.a.invited.write_text(json.dumps(ones))
        with self.assertRaises(PermissionError):
            self.enrol("late", word)

    def test_the_name_comes_from_the_authority_not_from_the_request(self):
        liar = self.enrol("shop", self.a.invite("visitor"))          # calls itself shop, was invited as visitor
        self.assertEqual(self.ask(liar.client_context()), (403, "visitor may not GET"))

    def test_renews_itself_and_dies_when_blocked(self):
        self.a.lifetime = SHORT
        shop = self.enrol("shop")
        context, first, until = shop.client_context(), shop.certificate().serial_number, time.time() + 5
        while time.time() < until:                                   # longer than the life of one certificate
            self.assertEqual(self.ask(context)[0], 200)
            time.sleep(0.2)
        self.assertNotEqual(shop.certificate().serial_number, first)
        self.a.blocked.write_text("shop\n")
        time.sleep(4)
        with self.assertRaises(OSError):
            self.ask(context)

    def test_secrets_are_private(self):
        for path in [*self.dir.rglob("*.key"), *self.dir.rglob("me.pem"), *self.dir.rglob("service.pem")]:
            self.assertEqual(os.stat(path).st_mode & 0o077, 0, path)


if __name__ == "__main__":
    unittest.main()
