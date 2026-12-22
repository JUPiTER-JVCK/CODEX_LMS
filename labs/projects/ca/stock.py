"""stock.py [WORD]: knows how much is on the shelf, and tells it only to the service "shop". The word is needed the first time."""
import http.server
import json
import sys

from authority import peer_name
from identity import Identity

SHELF = {"apples": 120, "nails": 4000}
MAY = {"shop": {"GET"}, "delivery": {"GET", "PUT"}}                  # who may do what


class Stock(http.server.BaseHTTPRequestHandler):
    def answer(self, status, body):
        data = json.dumps(body).encode() + b"\n"
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_one(self):
        who = peer_name(self.connection)                             # TLS has checked that it is true. Whether they may is up to us.
        if self.command not in MAY.get(who, ()):
            return self.answer(403, f"{who} may not {self.command}")
        item = self.path.strip("/")
        if self.command == "PUT":
            SHELF[item] = int(self.rfile.read(int(self.headers["Content-Length"])))
        self.answer(200, {item: SHELF.get(item, 0), "asked by": who})

    do_GET = do_PUT = handle_one

    def log_message(self, *_):
        pass


def serve(me, port=9443):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", port), Stock)
    s.socket = me.server_context().wrap_socket(s.socket, server_side=True)
    return s


if __name__ == "__main__":
    service = serve(Identity("stock", "https://localhost:8443", "ca/root.pem", *sys.argv[1:]))
    print("stock answers on https://localhost:9443", flush=True)
    service.serve_forever()
