"""python3 crash.py [rounds]: a program writes as fast as it can and reports every number the store has confirmed.
We kill it without warning at a random moment, open the store again, and look for every single number."""
import os
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import kv

WRITER = """
import sys, kv
store = kv.Store(sys.argv[1], limit=300, merge_at=3)
n = int(sys.argv[2])
while True:
    store.put(f"{n:08}", b"value %d" % n)
    print(n, flush=True)                          # only after put() has returned
    n += 1
"""

folder, last, total = tempfile.mkdtemp(), 0, 0
for round in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 6):
    writer = subprocess.Popen([sys.executable, "-c", WRITER, folder, str(last + 1)], stdout=subprocess.PIPE, text=True)
    time.sleep(random.uniform(0.3, 1.2))
    os.kill(writer.pid, signal.SIGKILL)
    confirmed = [int(n) for n in writer.stdout.read().split()]
    last = max(confirmed, default=last)
    store = kv.Store(folder)
    missing = [n for n in range(1, last + 1) if store.get(f"{n:08}") != b"value %d" % n]
    extra = sum(1 for _ in store.scan(f"{last + 1:08}"))
    print(f"round {round}: killed after {len(confirmed):5} writes, {last:6} confirmed in all, missing: {len(missing)}, written but not yet confirmed: {extra}")
    last += extra
    store.close()
shutil.rmtree(folder)
