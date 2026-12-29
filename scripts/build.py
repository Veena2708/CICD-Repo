"""Package only the original, dependency-free static demonstration."""
import hashlib
import json
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("index.html", "styles.css", "app.js")
MANIFEST = "manifest.json"


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.resources = []
        self.ids = []
        self.labels = []
        self.checkboxes = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "label" and "for" in attrs:
            self.labels.append(attrs["for"])
        if tag == "input" and attrs.get("type") == "checkbox":
            self.checkboxes += 1
        for attribute in ("src", "href"):
            if attribute in attrs:
                self.resources.append(attrs[attribute])


def validate_source(source: Path):
    for name in ASSETS:
        path = source / name
        if not path.is_file() or path.is_symlink() or path.stat().st_size == 0:
            raise ValueError(f"Required regular file missing or empty: {name}")
    parser = References()
    parser.feed((source / "index.html").read_text(encoding="utf-8"))
    if set(parser.resources) != {"styles.css", "app.js"}:
        raise ValueError("Unexpected or missing page resource; only local allowlisted files are permitted.")
    if len(set(parser.ids)) != len(parser.ids) or not set(parser.labels) <= set(parser.ids):
        raise ValueError("Duplicate IDs or broken label references.")
    if parser.checkboxes != 4 or not {"status", "progress", "reset"} <= set(parser.ids):
        raise ValueError("Checklist controls missing.")


def package(source: Path, destination: Path):
    validate_source(source)
    if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
        raise ValueError("Build destination must be a normal directory.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Build into a temporary sibling; replace only the designated generated directory.
    with tempfile.TemporaryDirectory(prefix=".static-build-", dir=destination.parent) as temp:
        stage = Path(temp) / "site"
        stage.mkdir()
        manifest = {}
        for name in ASSETS:
            shutil.copyfile(source / name, stage / name)
            manifest[name] = hashlib.sha256((stage / name).read_bytes()).hexdigest()
        (stage / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if destination.exists():
            shutil.rmtree(destination)
        stage.rename(destination)
    return manifest


if __name__ == "__main__":
    result = package(ROOT / "site", ROOT / "dist")
    print(f"Packaged {len(result)} static files and their SHA-256 manifest into dist/.")
