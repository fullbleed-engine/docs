"""Pack the sample data and source used by the receipt generator."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/assets/receipt-generator"
SOURCE = BASE / "python"
FONTS = ROOT / "docs/assets/playground/fonts"
PREFIX = "fullbleed-receipt/"


def sources():
    files = {name: SOURCE / name for name in (
        "render.py", "paper.py", "requirements.txt", "receipt.txt", "item.txt", "receipt.css", "README.txt")}
    files["LICENSE.txt"] = FONTS.parent / "project/LICENSE.txt"
    files.update({"fonts/" + name: FONTS / name for name in (
        "BebasNeue-Regular.ttf", "Inter-Variable.ttf", "DMSerifDisplay-Regular.ttf",
        "DMSerifDisplay-Italic.ttf", "BebasNeue-OFL.txt", "Inter-OFL.txt", "DMSerifDisplay-OFL.txt")})
    return files


def build():
    files = {**sources(), "data.json": SOURCE / "data.json"}
    with ZipFile(BASE / "fullbleed-receipt.zip", "w") as archive:
        for name, path in sorted(files.items()):
            info = ZipInfo(PREFIX + name, (2026, 12, 19, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            raw = path.read_bytes()
            if not name.endswith(".ttf"):
                raw = raw.replace(b"\r\n", b"\n")
            archive.writestr(info, raw, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    build()
