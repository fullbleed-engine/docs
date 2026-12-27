"""Build a wheel-only Simple Repository and pip locks from reviewed release inventories."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
RELEASES = "https://github.com/fullbleed-engine/fullbleed-official/releases/download"
INDEX = "https://docs.fullbleed.dev/simple"
# Targets shared by every release in the index.
PLATFORMS = {
    "win_amd64": "Windows · x86-64",
    "win_arm64": "Windows · ARM64",
    "win32": "Windows · x86",
    "macosx_11_0_arm64": "macOS · Apple silicon",
    "macosx_10_12_x86_64": "macOS · Intel",
    **{f"manylinux_2_17_{a}.manylinux2014_{a}": f"Linux · glibc · {a}"
       for a in ("x86_64", "aarch64", "armv7l", "i686", "ppc64le", "s390x")},
    **{f"musllinux_1_2_{a}": f"Linux · musl · {a}"
       for a in ("x86_64", "aarch64", "armv7l", "i686")},
}


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key in Python inventory")
    return obj


def load_release(path: Path) -> tuple[str, dict]:
    version = path.stem
    data = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
    if (not re.fullmatch(r"(?:(?:0|[1-9][0-9]*)\.){2}(?:0|[1-9][0-9]*)", version)
            or data["tag"] != "v" + version
            or not all(re.fullmatch("[0-9a-f]{40}", data[k]) for k in ("tag_object", "commit"))
            or type(data["run_id"]) is not int or data["run_id"] < 1):
        raise ValueError(f"Invalid release identity in {path.name}")
    # Inventories also record the sdist. Never trigger a source build on a
    # platform without a compatible prebuilt wheel.
    files = data["files"]
    platforms = PLATFORMS.copy()
    if tuple(map(int, version.split("."))) >= (2, 5, 65):
        platforms["manylinux_2_39_riscv64"] = "Linux · glibc 2.39+ · riscv64"
    expected = {f"fullbleed-{version}-cp310-abi3-{platform}.whl": platform
                for platform in platforms}
    if set(files) != set(expected) | {f"fullbleed-{version}.tar.gz"}:
        raise ValueError(f"Unexpected or missing distribution in {path.name}")
    for name, record in files.items():
        if (not re.fullmatch("[0-9a-f]{64}", record["sha256"])
                or type(record["size"]) is not int or record["size"] < 1):
            raise ValueError(f"Invalid distribution metadata for {name}")
    return version, {name: {**files[name], "target": platforms[platform]}
                     for name, platform in expected.items()}


def requirements(version: str, wheels: dict) -> str:
    hashes = sorted("--hash=sha256:" + record["sha256"] for record in wheels.values())
    return (
        "--no-index\n"
        "--only-binary :all:\n"
        "--require-hashes\n"
        f"--find-links {INDEX}/fullbleed/\n"
        + " \\\n    ".join([f"fullbleed=={version}", *hashes]) + "\n"
    )


def listing(version: str, wheels: dict, *, latest: bool) -> str:
    lines = []
    for name, info in wheels.items():
        digest = info["sha256"]
        url = f"{RELEASES}/v{version}/{name}#sha256={digest}"
        # Package clients require the filename as the complete anchor text.
        lines.append(
            f'<li><strong>{escape(info["target"])}</strong>'
            f'<span>{info["size"] / 2**20:.1f} MiB</span>'
            f'<a href="{url}" data-requires-python="&gt;=3.10">{name}</a>'
            f'<details><summary>SHA-256</summary><code>{digest}</code></details></li>'
        )
    badge = "<small>Latest in this index</small>" if latest else ""
    return (f'<section><h2>Fullbleed {version} {badge}</h2>'
            f'<p>For a pinned install with hashes</p>'
            f'<pre>python -m pip install -r https://docs.fullbleed.dev/install/{version}.txt</pre>'
            '<ul>\n' + "\n".join(lines) + "\n</ul></section>")


def page(title: str, content: str) -> str:
    styles = (TOOLS / "python_wheels.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}</title>
<link rel="icon" href="/assets/brand/fullbleed-print-mark.svg">
<style>{styles}</style>
</head>
<body><main>
<header><img src="/assets/brand/fullbleed-print-mark.svg" width="32" height="32" alt="">Fullbleed</header>
<h1>{title}</h1>
{content}
</main></body>
</html>
"""


def build(site: Path, inventories: Path) -> None:
    releases = [load_release(path) for path in sorted(inventories.glob("*.json"))]
    if not releases:
        raise ValueError("No Python releases found")
    releases.sort(key=lambda item: tuple(map(int, item[0].split("."))), reverse=True)
    current = releases[0][0]
    project = site / "simple/fullbleed"
    project.mkdir(parents=True, exist_ok=True)
    locks = site / "install"
    locks.mkdir(exist_ok=True)
    root = page("Python package index", '<p>Choose a package to get its wheels and checksums.</p>'
                '<a href="fullbleed/">fullbleed</a>')
    (project.parent / "index.html").write_text(root, encoding="utf-8", newline="\n")
    intro = (
        '<p>For standard CPython 3.10–3.15 on Windows, macOS and Linux. '
        'Each wheel includes the engine, fonts and command line tools.</p>'
        '<p>Let pip choose a wheel for your machine.</p>'
        f'<pre>python -m pip install -i {INDEX} fullbleed=={current}</pre>'
        '<p>For offline use, download a wheel below from the GitHub release. '
        'The long filename identifies the processor and operating system. '
        'The cp310-abi3 tag also works on newer supported Python versions.</p>'
    )
    sections = []
    for version, wheels in releases:
        sections.append(listing(version, wheels, latest=version == current))
        (locks / f"{version}.txt").write_text(requirements(version, wheels), encoding="utf-8", newline="\n")
    (project / "index.html").write_text(
        page("Python wheels", intro + "\n".join(sections)), encoding="utf-8", newline="\n",
    )


def on_post_build(*, config, **kwargs):
    build(Path(config["site_dir"]), TOOLS / "python-releases")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination, TOOLS / "python-releases")
