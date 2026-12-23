"""Package verified Fullbleed release wheels for the first-party Conda channel."""
from __future__ import annotations

import argparse
import base64
import bz2
import csv
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from python_wheels import RELEASES, TOOLS, load_release, unique_keys

MANIFEST = TOOLS / "conda-release.json"
HOST = "https://docs.fullbleed.dev/conda"
PACKAGE_BASE = "https://github.com/fullbleed-engine/docs/releases/download/conda-packages"
# Keep the URLs that appeared in pre-CEP-15 package manifests and lock files.
LEGACY_VERSIONS = frozenset({"2.5.59", "2.5.60"})
# Use an architecture-specific subdirectory even with the Python link type.
# A solver must never select a Windows extension for another platform.
TARGETS = {
    "linux-64": ("manylinux_2_17_x86_64.manylinux2014_x86_64", "x86_64", ["__glibc >=2.17,<3.0.a0", "libgcc"]),
    "linux-aarch64": ("manylinux_2_17_aarch64.manylinux2014_aarch64", "aarch64", ["__glibc >=2.17,<3.0.a0", "libgcc"]),
    "osx-64": ("macosx_10_12_x86_64", "x86_64", ["__osx >=10.12"]),
    "osx-arm64": ("macosx_11_0_arm64", "arm64", ["__osx >=11.0"]),
    "win-64": ("win_amd64", "x86_64", ["__win", "vc14_runtime", "ucrt"]),
}
ENTRY = "fullbleed = fullbleed_cli.cli:main"


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def download(url, size):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent": "Fullbleed release builder"}), timeout=90) as r:
                return r.read(size + 1)
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def wheel_bytes(version, filename, metadata, local):
    if local is not None:
        data = (local / filename).read_bytes()
    else:
        data = download(f"{RELEASES}/v{version}/{filename}", metadata["size"])
    if len(data) != metadata["size"] or digest(data) != metadata["sha256"]:
        raise ValueError("Release wheel failed verification: " + filename)
    return data


def contents(data, version, target):
    """Read the exact installed payload. Never extract or run the input wheel."""
    dist = f"fullbleed-{version}.dist-info"
    record = f"{dist}/RECORD"
    files = {}
    with ZipFile(io.BytesIO(data)) as wheel:
        names = set()
        for info in wheel.infolist():
            name = info.filename
            path = PurePosixPath(name)
            if (name.casefold() in names or name != str(path) or path.is_absolute()
                    or not path.parts or path.parts[0] not in {dist, "fullbleed", "fullbleed_assets", "fullbleed_cli"}
                    or ".." in path.parts or "\\" in name or ":" in name
                    or (info.external_attr >> 16) & 0o170000 not in (0, 0o100000)):
                raise ValueError("Unsafe or unexpected wheel member: " + name)
            names.add(name.casefold())
            files[name] = wheel.read(info)
    for name, checksum, size in csv.reader(io.StringIO(files[record].decode())):
        if name.casefold() not in names:
            raise ValueError("Duplicate or unexpected RECORD entry: " + name)
        names.remove(name.casefold())
        if name == record and not checksum and not size:
            continue
        actual = base64.urlsafe_b64encode(hashlib.sha256(files[name]).digest()).decode().rstrip("=")
        if checksum != "sha256=" + actual or size != str(len(files[name])):
            raise ValueError("Wheel member failed verification: " + name)
    if names:
        raise ValueError("Incomplete wheel RECORD")
    metadata = BytesParser().parsebytes(files[f"{dist}/METADATA"])
    wheel = BytesParser().parsebytes(files[f"{dist}/WHEEL"])
    scripts = files[f"{dist}/entry_points.txt"].decode().replace(" ", "").splitlines()
    binary = "fullbleed/_fullbleed" + (".pyd" if target == "win_amd64" else ".abi3.so")
    natives = {p for p in files if p.lower().endswith((".so", ".pyd", ".dll", ".dylib"))}
    if (metadata["Name"] != "fullbleed" or metadata["Version"] != version
            or metadata["Requires-Python"] != ">=3.10" or metadata.get_all("Requires-Dist")
            or wheel.get_all("Tag") != ["cp310-abi3-" + target]
            or natives != {binary} or f"{dist}/licenses/LICENSE" not in files
            or scripts != ["[console_scripts]", ENTRY.replace(" ", "")]):
        raise ValueError("Review the Python or ABI requirements for this wheel")
    return files


def archive(payload, info, timestamp):
    paths = []
    for path, data in sorted(payload.items()):
        paths.append({"_path": path, "path_type": "hardlink",
                      "sha256": digest(data), "size_in_bytes": len(data)})
    info["info/paths.json"] = encoded({"paths_version": 1, "paths": paths})
    info["info/files"] = "".join(path + "\n" for path in sorted(payload)).encode()
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:bz2", format=tarfile.PAX_FORMAT) as out:
        for path, data in sorted({**info, **payload}.items()):
            item = tarfile.TarInfo(path)
            item.size = len(data)
            item.mtime = timestamp
            item.mode = 0o644
            out.addfile(item, io.BytesIO(data))
    return stream.getvalue()


def package(version, timestamp, number, subdir, wheels, local):
    target, arch, runtime = TARGETS[subdir]
    wheel = f"fullbleed-{version}-cp310-abi3-{target}.whl"
    meta = wheels[wheel]
    data = wheel_bytes(version, wheel, meta, local)
    source = {"url": f"{RELEASES}/v{version}/{wheel}", "sha256": meta["sha256"]}
    files = contents(data, version, target)
    # Keep the same interpreter constraints as the tested abi3 wheels. The
    # conda-forge ABI support metapackage selects CPython with the GIL.
    build = f"py310h{meta['sha256'][:7]}_{number}"
    index = {
        "name": "fullbleed", "version": version, "license": "MIT",
        "platform": subdir.split("-")[0], "arch": arch, "subdir": subdir,
        "build": build, "build_number": number, "timestamp": timestamp * 1000,
        "depends": ["python >=3.10,<3.16.0a0", "cpython >=3.10,<3.16.0a0",
                    "_python_abi3_support 1.*", *runtime],
        "noarch": "python",
    }
    link = {"package_metadata_version": 1, "noarch": {"type": "python", "entry_points": [ENTRY]}}
    about = {"home": "https://fullbleed.dev/", "license": "MIT",
             "dev_url": "https://github.com/fullbleed-engine/fullbleed-official",
             "doc_url": "https://docs.fullbleed.dev/",
             "summary": "Generate PDFs and PNG previews from HTML, CSS and Python components."}
    info = {"info/index.json": encoded(index), "info/about.json": encoded(about),
            "info/link.json": encoded(link), "info/fullbleed-source.json": encoded(source)}
    payload = {}
    for name, content in files.items():
        payload["site-packages/" + name] = content
        if "/licenses/" in name:
            info["info/licenses/" + name.split("/licenses/", 1)[1]] = content
    result = archive(payload, info, timestamp)
    name = f"fullbleed-{version}-{build}.tar.bz2"
    return name, result, {**index, "sha256": digest(result), "size": len(result),
                          "md5": hashlib.md5(result, usedforsecurity=False).hexdigest()}, source


def release_wheels(pin, *, candidate):
    """Resolve one release. A retained version always requires the original digests."""
    version = pin["version"]
    if not isinstance(version, str) or not version or not all(c in "0123456789." for c in version):
        raise ValueError("Invalid version")
    actual, wheels = load_release(TOOLS / "python-releases" / (version + ".json"))
    if actual != version:
        raise ValueError("Mismatched wheel manifest")
    timestamp, number = pin["timestamp"], pin["build_number"]
    if type(timestamp) is not int or timestamp < 1 or type(number) is not int or number < 0:
        raise ValueError("Invalid build metadata")
    if not candidate and set(pin["sha256"]) != set(TARGETS):
        raise ValueError("Each target must have a reviewed package digest")
    return wheels


def build(destination, release, local=None, *, candidate=False, hosted=False):
    if hosted and candidate:
        raise ValueError("Review candidate archives locally before publishing")
    pin = json.loads(release.read_bytes(), object_pairs_hook=unique_keys)
    version = pin["version"]
    # Preserve exact installs from existing environment.yml files. The current
    # release alone supplies the example environment and the quickstart links.
    releases = [(pin, release_wheels(pin, candidate=candidate))]
    seen = {version}
    for prior in pin.get("previous", []):
        if prior["version"] in seen or "previous" in prior:
            raise ValueError("Expected a flat list of distinct Conda releases")
        releases.append((prior, release_wheels(prior, candidate=False)))
        seen.add(prior["version"])
    # MkDocs renders the channel's human-readable landing page first. Never
    # mix a new index with stale package archives from a previous release.
    if destination.exists():
        if destination.is_symlink() or sorted(p.name for p in destination.iterdir()) != ["index.html"]:
            raise FileExistsError("Build into a fresh site or candidate directory")
    else:
        destination.mkdir(parents=True)
    report = {}
    checksums = []
    filenames = set()
    for subdir in ["noarch", *TARGETS]:
        root = destination / subdir
        root.mkdir()
        packages = {}
        if subdir != "noarch":
            for release_pin, wheels in releases:
                current = release_pin is pin
                filename, data, index, src = package(
                    release_pin["version"], release_pin["timestamp"], release_pin["build_number"],
                    subdir, wheels, local,
                )
                if not (candidate and current) and index["sha256"] != release_pin["sha256"][subdir]:
                    raise ValueError("Conda package digest changed: " + filename)
                # GitHub Releases has a single filename namespace for all platforms.
                if filename in filenames:
                    raise ValueError("Duplicate Conda package filename: " + filename)
                filenames.add(filename)
                if hosted and local is None:
                    if download(f"{PACKAGE_BASE}/{filename}", len(data)) != data:
                        raise ValueError("Published Conda package differs: " + filename)
                if not hosted or release_pin["version"] in LEGACY_VERSIONS:
                    (root / filename).write_bytes(data)
                packages[filename] = index
                checksums.append(f"{index['sha256']}  {subdir}/{filename}\n")
                if current:
                    base = PACKAGE_BASE if hosted else f"{HOST}/{subdir}"
                    report[subdir] = {"url": f"{base}/{filename}", "source": src,
                                      "sha256": index["sha256"], "size": index["size"]}
                print(subdir, filename, index["sha256"], flush=True)
        info = {"subdir": subdir}
        if hosted and packages:
            info["base_url"] = PACKAGE_BASE
        repodata = encoded({"info": info, "packages": packages, "packages.conda": {},
                            "repodata_version": 2 if "base_url" in info else 1, "removed": []})
        for name in ("repodata.json", "current_repodata.json"):
            (root / name).write_bytes(repodata)
            (root / (name + ".bz2")).write_bytes(bz2.compress(repodata))
    (destination / "packages.json").write_bytes(encoded(report))
    (destination / "environment.yml").write_bytes((
        f"name: fullbleed-demo\nchannels:\n  - {HOST}\n  - conda-forge\n  - nodefaults\n"
        f"dependencies:\n  - python=3.12\n  - fullbleed={version}\n"
    ).encode())
    (destination / "SHA256SUMS").write_bytes("".join(checksums).encode())
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("--wheels", type=Path, help="Verify local release wheels instead of downloading")
    parser.add_argument("--candidate", action="store_true", help="Print hashes for a new release outside the site")
    args = parser.parse_args()
    directory = args.site / ("conda-candidate" if args.candidate else "conda")
    build(directory, MANIFEST, args.wheels, candidate=args.candidate, hosted=not args.candidate)
