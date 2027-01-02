"""Small negative controls for the Conda channel builder. No network access."""
from __future__ import annotations

from base64 import urlsafe_b64encode
from hashlib import sha256
import bz2
import io
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import prepare_conda_channel as channel


def wheel(extra=None, skip=None, tag="cp310-abi3-win_amd64", version="2.5.59"):
    info = f"fullbleed-{version}.dist-info/"
    files = {
        info + "METADATA": f"Name: fullbleed\nVersion: {version}\nRequires-Python: >=3.10\n".encode(),
        info + "WHEEL": f"Tag: {tag}\n".encode(),
        info + "entry_points.txt": b"[console_scripts]\nfullbleed=fullbleed_cli.cli:main\n",
        info + "licenses/LICENSE": b"MIT",
        "fullbleed/_fullbleed.pyd": b"test stub",
        "fullbleed/__init__.py": b"",
    }
    files.update(extra or {})
    record = info + "RECORD"
    rows = []
    for path, data in files.items():
        if path != skip:
            checksum = urlsafe_b64encode(sha256(data).digest()).decode().rstrip("=")
            rows.append(f"{path},sha256={checksum},{len(data)}\n")
    files[record] = ("".join(rows) + record + ",,\n").encode()
    stream = io.BytesIO()
    with ZipFile(stream, "w") as package:
        for path, data in files.items():
            package.writestr(path, data)
    return stream.getvalue()


class CondaChannelTests(unittest.TestCase):
    def test_reject_altered_download(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "sample.whl").write_bytes(b"xyz")
            with self.assertRaisesRegex(ValueError, "failed verification"):
                channel.wheel_bytes("2.5.59", "sample.whl", {"size": 3, "sha256": "0"*64}, path)

    def test_reject_unsafe_paths_or_an_extra_binary(self):
        for path in ("fullbleed/../outside", "fullbleed/Extra.dll", "fullbleed/__INIT__.py",
                     "fullbleed\\outside", "scripts/foo", "/fullbleed/foo", "fullbleed//x"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                channel.contents(wheel({path: b"extra"}), "2.5.59", "win_amd64")

    def test_reject_incomplete_record_and_abi_change(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            channel.contents(wheel(skip="fullbleed/__init__.py"), "2.5.59", "win_amd64")
        with self.assertRaisesRegex(ValueError, "ABI"):
            channel.contents(wheel(tag="cp312-cp312-win_amd64"), "2.5.59", "win_amd64")

    def test_require_matching_release_dependencies(self):
        changed = {"fullbleed-2.5.59.dist-info/METADATA":
                   b"Name: fullbleed\nVersion: 2.5.59\nRequires-Python: >=3.10\nRequires-Dist: pillow\n"}
        with self.assertRaisesRegex(ValueError, "requirements"):
            channel.contents(wheel(changed), "2.5.59", "win_amd64")

    def test_saved_environment_remains_installable_after_an_update(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            pin = root / "release.json"
            targets = {"win-64": channel.TARGETS["win-64"]}

            def release(path):
                version = path.stem
                name = f"fullbleed-{version}-cp310-abi3-win_amd64.whl"
                data = (root / name).read_bytes()
                return version, {name: {"sha256": channel.digest(data), "size": len(data)}}

            with patch.object(channel, "TARGETS", targets), patch.object(channel, "load_release", release):
                pins = []
                versions = ("2.5.59", "2.5.60", "2.5.61", "2.5.62", "2.5.63", "2.5.64", "2.5.65", "2.5.66", "2.5.67", "2.5.68", "2.5.69", "2.5.70", "2.5.71", "2.5.72")
                for version in versions:
                    (root / f"fullbleed-{version}-cp310-abi3-win_amd64.whl").write_bytes(wheel(version=version))
                    manifest = {"version": version, "timestamp": 1797952673, "build_number": 0}
                    pin.write_bytes(channel.encoded(manifest))
                    report = channel.build(root / version, pin, root, candidate=True)
                    manifest["sha256"] = {"win-64": report["win-64"]["sha256"]}
                    pins.append(manifest)
                *previous, latest = pins
                latest["previous"] = previous
                pin.write_bytes(channel.encoded(latest))
                site = root / "site"
                self.assertEqual(channel.build(site, pin, root), report)
                self.assertIn(f"fullbleed={versions[-1]}", (site / "environment.yml").read_text())
                entries = json.loads((site / "win-64/repodata.json").read_bytes())["packages"]
                self.assertEqual({row["version"] for row in entries.values()}, set(versions))
                for name, row in entries.items():
                    blob = (site / "win-64" / name).read_bytes()
                    self.assertEqual(blob, (root / row["version"] / "win-64" / name).read_bytes())
                    self.assertIn(f"{channel.digest(blob)}  win-64/{name}", (site / "SHA256SUMS").read_text())
                hosted = root / "hosted"
                public = channel.build(hosted, pin, root, hosted=True)
                self.assertEqual((hosted / "SHA256SUMS").read_bytes(), (site / "SHA256SUMS").read_bytes())
                platform = hosted / "win-64"
                index = (platform / "repodata.json").read_bytes()
                for name in ("repodata.json", "current_repodata.json"):
                    self.assertEqual((platform / name).read_bytes(), index)
                    self.assertEqual(bz2.decompress((platform / (name + ".bz2")).read_bytes()), index)
                metadata = json.loads(index)
                self.assertEqual(metadata["repodata_version"], 2)
                self.assertEqual(metadata["info"], {"subdir": "win-64", "base_url": channel.PACKAGE_BASE})
                self.assertEqual(metadata["packages"], entries)
                for name, row in entries.items():
                    if row["version"] in versions[2:]:
                        self.assertFalse((platform / name).exists())
                        if row["version"] == versions[-1]:
                            self.assertEqual(public["win-64"]["url"], f"{channel.PACKAGE_BASE}/{name}")
                    else:
                        self.assertEqual((platform / name).read_bytes(), (site / "win-64" / name).read_bytes())
                with patch.object(channel, "wheel_bytes", return_value=wheel(version=versions[-1])), \
                        patch.object(channel, "download", return_value=b"changed"):
                    with self.assertRaisesRegex(ValueError, "Published Conda package differs"):
                        channel.build(root / "mismatch", pin, hosted=True)
                with self.assertRaisesRegex(ValueError, "candidate"):
                    channel.build(root / "unchecked", pin, root, hosted=True, candidate=True)
                previous[0]["sha256"]["win-64"] = "0" * 64
                pin.write_bytes(channel.encoded(latest))
                with self.assertRaisesRegex(ValueError, "digest changed"):
                    channel.build(root / "bad", pin, root, candidate=True)
                with self.assertRaisesRegex(ValueError, "digest changed"):
                    channel.build(root / "bad-hosted", pin, root, hosted=True)

    def test_platform_index_payload_linking_and_output_digest(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            filename = "fullbleed-2.5.59-cp310-abi3-win_amd64.whl"
            data = wheel()
            (root / filename).write_bytes(data)
            inputs = {filename: {"size": len(data), "sha256": channel.digest(data)}}
            pin = root / "release.json"
            manifest = {"version": "2.5.59", "timestamp": 1797952673, "build_number": 0,
                        "sha256": {"win-64": "0"*64}}
            pin.write_bytes(channel.encoded(manifest))
            targets = {"win-64": channel.TARGETS["win-64"]}
            with patch.object(channel, "TARGETS", targets), patch.object(
                    channel, "load_release", return_value=("2.5.59", inputs)):
                with self.assertRaisesRegex(ValueError, "digest changed"):
                    channel.build(root / "failed", pin, root)
                report = channel.build(root / "review", pin, root, candidate=True)
                manifest["sha256"]["win-64"] = report["win-64"]["sha256"]
                pin.write_bytes(channel.encoded(manifest))
                self.assertEqual(channel.build(root / "ready", pin, root), report)
            self.assertEqual(json.loads((root / "ready/noarch/repodata.json").read_bytes())["packages"], {})
            platform = root / "ready/win-64"
            index = json.loads((platform / "repodata.json").read_bytes())
            name, = index["packages"]
            item = index["packages"][name]
            self.assertEqual(item["subdir"], "win-64")
            self.assertIn("_python_abi3_support 1.*", item["depends"])
            self.assertEqual(channel.digest((platform / name).read_bytes()), item["sha256"])
            with tarfile.open(platform / name) as package:
                def read(path):
                    return package.extractfile(path).read()

                self.assertEqual(read("info/licenses/LICENSE"), b"MIT")
                self.assertEqual(json.loads(read("info/link.json"))["noarch"]["entry_points"], [channel.ENTRY])
                paths = json.loads(read("info/paths.json"))["paths"]
                self.assertEqual(sorted(p["_path"] for p in paths), read("info/files").decode().splitlines())
                for p in paths:
                    self.assertEqual(channel.digest(read(p["_path"])), p["sha256"])
                    self.assertTrue(p["_path"].startswith("site-packages/"))


if __name__ == "__main__":
    unittest.main()
