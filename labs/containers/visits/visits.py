from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psycopg

PASSWORD = Path("/run/secrets/db_password").read_text().strip()

def database():
    return psycopg.connect(host="db", user="postgres", password=PASSWORD, connect_timeout=3)   # "db" is the name in compose.yaml

with database() as db:
    db.execute("CREATE TABLE IF NOT EXISTS visits (at timestamptz DEFAULT now())")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        with database() as db:
            if self.path != "/readyz":
                db.execute("INSERT INTO visits DEFAULT VALUES")
            count = db.execute("SELECT count(*) FROM visits").fetchone()[0]
        body = f"visit number {count}, counted by a database that survives\n".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
