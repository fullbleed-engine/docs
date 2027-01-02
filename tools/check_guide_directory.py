"""Check the built guide directory, deep links and script-free fallback."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

from check_pdf_tools import check_tools


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(browser, origin, out):
    source = Path(__file__).resolve().parents[1] / "docs"
    guides = {
        "/" + path.relative_to(source).with_suffix("").as_posix() + "/"
        for section in ("getting-started", "guides")
        for path in (source / section).rglob("*.md")
        if path.name != "index.md"
    }
    directory = urljoin(origin, "guides/")
    fallback = browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 844})
    fallback.goto(directory)
    expect(fallback.locator("#guide-filters")).to_be_hidden()
    anchors = fallback.locator("#guide-directory li a:visible")
    urls = anchors.evaluate_all("links => links.map(link => new URL(link.href).pathname)")
    assert len(urls) == len(set(urls)), "Duplicate guide links"
    assert set(urls) == guides, f"Missing or unexpected guides: {set(urls) ^ guides}"
    fallback.close()

    page = browser.new_page(viewport={"width": 1440, "height": 960}, color_scheme="light")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin)
    expect(page.locator("article a[href='guides/']")).to_be_visible()
    page.locator("article a[href='guides/']").click()
    expect(page).to_have_url(directory)
    form = page.locator("#guide-filters")
    search = form.get_by_role("searchbox")
    links = page.locator("#guide-directory li a:visible")
    expect(links).to_have_count(len(guides))
    expect(form).to_be_visible()
    page.screenshot(path=out / "desktop.png")
    search.focus()
    search.press_sequentially("WeasyPrint")
    expect(links.filter(has_text="Migrate from WeasyPrint")).to_be_visible()
    search.fill("")

    def matches():
        return set(links.evaluate_all("links => links.map(link => new URL(link.href).pathname)"))

    def stack(name):
        return form.locator(f'[data-stack="{name}"]')

    counts = {}
    for name in form.locator("button[data-stack]").evaluate_all("list => list.map(b => b.dataset.stack)"):
        stack(name).click()
        expect(stack(name)).to_have_attribute("aria-pressed", "true")
        counts[name] = links.count()
        assert counts[name] > 0, name

    stack("go").click()
    assert "/getting-started/go/" in matches()
    stack("javascript").click()
    assert {"/guides/browser-pdf/", "/getting-started/node/", "/guides/cloudflare-pdf/"} <= matches()
    stack("all").click()
    for query, expected in [
        ("react pdf", "guides/react-pdf"),
        ("Go", "getting-started/go"),
        ("C#", "getting-started/dotnet"),
        (".NET", "guides/aspnet-pdf"),
        ("TS", "guides/mui-data-grid-pdf"),
        ("Next.js", "guides/nextjs-pdf"),
        ("resume", "guides/json-resume-pdf"),
        ("Jupyter", "guides/jupyter-notebook-to-pdf"),
        ("WeasyPrint", "guides/weasyprint-to-fullbleed"),
        ("Django", "guides/web-frameworks"),
        ("CSV to PDF", "guides/csv-to-pdf"),
        ("Word to PDF", "guides/docx-to-pdf"),
        ("merge PDFs", "guides/merge-pdf"),
        ("extract pages", "guides/merge-pdf"),
        ("Kotlin", "guides/java-pdf"),
        ("Spring Boot", "guides/java-pdf"),
        ("Gradle", "guides/java-pdf"),
        ("Chart.js", "guides/javascript-pdf-download"),
        ("webpack receipt", "guides/javascript-pdf-download"),
        ("running headers", "guides/running-headers-and-footnotes"),
        ("landscape footnotes", "guides/running-headers-and-footnotes"),
    ]:
        search.fill(query)
        assert "/" + expected + "/" in matches(), query

    search.fill("Jupyter")
    stack("node").click()
    expect(links).to_have_count(1)
    assert matches() == {"/guides/jupyter-notebook-to-pdf/"}
    shared = page.url
    page.reload()
    expect(search).to_have_value("Jupyter")
    expect(links).to_have_count(1)
    stack("rust").click()
    expect(links).to_have_count(0)
    expect(page.locator("#no-guides")).to_be_visible()
    page.go_back()
    expect(stack("node")).to_have_attribute("aria-pressed", "true")
    expect(links).to_have_count(1)
    form.get_by_role("button", name="Clear filters").click()
    expect(search).to_be_focused()
    expect(links).to_have_count(len(guides))

    page.goto(directory + "?stack=python")
    expect(stack("python")).to_have_attribute("aria-pressed", "true")
    assert "/getting-started/quickstart/" in matches()
    assert "/getting-started/go/" not in matches()
    form.get_by_role("button", name="Clear filters").click()
    page.reload()
    expect(links).to_have_count(len(guides))
    page.goto(directory + "#stack=unknown&q=%3Cimg%20src%3Dx%3E")
    expect(stack("all")).to_have_attribute("aria-pressed", "true")
    expect(search).to_have_value("<img src=x>")
    expect(page.locator("#guide-directory img")).to_have_count(0)

    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(shared)
    expect(links).to_have_count(1)
    expect(links).to_be_in_viewport()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=out / "mobile.png")
    page.locator('label[title="Switch to dark mode"]').click()
    expect(page.locator("body")).to_have_attribute("data-md-color-scheme", "slate")
    page.screenshot(path=out / "dark.png", animations="disabled")
    links.first.click()
    expect(page).to_have_url(directory + "jupyter-notebook-to-pdf/")
    expect(page.locator("article h1")).to_contain_text("Jupyter")
    assert not errors, errors
    return {"guides": len(guides), "counts": counts, "shared": shared, "browser": browser.version}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--browser", choices=["chromium", "firefox", "webkit"], default="chromium")
    parser.add_argument("--base-url")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(args.site.resolve()))) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            origin = args.base_url or f"http://127.0.0.1:{server.server_port}/"
            with sync_playwright() as playwright:
                browser = getattr(playwright, args.browser).launch()
                result = check(browser, origin, args.out)
                result["tools"] = check_tools(browser, origin, args.out)
                browser.close()
        finally:
            server.shutdown()
    (args.out / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
