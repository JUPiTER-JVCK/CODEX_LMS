"""A local service that ignores PORT. Fix it so it reads PORT, then prove it on two ports.
The fixed service still listens on 127.0.0.1. Cloud Run expects 0.0.0.0. This local run does not.
"""
import socketserver
from http.server import BaseHTTPRequestHandler, HTTPServer

# This ignores the environment. Cloud Run chooses the port and sets PORT.
PORT = 8080


class Quiet(HTTPServer):
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name = '127.0.0.1'
        self.server_port = self.server_address[1]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = ('shop ready on %s\n' % PORT).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


def main():
    server = Quiet(('127.0.0.1', PORT), Handler)
    print('listening on 127.0.0.1:%s' % PORT, flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
