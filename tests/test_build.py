import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build import ASSETS, MANIFEST, package, validate_source
from smoke import verify


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "source"
        self.dist = Path(self.temp.name) / "dist"
        shutil.copytree(ROOT / "site", self.source)

    def test_valid_source(self):
        validate_source(self.source)

    def test_allowlist_and_repeatable_manifest(self):
        (self.source / "legacy.mp3").write_bytes(b"dummy non-audio fixture")
        (self.source / "notes.txt").write_text("excluded")
        first = package(self.source, self.dist)
        (self.dist / "obsolete.txt").write_text("old output")
        second = package(self.source, self.dist)
        self.assertEqual(first, second)
        self.assertEqual(set(first), set(ASSETS))
        self.assertEqual({p.name for p in self.dist.iterdir()}, set(ASSETS) | {MANIFEST})
        self.assertEqual(json.loads((self.dist / MANIFEST).read_text()), first)

    def test_missing_source_fails(self):
        (self.source / "styles.css").unlink()
        with self.assertRaises(ValueError):
            package(self.source, self.dist)

    def test_external_resource_fails(self):
        path = self.source / "index.html"
        path.write_text(path.read_text().replace('href="styles.css"', 'href="https://example.invalid/styles.css"'))
        with self.assertRaises(ValueError):
            package(self.source, self.dist)

    def test_http_smoke(self):
        package(self.source, self.dist)
        self.assertEqual(verify(self.dist), 4)

    def test_tampered_artifact_fails(self):
        package(self.source, self.dist)
        (self.dist / "app.js").write_text("tampered")
        with self.assertRaisesRegex(ValueError, "Hash mismatch"):
            verify(self.dist)

    def test_symlink_destination_rejected(self):
        elsewhere = Path(self.temp.name) / "elsewhere"
        elsewhere.mkdir()
        self.dist.symlink_to(elsewhere, target_is_directory=True)
        with self.assertRaises(ValueError):
            package(self.source, self.dist)


if __name__ == "__main__":
    unittest.main()
