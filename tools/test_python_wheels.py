"""Check the package client view and the pip hash pins, without a network."""
import json
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from python_wheels import TOOLS, build, load_release


class Anchors(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.attributes = dict(attrs)
            self.text = ""

    def handle_data(self, data):
        if getattr(self, "attributes", None) is not None:
            self.text += data

    def handle_endtag(self, tag):
        if tag == "a":
            self.links.append((self.text, self.attributes))
            self.attributes = None


class PythonWheelTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.site = self.root / "site"
        self.releases = TOOLS / "python-releases"

    def test_simple_index_and_versioned_requirements(self):
        build(self.site, self.releases)
        root = self.site / "simple"
        self.assertEqual(Anchors(root / "index.html").links,
                         [("fullbleed", {"href": "fullbleed/"})])
        links = Anchors(root / "fullbleed/index.html").links
        expected = {}
        for path in self.releases.glob("*.json"):
            files = json.loads(path.read_bytes())["files"]
            hashes = []
            for name, record in files.items():
                if name.endswith(".whl"):
                    digest = record["sha256"]
                    hashes.append(f"--hash=sha256:{digest}")
                    expected[name] = {
                        "href": ("https://github.com/fullbleed-engine/fullbleed-official"
                                 f"/releases/download/v{path.stem}/{name}#sha256={digest}"),
                        "data-requires-python": ">=3.10",
                    }
            expected_count = 16 if tuple(map(int, path.stem.split("."))) >= (2, 5, 65) else 15
            self.assertEqual(len(set(hashes)), expected_count)
            pins = (self.site / "install" / f"{path.stem}.txt").read_text(encoding="ascii")
            self.assertEqual(pins.replace(" \\\n    ", " ").splitlines(), [
                "--no-index", "--only-binary :all:", "--require-hashes",
                "--find-links https://docs.fullbleed.dev/simple/fullbleed/",
                " ".join([f"fullbleed=={path.stem}", *sorted(hashes)]),
            ])
        self.assertEqual(len(links), len(expected))
        self.assertEqual(dict(links), expected)

    def test_riscv64_wheel_starts_at_2_5_65(self):
        target = "manylinux_2_39_riscv64"
        for version, required in [("2.5.64", False), ("2.5.65", True)]:
            with self.subTest(version=version):
                path = self.root / f"{version}.json"
                source = self.releases / path.name
                name = f"fullbleed-{version}-cp310-abi3-{target}.whl"
                _, wheels = load_release(source)
                self.assertEqual(name in wheels, required)
                data = json.loads(source.read_bytes())
                if required:
                    del data["files"][name]
                else:
                    data["files"][name] = {"size": 1, "sha256": "a" * 64}
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "missing distribution"):
                    load_release(path)

    def test_incomplete_or_malformed_inventory_never_publishes(self):
        path = self.root / "2.5.57.json"
        source = (self.releases / path.name).read_text(encoding="utf-8")
        for problem in ("missing", "extra", "sha256", "size", "tag", "commit", "run_id"):
            with self.subTest(problem=problem):
                data = json.loads(source)
                files = data["files"]
                name = next(n for n in files if n.endswith(".whl"))
                if problem == "missing":
                    del files[name]
                elif problem == "extra":
                    files["../extra.whl"] = files[name]
                elif problem in {"sha256", "size"}:
                    files[name][problem] = "a" * 63 if problem == "sha256" else 0
                else:
                    data[problem] = {"tag": "v2.5.58", "commit": "HEAD", "run_id": True}[problem]
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(ValueError):
                    build(self.site, self.root)
                self.assertFalse(self.site.exists())
        path.write_text(source.replace('"files":', '"files": {}, "files":'), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_release(path)

    def test_no_release_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "No Python releases"):
            build(self.site, self.root)


if __name__ == "__main__":
    unittest.main()
