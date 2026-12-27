"""Origin for the Cloudflare cache project. Listens on 127.0.0.1 port 8798.
The server name is set here, so the bind does not wait on a host-name lookup.
"""
import socketserver
from http.server import BaseHTTPRequestHandler, HTTPServer

BODY = b'origin body'


class Origin(HTTPServer):
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name = '127.0.0.1'
        self.server_port = self.server_address[1]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        print('origin saw %s' % self.path, flush=True)
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(BODY)))
        self.end_headers()
        self.wfile.write(BODY)

    def log_message(self, fmt, *args):
        return


def main():
    server = Origin(('127.0.0.1', 8798), Handler)
    print('origin on 127.0.0.1:8798', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
