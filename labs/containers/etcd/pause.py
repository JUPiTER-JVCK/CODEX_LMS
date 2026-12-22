"""Write a number ten times a second and report every gap: python3 pause.py [seconds]. Uses the HTTP interface of etcd."""
import base64, json, sys, time, urllib.request

NODES = [f"http://127.0.0.1:{n}2379" for n in (1, 2, 3)]

def ask(node, path, **body):
    data = json.dumps({k: base64.b64encode(v.encode()).decode() for k, v in body.items()}).encode()
    with urllib.request.urlopen(urllib.request.Request(node + path, data, {"Content-Type": "application/json"}), timeout=1) as answer:
        return json.load(answer)

end, number, last, written = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 30), 0, time.time(), []
while time.time() < end:
    number += 1
    for node in NODES:
        try:
            ask(node, "/v3/kv/put", key=f"n/{number:05}", value=str(number))
        except OSError:
            continue                                     # dead or without a majority: ask the next one
        if time.time() - last > 0.5:
            print(f"no write for {time.time() - last:.1f} s, then number {number} was accepted")
        written.append(number)
        last = time.time()
        break
    time.sleep(0.1)

for node in NODES:
    try:
        found = ask(node, "/v3/kv/range", key="n/", range_end="n0")
        stored = {int(base64.b64decode(kv["value"])) for kv in found.get("kvs", [])}
        print(node, "has", len(stored), "numbers;", "missing although confirmed:", sorted(set(written) - stored) or "none")
    except OSError as problem:
        print(node, "does not answer:", problem)
