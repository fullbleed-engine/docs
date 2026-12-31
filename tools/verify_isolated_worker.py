"""Print from the public ZIP and check FastAPI responses against the sample PDFs."""

import asyncio
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import httpx

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets/isolated-worker"
ARCHIVE = ASSETS / "project.zip"
GUIDE = ROOT / "docs/guides/python-pdf-timeout.md"
# The two Python sources below come from fullbleed-engine/fullbleed-official
# commit 07d5475268cd3bc699a9a2198c2e510c2690b42a.
HASHES = {
    "fullbleed_worker.py": "c03577c80b47c75854f192063d11a795b29f82f0b8b90d46703b76da056bec1c",
    "press.py": "d90bf7125b52f76961b8a09bcb67ce1f48f4da943c8b9f13ae5a72f112b99755",
}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def unpack(project):
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = {"README.md", "LICENSE", "app.py", *HASHES}
        require(sorted(archive.namelist()) == sorted(names), "Unexpected project contents")
        for name in names:
            data = archive.read(name)
            if name in HASHES:
                require(hashlib.sha256(data).hexdigest() == HASHES[name], name)
            if name == "app.py":
                block = "```python\n" + data.decode("utf8") + "```"
                require(block in GUIDE.read_text(encoding="utf8"), "FastAPI example differs")
            (project / name).write_bytes(data)


async def check_web(project, samples):
    sys.path.insert(0, str(project))
    import app
    require(Path(app.__file__).resolve() == project / "app.py", "Wrong app loaded")
    transport = httpx.ASGITransport(app=app.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        keys = list(samples)
        replies = await asyncio.gather(*(client.get("/proof/" + key) for key in keys))
        for key, response in zip(keys, replies):
            require(response.status_code == 200 and response.content == samples[key], key)
            require(response.headers["content-type"] == "application/pdf", "Content type")
            require(response.headers["cache-control"] == "private, no-store", "Cache policy")
            require(response.headers["content-disposition"] == f'inline; filename="press-{key}"', key)
        require((await client.get("/proof/999.pdf")).status_code == 404, "Unknown job")
        for code, status in [("BUSY", 503), ("TIMEOUT", 504), ("RENDER_FAILED", 500)]:
            with patch.object(app.renderer, "render_pdf", side_effect=app.RenderError(code)):
                response = await client.get("/proof/341.pdf")
                require(response.status_code == status and code not in response.text, code)
                if code == "BUSY":
                    require(response.headers.get("retry-after") == "2", "Retry hint")


def main():
    require(version("fullbleed") == "2.5.66", "Use the version in the guide")
    with tempfile.TemporaryDirectory() as work:
        project = Path(work).resolve()
        unpack(project)
        subprocess.run([sys.executable, "-B", "press.py", "proof"], cwd=project, check=True, timeout=60)
        samples = {}
        for key in ("341.pdf", "342.pdf"):
            name = "press-" + key
            data = (project / "proof" / name).read_bytes()
            require(data.startswith(b"%PDF-") and data == (ASSETS / name).read_bytes(), name)
            samples[key] = data
        require(samples["341.pdf"] != samples["342.pdf"], "Expected two distinct editions")
        asyncio.run(check_web(project, samples))
    print(json.dumps({"ok": True, "cli_pdfs": 2, "fastapi_pdfs": 2, "error_responses": 4}))


if __name__ == "__main__":
    main()
