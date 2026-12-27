"""Local service for the Google Cloud chapter. It reads PORT and listens on 127.0.0.1.
This is not Cloud Run. Cloud Run injects PORT and expects the container to listen on 0.0.0.0.
"""
import os
import socketserver
from http.server import BaseHTTPRequestHandler, HTTPServer


class Quiet(HTTPServer):
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name = '127.0.0.1'
        self.server_port = self.server_address[1]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        port = os.environ['PORT']
        body = ('shop ready on %s\n' % port).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


def main():
    port = int(os.environ['PORT'])
    server = Quiet(('127.0.0.1', port), Handler)
    print('listening on 127.0.0.1:%s' % port, flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
