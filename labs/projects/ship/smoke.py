"""python3 smoke.py [ADDRESS]: opens every page in a real browser and fails if one of them reports an error.
Without an address it serves the folder site/ itself. Needs: python3 -m pip install playwright && playwright install chromium"""
import functools
import http.server
import sys
import threading

from playwright.sync_api import sync_playwright


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def local():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory="site"))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}/"


def main(home):
    failed = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda e: failed.append(f"{page.url}: {e}"))
        page.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 and not r.url.endswith("favicon.ico") else None)
        page.goto(home, wait_until="networkidle")
        links = [link for link in page.eval_on_selector_all("a[href]", "as => as.map(a => a.href)") if link.startswith(home)]
        if not links:
            failed.append(f"{home}: the front page leads nowhere")
        for link in links:
            page.goto(link, wait_until="networkidle")
            print(f"{page.title()!r}", link)
            if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                failed.append(f"{link}: wider than the screen")
        browser.close()
    return failed


if __name__ == "__main__":
    problems = main(sys.argv[1] if len(sys.argv) > 1 else local())
    print("\n".join(problems) or "every page opens without an error")
    sys.exit(bool(problems))
