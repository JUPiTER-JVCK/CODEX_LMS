"""Prints every alarm. Replace `ring` by whatever wakes you: a mail, ntfy, a lamp."""
import http.server
import json


def ring(alert):
    text = alert["annotations"]
    print(("OVER   " if alert["status"] == "resolved" else "ALARM  ") + f"[{alert['labels']['severity']}] {text['summary']}\n       {text['do']}")


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        for alert in json.loads(self.rfile.read(int(self.headers["Content-Length"])))["alerts"]:
            ring(alert)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    http.server.HTTPServer(("0.0.0.0", 9300), Handler).serve_forever()
