"""shop.py [WORD]: asks the stock."""
import sys
import urllib.request

from identity import Identity

me = Identity("shop", "https://localhost:8443", "ca/root.pem", *sys.argv[1:])
with urllib.request.urlopen("https://localhost:9443/apples", context=me.client_context(), timeout=5) as answer:
    print(answer.read().decode(), end="")
print(f"my certificate lives for another {me.left() / 60:.0f} minutes")
