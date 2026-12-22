"""measure.py: where does the time go?

    python3 measure.py http://127.0.0.1:8076/report              once
    python3 measure.py http://127.0.0.1:8076/search -n 40        forty times, one after the other
    python3 measure.py http://127.0.0.1:8076/till -n 10 -p 10    ten at the same time
"""
import argparse
import concurrent.futures
import http.client
import json
import time
import urllib.parse


def once(url):
    """Milliseconds for: connecting, waiting for the first byte, loading the rest. Redirects are followed and counted."""
    hops, connect, first, start = 0, 0.0, 0.0, time.perf_counter()
    while True:
        u = urllib.parse.urlsplit(url)
        c = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.hostname, u.port, timeout=30)
        t = time.perf_counter()
        c.connect()
        t1 = time.perf_counter()
        c.request("GET", (u.path or "/") + (f"?{u.query}" if u.query else ""), headers={"User-Agent": "measure"})
        r = c.getresponse()
        t2 = time.perf_counter()
        body = r.read()
        t3 = time.perf_counter()
        c.close()
        if r.status in (301, 302, 303, 307, 308) and hops < 10:
            url, hops = urllib.parse.urljoin(url, r.getheader("Location")), hops + 1
            continue
        ms = lambda x: round(x * 1000, 1)
        return {"redirects": hops, "redirected": ms(t - start), "connect": ms(t1 - t), "wait": ms(t2 - t1), "load": ms(t3 - t2), "total": ms(t3 - start), "bytes": len(body), "status": r.status}


def many(url, n=1, parallel=1):
    with concurrent.futures.ThreadPoolExecutor(parallel) as pool:
        return list(pool.map(once, [url] * n))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("url")
    p.add_argument("-n", type=int, default=1)
    p.add_argument("-p", type=int, default=1, help="how many at the same time")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    runs = many(a.url, a.n, a.p)
    if a.json:
        print(json.dumps(runs))
    else:
        for r in runs if a.n <= 12 else []:
            print(f"redirects {r['redirects']} ({r['redirected']:7.1f} ms)  connect {r['connect']:6.1f}  wait {r['wait']:7.1f}  load {r['load']:7.1f}  total {r['total']:7.1f} ms  {r['bytes']:,} bytes")
        total = sorted(r["total"] for r in runs)
        if a.n > 1:
            print(f"{a.n} runs: middle {total[len(total) // 2]:.0f} ms, 95% below {total[min(len(total) - 1, int(len(total) * 0.95))]:.0f} ms, slowest {total[-1]:.0f} ms")
