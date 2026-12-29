"""A pretend live broadcast of the high rendition, on http://127.0.0.1:8001/live.m3u8. Standard library only."""
import functools
import http.server
import time
from pathlib import Path

PIECES, SECONDS, WINDOW = 6, 2, 3
START = time.monotonic() - WINDOW * SECONDS          # as if we went on air a moment ago


def playlist(elapsed):
    done = max(WINDOW, int(elapsed // SECONDS))              # a segment exists only once it is complete
    first = done - WINDOW
    lines = ["#EXTM3U", "#EXT-X-VERSION:6", f"#EXT-X-TARGETDURATION:{SECONDS}", f"#EXT-X-MEDIA-SEQUENCE:{first}",
             f"#EXT-X-DISCONTINUITY-SEQUENCE:{max(first - 1, 0) // PIECES}"]
    for n in range(first, done):
        if n and n % PIECES == 0:
            lines.append("#EXT-X-DISCONTINUITY")    # the six pieces start again, and so do their clocks
        lines += [f"#EXTINF:{SECONDS}.000000,", f"high/seg{n % PIECES}.ts"]
    return "\n".join(lines) + "\n"


class Live(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/live.m3u8":
            return super().do_GET()
        body = playlist(time.monotonic() - START).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/vnd.apple.mpegurl")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", f"max-age={SECONDS // 2}")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("live playlist: http://127.0.0.1:8001/live.m3u8   (Ctrl+C to stop)")
    here = str(Path(__file__).resolve().parent)     # serve this folder only, wherever you start it from
    with http.server.ThreadingHTTPServer(("127.0.0.1", 8001), functools.partial(Live, directory=here)) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped")
