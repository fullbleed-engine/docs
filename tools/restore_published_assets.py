"""Restore checksum-pinned generated assets without invoking native or frontend builds."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://docs.fullbleed.dev/"
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_TOTAL_BYTES = 128 * 1024 * 1024
PREFIXES = ("assets/browser-demo/", "assets/react-demo/", "assets/vue-demo/", "assets/playground/")
FILES = {"assets/browser-starter/edit-online.html", "assets/react-starter/edit-online.html",
         "assets/vue-starter/edit-online.html", "assets/node/guide-verification.json"}


def validate_manifest(manifest: dict) -> list[dict]:
    if (manifest.get("schema") != "fullbleed.docs-published-assets.v1"
            or manifest.get("base_url") != BASE_URL
            or not re.fullmatch(r"[0-9a-f]{40}", manifest.get("source_commit", ""))
            or type(manifest.get("source_run")) is not int or manifest["source_run"] <= 0):
        raise ValueError("Invalid published-asset provenance")
    files = manifest.get("files")
    if not isinstance(files, list) or not 1 <= len(files) <= 256:
        raise ValueError("Invalid published-asset count")
    seen = set()
    total = 0
    for item in files:
        path = item.get("path", "")
        pure = PurePosixPath(path)
        if (path != pure.as_posix() or pure.is_absolute() or ".." in pure.parts
                or not re.fullmatch(r"[A-Za-z0-9_./-]+", path)
                or not (path.startswith(PREFIXES) or path in FILES) or path in seen):
            raise ValueError(f"Unsafe or duplicate asset path: {path}")
        if (type(item.get("bytes")) is not int or not 0 < item["bytes"] <= MAX_FILE_BYTES
                or not re.fullmatch(r"[0-9a-f]{64}", item.get("sha256", ""))):
            raise ValueError(f"Invalid asset integrity record: {path}")
        seen.add(path)
        total += item["bytes"]
    if total > MAX_TOTAL_BYTES:
        raise ValueError("Published-asset bundle exceeds its size budget")
    return files


def verified_bytes(data: bytes, item: dict) -> None:
    if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise ValueError(f"Published asset changed or is incomplete: {item['path']}")


def restore(item: dict, docs: Path) -> dict:
    target = docs / item["path"]
    if not target.resolve().is_relative_to(docs.resolve()):
        raise ValueError("Asset destination escapes the docs directory")
    current = target
    while current.is_relative_to(docs):
        if current.is_symlink() or (current.exists() and getattr(current.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Asset destination traverses a link")
        current = current.parent
    if target.is_file():
        data = target.read_bytes()
        if len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"]:
            return {"path": item["path"], "source": "verified local copy"}
    url = BASE_URL + item["path"]
    with urlopen(Request(url, headers={"User-Agent": "Fullbleed-docs-content/1.0"}), timeout=60) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected asset redirect")
        data = response.read(item["bytes"] + 1)
    verified_bytes(data, item)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return {"path": item["path"], "source": "verified published copy"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("output/published-assets-verification.json"))
    args = parser.parse_args()
    manifest = json.loads((ROOT / "tools/published-assets.json").read_bytes())
    files = validate_manifest(manifest)
    with ThreadPoolExecutor(max_workers=8) as pool:
        restored = list(pool.map(lambda item: restore(item, ROOT / "docs"), files))
    report = {"ok": True, "source_commit": manifest["source_commit"],
              "source_run": manifest["source_run"], "files": restored,
              "bytes": sum(item["bytes"] for item in files)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "files": len(files), "bytes": report["bytes"]}))


if __name__ == "__main__":
    main()
