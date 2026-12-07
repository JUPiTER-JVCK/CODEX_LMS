"""Serve https://localhost:8443/ with one of the book's lab certificates. Lab use only.

    python3 serve.py                  # healthy: leaf + intermediate, trusted once you add ca.pem to a lab trust store
    python3 serve.py expired          # also: future, wronghost, selfsigned, leaf-only
"""
import http.server
import ssl
import sys

CASES = {
    'good': ('chain-full.pem', 'leaf-localhost.key'),
    'leaf-only': ('chain-leaf-only.pem', 'leaf-localhost.key'),
    'expired': ('leaf-expired.pem', 'leaf-localhost.key'),
    'future': ('leaf-future.pem', 'leaf-localhost.key'),
    'wronghost': ('leaf-wronghost.pem', 'leaf-localhost.key'),
    'selfsigned': ('selfsigned.pem', 'rogue.key'),
}
case = sys.argv[1] if len(sys.argv) > 1 else 'good'
cert, key = CASES[case]
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(cert, key)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8443), http.server.SimpleHTTPRequestHandler)
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
print('serving', case, 'on https://localhost:8443/  (Ctrl-C to stop)')
srv.serve_forever()
