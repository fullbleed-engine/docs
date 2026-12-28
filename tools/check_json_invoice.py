"""Exercise the JSON invoice editor, including the ZIP it hands to a developer."""
import argparse
from contextlib import contextmanager
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import re
from pathlib import Path
import threading
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "docs/assets/json-invoice"


@contextmanager
def serve(root):
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/'
        finally:
            server.shutdown()
            worker.join()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_invoice(path, data):
    pdf = PdfReader(path, strict=True)
    compact = lambda text: ''.join(text.split())
    pages = [compact(page.extract_text()) for page in pdf.pages]
    document = ''.join(pages)
    names = [compact(line['title']) for line in data['items']]
    positions = [document.index(name) for name in names]
    assert positions == sorted(positions) and all(document.count(name) == 1 for name in names)
    assert compact(data['customer']) in document
    total = sum(row['rateCents'] * row['hours'] for row in data['items'])
    dollars = f'${total // 100:,}.{total % 100:02d}'
    assert pages[-1].count(dollars) == 2 and 'PAYMENTDETAILS' in pages[-1]
    for i, text in enumerate(pages, start=1):
        assert f'Page{i}of{len(pages)}' in text
    return dict(pdfSha256=digest(path), pages=len(pages), cents=total, items=len(names))


def extract_project(archive, root, data):
    with ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        names = set(bundle.namelist())
        assert len(names) == len(bundle.namelist())
        assert all((root / name).resolve().is_relative_to(root) and '\\' not in name for name in names)
        assert json.loads(bundle.read('current.json')) == data
        manifest = json.loads(bundle.read('fullbleed/build.json'))
        assert {'engine.wasm', 'worker.js', 'client.js', 'THIRD_PARTY_NOTICES.txt', 'LICENSE.txt'} <= manifest['files'].keys()
        expected = {'invoice.js', 'editor.js', 'editor.css', 'invoice.html.txt', 'invoice.css', 'README.txt',
                    'index.html', 'mark.svg', 'current.json', 'invoice.json', 'launch.json', 'project.js',
                    'node-project.json', 'zip-store.js', 'fullbleed/build.json'}
        assert names == expected | {'fullbleed/' + name for name in manifest['files']}
        for name, info in manifest['files'].items():
            raw = bundle.read('fullbleed/' + name)
            assert len(raw) == info['bytes'] and sha256(raw).hexdigest() == info['sha256']
        bundle.extractall(root)


def verify_node_archive(archive, data):
    manifest = json.loads((ROOT / 'docs/assets/node/project.json').read_bytes())
    with ZipFile(archive) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == sorted(manifest['files'])
        for name, expected in manifest['files'].items():
            if name == 'invoice.json':
                assert json.loads(z.read(name)) == data
            else:
                assert sha256(z.read(name)).hexdigest() == expected['sha256'], name
    return digest(archive)


def check(browser, url, out, prior=None):
    # A fresh context rules out cached runtime assets from the public site.
    context = browser.new_context(viewport={'width': 1366, 'height': 850}, service_workers='block')
    page = context.new_page()
    errors = []
    requests = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    origin = urlsplit(url).netloc

    def allow_local(route):
        request = route.request
        parts = urlsplit(request.url)
        if parts.scheme in ('http', 'https'):
            if request.method != 'GET' or parts.netloc != origin:
                errors.append(request.method + ' ' + request.url)
                route.abort()
                return
            requests.append(parts.path)
        route.continue_()

    context.route('**/*', allow_local)
    field = page.locator('#data')
    render = page.locator('#render')
    pdf = page.locator('#download')

    def ready():
        page.wait_for_function("""() => document.querySelector('#download').href ||
            document.querySelector('#status').classList.contains('error')""", timeout=60000)
        assert pdf.get_attribute('href'), page.locator('#status').inner_text()
        page.locator('#page').evaluate('img => img.decode()')

    def download(selector, name):
        with page.expect_download(timeout=60000) as event:
            page.locator(selector).click()
        event.value.save_as(out / name)
        return out / name

    def open_json(source):
        with page.expect_file_chooser() as chooser:
            page.locator('#open-json').click()
        chooser.value.set_files(dict(name='import.json', mimeType='application/json', buffer=source))

    try:
        page.goto(url, wait_until='domcontentloaded')
        ready()
        data = json.loads(field.input_value())
        if prior:
            assert data == prior['data']
            assert digest(download('#download', 'roundtrip.pdf')) == prior['edited']['pdfSha256']
            assert digest(download('#project', 'roundtrip.zip')) == prior['zipSha256']
            assert digest(download('#node-project', 'offline-node.zip')) == prior['nodeZipSha256']
            assert json.loads(download('#save-json', 'offline.json').read_bytes()) == data
            # Run the exact code block and order printed in the guide.
            guide = (ROOT / 'docs/guides/javascript-invoice.md').read_text(encoding='utf-8')
            module, = re.findall(r'```js\n(.*?)```', guide, re.S)
            order, = re.findall(r'```json\n(.*?)```', guide, re.S)
            (out / 'project/render.js').write_text(module, encoding='utf-8')
            raw = page.evaluate("""async data => {
                const { renderInvoice } = await import('./render.js');
                return Array.from(await renderInvoice(data));
            }""", json.loads(order))
            (out / 'guide.pdf').write_bytes(bytes(raw))
            example = verify_invoice(out / 'guide.pdf', json.loads(order))
            assert example['cents'] == 38200
            assert not errors, errors
            return dict(offlinePdf=True, offlineExport=True, localRequests=len(requests), guide=example)
        short = verify_invoice(download('#download', 'short.pdf'), data)
        assert short['pages'] == 1 and short['cents'] == 187000
        reference = ROOT / 'docs/assets/browser-starter/invoice-verification.json'
        original = json.loads(reference.read_bytes())['cases'][0]['pdfSha256']
        assert short['pdfSha256'] == original == digest(SAMPLES / 'northstar.pdf')
        for width in (1366, 390, 320):
            page.set_viewport_size({'width': width, 'height': 850})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.screenshot(path=out / f'editor-{width}.png', full_page=True)
        page.locator('#zoom').click()
        expect(page.locator('dialog')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('dialog')).not_to_be_visible()
        saved = download('#save-json', 'saved.json')
        assert json.loads(saved.read_bytes()) == data
        for invalid in [b'{', b'{"items":[]}', b' ' * 40001, b' ' * 120001]:
            open_json(invalid)
            expect(page.locator('#status')).to_contain_text('Could not open file.')
            assert json.loads(field.input_value()) == data and pdf.get_attribute('href')
            expect(page.locator('#node-project')).to_be_enabled()
        assert digest(download('#download', 'after-invalid.pdf')) == short['pdfSha256']
        open_json((SAMPLES / 'launch.json').read_bytes())
        expect(page.locator('#counter')).to_have_text('1 / 3', timeout=60000)
        ready()
        long = verify_invoice(download('#download', 'long.pdf'), json.loads(field.input_value()))
        assert long['pages'] == 3 and long['items'] == 24 and long['cents'] == 1095000
        assert long['pdfSha256'] == digest(SAMPLES / 'launch.pdf')
        for n in range(1, long['pages'] + 1):
            if n > 1:
                page.locator('#next').click()
            expect(page.locator('#counter')).to_have_text(f'{n} / {long["pages"]}')
            page.locator('#page').evaluate('img => img.decode()')
            page.locator('#page').screenshot(path=out / f'preview-{n}.png')
        expect(page.locator('#next')).to_be_disabled()
        page.locator('#previous').click()
        expect(page.locator('#counter')).to_have_text(f'{long["pages"] - 1} / {long["pages"]}')
        open_json(saved.read_bytes())
        expect(page.locator('#counter')).to_have_text('1 / 1', timeout=60000)
        assert digest(download('#download', 'restored.pdf')) == short['pdfSha256']
        page.locator('[data-example="launch.json"]').click()
        ready()
        assert digest(download('#download', 'long-example.pdf')) == long['pdfSha256']
        page.locator('[data-example="invoice.json"]').click()
        ready()
        for invalid in ['{', '{"items":[]}', json.dumps({**data, 'items': [dict(data['items'][0], hours=1.5)]}),
                        json.dumps({**data, 'items': [dict(data['items'][0], rateCents=-1)]})]:
            field.fill(invalid)
            render.click()
            expect(field).to_have_attribute('aria-invalid', 'true')
            for selector in ('#project', '#node-project', '#save-json'):
                expect(page.locator(selector)).to_be_disabled()
            assert not pdf.get_attribute('href')
        data['customer'] = 'A & B <Test> {{rows}}'
        data['items'][0]['rateCents'] = 10001
        field.fill(json.dumps(data))
        expect(page.locator('#node-project')).to_be_disabled()
        render.click()
        ready()
        edited = verify_invoice(download('#download', 'edited.pdf'), data)
        assert edited['cents'] == 167008
        assert json.loads(download('#save-json', 'edited.json').read_bytes()) == data
        node_sha = verify_node_archive(download('#node-project', 'node.zip'), data)
        bundle = download('#project', 'project.zip')
        extract_project(bundle, out / 'project', data)
        assert not errors, errors
        return dict(data=data, short=short, long=long, edited=edited, zipSha256=digest(bundle),
                    nodeZipSha256=node_sha, sameOriginRequests=len(requests), invalidCases=4, invalidFiles=4)
    except Exception:
        page.screenshot(path=out / 'failed.png', full_page=True)
        print(page.locator('#status').text_content(), errors, flush=True)
        raise
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('docs'))
    parser.add_argument('--origin', help='Public URL of the hosted editor')
    parser.add_argument('--out', type=Path, default=Path('output/json-invoice'))
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        with serve(args.root) as root:
            proof = check(browser, args.origin or root + 'assets/json-invoice/', out)
        with serve(out / 'project') as local:
            proof.update(check(browser, local, out, proof))
        proof.update(ok=True, browser=browser.version)
        browser.close()
    (out / 'verification.json').write_text(json.dumps(proof, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(proof['long']), flush=True)


if __name__ == '__main__':
    main()
