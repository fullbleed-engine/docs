---
title: Generate tagged PDFs with Python
description: Download a runnable Python starter for tagged PDF generation, with semantic components, explicit fonts, a PDF/UA-1 validation report and editable styles.
---
# Tagged PDFs and PDF/UA accessibility {#tagged-pdfs-and-accessibility-checks}

Create a tagged PDF from Python components, with headings, a table and a list.
The starter below runs from the published **Fullbleed 2.5.52** package. Its fonts
come from the package, and its content and styles live in one editable Python file.

[PDF/UA](https://pdfa.org/techniques-for-accessible-pdf-background/) defines
requirements for accessible PDF documents. Semantic authoring, final-artifact
validation and human review each contribute evidence; choosing an output profile
alone does not establish conformance.

## Run the Python starter {#try-the-checked-example}

[Download the starter ZIP](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-tagged-notice.zip){ .md-button .md-button--primary }
[Download the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-tagged-notice.pdf){ .md-button }

Use Python 3.10 or newer. Extract the ZIP, open a terminal in its
`fullbleed-tagged-notice` folder, and run:

```bash
python -m pip install --only-binary=:all: -r requirements.txt
python notice.py
```

Open `output/notice.pdf` and `output/notice_page1.png`. The same run writes HTML,
CSS, font diagnostics, reading-order and structure traces, and verification reports.
The ZIP's `reference/` folder contains the checked specimen; `evidence/` contains
its retained reports. A repository checkout is not needed.

![A one-page library workshop notice with a captioned schedule and visit instructions.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-tagged-notice.png){ width="560" }

## Edit content and styles

The [complete Python source](https://github.com/fullbleed-engine/fullbleed-official/blob/4d5c4808c4ccce37808a50f4c032f44652cd4637/examples/tagged_notice/notice.py)
uses `WORKSHOPS` for the table data and `STYLES` for its CSS rules. `ColumnHeader`
supplies column scope; heading levels, document title and language describe the
content's structure.

`class_name="intro"` gives a paragraph the `intro` class. The `.intro` selector in
the stylesheet applies its font size:

```python
Paragraph("Riverton Library · Saturday, 12 December 2026", class_name="intro")
StyleSheet({".intro": {"font_size": "13pt"}})
```

These are excerpts from the starter. See the [worked styling examples](../guides/python-components.md#class-names-and-styles)
for reusable components and style composition. In this API, `to_html()` exports
the HTML document and `to_css()` emits its styles separately. The starter's output
HTML links to the generated CSS file.

## Author, inspect, and verify

1. Create semantic content with the [component and accessibility API](../ui/overview.md).
2. Choose the output profile and register embeddable fonts.
3. Render and inspect the finalized PDF and every page preview.
4. Run the applicable validation tools and retain their reports alongside the exact PDF.
5. Review content-dependent requirements such as reading order, alternative text, and contrast.

Inspect the exact PDF you generated:

```bash
python -m fullbleed inspect pdf output/notice.pdf --json
```

For a separate standards check, install [veraPDF](https://docs.verapdf.org/install/)
and run `verapdf --format json -f ua1 output/notice.pdf`. This is a validation step;
veraPDF is not required to generate the document.

## Evidence and current scope

The exact notice linked above was checked on **5 December 2026**, using the
published Fullbleed 2.5.52 wheel on Windows with Python 3.11.8:

- [veraPDF 1.30.4's PDF/UA-1 report](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-tagged-notice-verapdf.json)
  records **106 passed rules and 2,341 passed checks, with no failures**.
- Independent inspection found an embedded font, title and language metadata,
  three column-scoped table headers, and matching tag and painted-content order.
  Both pypdf and PyMuPDF recovered the expected text in order.
- Two separate runs produced identical PDF, PNG, HTML and CSS bytes. The page was
  visually reviewed in Fullbleed and PyMuPDF renders.

The [verification summary and hashes](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-tagged-notice-verification.json)
record the scope of those checks. Fullbleed's internal report still says
`manual_review_required` and retains a claim-readiness warning. No assistive-technology
test was performed, and these results do not establish WCAG or legal compliance.
Review your content, reading order, contrast and assistive-technology behavior;
any changes need their own validation.

## More examples

- The [Common Ground component showcase](../guides/accessible-showcase.md) is a
  designed two-page guide using the component preview release pinned on that page.
  It includes Python source, HTML exports and retained validation evidence.
- The [C# tagged-notice starter](../guides/csharp-tagged-pdf.md) includes styled
  HTML/CSS, explicit fonts, a table and captioned illustration, with PDF/UA-1 and
  PDF/UA-2 output and retained verification.
- The earlier service notice has [PDF](../assets/examples/accessible.pdf),
  [HTML](../assets/examples/accessible.html) and [CSS](../assets/examples/accessible.css)
  downloads. Its historical checks are documented in the
  [2.4.0 validation report](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.4.0/docs/release/2.4.0-validation-report.md).

Use `python -m fullbleed agent-contract --format json` to discover the profiles and verification commands supported by your installed version.
