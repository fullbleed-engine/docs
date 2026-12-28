"""Bundle the checked Node invoice and report project reproducibly."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/node"
OUTPUT = ROOT / "docs/assets/node"
# The browser and the Node download use the same invoice data, escaping and layout.
# Keep a runnable copy in examples/node for people who clone the repository.
BROWSER = ROOT / "docs/assets/json-invoice"
INVOICE = {
    "invoice.html": "invoice.html.txt",
    "invoice.css": "invoice.css",
    "invoice.js": "invoice.js",
    "invoice.json": "invoice.json",
    "launch.json": "launch.json",
}
for dest, name in INVOICE.items():
    (SOURCE / dest).write_bytes((BROWSER / name).read_bytes())
NAMES = [
    "LICENSE", "README.md", *INVOICE, "make-invoice.mjs", "package-lock.json",
    "package.json", "render.mjs", "report.html", "report.css", "render-report.mjs",
]
record = json.loads((SOURCE / "source.json").read_text(encoding="utf8"))
files = {}
OUTPUT.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(OUTPUT / "project.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    for name in NAMES:
        data = (SOURCE / name).read_bytes()
        files[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        info = zipfile.ZipInfo(name, (2026, 10, 2, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        archive.writestr(info, data)
record["files"] = files
record["zip_sha256"] = hashlib.sha256((OUTPUT / "project.zip").read_bytes()).hexdigest()
(OUTPUT / "project.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf8", newline="\n")
print(json.dumps({"ok": True, "files": len(files), "zip_sha256": record["zip_sha256"]}))

# The editor can fill invoice.json locally, even when opened from its offline ZIP.
# Keep its other files identical to the static download, including the npm lock.
node_files = {
    name: (SOURCE / name).read_bytes().decode("utf-8")
    for name in NAMES if name != "invoice.json"
}
(BROWSER / "node-project.json").write_text(
    json.dumps(node_files, ensure_ascii=False, separators=(",", ":")) + "\n",
    encoding="utf-8", newline="\n",
)
