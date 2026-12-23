"""Exercise the Conda channel as a user, including the two current Python quickstarts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent

from pypdf import PdfReader

from prepare_conda_channel import HOST, MANIFEST, PACKAGE_BASE, TOOLS


def verify(manager, channel, python, prefix, out, upgrade, local=None):
    pin = json.loads(MANIFEST.read_bytes())
    version = pin["version"]
    if prefix.exists() or out.exists():
        raise FileExistsError("Choose unused prefix and output directories")
    out.mkdir(parents=True)
    executable = shutil.which(manager)
    if not executable:
        raise FileNotFoundError(manager)
    tool = [executable]
    env = os.environ.copy()
    micromamba = "micromamba" in Path(executable).name.lower()
    if micromamba:
        env.pop("MAMBARC", None)
        env.pop("CONDARC", None)
        tool.append("--no-rc")
    channels = ["--override-channels", "-c", channel, "-c", "conda-forge"]
    target = ["--prefix", str(prefix)]

    def execute(*args):
        result = subprocess.run([*tool, *args], cwd=out, stdout=subprocess.PIPE, env=env, text=True, timeout=600)
        if result.returncode:
            print(result.stdout[-1600:], file=sys.stderr)
            result.check_returncode()
        return result.stdout.strip()

    def run(*args):
        return execute("run", *target, *args)

    def install(operation, minor):
        flags = ["--no-pyc"] if micromamba else ["--solver", "libmamba"]
        execute(operation, "-y", *flags, *target, *channels, "python=" + minor, "fullbleed=" + version)
        record, = (prefix / "conda-meta").glob("fullbleed-*.json")
        pkg = json.loads(record.read_bytes())
        assert pkg["version"] == version and pkg["sha256"] == pin["sha256"][pkg["subdir"]], pkg["name"]
        expected = f"{PACKAGE_BASE}/{pkg['fn']}"
        if local is not None:
            index = json.loads((local / pkg["subdir"] / "repodata.json").read_bytes())
            if index["repodata_version"] == 1:
                expected = f"{channel}/{pkg['subdir']}/{pkg['fn']}"
        assert pkg["url"] == expected, pkg["url"]
        assert run("fullbleed", "--version") == "fullbleed-cli " + version
        run("fullbleed", "doctor", "--strict")
        # Micromamba 2.10 also interprets the nested --json flag and appends
        # its own log record after the Fullbleed CLI's JSON document.
        raw = run("fullbleed", "doctor", "--strict", "--json")
        doctor, end = json.JSONDecoder().raw_decode(raw)
        if raw[end:].strip():
            assert micromamba
            assert json.loads(raw[end:]) == {"log_history": []}
        assert doctor["ok"] and doctor["python"].startswith(minor + ".")
        (out / f"doctor-{minor}.json").write_text(json.dumps(doctor, indent=2) + "\n", encoding="utf-8")
        return dict(platform=pkg["subdir"], python=doctor["python"], sha256=pkg["sha256"], version=version)

    def check(path, text):
        reader = PdfReader(path)
        assert len(reader.pages) == 1, path
        body = reader.pages[0].extract_text()
        for part in text:
            assert part in body, (path, part, body[:180])
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def quickstart(minor):
        source = (TOOLS.parent / "docs/getting-started/quickstart.md").read_text(encoding="utf-8")
        samples = re.findall(r'^=== "(HTML/CSS|Python components)"\n\s*\n    ```python\n(.*?)    ```',
                             source, flags=re.M | re.S)
        assert [label for label, _ in samples] == ["HTML/CSS", "Python components"]
        hashes = []
        for name, (_, code) in zip(("html", "components"), samples):
            script = out / (name + ".py")
            script.write_text(dedent(code), encoding="utf-8")
            run("python", "-I", script.name)
            result = out / f"{name}-{minor}.pdf"
            (out / "invoice.pdf").rename(result)
            hashes.append(check(result, ["Invoice INV-1042", "USD 1,200.00"]))
        assert hashes[0] == hashes[1], hashes
        return hashes[0]

    report = {"client": execute("--version"), "installs": [install("create", python)]}
    report["invoice"] = quickstart(python)
    guide = (TOOLS.parent / "docs/conda.md").read_text(encoding="utf-8")
    label, = re.findall(r"^```python\n(.*?)^```", guide, flags=re.M | re.S)
    (out / "label.py").write_text(label, encoding="utf-8")
    run("python", "-I", "label.py")
    report["label"] = check(out / "label.pdf", ["Studio pickup", "Order FB-8739"])
    box = PdfReader(out / "label.pdf").pages[0].mediabox
    assert (box.width, box.height) == (288, 144)
    run("fullbleed", "demo")
    folder = out / "fullbleed-demo"
    pdf = folder / "output/invoice.pdf"
    report["demo"] = check(pdf, ["FB-1042", "Design workshop"])
    shutil.copyfile(pdf, out / "original.pdf")
    data = folder / "data.json"
    invoice = json.loads(data.read_bytes())
    invoice["invoice_number"] = "FB-8739"
    data.write_text(json.dumps(invoice), encoding="utf-8")
    run("python", "fullbleed-demo/report.py")
    report["edited"] = check(pdf, ["FB-8739", "Design workshop"])
    assert report["edited"] != report["demo"] and "FB-1042" not in PdfReader(pdf).pages[0].extract_text()
    if upgrade:
        report["installs"].append(install("install", upgrade))
        assert quickstart(upgrade) == report["invoice"]
    remove_channels = [] if micromamba else ["--solver", "libmamba", *channels]
    execute("remove", "-y", *target, *remove_channels, "fullbleed")
    (out / "removed.py").write_text(
        "from importlib.util import find_spec\n"
        "assert not any(find_spec(n) for n in ('fullbleed','fullbleed_cli','fullbleed_assets'))\n",
        encoding="utf-8",
    )
    run("python", "-I", "removed.py")
    assert not any((prefix / folder / name).exists() for folder, name in
                   (("bin", "fullbleed"), ("Scripts", "fullbleed.exe"), ("Scripts", "fullbleed-script.py")))
    report["removed"] = True
    (out / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manager", default="micromamba")
    parser.add_argument("--channel", type=Path, help="Local channel. Omit to use the published URL")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--python", default="3.12")
    parser.add_argument("--upgrade", help="Also test changing Python to this minor release")
    args = parser.parse_args()
    channel = args.channel.resolve().as_uri() if args.channel else HOST
    with TemporaryDirectory() as temp:
        verify(args.manager, channel, args.python, Path(temp) / "fullbleed-test", args.out.resolve(), args.upgrade, args.channel)
