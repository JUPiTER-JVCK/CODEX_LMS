import os, signal, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ready = threading.Event()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/livez":
            self.answer(200, "alive")
        elif self.path == "/readyz":
            self.answer(200, "ready") if ready.is_set() else self.answer(503, "not now")
        elif self.path == "/slow":
            time.sleep(4)
            self.answer(200, "that took a while")
        else:
            self.answer(200, f"hello from {os.uname().nodename}, version {os.environ.get('VERSION', '1')}")

    def answer(self, status, text):
        body = (text + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def stop(*_):
    print("asked to stop", flush=True)
    ready.clear()                                                    # no new visitors, please
    threading.Thread(target=lambda: (time.sleep(2), server.shutdown())).start()

server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
server.daemon_threads = False                                        # finish what has been started
signal.signal(signal.SIGTERM, stop)
ready.set()
server.serve_forever()
server.server_close()                                                # waits for open answers
print("closed cleanly", flush=True)
