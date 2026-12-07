"""Serve https://localhost:8443/ with one of the book's lab certificates. Lab use only.

    python3 serve.py                  # healthy: leaf + intermediate, trusted once you add ca.pem to a lab trust store
    python3 serve.py expired          # also: future, wronghost, selfsigned, leaf-only
"""
import http.server
import os
import ssl
import sys
import tempfile

# Each case sends a leaf and, except where the case is about the chain, the issuing CA after it, as a real server should.
CASES = {
    'good': (['leaf-localhost.pem', 'issuing-ca.pem'], 'leaf-localhost.key'),
    'leaf-only': (['leaf-localhost.pem'], 'leaf-localhost.key'),
    'expired': (['leaf-expired.pem', 'issuing-ca.pem'], 'leaf-localhost.key'),
    'future': (['leaf-future.pem', 'issuing-ca.pem'], 'leaf-localhost.key'),
    'wronghost': (['leaf-wronghost.pem', 'issuing-ca.pem'], 'leaf-localhost.key'),
    'selfsigned': (['selfsigned.pem'], 'rogue.key'),
}
case = sys.argv[1] if len(sys.argv) > 1 else 'good'
if case not in CASES:
    sys.exit('cases: ' + ', '.join(CASES))
certs, key = CASES[case]
with tempfile.NamedTemporaryFile('w', suffix='.pem', delete=False) as chain:
    for c in certs:
        chain.write(open(c).read())
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(chain.name, key)
os.unlink(chain.name)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8443), http.server.SimpleHTTPRequestHandler)
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
print('serving', case, 'on https://localhost:8443/  (Ctrl-C to stop)')
srv.serve_forever()
