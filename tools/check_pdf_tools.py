"""Check the PDF tools directory without loading external editors in docs CI."""
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import expect


def check_tools(browser, origin, out):
    directory = urljoin(origin, "tools/")
    no_js = browser.new_page(java_script_enabled=False, viewport={"width": 360, "height": 820})
    assert no_js.goto(directory).ok
    expect(no_js.locator("#tool-filters")).to_be_hidden()
    expect(no_js.locator("article h1")).to_have_text("Free PDF tools")
    cards = no_js.locator("#tool-list li:visible")
    pairs = cards.evaluate_all("""cards => cards.map(card => [
        card.querySelector("a.tool-open").href, card.querySelector("a.tool-guide").href
    ])""")
    editors = "https://fullbleed-engine.github.io/fullbleed-node/"
    local = ["playground/", "invoice-generator/", "bulk-invoice-generator/", "receipt-generator/"]
    apps = ["", "docx/", "xlsx/", "photos/", "compare/", "merge/", "csv/", "labels/", "certificates/",
            "resume/", "notebook/", "estimate/", "tailwind/", "tiptap/", "quill/"]
    expected = {urljoin(origin, path) for path in local} | {editors + path for path in apps}
    assert {app for app, _ in pairs} == expected and len(pairs) == len(expected)
    assert [editors + "merge/", urljoin(origin, "guides/merge-pdf/")] in pairs
    assert all(urlsplit(guide).netloc == urlsplit(origin).netloc for _, guide in pairs)
    expect(cards.locator("a.tool-guide:visible")).to_have_count(len(expected))
    no_js.close()

    page = browser.new_page(viewport={"width": 1400, "height": 930}, color_scheme="light")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin)
    page.locator('article a[href="tools/"]').click()
    expect(page).to_have_url(directory)
    form = page.locator("#tool-filters")
    search = form.get_by_role("searchbox")
    visible = page.locator("#tool-list li:visible")
    expect(form).to_be_visible()
    expect(visible).to_have_count(len(pairs))
    page.screenshot(path=out / "tools-desktop.png", animations="disabled")

    # An expanded hit area on the card must leave the separate guide operable.
    for selector, target in [("strong", "tool-open"), (".tool-guide", "tool-guide")]:
        actual = visible.first.locator(selector).evaluate("""node => {
            const rect = node.getBoundingClientRect();
            return document.elementFromPoint(rect.left + rect.width/2, rect.top + rect.height/2)
                .closest("a")?.className;
        }""")
        assert actual == target, (selector, actual)

    def results():
        return visible.locator("strong").all_text_contents()

    for phrase, title in [
        ("Revised draft.DOCX", "Word to PDF"),
        ("June.2026.xlsx", "Excel to PDF"),
        ("diagrams", "Markdown to PDF"),
        ("jpg to pdf", "Photos to PDF"),
        ("snapshot.JPEG", "Photos to PDF"),
        ("resume", "Résumé builder"),
        (".ipynb", "Jupyter to PDF"),
        ("combine", "Merge PDFs"),
        ("extract pages", "Merge PDFs"),
    ]:
        search.fill(phrase)
        assert results() == [title], (phrase, results())
        expect(form.get_by_role("status")).to_have_text("1 tool")
        assert page.url == directory
    search.fill("estimate.pdf")
    assert results() == ["Compare PDFs", "Merge PDFs"]
    expect(form.get_by_role("status")).to_have_text("2 tools")
    assert page.url == directory
    form.get_by_role("button", name="Clear").click()
    expect(search).to_be_focused()
    expect(visible).to_have_count(len(pairs))

    def group(slug):
        return form.locator(f'[data-filter="{slug}"]')

    counts = {}
    for slug in ("documents", "business", "code", "sheets"):
        group(slug).click()
        expect(group(slug)).to_have_attribute("aria-pressed", "true")
        assert 0 < visible.count() < len(pairs)
        counts[slug] = visible.count()
    expect(page).to_have_url(directory + "#sheets")
    page.reload()
    expect(group("sheets")).to_have_attribute("aria-pressed", "true")
    assert "Mailing labels" in results() and "Word to PDF" not in results()
    search.fill(".csv")
    assert set(results()) == {"CSV to PDF", "Bulk invoices", "Mailing labels", "Certificates"}
    group("code").click()
    expect(visible).to_have_count(0)
    expect(page.locator("#tool-empty")).to_be_visible()
    page.go_back()
    expect(group("sheets")).to_have_attribute("aria-pressed", "true")
    expect(visible).to_have_count(4)
    page.go_forward()
    page.get_by_role("button", name="Show all tools").click()
    expect(search).to_be_focused()
    expect(search).to_have_value("")
    expect(visible).to_have_count(len(pairs))
    expect(page).to_have_url(directory)

    for width in (320, 390, 768, 1280):
        page.set_viewport_size({"width": width, "height": 890})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
        assert visible.evaluate_all("cards => cards.every(c => c.scrollWidth <= c.clientWidth + 1)")
        if width == 390:
            page.screenshot(path=out / "tools-mobile.png", animations="disabled")

    search.fill("Word to PDF")
    visible.locator("a.tool-guide").click()
    expect(page).to_have_url(urljoin(origin, "guides/docx-to-pdf/"))
    assert not errors, errors
    page.close()
    return {"links": pairs, "counts": counts}
