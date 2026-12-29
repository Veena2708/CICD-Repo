"""Verify artifact hashes and HTTP delivery on an ephemeral loopback server."""
import hashlib
import json
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

from build import ASSETS, MANIFEST, ROOT


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def verify(dist: Path):
    expected = set(ASSETS) | {MANIFEST}
    if {p.name for p in dist.iterdir()} != expected:
        raise ValueError("Unexpected or missing distribution files.")
    if any(p.is_symlink() or not p.is_file() for p in dist.iterdir()):
        raise ValueError("Distribution must contain only regular files.")
    manifest = json.loads((dist / MANIFEST).read_text(encoding="utf-8"))
    if set(manifest) != set(ASSETS):
        raise ValueError("Manifest entries do not match the asset allowlist.")
    for name in ASSETS:
        if hashlib.sha256((dist / name).read_bytes()).hexdigest() != manifest[name]:
            raise ValueError(f"Hash mismatch: {name}")

    handler = partial(QuietHandler, directory=str(dist))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            address = f"http://127.0.0.1:{server.server_port}"
            routes = {"/": "index.html", "/styles.css": "styles.css", "/app.js": "app.js", "/manifest.json": MANIFEST}
            for route, name in routes.items():
                with urlopen(address + route, timeout=5) as response:
                    if response.status != 200 or response.read() != (dist / name).read_bytes():
                        raise ValueError(f"HTTP smoke check failed: {route}")
        finally:
            server.shutdown()
            thread.join(timeout=5)
    return len(routes)


if __name__ == "__main__":
    print(f"Artifact manifest verified; {verify(ROOT / 'dist')} HTTP smoke checks passed.")
