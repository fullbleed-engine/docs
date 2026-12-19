"""Exercise the shipped CSV tool and replay its actual source download."""
import argparse
from functools import partial
from hashlib import sha256
from http.server import ThreadingHTTPServer
from io import BytesIO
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

from check_invoice_generator import Handler


ASSETS = Path(__file__).resolve().parents[1] / 'docs/assets/invoice-generator'
PROJECT = 'fullbleed-invoice-batch'
EXPECTED = {
    '001-NS-1042.pdf': ('Maple & Finch', '1,870.00', 'USD', 'Discovery', 'handoff'),
    '002-NS-1043.pdf': ('Juniper Works, Ltd.', '731.00', 'USD', '680.00', '51.00'),
    '003-NS-1044.pdf': ('Harbor Books', '312.50', 'EUR', 'Print production'),
}
HEADER = 'invoice_number,invoice_date,due_date,company_name,customer_name,currency,tax_percent,description,quantity,unit_price'
ROW = '009,2026-10-01,2026-10-16,Sender,LocalCanary,EUR,7.5,Product,2,1.50'
MANY = '\n'.join([HEADER] + [ROW.replace('Product', f'Product-{i:02d}') for i in range(24)]).replace(',', '\t')
CONFLICT = '\n'.join([HEADER, ROW, ROW.replace('LocalCanary', 'Different')])
MISSING = '\n'.join([HEADER, ROW, ROW.replace('009', '010').replace('Product', 'Missing \u4e2d')])


def pdf_text(pdf):
    reader = PdfReader(BytesIO(pdf))
    return [''.join(page.extract_text().split()) for page in reader.pages]


def verify_archive(path):
    texts = {}
    with ZipFile(path) as archive:
        assert archive.namelist() == list(EXPECTED)
        for name, fields in EXPECTED.items():
            pages = pdf_text(archive.read(name))
            assert len(pages) == 1
            text = texts[name] = pages[0]
            for term in (name[4:-4], *fields):
                assert ''.join(term.split()) in text, (term, text)
            for other, (recipient, *_) in EXPECTED.items():
                if other != name:
                    assert ''.join(recipient.split()) not in text and other[4:-4] not in text
    return texts


def verify_project(source, csv):
    # Never execute downloaded code before checking every path, script and pin.
    paths = ['batch/batch.py', 'python/render.py', 'python/requirements.txt',
             'batch/render.mjs', 'batch/README.txt', 'batch.js', 'invoice.js', 'invoice.css',
             'project/package.json', 'project/package-lock.json', '../playground/zip-store.js',
             '../playground/project/LICENSE.txt']
    files = {Path(p).name: (ASSETS / p).read_bytes() for p in paths}
    for font in ('Inter-Variable.ttf', 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf',
                 'BebasNeue-Regular.ttf', 'Inter-OFL.txt', 'DMSerifDisplay-OFL.txt', 'BebasNeue-OFL.txt'):
        files['fonts/' + font] = (ASSETS / '../playground/fonts' / font).read_bytes()
    templates = subprocess.check_output(
        ['node', '--input-type=module', '-e',
         "import {pythonTemplates} from './invoice.js'; console.log(JSON.stringify(pythonTemplates()))"],
        cwd=ASSETS)
    files.update({name: data.encode() for name, data in json.loads(templates).items()})
    files['.gitignore'] = b'.venv/\n__pycache__/\nnode_modules/\noutput/\ninvoices.csv\n'
    files['invoices.csv'] = csv
    with ZipFile(source) as archive:
        assert sorted(archive.namelist()) == sorted(PROJECT + '/' + name for name in files)
        for name, expected in files.items():
            actual = archive.read(PROJECT + '/' + name)
            if name.endswith('.ttf') or name == 'invoices.csv':
                assert actual == expected, name
            else:
                assert actual.replace(b'\r\n', b'\n') == expected.replace(b'\r\n', b'\n'), name


def replay(args, out, sample, many):
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / PROJECT
        with ZipFile(out / (PROJECT + '.zip')) as archive:
            archive.extractall(tmp)
        npm = ['node', args.npm_cli] if args.npm_cli else [shutil.which('npm.cmd' if os.name == 'nt' else 'npm')]
        subprocess.run([*npm, 'ci', '--ignore-scripts', '--no-fund', '--no-audit'], cwd=project, check=True)
        target = project / 'output/invoices.zip'
        csv = project / 'invoices.csv'
        original = csv.read_bytes()
        for label, command in [('python', [args.python, 'batch.py']), ('node', [*npm, 'start'])]:
            csv.write_bytes(original)
            subprocess.run(command, cwd=project, check=True)
            assert verify_archive(target) == sample
            (out / (label + '-invoices.zip')).write_bytes(target.read_bytes())
            csv.write_bytes(MANY.encode())
            subprocess.run(command, cwd=project, check=True)
            with ZipFile(target) as archive:
                assert archive.namelist() == ['001-009.pdf']
                assert pdf_text(archive.read('001-009.pdf')) == many
            good = target.read_bytes()
            for invalid in (CONFLICT, MISSING):
                csv.write_bytes(invalid.encode())
                result = subprocess.run(command, cwd=project, capture_output=True)
                assert result.returncode and target.read_bytes() == good
                assert list(target.parent.iterdir()) == [target]


def exercise(page, origin, out):
    errors, requests = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.context.on('request', lambda r: requests.append((r.method, r.url, r.post_data_buffer)))
    loc = page.locator

    def download(selector, name, save_as=None):
        with page.expect_download(timeout=60000) as info:
            loc(selector).click()
        assert info.value.suggested_filename == name
        path = out / (save_as or name)
        info.value.save_as(path)
        return path

    def ready(status):
        expect(loc('#all-pdfs')).to_be_enabled(timeout=90000)
        expect(loc('#batch-status')).to_have_text(status)
        expect(loc('#single-pdf')).to_be_enabled()
        expect(loc('#batch-source')).to_be_enabled()
        loc('#page-image').evaluate('img => img.decode()')

    def empty():
        for button in ['#all-pdfs', '#batch-source', '#single-pdf']:
            expect(loc(button)).to_be_disabled()
        expect(loc('#page-image')).to_be_hidden()
        expect(loc('#invoice-list button')).to_have_count(0)

    def load(text):
        loc('#csv-file').set_input_files(dict(name='sheet.csv', mimeType='text/csv', buffer=text.encode()))

    response = page.goto(origin.rstrip('/') + '/bulk-invoice-generator/', wait_until='domcontentloaded')
    assert response.status == 200
    ready('3 PDFs ready · 6 line items')
    expect(loc('#invoice-list button')).to_have_count(3)
    expect(loc('#invoice-list')).to_contain_text('USD 1,870.00')
    expect(loc('#invoice-list')).to_contain_text('EUR 312.50')
    loc('#invoice-list button').nth(1).click()
    expect(loc('#preview-title')).to_have_text('Invoice NS-1043')
    expect(loc('[aria-pressed=true]')).to_contain_text('USD 731.00')
    loc('#page-image').evaluate('img => img.decode()')
    loc('#batch-app').screenshot(path=out / 'desktop.png')
    csv = download('#batch-app a[download]', 'invoices.csv').read_bytes()
    assert csv.replace(b'\r\n', b'\n') == (ASSETS / 'batch/sample.csv').read_bytes().replace(b'\r\n', b'\n')
    individual = download('#single-pdf', '002-NS-1043.pdf')
    batch = download('#all-pdfs', 'invoices.zip')
    sample = verify_archive(batch)
    with ZipFile(batch) as archive:
        assert individual.read_bytes() == archive.read(individual.name)
    project = download('#batch-source', PROJECT + '.zip')
    verify_project(project, csv)

    loc('#paste-rows').click()
    loc('#csv-text').fill(CONFLICT)
    loc('#apply-rows').click()
    expect(loc('#batch-error')).to_contain_text('customer_name differs from line 2')
    expect(loc('#csv-text')).to_have_value(CONFLICT)
    empty()
    loc('#csv-text').fill(MANY)
    loc('#apply-rows').click()
    ready('1 PDF ready · 24 line items')
    expect(loc('#csv-text')).to_be_hidden()
    loc('#next').click()
    expect(loc('#page-count')).to_contain_text('Page 2 of')
    loc('#previous').click()
    expect(loc('#page-count')).to_contain_text('Page 1 of')
    many = pdf_text(download('#single-pdf', '001-009.pdf').read_bytes())
    assert len(many) > 1 and all(s in ''.join(many) for s in ('LocalCanary', 'Product-00', 'Product-23', '77.40'))
    verify_project(download('#batch-source', PROJECT + '.zip', 'edited.zip'), MANY.encode())

    # A later render failure must invalidate the entire batch, including previews.
    load(MISSING)
    expect(loc('#batch-error')).to_contain_text('Invoice 2', timeout=70000)
    expect(loc('#batch-error')).to_contain_text('missing')
    empty()
    # Cancel in the same turn, independent of render speed.
    expect(loc('#retry')).to_be_visible()
    loc('#retry').evaluate('button => { button.click(); document.querySelector("#stop").click(); }')
    expect(loc('#batch-status')).to_contain_text('Stopped')
    empty()
    load('\ufeff' + HEADER + '\r\n' + ROW)
    ready('1 PDF ready · 1 line item')
    expect(loc('#invoice-list')).to_contain_text('EUR 3.23')
    page.set_viewport_size(dict(width=320, height=760))
    loc('#invoice-list button').click()
    expect(loc('#preview-title')).to_be_focused()
    loc('.batch-return').click()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.screenshot(path=out / 'mobile.png', full_page=True)
    loc('#clear').click()
    empty()
    loc('#example').click()
    ready('3 PDFs ready · 6 line items')
    assert not errors, errors
    http = [(m, u, data) for m, u, data in requests if u.startswith('http')]
    assert http and all(m == 'GET' and 'LocalCanary' not in u and not data for m, u, data in http)
    record = dict(invoices=list(sample), multipage=len(many), http_gets=len(http),
                  hashes={p.name: sha256(p.read_bytes()).hexdigest() for p in (project, batch, individual)})
    return sample, many, record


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
            sample, many, record = exercise(page, origin, out)
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
    if args.browser == 'chrome':
        replay(args, out, sample, many)
    record.update(browser=args.browser, replay=args.browser == 'chrome')
    (out / 'verification.json').write_text(json.dumps(record, indent=2), encoding='utf8')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
