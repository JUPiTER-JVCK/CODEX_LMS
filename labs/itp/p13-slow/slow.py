"""slow.py: six pages that are slow, each for a different reason, and one that is well. Only for your own computer.

    python3 slow.py            then http://127.0.0.1:8076/
"""
import http.server
import itertools
import threading
import time

COUNT = itertools.count(1)
ONE_AT_A_TIME = threading.Lock()


class Ward(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def reply(self, body, status=200, kind="text/plain", **headers):
        self.send_response(status)
        for name, value in {"Content-Type": kind, "Content-Length": str(len(body)), **{k.replace("_", "-"): v for k, v in headers.items()}}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            pages = ["ok", "report", "photo", "old", "shop", "search", "till"]
            self.reply(("<!doctype html><title>Ward</title><ul>" + "".join(f'<li><a href="/{p}">{p}</a>' for p in pages)).encode(), kind="text/html")
        elif path == "/ok":
            self.reply(b"fine\n")
        elif path == "/report":                              # A: thinks for a long time, then answers at once
            time.sleep(1.2)
            self.reply(b"report\n" * 100)
        elif path == "/photo":                               # B: answers at once, but the line is narrow
            self.send_response(200)
            self.send_header("Content-Length", str(900_000))
            self.end_headers()
            for _ in range(30):
                self.wfile.write(bytes(30_000))
                time.sleep(0.045)
        elif path.startswith("/old"):                        # C: sends you from door to door
            n = int(path[4:] or 0)
            time.sleep(0.22)
            if n < 5:
                self.reply(b"", 302, Location=f"/old{n + 1}")
            else:
                self.reply(b"here at last\n")
        elif path == "/shop":                                # D: small, but it needs 20 more files, one after the other
            self.reply(b"\n".join(b"/part%d" % n for n in range(20)) + b"\n", X_Needs="20 parts, one after the other")
        elif path.startswith("/part"):
            time.sleep(0.06)
            self.reply(b"part\n")
        elif path == "/search":                              # E: usually quick, now and then terribly slow
            time.sleep(1.5 if next(COUNT) % 12 == 0 else 0.04)
            self.reply(b"found\n")
        elif path == "/till":                                # F: quick on its own, but serves only one customer at a time
            with ONE_AT_A_TIME:
                time.sleep(0.12)
            self.reply(b"thank you\n")
        else:
            self.reply(b"no such page\n", 404)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print("http://127.0.0.1:8076/  (Ctrl-C ends it)")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8076), Ward).serve_forever()
