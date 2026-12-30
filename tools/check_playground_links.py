"""Verify source links between independent playground tabs with real PDF downloads."""
import argparse
import base64
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from urllib.parse import urlsplit
from zipfile import ZipFile
import zlib

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader


def ticket():
    src = Path(__file__).parent / 'playground-fixtures'
    return [(src / f'aquarium.{ext}').read_text(encoding='utf-8') for ext in ('html', 'css')]


def fragment(parts):
    # A producer independent of the JavaScript codec.
    data = json.dumps(parts, ensure_ascii=False, separators=(',', ':')).encode()
    return '#code-v1-' + base64.urlsafe_b64encode(zlib.compress(data)).decode().rstrip('=')


def exercise(browser, base, out):
    marker = 'SHARED-479'
    requests, errors = [], []
    context = browser.new_context(viewport={'width': 1280, 'height': 960}, accept_downloads=True)
    context.on('request', lambda req: requests.append((req.method, req.url, req.headers.get('referer', ''))))
    context.on('page', lambda page: page.on('pageerror', lambda exc: errors.append(str(exc))))
    # Exercise both clipboard outcomes without changing the operator's clipboard.
    context.add_init_script("""
      Object.defineProperty(navigator, 'clipboard', { value: {
        async writeText(text) {
          if (window.denyCopy) throw new Error('Clipboard unavailable');
          window.copied = text;
        }
      }});
    """)

    def open_page(url):
        page = context.new_page()
        page.goto(url, wait_until='domcontentloaded')
        expect(page.locator('#pg-share')).to_be_enabled(timeout=45000)
        return page

    def download(page, selector, filename):
        with page.expect_download(timeout=60000) as item:
            page.locator(selector).click()
        item.value.save_as(out / filename)
        return (out / filename).read_bytes()

    def render(page, filename):
        page.locator('#pg-render').click()
        expect(page.locator('#pg-download')).to_have_attribute('href', re.compile('^blob:'), timeout=65000)
        return download(page, '#pg-download', filename)

    def fits(page):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')

    home = base + 'playground/'
    html, css = ticket()
    guide = context.new_page()
    guide.goto(base + 'guides/playground-walkthrough/#share-a-ticket', wait_until='domcontentloaded')
    preview = guide.locator('#pg-ticket img')
    expect(preview).to_be_visible()
    guide.wait_for_function('document.querySelector("#pg-ticket img").naturalWidth === 560')
    ticket_url = guide.locator('#pg-ticket').get_attribute('href')
    assert ticket_url.startswith('https://docs.fullbleed.dev/playground/#code-v1-')
    guide.locator('#share-a-ticket').scroll_into_view_if_needed()
    guide.screenshot(path=out / 'walkthrough.png')
    guide.close()
    # Test the published example against the current build, including local builds.
    editor = open_page(home + '?omit=private#' + urlsplit(ticket_url).fragment)
    expect(editor.locator('#pg-html')).to_have_value(html)
    expect(editor.locator('#pg-css')).to_have_value(css)
    expect(editor.locator('#pg-output')).to_have_attribute('aria-busy', 'false')
    expect(editor.locator('#pg-status')).to_contain_text('Review')
    assert not any('/playground/worker.js' in url or '/fullbleed.wasm' in url for _, url, _ in requests)
    render(editor, 'ticket.pdf')
    expect(editor.locator('#pg-preview')).to_be_visible()
    editor.locator('#pg-preview').screenshot(path=out / 'ticket.png')
    editor.screenshot(path=out / 'editor.png')
    edited = html.replace('After Hours', 'Moonlight').replace('<main>', f'<main id="{marker}">')
    edited += '<!-- 水 -->'
    style = css.replace('#ffb38d', '#ffdb75')
    editor.locator('#pg-html').fill(edited)
    editor.locator('#pg-css-tab').click()
    editor.locator('#pg-css').fill(style)
    expected = render(editor, 'edited.pdf')
    assert len(PdfReader(out / 'edited.pdf').pages) == 1
    assert 'Moonlight' in PdfReader(out / 'edited.pdf').pages[0].extract_text()
    editor.locator('#pg-share').click()
    expect(editor.locator('#pg-share-copy')).to_be_visible()
    link = editor.locator('#pg-share-url').input_value()
    assert link.startswith(home + '#code-v1-') and len(link) <= 8000
    editor.screenshot(path=out / 'share.png')
    editor.locator('#pg-share-copy').click()
    expect(editor.locator('#pg-share-status')).to_have_text('Link copied.')
    assert editor.evaluate('window.copied') == link
    editor.keyboard.press('Escape')
    expect(editor.locator('#pg-share-dialog')).not_to_be_visible()
    editor.locator('#pg-css').fill('body { color: purple }')
    editor.evaluate('hash => location.hash = hash', urlsplit(link).fragment)
    expect(editor.locator('#pg-incoming')).to_be_visible()
    expect(editor.locator('#pg-css')).to_have_value('body { color: purple }')
    assert editor.locator('#pg-incoming-link').get_attribute('href').endswith('#' + urlsplit(link).fragment)

    reader = open_page(link)
    reader.set_viewport_size({'width': 320, 'height': 740})
    expect(reader.locator('#pg-editor')).to_be_visible()
    expect(reader.locator('#pg-html')).to_have_value(edited)
    expect(reader.locator('#pg-css')).to_have_value(style)
    assert reader.locator(f'#{marker}').count() == 0
    assert reader.locator('#pg-download').get_attribute('href') is None
    fits(reader)
    reader.screenshot(path=out / 'mobile-source.png')
    reader.evaluate('window.denyCopy = true')
    reader.locator('#pg-share').click()
    reader.locator('#pg-share-copy').click()
    expect(reader.locator('#pg-share-status')).to_contain_text('selected link')
    assert reader.locator('#pg-share-url').evaluate(
        'el => el.selectionStart === 0 && el.selectionEnd === el.value.length')
    reader.screenshot(path=out / 'mobile-link.png')
    reader.get_by_role('button', name='Close share dialog').click()
    assert render(reader, 'received.pdf') == expected
    reader.locator('#pg-tools > summary').click()
    download(reader, '#pg-project', 'source.zip')
    with ZipFile(out / 'source.zip') as archive:
        assert archive.read('input.html').decode() == edited and archive.read('style.css').decode() == style

    reader.locator('#pg-view-source').click()
    reader.locator('#pg-html').fill('<p>Temporary</p>')
    reader.locator('#pg-reset').click()
    expect(reader.locator('#pg-html')).to_have_value(edited)
    assert reader.locator('#pg-download').get_attribute('href') is None
    reader.locator('#pg-files').set_input_files(
        {'name': 'license.txt', 'mimeType': 'text/plain', 'buffer': b'local only'})
    expect(reader.locator('#pg-asset-count')).to_have_text('1 local asset')
    reader.locator('#pg-share').click()
    expect(reader.locator('#pg-share-status')).to_contain_text('Download project')
    expect(reader.locator('#pg-share-fields')).to_be_hidden()
    assert not reader.locator('#pg-share-url').input_value()

    broken = open_page(link[:-8])
    expect(broken.locator('#pg-status')).to_contain_text('invalid')
    assert broken.locator('#pg-download').get_attribute('href') is None
    broken.locator('#pg-share').click()
    expect(broken.locator('#pg-share-url')).to_have_value(home + '#invoice')
    oversized = open_page(home + fragment(['X' * 49152, '']))
    expect(oversized.locator('#pg-status')).to_contain_text('invalid')
    # Built-in links render on arrival. Even a one-character change must
    # switch sharing back to a source snapshot and require review on open.
    workshop = open_page(home + '#ticket')
    expect(workshop.locator('#pg-example')).to_have_value('ticket')
    expect(workshop.locator('#pg-download')).to_have_attribute('href', re.compile('^blob:'), timeout=65000)
    download(workshop, '#pg-download', 'workshop.pdf')
    original, = PdfReader(out / 'workshop.pdf').pages
    assert (original.mediabox.width, original.mediabox.height) == (432, 180)
    assert '08' in original.extract_text()
    workshop.locator('#pg-share').click()
    expect(workshop.locator('#pg-share-url')).to_have_value(home + '#ticket')
    workshop.keyboard.press('Escape')
    source = workshop.locator('#pg-html')
    value = source.input_value()
    assert value.count('>08<') == 1
    workshop.locator('#pg-css-tab').click()
    workshop.set_viewport_size({'width': 375, 'height': 812})
    workshop.locator('#pg-edit-seat').click()
    expect(source).to_be_focused()
    assert source.evaluate('(el) => el.scrollTop > 0 && el.value.slice(el.selectionStart, el.selectionEnd) === "08"')
    fits(workshop)
    source.press_sequentially('09')
    expect(source).to_have_value(value.replace('>08<', '>09<'))
    expect(workshop.locator('#pg-edit-seat')).to_be_hidden()
    workshop.locator('#pg-share').click()
    snapshot = workshop.locator('#pg-share-url')
    expect(snapshot).to_have_value(re.compile(r'#code-v1-'))
    opened = open_page(snapshot.input_value())
    expect(opened.locator('#pg-status')).to_contain_text('Review')
    assert opened.locator('#pg-download').get_attribute('href') is None
    render(opened, 'workshop-edited.pdf')
    changed, = PdfReader(out / 'workshop-edited.pdf').pages
    assert '09' in changed.extract_text() and '08' not in changed.extract_text()
    fits(opened)
    assert not errors, errors
    assert all(method == 'GET' and marker not in url + ref and '#code-' not in ref
               for method, url, ref in requests)
    context.close()
    return dict(ok=True, engine=browser.version, linkLength=len(link), requests=len(requests),
                files={f.name: sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--site', type=Path)
    source.add_argument('--url')
    parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit'], default='chromium')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    server = None
    if args.site:
        class Handler(SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        handler = partial(Handler, directory=str(args.site.resolve()))
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}/'
    else:
        base = args.url.rstrip('/') + '/'
    try:
        with sync_playwright() as pw:
            with getattr(pw, args.browser).launch() as browser:
                result = exercise(browser, base, args.out)
        (args.out / 'verification.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(result))
    finally:
        if server:
            server.shutdown()
            server.server_close()


if __name__ == '__main__':
    main()
