"""exporter.py: figures that no ready-made program knows. Prometheus fetches them from http://127.0.0.1:9200/metrics.

    python3 exporter.py            settings are in the environment: BACKUP_STAMP, FOLDERS, PORT
"""
import http.server
import os
import pathlib
import shutil
import time


def metric(name, kind, about, samples):
    """One figure in the text format of Prometheus. samples: [({label: value}, number)]"""
    esc = lambda v: str(v).replace("\\", r"\\").replace('"', r"\"").replace("\n", r"\n")
    lines = [f"# HELP {name} {about}", f"# TYPE {name} {kind}"]
    for labels, value in samples:
        inside = ",".join(f'{k}="{esc(v)}"' for k, v in labels.items())
        lines.append(f"{name}{{{inside}}} {value}" if inside else f"{name} {value}")
    return "\n".join(lines) + "\n"


def backup(stamp):
    """When did the backup last succeed? backup.zsh writes the time into a file. No file: 0, that is, 1970, and that will raise the alarm."""
    try:
        return int(pathlib.Path(stamp).read_text())
    except (OSError, ValueError):
        return 0


def size(folder):
    """Files and bytes below a folder. Links are not followed."""
    files = total = 0
    for path, _, names in os.walk(folder):
        for name in names:
            try:
                total += os.lstat(os.path.join(path, name)).st_size
                files += 1
            except OSError:
                pass                                                 # vanished while we were counting
    return files, total


def collect(stamp, folders):
    start = time.perf_counter()
    sizes = {f: size(f) for f in folders}
    text = metric("home_backup_last_success_timestamp_seconds", "gauge", "Time of the last complete backup.", [({}, backup(stamp))])
    text += metric("home_folder_bytes", "gauge", "Size of a folder.", [({"folder": f}, b) for f, (_, b) in sizes.items()])
    text += metric("home_folder_files", "gauge", "Number of files in a folder.", [({"folder": f}, n) for f, (n, _) in sizes.items()])
    text += metric("home_disk_free_ratio", "gauge", "Free share of the disk that holds a folder.", [({"folder": f}, round(shutil.disk_usage(f).free / shutil.disk_usage(f).total, 4)) for f in folders if os.path.isdir(f)])
    return text + metric("home_exporter_seconds", "gauge", "How long it took to collect all this.", [({}, round(time.perf_counter() - start, 4))])


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            return self.send_error(404)
        body = collect(os.environ.get("BACKUP_STAMP", ""), [f for f in os.environ.get("FOLDERS", "").split(":") if f]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 9200))), Handler).serve_forever()
