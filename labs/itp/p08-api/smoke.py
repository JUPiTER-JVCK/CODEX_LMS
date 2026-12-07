#!/usr/bin/env python3
"""smoke.py: a browser smoke test through iTERMiNAL's browser pane, using itpctl.Client.
Serve the page first (python3 -m http.server 8000 in the folder that holds index.html)."""
from itpctl import Client

c = Client()
c.call('browser.open', url='http://localhost:8000/')
c.call('browser.wait', selector='form#search', timeout=10)
c.call('browser.fill', selector='form#search input[name=q]', value='hex')
c.call('browser.click', selector='form#search button')
c.call('browser.wait', selector='#results li', timeout=10)
text = c.call('browser.text', selector='#results')
assert 'hex' in str(text).lower(), text
print(c.call('browser.screenshot', path='~/lab/itp/smoke.png'))      # with no path, the PNG comes back as base64
print('smoke test passed')
