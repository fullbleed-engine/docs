---
title: Browse Fullbleed's CSS comparison results
description: Search all 1,662 CSS fixtures tested with the published Fullbleed 2.5.65 wheel. Inspect original verdicts, reference images and generated PDFs, including failures and disputed references.
hide:
  - toc
---

# See what the CSS tests render

**1,643 passed, three failed and 16 have disputed references.** The gate
still fails. Open a failure to compare its reference image, rendered page and PDF.

- [Repeated border tiles](css-explorer.md?version=2.5.65&case=backgrounds-borders%2Fborder-image-fill-axis-repeat)
- [Rounded border tiles](css-explorer.md?version=2.5.65&case=backgrounds-borders%2Fborder-image-round-horizontal)
- [Blurred inset shadow](css-explorer.md?version=2.5.65&case=effects%2Fr2-box-shadow-inset-blur-radius)

[Review all 19 cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-css-review.zip)
by extracting the ZIP and opening `review.html`. [Verify the comparison](css-corpus.md).

Find a layout or CSS feature, compare the printed pages, and download the actual
Fullbleed PDF. The default view shows a maintainer-run comparison of the **published Fullbleed
2.5.65 Linux wheel** against the pinned, independent IronPress corpus.

Choose a package version to inspect its own results. Shared case links keep the
selected version, filters and fixture. Earlier [2.5.64 results](css-explorer.md?version=2.5.64),
[2.5.63 results](css-explorer.md?version=2.5.63),
[2.5.62 results](css-explorer.md?version=2.5.62),
[2.5.61 results](css-explorer.md?version=2.5.61),
[2.5.60 results](css-explorer.md?version=2.5.60),
[2.5.59 results](css-explorer.md?version=2.5.59),
[2.5.58 results](css-explorer.md?version=2.5.58),
[2.5.43 results](css-explorer.md?version=2.5.43),
[2.5.39 results](css-explorer.md?version=2.5.39),
[2.5.34 results](css-explorer.md?version=2.5.34),
and [2.5.22 results](css-explorer.md?version=2.5.22) remain available with their
[evidence records](css-corpus.md).

The 2.5.65 report downloads as a ZIP containing the original `report.json`.
A PDF or image link may point to an earlier release when both packages
produced identical bytes for that fixture. The build checks each file
against the selected package's archive. If two releases share a fixture list,
your browser checks its SHA-256 before displaying the results.

A pass means the fixture met the comparator's policy. It does not guarantee
complete CSS support or identical pixels. Failures
and disputed references retain their original labels. [Read the method and
limits](css-corpus.md).

The description labeled “Upstream fixture” is the corpus author’s original text.
Its support notes describe upstream test context; use the selected Fullbleed
result and saved document to assess this version.

<link rel="stylesheet" href="../../assets/css-corpus/explorer-v2.css?v=27dbf42a99ab">
<div id="css-explorer" class="css-explorer" data-index="../../assets/css-corpus/2.5.65/index.json" data-versions="../../assets/css-corpus/versions.json?v=2.5.65">
  <p id="ce-loading" role="status">Loading the fixture index…</p>
  <div id="ce-controls" hidden>
    <p id="ce-provenance" class="ce-links"></p>
    <div class="ce-version"><label for="ce-version">Package version</label><select id="ce-version"></select></div>
    <div class="ce-filters">
      <label for="ce-search">Search fixtures<input id="ce-search" type="search" placeholder="Try grid, counters, or border-image" autocomplete="off"></label>
      <label for="ce-category">CSS category<select id="ce-category"><option value="">All categories</option></select></label>
      <label for="ce-verdict">Verdict<select id="ce-verdict"><option value="">All verdicts</option><option value="PASS">PASS</option><option value="FAIL">FAIL</option><option value="REFERENCE-DISPUTED">REFERENCE-DISPUTED</option></select></label>
    </div>
    <p id="ce-counts" class="ce-counts"></p>
    <p id="ce-results-status" role="status" aria-live="polite"></p>
    <section id="ce-detail" class="ce-detail" aria-labelledby="ce-detail-title" tabindex="-1" hidden></section>
    <div id="ce-results" class="ce-results"></div>
    <nav class="ce-pagination" aria-label="Fixture result pages"><button id="ce-previous" type="button">Previous</button><span id="ce-page"></span><button id="ce-next" type="button">Next</button></nav>
  </div>
</div>
<script src="../../assets/css-corpus/explorer-v2.js?v=42cba4433b79"></script>

<noscript>The interactive filters require JavaScript. The <a href="../css-corpus/">evidence guide</a> also links to the complete downloadable report.</noscript>

## Read a result

- **PASS:** the fixture meets the unchanged upstream comparison policy.
- **FAIL:** a comparison or rendering check failed. Inspect the actual pages;
  the label alone does not identify the cause or establish missing content.
- **REFERENCE-DISPUTED:** the candidate differs from a reference marked disputed
  by the upstream corpus. These cases are not counted as passes.

The reference's own status is shown separately, including when a fixture with a
disputed reference receives a PASS verdict. The images use the original report's
rasterization, and each PDF download preserves the tested bytes.
Reference notes are upstream review text; mentions of IronPress in those notes
describe that project's reference review.

The corpus uses static HTML/CSS and explicit assets. Its results do not establish
support for every CSS feature, arbitrary websites, browser JavaScript,
accessibility standards, or PDF conformance. Try representative data and your
own fonts in the [HTML/CSS playground](../playground.md) before choosing a layout.
