"""Prepare the original Bootstrap alpha wheels for archive checks, without PyPI."""
import argparse
import json
from pathlib import Path

from build_component_preview_starter import build_installer

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/fullbleed-engine/fullbleed-official"
ARCHIVES = {"alpha": "2.6.0a1", "alpha2": "2.6.0a2"}


def github_wheels(channel, wheels):
    """Change only the origin. Keep every original filename and SHA-256."""
    version = ARCHIVES[channel]
    tag = "v" + version
    if wheels["package_version"] != version or wheels["release_url"] != f"{REPO}/releases/tag/{tag}":
        raise ValueError("Unexpected historical Bootstrap release")
    files = []
    for record in wheels["files"]:
        name = record["file"]
        if not name.startswith(f"fullbleed-{version}-cp310-abi3-") or not name.endswith(".whl") or any(
            c not in "abcdefghijklmnopqrstuvwxyz0123456789._-" for c in name
        ):
            raise ValueError(f"Unexpected wheel name {name}")
        files.append({**record, "url": f"{REPO}/releases/download/{tag}/{name}"})
    return {**wheels, "release_tag": tag, "files": files}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", required=True, choices=ARCHIVES)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source = ROOT / f"examples/bootstrap-{args.channel}"
    upstream = json.loads((source / "upstream.json").read_bytes())
    if upstream["repository"] != REPO:
        raise ValueError("Unexpected source repository")
    upstream["engine_wheels"] = github_wheels(args.channel, upstream["engine_wheels"])
    args.out.mkdir(parents=True, exist_ok=True)
    build_installer(upstream, source=args.out)
