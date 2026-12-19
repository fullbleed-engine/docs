"""Test the built receipt editor, downloaded documents and Python handoff."""
import argparse
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import tempfile
from threading import Thread
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

from build_receipt_starter import sources

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/assets/receipt-generator/python"
SAMPLE = json.loads((SOURCE / "data.json").read_bytes())


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_print(pdf, image, dots):
    reader = PdfReader(BytesIO(pdf))
    [page] = reader.pages
    width, height = map(float, (page.mediabox.width, page.mediabox.height))
    assert abs(width - dots * 72 / 203) < .001 and 0 < height <= 4096
    assert image.startswith(b"\x89PNG\r\n\x1a\n")
    assert struct.unpack(">II", image[16:24]) == (dots, int(height * 203 / 72 + .5))
    text = page.extract_text()
    assert "RECEIPT" in text and "TOTAL" in text
    return dict(width=width, height=height, text=text)


def confirm_project(path, expected, python, document):
    expected_files = sources()
    prefix = "fullbleed-receipt/"
    with ZipFile(path) as z, tempfile.TemporaryDirectory() as folder:
        assert sorted(z.namelist()) == sorted(prefix + name for name in [*expected_files, "data.json"])
        for name, source in expected_files.items():
            remote, local = z.read(prefix + name), source.read_bytes()
            if not name.endswith(".ttf"):
                remote, local = (s.replace(b"\r\n", b"\n") for s in (remote, local))
            assert remote == local, name
        assert z.read(prefix + "data.json") == expected
        if not python:
            return
        z.extractall(folder)
        project = Path(folder) / "fullbleed-receipt"

        def replay():
            subprocess.run([python, "-B", project / "render.py"], cwd=folder, check=True, timeout=60)
            return [(project / "output" / ("receipt." + ext)).read_bytes() for ext in ("pdf", "png")]

        pdf, png = replay()
        assert check_print(pdf, png, json.loads(expected)["dots"]) == document
        assert [pdf, png] == replay()
        path.with_suffix(".pdf").write_bytes(pdf)
        path.with_suffix(".png").write_bytes(png)
        # A new order from the downloaded source. Force an explicit page
        # break in a separate template to ensure no second page is discarded.
        subprocess.run([python, "-B", "-c", """
import json
from pathlib import Path
from render import render, receipt_html
from paper import fit_receipt
from fullbleed import PdfEngine
order = json.loads(Path("data.json").read_bytes())
order["items"] = [{"description": "Bag", "quantity": "1", "price": "0.05"}]
order["tax_percent"] = "10"
assert "0.06" in receipt_html(order)
assert render(order)[0].startswith(b"%PDF")
order["items"][0]["price"] = "1.001"
for call in [lambda: render(order), lambda: fit_receipt(PdfEngine(), '<p>A</p><p class="new">B</p>',
             ".new { break-before: page; }")]:
    try:
        call()
    except ValueError:
        continue
    raise AssertionError("Invalid receipt accepted")
"""], cwd=project, timeout=60, check=True)


def exercise(page, origin, out, python):
    errors, requests = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda r: requests.append((r.method, r.url)) if r.url.startswith("http") else None)
    at = page.locator

    def ready():
        page.wait_for_function("""() => !document.getElementById('r-pdf').disabled ||
                                document.getElementById('r-status').hasAttribute('data-error')""", timeout=45_000)
        assert at("#r-pdf").is_enabled(), (at("#r-status").inner_text(), errors)
        assert at("#r-paper").is_visible() and page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def save(button, name, dest):
        with page.expect_download(timeout=45_000) as info:
            at("#r-" + button).click()
        assert info.value.suggested_filename == name
        info.value.save_as(out / dest)
        return (out / dest).read_bytes()

    def take(label, dots):
        ready()
        pdf = save("pdf", "receipt.pdf", label + ".pdf")
        png = save("png", "receipt.png", label + ".png")
        record = check_print(pdf, png, dots)
        record.update(pdf=sha256(pdf).hexdigest(), png=sha256(png).hexdigest())
        return record

    def load(data):
        at("#r-file").set_input_files(dict(name="order.json", mimeType="application/json",
                                           buffer=json.dumps(data).encode()))

    page.goto(origin.rstrip("/") + "/receipt-generator/", timeout=120_000)
    wide = take("sample", 576)
    assert "Pip & Peel" in wide["text"] and "TOTAL/USD25.20" in "".join(wide["text"].split())
    page.evaluate("window.scrollTo(0,0)")
    page.screenshot(path=out / "desktop.png")
    boundary = len(requests)
    # Invalid input immediately revokes the preceding successful download.
    at("[name=tax_percent]").fill("101")
    assert at("#r-pdf").is_disabled() and at("#r-paper").is_hidden()
    at("#r-clear").click()
    assert at("#r-save").is_disabled() and at("[name=shop]").input_value() == ""
    at("#r-sample").click()
    at("[name=shop]").fill("LocalCanary & Co")
    at('[data-dots="384"]').click()
    at("[name=mark]").uncheck()
    at("#r-add").click()
    assert at("#r-pdf").is_disabled()
    at("[name=description]").last.fill("Bag $items <green>")
    at("[name=price]").last.fill("0.05")
    at("[name=tax_percent]").fill("10")
    page.set_viewport_size(dict(width=390, height=844))
    narrow = take("edited", 384)
    content = "".join(narrow["text"].split())
    assert "LocalCanary&Co" in content and "Bag$items<green>" in content
    assert "Tax10%2.41" in content and "TOTAL/USD26.46" in content
    at("#r-preview").scroll_into_view_if_needed()
    page.screenshot(path=out / "mobile.png")
    saved = save("save", "receipt.json", "edited.json")
    assert len(requests) == boundary, requests[boundary:]
    save("python", "fullbleed-receipt.zip", "python.zip")
    for method, url in requests[boundary:]:
        assert method == "GET" and url.startswith(origin.rstrip("/") + "/assets/")
        assert not urlsplit(url).query and "LocalCanary" not in url
    assert requests[boundary:]
    boundary = len(requests)
    at(".r-remove").last.click()
    assert at(".r-row input[name=price]").count() == 3
    load(dict(SAMPLE, dots=592))
    at("#r-notice").wait_for(state="visible")
    assert at("[name=shop]").input_value() == "LocalCanary & Co"
    # A missing glyph fails the job. Another valid job must still succeed.
    at("[name=note]").fill("Missing \u4e2d")
    at("#r-retry").wait_for(state="visible", timeout=45_000)
    assert at("#r-python").is_disabled()
    assert "character" in at("#r-status").inner_text()
    item = dict(description="One box of orchard fruit and jars for the market", quantity="2", price="2.50")
    load(dict(SAMPLE, dots=384, items=[item] * 32))
    page.wait_for_function("document.querySelectorAll('#r-items .r-row').length === 32")
    many = take("many", 384)
    assert many["height"] > narrow["height"] * 2 and many["text"].count("One box") == 32
    assert "168.00" in many["text"] and at("#r-add").is_disabled()
    load(json.loads(saved))
    page.wait_for_function("document.querySelector('[name=shop]').value === 'LocalCanary & Co'")
    assert take("reloaded", 384) == narrow
    assert not errors and all("LocalCanary" not in url and method == "GET" for method, url in requests)
    assert all("/assets/playground/" in url for _, url in requests[boundary:]), requests[boundary:]
    assert all(not urlsplit(url).query or urlsplit(url).query == "receipt=1" for _, url in requests[boundary:])
    def spec(record):
        return {k: record[k] for k in ("width", "height", "text")}

    confirm_project(out / "python.zip", saved, python, spec(narrow))
    for filename in ["fullbleed-receipt.zip", "sample.pdf"]:
        url = at('a[href$="/' + filename + '"]').first.evaluate("link => link.href")
        assert url == origin.rstrip("/") + "/assets/receipt-generator/" + filename
        response = page.request.get(url)
        assert response.ok
        assert response.body() == (SOURCE.parent / filename).read_bytes()
        if filename.endswith(".zip"):
            (out / filename).write_bytes(response.body())
    confirm_project(out / "fullbleed-receipt.zip",
                    (SOURCE / "data.json").read_bytes().replace(b"\r\n", b"\n"), python, spec(wide))
    assert check_print((SOURCE.parent / "sample.pdf").read_bytes(),
                       (out / "sample.png").read_bytes(), 576) == spec(wide)
    return dict(sample=wide, edited=narrow, many=many, python=bool(python))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--origin")
    source.add_argument("--site", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--python", type=Path)
    parser.add_argument("--browser", choices=("chrome", "firefox", "webkit"), default="chrome")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    server = None
    if args.site:
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(args.site.resolve())))
        Thread(target=server.serve_forever, daemon=True).start()
        args.origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as pw:
            browser = (pw.chromium.launch(channel="chrome") if args.browser == "chrome"
                       else getattr(pw, args.browser).launch())
            page = browser.new_page(viewport=dict(width=1400, height=1040), accept_downloads=True)
            checks = exercise(page, args.origin, args.out, args.python.absolute() if args.python else None)
            checks.update(browser=args.browser, version=browser.version)
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
    (args.out / "verification.json").write_text(json.dumps(checks, indent=2), encoding="utf8")
    print(args.browser, checks["edited"]["pdf"], "passed")
