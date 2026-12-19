"""Exercise the built invoice editor, local downloads and both developer handoffs."""

import argparse
import base64
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Thread
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionError):
            pass  # superseded worker


def python_project(out, archive_name, expected):
    """Check every file in the download against the source tree before executing it."""
    assets = Path(__file__).resolve().parents[1] / 'docs/assets/invoice-generator'
    prefix = 'fullbleed-invoice-python/'
    files = {name: assets / 'python' / name for name in ('render.py', 'requirements.txt', 'README.txt')}
    files['invoice.css'] = assets / 'invoice.css'
    files['LICENSE.txt'] = assets / '../playground/project/LICENSE.txt'
    for name in ('Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf',
                 'BebasNeue-Regular.ttf', 'Inter-OFL.txt', 'DMSerifDisplay-OFL.txt', 'BebasNeue-OFL.txt'):
        files['fonts/' + name] = assets / '../playground/fonts' / name
    templates = {'invoice.html', 'item.html', 'payment.html'}
    with ZipFile(out / archive_name) as archive:
        names = set(files) | templates | {'data.json', '.gitignore'}
        assert sorted(archive.namelist()) == sorted(prefix + name for name in names)
        for name, path in files.items():
            actual = archive.read(prefix + name)
            source = path.read_bytes()
            if name.endswith('.ttf'):
                assert actual == source
            else:
                assert actual.replace(b'\r\n', b'\n') == source.replace(b'\r\n', b'\n'), name
        assert archive.read(prefix + '.gitignore') == b'.venv/\n__pycache__/\n*.pdf\noutput/\ndata.json\n'
        assert json.loads(archive.read(prefix + 'data.json')) == expected
        for name in templates:
            assert b'LocalCanary' not in archive.read(prefix + name)


def replay_python(args, out):
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / 'fullbleed-invoice-python'
        with ZipFile(out / 'fullbleed-invoice-python.zip') as archive:
            archive.extractall(tmp)
        data = project / 'data.json'
        obj = json.loads(data.read_bytes())
        assert data.read_bytes() == (out / 'data.json').read_bytes()
        with ZipFile(out / 'many-python.zip') as archive:
            many = archive.read(project.name + '/data.json')

        def render(browser_pdf):
            subprocess.run([args.python, '-I', 'render.py'], cwd=project, check=True)
            output = project / 'output'
            pdf = output / 'invoice.pdf'

            def text(path):
                return [''.join(p.extract_text().split()) for p in PdfReader(path).pages]

            pages = text(pdf)
            assert pages == text(out / browser_pdf)
            previews = list(output.glob('invoice-*.png'))
            assert len(previews) == len(pages)
            for i in range(1, 1 + len(pages)):
                assert (output / f'invoice-{i}.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
            shutil.copyfile(pdf, out / ('export-' + browser_pdf))

        # A shorter second invoice must not leave extra previews from the first.
        data.write_bytes(many)
        render('many.pdf')
        data.write_bytes((out / 'data.json').read_bytes())
        render('invoice.pdf')
        obj['items'][0]['unit_price'] = '2.00'
        obj['payment_note'] = ''
        obj['customer_name'] = "$items & <em>Studio</em>"
        data.write_text(json.dumps(obj), encoding='utf8')
        subprocess.run([args.python, '-B', '-c', """
import json
from pathlib import Path
from render import invoice_html, render_pdf
data = json.loads(Path('data.json').read_bytes())
html = invoice_html(data)
assert '$items &amp; &lt;em&gt;Studio&lt;/em&gt;' in html
assert '2.32' in html and 'class="note-title"' not in html
data['payment_note'] = 'Pay $5 & $10'
assert '<p class="note-title">Payment</p>' in invoice_html(data)
assert '<p class="note">Pay $5 &amp; $10</p>' in invoice_html(data)
data['payment_note'] = ''
for invalid in [dict(data, total='0'), dict(data, tax_rate='1.1'), dict(data, items=[]),
                dict(data, due_date='2026-02-30'), dict(data, currency='USD<script>')]:
    try:
        invoice_html(invalid)
    except ValueError:
        continue
    raise AssertionError('invalid invoice accepted')
Path('api.pdf').write_bytes(render_pdf(data))
"""], cwd=project, check=True)
        assert '2.32' in PdfReader(project / 'api.pdf').pages[0].extract_text()


def replay(args, out, pdf, png):
    assets = Path(__file__).resolve().parents[1] / 'docs/assets/invoice-generator'
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / 'fullbleed-invoice'
        with ZipFile(out / 'fullbleed-invoice.zip') as archive:
            # Only run source and dependency pins that match the checkout.
            paths = ['invoice.js', 'invoice.css', 'project/render.mjs', 'project/package.json',
                     'project/package-lock.json', 'project/README.txt', '../playground/project/LICENSE.txt']
            names = ['fullbleed-invoice/' + Path(p).name for p in paths + ['.gitignore', 'data.json']]
            assert sorted(archive.namelist()) == sorted(names)
            for path, name in zip(paths, names):
                assert archive.read(name).replace(b'\r\n', b'\n') == (assets / path).read_bytes().replace(b'\r\n', b'\n'), path
            assert archive.read(names[-1]) == (out / 'data.json').read_bytes()
            assert archive.read(names[-2]) == b'node_modules/\noutput/\ndata.json\n'
            archive.extractall(tmp)
        node = shutil.which('node')
        assert node
        npm = [node, args.npm_cli] if args.npm_cli else [shutil.which('npm.cmd' if os.name == 'nt' else 'npm')]
        subprocess.run([*npm, 'ci', '--ignore-scripts', '--no-fund', '--no-audit'], cwd=project, check=True)
        subprocess.run([*npm, 'start'], cwd=project, check=True)
        assert (project / 'output/invoice.pdf').read_bytes() == pdf
        assert (project / 'output/invoice-1.png').read_bytes() == png
        obj = json.loads((project / 'data.json').read_bytes())
        obj['items'][0]['unit_price'] = '2.00'
        (project / 'data.json').write_text(json.dumps(obj), 'utf8')
        subprocess.run([*npm, 'start'], cwd=project, check=True)
        assert '2.32' in PdfReader(project / 'output/invoice.pdf').pages[0].extract_text()

        subprocess.run([args.python, '-m', 'fullbleed', 'new', 'local', 'invoice', 'my-invoice'], cwd=tmp, check=True)
        shutil.copyfile(out / 'data.json', Path(tmp) / 'my-invoice/data.json')
        subprocess.run([args.python, 'my-invoice/report.py'], cwd=tmp, check=True)
        output = Path(tmp) / 'my-invoice/output'
        calculated = json.loads((output / 'invoice_run_report.json').read_bytes())['calculated']
        assert calculated == dict(item_count=3, currency='EUR', subtotal='1.16', tax='0.09', total='1.25')
        assert '1.25' in PdfReader(output / 'invoice.pdf').pages[0].extract_text()
        shutil.copyfile(output / 'invoice.pdf', out / 'python.pdf')
        shutil.copyfile(output / 'preview/invoice_page1.png', out / 'python.png')


def exercise(page, origin, out):
    errors, requests = [], []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('request', lambda r: requests.append((r.method, r.url, r.post_data_buffer)))
    page.on('dialog', lambda dialog: dialog.accept())
    locator = page.locator

    def download(button, name, save_as=None):
        with page.expect_download(timeout=60000) as info:
            locator(button).click()
        assert info.value.suggested_filename == name
        path = out / (save_as or name)
        info.value.save_as(path)
        return path.read_bytes()

    def ready():
        expect(locator('#download')).to_be_enabled(timeout=70000)
        expect(locator('#render-message')).to_have_text('PDF ready')
        locator('#page-image').evaluate('img => img.decode()')

    def load(data):
        locator('#data-file').set_input_files(dict(name='data.json', mimeType='application/json', buffer=data))

    response = page.goto(origin.rstrip('/') + '/invoice-generator/', wait_until='domcontentloaded')
    assert response.status == 200
    ready()
    expect(locator('#total')).to_have_text('USD 1,870.00')
    expect(locator('#page-controls')).to_be_hidden()
    page.screenshot(path=out / 'desktop.png')
    locator('#zoom').click()
    expect(locator('#enlarged')).to_be_visible()
    locator('#close-preview').click()
    locator('#add-item').click()
    expect(locator('#download')).to_be_disabled()
    expect(locator('#page-image')).to_be_hidden()
    locator('[aria-label="Remove item 4"]').click()
    locator('[name=customer_name]').fill('Superseded')
    locator('[name=customer_name]').fill('LocalCanary & <Studio>')
    locator('[name=currency]').select_option('EUR')
    for i, (q, rate) in enumerate([('1.005', '1'), ('1', '0.005'), ('0.25', '0.54')]):
        locator('[name=quantity]').nth(i).fill(q)
        locator('[name=unit_price]').nth(i).fill(rate)
    locator('[name=percent]').fill('7.5')
    ready()
    expect(locator('#total')).to_have_text('EUR 1.25')
    pdf = download('#download', 'invoice.pdf')
    text = PdfReader(out / 'invoice.pdf').pages[0].extract_text()
    assert 'Superseded' not in text and 'LocalCanary & <Studio>' in text, text
    assert all(word in text for word in ['1.16', '7.5%', '0.09', '1.25'])
    png = base64.b64decode(locator('#page-image').evaluate("""async image => {
        const blob = await (await fetch(image.src)).blob();
        const reader = new FileReader();
        return new Promise(resolve => {
            reader.onload = () => resolve(reader.result.split(',')[1]);
            reader.readAsDataURL(blob);
        });
    }"""))
    (out / 'invoice.png').write_bytes(png)
    data = download('#save-data', 'data.json')
    assert json.loads(data)['tax_rate'] == '0.075'
    download('#node-project', 'fullbleed-invoice.zip')
    download('#python-project', 'fullbleed-invoice-python.zip')
    python_project(out, 'fullbleed-invoice-python.zip', json.loads(data))
    load(b'{"company_name": "Only a name"}')
    expect(locator('#import-message')).to_contain_text('Invoice unchanged')
    expect(locator('#total')).to_have_text('EUR 1.25')
    expect(locator('#download')).to_be_enabled()
    load(b' ' * 65537)
    expect(locator('#import-message')).to_contain_text('64 KiB')
    locator('[name=customer_name]').fill('Customer \u4e2d')
    expect(locator('#render-message')).to_contain_text('missing', timeout=60000)
    expect(locator('#download')).to_be_disabled()
    expect(locator('#page-image')).to_be_hidden()
    expect(locator('#save-data')).to_be_enabled()
    expect(locator('#python-project')).to_be_disabled()
    locator('[name=percent]').fill('101')
    expect(locator('#save-data')).to_be_disabled()
    expect(locator('#node-project')).to_be_disabled()
    expect(locator('#python-project')).to_be_disabled()
    locator('#clear-invoice').click()
    expect(locator('[name=customer_name]')).to_have_value('')
    expect(locator('#download')).to_be_disabled()
    page.set_viewport_size(dict(width=320, height=780))
    load(data)
    ready()
    expect(locator('#total')).to_have_text('EUR 1.25')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path=out / 'mobile.png', full_page=True)
    assert download('#download', 'invoice.pdf') == pdf
    many = json.loads(data)
    many['items'] = [dict(description=f'Product-{i:02d}', quantity='2', unit_price='1.50') for i in range(24)]
    load(json.dumps(many).encode())
    expect(locator('#add-item')).to_be_disabled()
    ready()
    expect(locator('#next')).to_be_enabled()
    locator('#next').click()
    expect(locator('#page-count')).to_contain_text('2 /')
    locator('#previous').click()
    locator('#download').scroll_into_view_if_needed()
    with page.expect_download() as info:
        locator('#download').click()
    info.value.save_as(out / 'many.pdf')
    download('#python-project', 'fullbleed-invoice-python.zip', 'many-python.zip')
    python_project(out, 'many-python.zip', many)
    reader = PdfReader(out / 'many.pdf')
    assert len(reader.pages) > 1
    full = '\n'.join(p.extract_text() for p in reader.pages)
    assert all(full.count(item['description']) == 1 for item in many['items'])
    assert '77.40' in full
    assert not errors, errors
    assert all(method == 'GET' and 'LocalCanary' not in url and not body
               for method, url, body in requests if url.startswith('http'))
    return pdf, png, len(reader.pages)


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--site', type=Path)
    source.add_argument('--origin')
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--browser', choices=['chrome', 'webkit', 'firefox'], default='chrome')
    parser.add_argument('--npm-cli', type=Path)
    parser.add_argument('--python', type=Path, default=Path(sys.executable))
    args = parser.parse_args()
    # Keep the venv's executable path intact even when it is a symlink.
    args.python = args.python.absolute()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    origin = args.origin
    server = None
    if args.site:
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(args.site.resolve())))
        Thread(target=server.serve_forever, daemon=True).start()
        origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome') if args.browser == 'chrome' else getattr(p, args.browser).launch()
            page = browser.new_page(viewport=dict(width=1400, height=1050))
            pdf, png, pages = exercise(page, origin, out)
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
    if args.browser == 'chrome':
        replay(args, out, pdf, png)
        replay_python(args, out)
    record = dict(browser=args.browser, replay=args.browser == 'chrome', pages=pages,
                  pdf=sha256(pdf).hexdigest(), preview=sha256(png).hexdigest())
    (out / 'verification.json').write_text(json.dumps(record, indent=2), encoding='utf8')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
