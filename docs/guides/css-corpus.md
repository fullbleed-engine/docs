---
title: Fullbleed CSS comparison on the IronPress corpus
description: "Inspect the Fullbleed 2.5.65 CSS comparison evidence: 1,662 fixtures, tested PDFs, original verdicts and a standalone verifier. Earlier browser results remain available."
---
# Inspect the CSS comparison

## Published-wheel comparison 2.5.65

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/52109770564) matched [2.5.64](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/52061238137)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.65&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.65&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.65&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-css-review.zip){ .md-button }

### Verify 2.5.65

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-published-css-summary.json),
[2.5.64 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/fullbleed-2.5.64-published-css-corpus.zip)
and [2.5.65 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.65/fullbleed-2.5.65-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.65-published-css-summary.json fullbleed-2.5.64-published-css-corpus.zip fullbleed-2.5.65-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/published.json)
identifies the wheel, run and archive. When releases share an image or PDF, the site checks the bytes
against the archive for each version before reusing the file.

The explorer also reuses identical fixture lists and file maps from 2.5.62.
The build checks each field against the complete earlier record. The browser
verifies the referenced file's SHA-256 before displaying shared fixtures.
The ZIP above contains the full comparison for 2.5.65.

## Published-wheel comparison 2.5.64

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/52061238137) matched [2.5.63](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51997303053)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.64&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.64&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.64&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/fullbleed-2.5.64-css-review.zip){ .md-button }

### Verify 2.5.64

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/fullbleed-2.5.64-published-css-summary.json),
[2.5.63 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-published-css-corpus.zip)
and [2.5.64 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.64/fullbleed-2.5.64-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.64-published-css-summary.json fullbleed-2.5.63-published-css-corpus.zip fullbleed-2.5.64-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.64.json)
identifies the wheel, run and archive. When releases share an image or PDF, the site checks the bytes
against the archive for each version before reusing the file.

The explorer also reuses identical fixture lists and file maps from 2.5.62.
The build checks each field against the complete earlier record. The browser
verifies the referenced file's SHA-256 before displaying shared fixtures.
The ZIP above contains the full comparison for 2.5.64.

## Published-wheel comparison 2.5.63

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51997303053) matched [2.5.62](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51700085184)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.63&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.63&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.63&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-css-review.zip){ .md-button }

### Verify 2.5.63

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-published-css-summary.json),
[2.5.62 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-published-css-corpus.zip)
and [2.5.63 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.63/fullbleed-2.5.63-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.63-published-css-summary.json fullbleed-2.5.62-published-css-corpus.zip fullbleed-2.5.63-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.63.json)
identifies the wheel, run and archive. When releases share an image or PDF, the site checks the bytes
against the archive for each version before reusing the file.

The explorer also reuses identical fixture lists and file maps from 2.5.62.
The build checks each field against the complete earlier record. The browser
verifies the referenced file's SHA-256 before displaying shared fixtures.
The ZIP above contains the full comparison for 2.5.63.

## Published-wheel comparison 2.5.62

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51700085184) matched [2.5.61](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51413502029)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.62&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.62&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.62&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-css-review.zip){ .md-button }

### Verify 2.5.62

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-published-css-summary.json),
[2.5.61 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/fullbleed-2.5.61-published-css-corpus.zip)
and [2.5.62 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.62-published-css-summary.json fullbleed-2.5.61-published-css-corpus.zip fullbleed-2.5.62-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.62.json)
identifies the wheel, run and archive. When releases share an image or PDF, the site checks the bytes
against the archive for each version before reusing the file.

## Published-wheel comparison 2.5.61

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51413502029) matched [2.5.60](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51248175363)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.61&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.61&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.61&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/fullbleed-2.5.61-css-review.zip){ .md-button }

### Verify 2.5.61

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/fullbleed-2.5.61-published-css-summary.json),
[2.5.60 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/fullbleed-2.5.60-published-css-corpus.zip)
and [2.5.61 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.61/fullbleed-2.5.61-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.61-published-css-summary.json fullbleed-2.5.60-published-css-corpus.zip fullbleed-2.5.61-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.61.json)
identifies the wheel, run and archive. When releases share an image or PDF, the site checks the bytes
against the archive for each version before reusing the file.

## Published-wheel comparison 2.5.60

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51248175363) matched [2.5.59](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51093639915)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.60&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.60&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.60&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/fullbleed-2.5.60-css-review.zip){ .md-button }

### Verify 2.5.60

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/fullbleed-2.5.60-published-css-summary.json),
[2.5.59 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/fullbleed-2.5.59-published-css-corpus.zip)
and [2.5.60 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.60/fullbleed-2.5.60-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.60-published-css-summary.json fullbleed-2.5.59-published-css-corpus.zip fullbleed-2.5.60-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.60.json)
identifies the wheel, run and archive. The site reuses an earlier page image
only when the PNG bytes match for the same fixture, page and side. Each PDF
comes from the selected release.

## Published-wheel comparison 2.5.59

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/51093639915) matched [2.5.58](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50972687808)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.59&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.59&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.59&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/fullbleed-2.5.59-css-review.zip){ .md-button }

### Verify 2.5.59

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/fullbleed-2.5.59-published-css-summary.json),
[2.5.58 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.58/fullbleed-2.5.58-published-css-corpus.zip)
and [2.5.59 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.59/fullbleed-2.5.59-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.59-published-css-summary.json fullbleed-2.5.58-published-css-corpus.zip fullbleed-2.5.59-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.59.json)
identifies the wheel, run and archive. The site reuses an earlier page image
only when the PNG bytes match for the same fixture, page and side. Each PDF
comes from the selected release.

## Published-wheel comparison 2.5.58

The [published Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50972687808) matched [2.5.57](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50846714532)
on all **1,662 PDF hashes, difference scores and verdicts**. Both runs used
the same 1,662 HTML fixtures and 1,913 reference images at 300 dpi.

**1,643 passed, three failed and 16 have disputed references.** The gate still
fails. Compare the [repeated tiles](css-explorer.md?version=2.5.58&case=backgrounds-borders%2Fborder-image-fill-axis-repeat),
[rounded tiles](css-explorer.md?version=2.5.58&case=backgrounds-borders%2Fborder-image-round-horizontal)
and [inset shadow](css-explorer.md?version=2.5.58&case=effects%2Fr2-box-shadow-inset-blur-radius)
with the references. [Issue #54](https://github.com/fullbleed-engine/fullbleed-official/issues/54) tracks the investigation.

[Browse all 1,662 fixtures](css-explorer.md?version=2.5.58){ .md-button .md-button--primary }
[Review the 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.58/fullbleed-2.5.58-css-review.zip){ .md-button }

### Verify 2.5.58

Save the [verification script](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.58/verify_css_comparison.py),
[summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.58/fullbleed-2.5.58-published-css-summary.json),
[2.5.57 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.57/fullbleed-2.5.57-published-css-corpus.zip)
and [2.5.58 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.58/fullbleed-2.5.58-published-css-corpus.zip)
in one directory. From that directory run

```sh
python verify_css_comparison.py fullbleed-2.5.58-published-css-summary.json fullbleed-2.5.57-published-css-corpus.zip fullbleed-2.5.58-published-css-corpus.zip
```

`verified` checks the saved evidence. `gatePassed` reports the upstream
comparison result and remains false. The [explorer build record](../assets/css-corpus/history/2.5.58.json)
identifies the wheel, run and archive. The site reuses an earlier page image
only when the PNG bytes match for the same fixture, page and side. Each PDF
comes from the selected release.

## Published-wheel comparison 2.5.56

The [published 2.5.56 Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50541398852) produced the same PDF bytes
as [2.5.55](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50510527984) on all **1,662 cases**. Each difference score
and verdict stayed the same. **1,643 passed, three failed and 16 had disputed
references.** The comparison still fails.

The remaining failures involve repeated and rounded border images and a
blurred inset shadow. Open `review.html` from the smaller ZIP to see the
expected image, Fullbleed output and difference for each page.
[Follow the investigation](https://github.com/fullbleed-engine/fullbleed-official/issues/54).

[Review 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-css-review.zip){ .md-button .md-button--primary }
[Download the complete archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-published-css-corpus.zip){ .md-button }

### Verify 2.5.56

Save the complete archive above, the [2.5.55 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-published-css-corpus.zip),
the [summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/fullbleed-2.5.56-published-css-summary.json) and the
[Python verifier](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.56/verify_css_comparison.py)
in one directory. Run this command there.

```sh
python verify_css_comparison.py fullbleed-2.5.56-published-css-summary.json fullbleed-2.5.55-published-css-corpus.zip fullbleed-2.5.56-published-css-corpus.zip
```

The verifier checks the recorded hashes and results, including the same
1,662 HTML inputs and 1,913 reference images at 300 dpi. Expect `verified: true`
and `gatePassed: false`. The 2.5.56 change to [invoice overflow checks](../cli/commands.md#check-the-invoice)
affects diagnostics.

## Published-wheel comparison 2.5.55

The [published 2.5.55 Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50510527984) rendered **1,662 cases**
at 300 dpi. **1,643 passed, three failed and 16 had disputed references.**
The comparison still fails. A disputed reference means the expected
result is uncertain.

[Review 19 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-css-review.zip){ .md-button .md-button--primary }
[Download the complete archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-published-css-corpus.zip){ .md-button }

Open `review.html` in the smaller ZIP. It covers all 24 page positions for
the failed and disputed cases. Search for `border-image` to see two failures.
The third is a blurred inset shadow. [Follow the investigation](https://github.com/fullbleed-engine/fullbleed-official/issues/54).

### What changed since 2.5.54

The engine now rounds the combined advance of a text run and applies a
shared horizontal offset to its words. The nested quotation and footnote
counter examples now pass. All 1,641 earlier passes stayed passes.
Some scores rose, including the footnote case. The upstream comparison
accepted its remaining differences in how much of a pixel each color covers.

Of the 1,662 PDFs, 23 changed. MuPDF and pypdf each extracted the same text
from the old and new versions on every page of those 23 PDFs.

### Verify 2.5.55

Download both complete archives, the [change summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/fullbleed-2.5.55-published-css-summary.json)
and the [2.5.55 Python verifier](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.55/verify_css_comparison.py) into the same directory.
The [2.5.54 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.54/fullbleed-2.5.54-published-css-corpus.zip) comes from
[the earlier run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50374854554). Use the verifier for the version pair
you are comparing.

```sh
python verify_css_comparison.py fullbleed-2.5.55-published-css-summary.json fullbleed-2.5.54-published-css-corpus.zip fullbleed-2.5.55-published-css-corpus.zip
```

The two runs used the same 1,662 HTML inputs and 1,913 reference images.
The verifier checks their hashes and the recorded verdicts. A successful
verification reports `verified: true` and `gatePassed: false`.

## Published-wheel comparison 2.5.54

The [published 2.5.54 Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/50374854554) rendered **1,662 cases** at
300 dpi. **1,641 passed, five failed and 16 had disputed references.**
The comparison gate still fails. A disputed reference means the expected
result is uncertain.

[Review 21 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.54/fullbleed-2.5.54-css-review.zip){ .md-button .md-button--primary }
[Download the complete archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.54/fullbleed-2.5.54-published-css-corpus.zip){ .md-button }

Extract the smaller ZIP and open `review.html`. It covers all 26 page
positions in the failed and disputed cases, including pages that only
one renderer produced. Search for `border-image` to inspect the tile
boundaries. The **Changes** view counts pixels. The upstream verdict uses
its own comparison rules.

The five failures cover horizontal border tiling, per-axis border tiling,
inset shadow blur, nested quote depth and a footnote counter reset.
[Track these cases](https://github.com/fullbleed-engine/fullbleed-official/issues/54) or open
`ironpress-evidence/current/reports/index.html` in the complete archive.
Fullbleed rendered the candidate PDFs even where the report calls the
candidate “ironpress”.

### Compare 2.5.53 and 2.5.54

Fifteen failed cases and two disputed cases now pass. No passing case
changed verdict. Some individual scores worsened, including the per-axis
border tiling example. Both runs used the same HTML inputs, 1,913 reference
images, adapter and rasterizer at IronPress revision `0d1e53b6d8174d0a5059a8696c24e62759381f6d`.
The two tested wheel hashes match PyPI.

Download the [2.5.53 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-published-css-corpus.zip),
the complete 2.5.54 archive above, the [change summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.54/fullbleed-2.5.54-published-css-summary.json)
and the [Python verifier](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.54/verify_css_comparison.py). Run this in the download directory.

```sh
python verify_css_comparison.py fullbleed-2.5.54-published-css-summary.json fullbleed-2.5.53-published-css-corpus.zip fullbleed-2.5.54-published-css-corpus.zip
```

`"verified": true` confirms the recorded comparison.
`"gatePassed": false` preserves the failed upstream result.

## Published-wheel comparison 2.5.53

The [2.5.53 Linux wheel](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/49936607205) rendered
1,662 fixtures at 300 dpi. **1,624 passed, 20 failed and 18 had disputed
references.** The upstream comparison gate still fails.

[Review the 38 open cases offline](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-css-review.zip){ .md-button .md-button--primary }
[Download all PDFs and images](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-published-css-corpus.zip){ .md-button }

Extract the smaller ZIP and open `review.html` in a browser. Search for a
feature, compare the pages side by side, drag the divider or highlight every
changed pixel. The viewer covers all 53 page positions in the 38 cases. It
flags pages where one side has no corresponding image.

For example, search for `grid-display-contents` and select page 3. The
grid spans three pages and ends with a verification link. All eight row end
markers occur exactly once in the extracted text. The final marker is on
page 3. The images still differ. See `INSPECT.md` in the ZIP to repeat
the text check on this and five other examples.

The complete download includes the tested wheel and all 1,662 cases.
Open `ironpress-evidence/current/reports/index.html` after extraction.
The report calls the candidate “ironpress”. Fullbleed rendered the PDFs.
Select [2.5.43 in the explorer](css-explorer.md?version=2.5.43) to view the earlier results.

### Verify the two releases

[2.5.52 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-published-css-corpus.zip) · [2.5.53 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-published-css-corpus.zip) · [Comparison summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/fullbleed-2.5.53-published-css-summary.json) · [Python verifier](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.53/verify_css_comparison.py)

Both runs use IronPress revision `0d1e53b6d8174d0a5059a8696c24e62759381f6d`,
the same adapter and the same rasterizer. The wheel hashes match PyPI.
All fixture inputs, verdicts and semantic difference values agree.
All 5,523 primary files match byte for byte, including 1,662 PDFs,
1,914 candidate images, 1,913 reference images and 34 difference images.

Download the 2.5.52 and 2.5.53 archives, the 2.5.53 JSON summary and the
Python verifier above into one directory. Use Python 3.11 or later to compare
them locally.

```sh
python verify_css_comparison.py fullbleed-2.5.53-published-css-summary.json fullbleed-2.5.52-published-css-corpus.zip fullbleed-2.5.53-published-css-corpus.zip
```

The verifier uses the Python standard library. It checks the two archive and
wheel digests, fixture inputs, outcomes and rendered files. A successful
verification means the archives agree. The [remaining CSS differences](https://github.com/fullbleed-engine/fullbleed-official/issues/54)
still need investigation.

## Published-wheel comparison: 2.5.52

The complete **4 December 2026** maintainer-run comparison tests the **published
Fullbleed 2.5.52 Linux wheel** against all 1,662 fixtures at pinned IronPress
revision `0d1e53b6d8174d0a5059a8696c24e62759381f6d`. It records
**1,624 PASS, 20 FAIL and 18 REFERENCE-DISPUTED**.
The unchanged comparison gate **fails**. The archive retains all tested PDFs,
reference and candidate images, original verdicts, and diagnostics.

[Download the 2.5.52 report (57.4 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-published-css-corpus.zip){ .md-button .md-button--primary }
[Read the verification summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-published-css-summary.json){ .md-button }

All 1,662 fixture verdicts are unchanged from the published 2.5.43 baseline. The summary also records changes in raster fingerprints and difference metrics.

The [browser explorer](css-explorer.md?version=2.5.43) still serves saved **2.5.43
and earlier** results. For 2.5.52, extract its archive and open
`ironpress-evidence/current/reports/index.html`. The upstream report labels its
candidate “ironpress”; the candidate renderer in this run is Fullbleed.

### How this run was qualified

This run executed a retained comparator binary against the exact public wheel;
neither engine was rebuilt. Before testing 2.5.52, the same setup reproduced
the published 2.5.43 baseline: **every fixture record and all 5,523 reference,
candidate, difference-image and PDF files matched exactly**. Only invocation and
environment metadata were excluded from the report comparison.

The retained setup carries a different Cargo lockfile from the original CI
run. Both identities are recorded; the exact baseline reproduction establishes
the observed equivalence. Across the two new runs, the comparator binary,
rasterizer, fixture inputs, reference image bytes, adapter and comparison policy
are unchanged. The tested wheel's SHA-256 matches PyPI's file record.
The [retained execution wrapper](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/corpus_container.py) is included for review;
its digest matches the archived run record. The record's `runner_commit` identifies
the core checkout supplying the adapter and report checks, while `runner_sha256`
identifies this separate wrapper.

### Check the evidence with Python

Download the [original published 2.5.43 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.43/fullbleed-2.5.43-published-css-corpus.zip),
the [2.5.43 reproduction archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.43-prebuilt-reproduction.zip),
the [2.5.52 archive](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/fullbleed-2.5.52-published-css-corpus.zip), and the
[standalone verifier](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.52/verify_css_evidence.py) into one directory. With Python 3.10 or
newer, run this single command:

```bash
python verify_css_evidence.py --published-baseline fullbleed-2.5.43-published-css-corpus.zip --reproduced-baseline fullbleed-2.5.43-prebuilt-reproduction.zip --candidate fullbleed-2.5.52-published-css-corpus.zip --out comparison.json
```

The verifier uses Python's standard library. It checks archive manifests,
complete PDF and image inventories, baseline reproduction, unchanged inputs,
and every fixture's verdict transition. It does not rerender documents or
replace the original comparison policy. A successful evidence check is separate
from the reported comparison gate. File hashes are in the summary and GitHub's
release-asset metadata.

These results cover one pinned CSS corpus and one Linux wheel. They do not
establish complete CSS support, arbitrary website rendering, PDF standards
conformance, accessibility, or performance. Historical results below retain
their original evidence and download URLs.

<span id="published-wheel-comparison-2543"></span>

## Historical published-wheel comparison: 2.5.43

[Browse every 2.5.43 fixture](css-explorer.md?version=2.5.43){ .md-button .md-button--primary }

The complete October 29, 2026 run tests the **published Fullbleed 2.5.43 Linux
wheel** against all 1,662 fixtures at pinned IronPress revision
`0d1e53b6d8174d0a5059a8696c24e62759381f6d`. It records **1,624 PASS, 20 FAIL and 18 REFERENCE-DISPUTED**.
The unchanged comparison gate **fails**. Failed cases, disputed references,
original images, and generated PDFs remain visible in the explorer.

Compared with the published 2.5.39 run, four text-decoration fixtures change
from FAIL to PASS: [thin decoration and offset geometry](css-explorer.md?version=2.5.43&case=inline-text%2Finline-text-decoration-subpoint-geometry), [line-through](css-explorer.md?version=2.5.43&case=inline-text%2Finline-text-text-decoration-line-through), [overline](css-explorer.md?version=2.5.43&case=inline-text%2Finline-text-text-decoration-overline), [decoration color](css-explorer.md?version=2.5.43&case=inline-text%2Finline-text-text-decoration-color).
All other fixture verdicts are unchanged.

The wheel was downloaded from PyPI, and its SHA-256 matches PyPI's file record.
All **1,662 candidate PDFs** and **5,489 compared PDF/PNG files** match
the [retained 2.5.43 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/40837578434)
byte for byte. Fixture verdicts, raw and above-floor differences, reference
metadata, and raster fingerprints also match. The summary records the complete
manifest verification and the exact scope of that comparison.

[Complete published-wheel evidence (57.4 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.43/fullbleed-2.5.43-published-css-corpus.zip)
· [Structured verification](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.43/fullbleed-2.5.43-published-css-summary.json)
· [SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.43/fullbleed-2.5.43-published-css-SHA256SUMS.txt)
· [Workflow run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/40921212032)
· [Explorer build pin](../assets/css-corpus/history/2.5.43.json)

Extract the archive and open `ironpress-evidence/current/reports/index.html`
for the offline report. The upstream report labels its candidate “ironpress”;
the candidate renderer in this run is Fullbleed.

These results apply to this exact Linux wheel, explicit assets, and pinned
comparison policy. They do not establish complete CSS support, arbitrary website
rendering, or PDF standards conformance. The historical records below retain
their original package versions, results, and download URLs.

<span id="published-wheel-comparison-2539"></span>

## Historical published-wheel corpus: 2.5.39

[Browse the 2.5.39 fixtures](css-explorer.md?version=2.5.39)

The complete October 27, 2026 run tests the **published Fullbleed 2.5.39 Linux
wheel** against all 1,662 fixtures at pinned IronPress revision
`0d1e53b6d8174d0a5059a8696c24e62759381f6d`. It records **1,620 PASS, 24 FAIL and 18 REFERENCE-DISPUTED**.
The unchanged comparison gate **fails**. Failed cases, disputed references,
original images, and generated PDFs remain visible in the explorer.

The wheel was downloaded from PyPI, and its SHA-256 matches PyPI's file record.
All **1,662 candidate PDFs** and **5,489 compared PDF/PNG files** match
the [retained 2.5.39 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/40460764282)
byte for byte. Fixture verdicts, raw and above-floor differences, reference
metadata, and raster fingerprints also match. The summary records the complete
manifest verification and the exact scope of that comparison.

[Complete published-wheel evidence (57.4 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.39/fullbleed-2.5.39-published-css-corpus.zip)
· [Structured verification](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.39/fullbleed-2.5.39-published-css-summary.json)
· [SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.39/fullbleed-2.5.39-published-css-SHA256SUMS.txt)
· [Workflow run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/40568838187)
· [Historical explorer build pin](../assets/css-corpus/history/2.5.39.json)

Extract the archive and open `ironpress-evidence/current/reports/index.html`
for the offline report. The upstream report labels its candidate “ironpress”;
the candidate renderer in this run is Fullbleed.

These results apply to this exact Linux wheel, explicit assets, and pinned
comparison policy. They do not establish complete CSS support, arbitrary website
rendering, or PDF standards conformance. The historical records below retain
their original package versions, results, and download URLs.

<span id="current-stable-published-wheel-corpus-2534"></span>

## Historical published-wheel corpus: 2.5.34

[Browse the 2.5.34 fixtures](css-explorer.md?version=2.5.34)

The complete October 19, 2026 run tests the **published Fullbleed 2.5.34 Linux
wheel** against all 1,662 fixtures at pinned IronPress revision
`0d1e53b6d8174d0a5059a8696c24e62759381f6d`. It records
**1,620 PASS, 24 FAIL and 18 REFERENCE-DISPUTED**. The unchanged
comparison gate **fails**; its original reasons, failed cases and disputed
references remain in the report.

The wheel was downloaded from PyPI, and its SHA-256 matches PyPI's file record.
All **1,662 candidate PDFs** and all **5,489 compared PDF/PNG files** match the
[reviewed 2.5.34 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39208485335)
byte for byte. Fixture verdicts, raw and above-floor differences, reference
metadata and raster fingerprints also match. The downloadable summary records
the complete manifest verification and the exact scope of that comparison.

[Complete published-wheel evidence (57.4 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.34/fullbleed-2.5.34-published-css-corpus.zip)
· [Structured verification](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.34/fullbleed-2.5.34-published-css-summary.json)
· [SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.34/fullbleed-2.5.34-published-css-SHA256SUMS.txt)
· [Workflow run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39337511855)
· [Historical explorer build pin](../assets/css-corpus/history/2.5.34.json)

Extract the ZIP once and open `ironpress-evidence/current/reports/index.html`
for the offline report. The upstream report calls its candidate “ironpress”;
the candidate renderer in this run is Fullbleed. The online explorer preserves
the original candidate/reference images, tested PDFs and fixture classifications.

These results apply to this exact Linux wheel, explicit assets and pinned
comparison policy. They do not establish complete CSS support, arbitrary website
rendering, or PDF standards conformance. The historical runs below keep their
original versions and results.

## Navigation alpha source comparison: 2.6.0a14

The [final alpha 14 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39953154688)
tests the tagged source tree at `0e418e174a0d1a4cfe44bc29828c48e635829d90`.
It records **1,625 PASS, 19 FAIL and 18 REFERENCE-DISPUTED** across the same
1,662 fixtures. The all-pass gate remains failed. Two fixtures improve against
published alpha 13, with no new failing fixtures.

All 7,467 manifest entries were verified. The 7,435 saved PDF/PNG files and
every fixture verdict and raster metric match the qualified candidate; the
29 remaining-failure PNGs also match published alpha 13. Inputs, references,
comparator and thresholds are unchanged.

[Complete source-run evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.6.0a14/fullbleed-css-corpus-2.6.0a14.zip)
· [Scoped release checks](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.6.0a14)

This is the final **source-built Linux wheel** comparison. The separate public
package checks verify distribution hashes, a fresh installation and targeted
fixtures; they are not a full-corpus run of every published wheel. The online
explorer continues to show the stable published-wheel result above.

## Component alpha source comparison: 2.6.0a11

The [alpha 11 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39403828268)
qualifies the source tree for commit `c9958ccb19d10f0ecf11cbc3500f2151844394b9` against all 1,662
fixtures. It records **1,623 PASS, 21 FAIL and 18 REFERENCE-DISPUTED**. The
comparison gate still **fails**.

All **7,437 saved PDF/PNG files** and every fixture verdict match the retained
alpha 10 source result below. The HTML-export spacing change does not alter
these native PDF outputs. No comparator inputs, references, rasterizer or
thresholds were changed.

[Download the complete alpha 11 source evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.6.0a11/fullbleed-css-corpus-2.6.0a11.zip)
or read the [component and HTML-export guide](component-preview-11.md).
This is a source-built Linux wheel comparison. The release's separate public
installation checks do not constitute a complete corpus run against a
downloaded alpha wheel. The interactive explorer remains pinned to the
published stable wheel above.

## Component alpha source comparison: 2.6.0a10

The [alpha 10 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39367401326)
tests commit `3d94fb036b9dc432688fc8741cb862a1c3d27f99` against all 1,662
fixtures. It records **1,623 PASS, 21 FAIL and 18 REFERENCE-DISPUTED**. The
comparison gate still **fails**.

All **7,437 saved PDF/PNG files** and every fixture measurement match the
[reviewed decoration-continuity implementation](https://github.com/fullbleed-engine/fullbleed-official/pull/108).
The final alpha version changes no comparator inputs, references, rasterizer or
thresholds. The archive retains the exact source-built wheel, complete report,
saved documents and file hashes.

[Download the complete alpha 10 source evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.6.0a10/fullbleed-css-corpus-2.6.0a10.zip)
or read the [component styling and HTML-export guide](component-preview-10.md).
This is a source-built Linux wheel result; the release's separate public-package
checks do not constitute a complete corpus run against a downloaded alpha wheel.
The interactive explorer remains pinned to the published stable wheel above.

## Component alpha source comparison: 2.6.0a9

The [alpha 9 source run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/39310439709)
tests commit `18154ba3003ead91be7ce324e302201942848a96` against the same 1,662
fixtures. It records **1,619 PASS, 25 FAIL and 18 REFERENCE-DISPUTED** and retains
the failed gate. This is a separate **source-built wheel** result; it is not the
stable 2.5.34 result or a complete corpus check of the downloaded alpha package.

[Download the unchanged alpha source evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.6.0a9/fullbleed-css-corpus-2.6.0a9.zip)
or read the [alpha guide and its qualification limits](component-preview-9.md).
Choose a published wheel in the [interactive explorer](css-explorer.md).

<span id="latest-reviewed-source-inset-shadow-corrections"></span>

## Historical source comparison: inset-shadow corrections

The [inset-shadow fix in PR #92](https://github.com/fullbleed-engine/fullbleed-official/pull/92)
was checked against the complete pinned 1,662-fixture corpus on October 16, 2026.
The [unchanged comparison run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/38992175451)
reports **1,620 PASS, 24 FAIL and 18 REFERENCE-DISPUTED**. Its overall conclusion
remains **failure**. The tested head is
`ba4ed7a827f97f5af7863b3f70fada02b03d9b61`; the merge at
`77baef2919e848fdfab30ed321a00a7745de42a0` has the same source tree.

The fix preserves signed spread, large offsets and translated rounded corners,
including table cells and blur at page edges. Relative to the 1,619/25/18
baseline, two cases change from FAIL to PASS and one clipping interaction changes
from PASS to FAIL. All 29 changed PDFs preserve text and page counts. Of their
34 page images, 33 have lower RGB absolute error against the frozen reference.

The clipping image improves despite its changed classification; the classifier
threshold cause is not established. Rounded blur remains a known difference from
Chrome print. These differences and the failed verdict are retained in the
[release review](https://github.com/fullbleed-engine/fullbleed-official/blob/35e0119ed0f619db36aa1d6f0936e3343f0484f0/docs/release/2.5.28-runbook.md).
No comparator reference or threshold was changed.

This is **source verification**, not a complete corpus run against a downloaded
2.5.28 package. The [2.5.43 results](css-explorer.md?version=2.5.43) remain available.
The historical 2.5.22 package record appears below. Older zero-failure
reports do not describe the current corpus result or establish complete CSS
conformance.

<span id="latest-published-wheel-2522"></span>

<span id="latest-complete-published-wheel-corpus-2522"></span>

## Historical published-wheel corpus: 2.5.22

[Browse the historical 2.5.22 results](css-explorer.md?version=2.5.22) or use the
complete archive below and its retained
[versioned fixture index](https://docs.fullbleed.dev/assets/css-corpus/2.5.22/index.json). Existing versioned
PDF and preview URLs retain their original bytes.

The complete October 14, 2026 run tests the **published Fullbleed 2.5.22 Linux
wheel** against the same pinned 1,662-fixture corpus. It records **1,619 PASS,
25 FAIL and 18 REFERENCE-DISPUTED**. The unchanged upstream gate still fails;
its original reasons and all fixture verdicts are retained.

All **1,662 generated PDFs are byte-identical** to the reviewed 2.5.22 source
run below. Fixture verdicts, reference metadata and reference page fingerprints
also match. The downloaded wheel's SHA-256 matches PyPI's published file record.

[Complete published-wheel evidence (57.4 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-2.5.22-published-css-corpus.zip)
· [Structured verification](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-2.5.22-published-css-summary.json)
· [SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-2.5.22-published-css-SHA256SUMS.txt)
· [Workflow run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/38600917475)
· [Historical explorer build pin](../assets/css-corpus/history/2.5.22.json)

For the original offline report, extract this ZIP once and open
`ironpress-evidence/current/reports/index.html`. The upstream report labels its
candidate “ironpress”; that candidate is Fullbleed in this run. The retained
versioned files preserve the original PDF and preview bytes, verdicts and reference
notes. Neither this record nor the current explorer changes the comparator's
policy or promotes disputed cases to passes.

These results apply to the exact Linux wheel, explicit assets, pinned references
and comparison policy. They do not establish complete CSS support, arbitrary
website rendering, or PDF standards conformance. Historical tables and failure
lists further down this page retain their stated release versions.

<span id="latest-reviewed-source-2522"></span>

## Historical source comparison: 2.5.22

The [2.5.22 release](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.22)
includes a complete run of the unchanged 1,662-fixture corpus against source
commit `4951d81c73f0e5eec56c312aaf5b17ababd731eb`. Its results are **1,619 PASS,
25 FAIL, and 18 REFERENCE-DISPUTED**. The existing upstream gate still fails;
the remaining failures and disputed references are retained in the evidence.

This earlier run tested a source candidate. The complete published-wheel run
above now verifies the final Linux package against the same corpus. Fresh public
Python and Rust packages also have separate focused verification. The tagged
release has the same source tree as the reviewed candidate.

That release fixes floated `::first-letter` layout. Large initials now
sit inside their styled box, and body text wraps beside the full float height.
In the unchanged comparator, `generated-content-first-letter-dropcap` moved
from REFERENCE-DISPUTED to PASS. The upstream reference's disputed metadata
is preserved. The other **1,661 PDFs are byte-identical** to the retained
source baseline reviewed for 2.5.21, with no new FAIL or lost PASS verdicts.

<div class="corpus-images corpus-images--pair" markdown>

<figure markdown>
[![Fullbleed 2.5.21: the initial protrudes above the paragraph border and only the first body line reserves its space](../assets/css-corpus/dropcap-2.5.21.png)](../assets/css-corpus/dropcap-2.5.21.png)
<figcaption>Before: 2.5.21</figcaption>
</figure>

<figure markdown>
[![Fullbleed 2.5.22: the initial sits within the paragraph border and three body lines wrap beside it](../assets/css-corpus/dropcap-2.5.22.png)](../assets/css-corpus/dropcap-2.5.22.pdf)
<figcaption>After: 2.5.22. Open the image for the actual PDF.</figcaption>
</figure>

</div>

These are unmodified renders of the same upstream fixture. The public 2.5.22
Python wheel produces the exact reviewed candidate PDF. Twenty focused cases
also compare text and decoration geometry with independent Chrome print
references; public Python reproduces all 60 direct/compiled/reflow PDFs, and
a default-feature crates.io consumer reproduces all 40 direct/compiled PDFs.

[Complete source corpus and review](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-source-4951d81-corpus.zip)
· [Browser references and runnable checks](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-2.5.22-first-letter-evidence.zip)
· [Verification record](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.22/fullbleed-2.5.22-verification.json)
· [Image and PDF provenance](../assets/css-corpus/first-letter-source.json)

To inspect the full source report, extract the outer archive, then its
`source-corpus-evidence.zip`, and open
`ironpress-evidence/current/reports/index.html`. The upstream report calls the
candidate “ironpress”; that candidate is Fullbleed in this run.

The [browser playground](../playground.md) and language-specific downloads
identify their own tested engine versions. Check that version when trying a
recent fix. These fixture results do not establish complete CSS parity or
PDF standards conformance.

## Published-wheel baseline: 2.5.14

This maintainer-run comparison tests the published Fullbleed 2.5.14 Linux wheel
against the independent IronPress corpus at commit
`0d1e53b6d8174d0a5059a8696c24e62759381f6d`. The corpus contains 1,662 HTML/CSS
fixtures and committed reference PDFs: 1,629 Chromium references and 33
WeasyPrint references. Each fixture identifies its reference renderer; this run uses those pinned PDFs rather than launching current browser
or WeasyPrint versions.

**The full run completed with 1,616 PASS, 27 FAIL, and 19 REFERENCE-DISPUTED across 1,662 fixtures.**

These are the retained 2.5.14 results. A [later border-image fix](#border-image-follow-up-in-2515) is available in 2.5.15.

| Verdict | Fixtures |
| --- | ---: |
| PASS | 1,616 |
| FAIL | 27 |
| REFERENCE-DISPUTED | 19 |
| Total | 1,662 |

**The unchanged upstream gate failed (process exit 101).** It records 27 failing fixtures. Its 799 gate entries also include changes relative to the committed IronPress baseline; several entries can refer to the same fixture. All reasons remain in the raw report.

The upstream gate also checks its committed IronPress raster baseline. A changed
fingerprint can fail that regression check even when the fixture's visibility
verdict is PASS. The run retains this gate result and its reasons alongside the
fixture verdicts; the baseline is not rewritten for this comparison.

## Read the verdicts

- **PASS** means the fixture meets the upstream visibility policy. It does not
  necessarily mean pixel-identical output. Raw differences remain in the report.
- **FAIL** means the candidate failed the comparator or a rendering check.
- **REFERENCE-DISPUTED** means a visible mismatch against a reference tagged
  as disputed by the upstream corpus. These verdicts are not counted as passes.
  The reference dispute does not establish that Fullbleed renders the case correctly.

The corpus marks 20 reference PDFs as disputed. In this run, 19 receive REFERENCE-DISPUTED verdicts and one receives PASS under the unchanged comparator. That PASS does not resolve the reference's standards dispute. The raw JSON retains both the verdict and reference metadata. The passing tagged case is `interactions/interactions-cartesian-effects-x-paged-media`.

The same Poppler `pdftoppm` 24.08.0 executable rasterizes both sides. The upstream
comparator compares the same coordinates without moving one image to fit the
other. Fixtures, reference PDFs, comparator source, and thresholds are unchanged;
the integration substitutes Fullbleed at the candidate-renderer boundary.

Of the 1,662 fixtures, **858 have identical candidate and reference page raster fingerprints**. This compares raster dimensions and RGBA hashes, not PDF file bytes. The remaining cases retain their measured differences and individual verdicts in the report.

## Inspect the evidence

[Download the complete evidence (50.0 MiB)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.14/fullbleed-2.5.14-ironpress-corpus-evidence.zip) · [Structured summary](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.14/fullbleed-2.5.14-css-corpus-summary.json) · [SHA-256 checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.14/fullbleed-2.5.14-css-corpus-SHA256SUMS.txt)

Open `ironpress-evidence/current/reports/index.html` in the downloaded archive.
The unmodified upstream report retains IronPress headings and candidate labels;
**its candidate is Fullbleed in this run**. The archive includes candidate PDFs,
reference and candidate page images, difference images, and the raw JSON report.
The upstream MIT license and font notices are retained. Category pages initially show non-PASS cases; select **show PASS** to inspect passing fixtures too.

`fullbleed-run.json` identifies the wheel, runner, adapter, patch, dependency lock,
container image, and invocation. `manifest.json` records each exported file's
SHA-256. The wrapper verifies a complete, unique fixture inventory and checks
that the JSON, Markdown, and HTML identify the same invocation and JSON digest.

### Example of a failing fixture

`border-image-intrinsic-overlap-reset` fails with a 4.30% above-floor page difference. The repeated border-image patterns differ visibly. These are unmodified page images from the retained report; open an image to inspect it at full size.

<div class="corpus-images" markdown>

<figure markdown>
[![Chromium reference for the border-image overlap and sizing fixture](../assets/css-corpus/border-image-reference.png)](../assets/css-corpus/border-image-reference.png)
<figcaption>Chromium reference</figcaption>
</figure>

<figure markdown>
[![Fullbleed 2.5.14 output for the same border-image fixture](../assets/css-corpus/border-image-fullbleed.png)](../assets/css-corpus/border-image-fullbleed.png)
<figcaption>Fullbleed 2.5.14</figcaption>
</figure>

<figure markdown>
[![Above-floor difference image highlighting changed border-image patterns](../assets/css-corpus/border-image-diff.png)](../assets/css-corpus/border-image-diff.png)
<figcaption>Above-floor difference</figcaption>
</figure>

</div>

[Image provenance and hashes](../assets/css-corpus/source.json) | [Upstream MIT license](../assets/css-corpus/IRONPRESS-LICENSE.txt). All failing cases remain in the complete report.

### Border-image follow-up in 2.5.15

Fullbleed 2.5.15 fixes the overlapping source slices in the fixture above.
In a complete corpus run of source commit `9ec4f71`, before the version bump,
that fixture changed from FAIL to PASS: **1,617 PASS, 26 FAIL and 19
REFERENCE-DISPUTED**. Its above-floor page difference fell from 4.30% to 0.24%.
The other 1,661 PDFs were byte-identical to the published 2.5.14 baseline;
there were no new failures or lost passes. The unchanged upstream gate still failed.

The source candidate's wheel reports 2.5.14; its commit and wheel hash distinguish
it from the published package. This is not a complete corpus run of the final
2.5.15 registry wheel. Fresh public Python and Rust installations passed 21 focused
border-image cases, with Rust's `svg_raster` feature enabled to match the Python
wheel. The original failing input also matched the reviewed source
pixels when the public 2.5.15 Python output was rendered with PDFium.

[Inspect the source corpus comparison](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.15/fullbleed-source-9ec4f71-css-corpus-summary.json),
[download its full evidence](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.15/fullbleed-source-9ec4f71-css-corpus-evidence.zip),
or [read the release verification and reproduction instructions](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/v2.5.15).
The [remaining failures are tracked publicly](https://github.com/fullbleed-engine/fullbleed-official/issues/54).
The tables, failure list and images on this page retain the original 2.5.14 results.

## Results by category

These are fixture counts within this corpus, not percentages of the CSS standard.

| Category | PASS | FAIL | Disputed |
| --- | ---: | ---: | ---: |
| backgrounds-borders | 79 | 3 | 1 |
| backgrounds-gradients | 46 | 0 | 0 |
| block-box-model | 59 | 0 | 0 |
| clip-mask | 52 | 0 | 0 |
| color-opacity | 49 | 0 | 1 |
| effects | 57 | 2 | 1 |
| filters | 46 | 0 | 1 |
| flexbox | 132 | 0 | 0 |
| fonts-advanced | 25 | 1 | 0 |
| generated-content | 33 | 2 | 2 |
| grid | 95 | 1 | 0 |
| images-replaced | 38 | 0 | 0 |
| inline-text | 45 | 4 | 1 |
| interactions | 350 | 10 | 2 |
| lists-counters | 34 | 0 | 1 |
| multicol | 36 | 0 | 0 |
| overflow-clipping | 17 | 0 | 3 |
| paged-media | 82 | 2 | 3 |
| positioning | 22 | 0 | 0 |
| probes | 6 | 0 | 0 |
| selectors-cascade | 60 | 0 | 0 |
| tables | 97 | 1 | 1 |
| text-advanced | 47 | 0 | 2 |
| transforms | 44 | 0 | 0 |
| typography | 23 | 1 | 0 |
| units-values | 42 | 0 | 0 |

### Failing fixtures

The raw report retains the diagnostics and images for every failing case.

- `backgrounds-borders/border-image-fill-axis-repeat`
- `backgrounds-borders/border-image-intrinsic-overlap-reset`
- `backgrounds-borders/border-image-round-horizontal`
- `effects/r2-box-shadow-inset-blur-radius`
- `effects/r2-text-shadow-blur-rgba`
- `fonts-advanced/fonts-advanced-font-synthesis-none`
- `generated-content/generated-content-counters-nested`
- `generated-content/generated-content-no-open-quote-depth`
- `grid/grid-display-contents-fragmentation-text-survival`
- `inline-text/inline-text-decoration-subpoint-geometry`
- `inline-text/inline-text-text-decoration-line-through`
- `inline-text/inline-text-text-decoration-overline`
- `inline-text/inline-text-text-decoration-color`
- `interactions/interactions-grid-fragmentation-svg-background-single-owner`
- `interactions/interactions-cartesian-backgrounds-borders-x-effects`
- `interactions/interactions-cartesian-block-box-model-x-clip-mask`
- `interactions/interactions-cartesian-clip-mask-x-clip-mask`
- `interactions/interactions-cartesian-clip-mask-x-tables`
- `interactions/interactions-cartesian-effects-x-overflow-clipping`
- `interactions/interactions-cartesian-effects-x-page-margins`
- `interactions/interactions-cartesian-filters-x-overflow-clipping`
- `interactions/interactions-cartesian-filters-x-paged-media`
- `interactions/interactions-transforms-x-font-synthesis-matrix`
- `paged-media/paged-footnote-counter-reset`
- `paged-media/paged-string-set-attr-start`
- `tables/tables-cell-generated-before-child`
- `typography/typography-font-weight-bold`

### Disputed references

These 19 REFERENCE-DISPUTED verdicts remain separate from the PASS count. The reference metadata is retained for every fixture, including the passing tagged case described above.

- `background-clip-text-gradient`
- `opacity-text-glyph-group`
- `r2-mix-blend-mode-text-difference`
- `r2-filter-url-feturbulence-displacement`
- `generated-content-first-letter-dropcap`
- `generated-content-string-set-running-header`
- `inline-text-text-decoration-wavy`
- `interactions-cartesian-page-margins-x-paged-media`
- `interactions-cartesian-positioning-x-tables`
- `lists-counters-marker-side-match-parent`
- `overflow-axis-visible-hidden-coercion`
- `overflow-scroll-print-clip`
- `overflow-x-y-separate`
- `footnote-float`
- `paged-footnote-display-compact`
- `paged-footnote-max-height`
- `tables-colspan-max-clamp`
- `text-advanced-text-combine-upright-center`
- `text-advanced-text-combine-upright-digits`

## Reproduce and evaluate your templates

Follow the [pinned runner instructions](https://github.com/fullbleed-engine/fullbleed-official/blob/0136a801a4bfe4a0cab5379abdb17fbaa336b4b2/docs/ironpress-parity.md) to use the same corpus and adapter. The [retained workflow run](https://github.com/fullbleed-engine/fullbleed-official/actions/runs/37700802857) records the execution.

The corpus runner needs Git, Docker, and a compatible Linux wheel. Its container
and external rasterizer are test tools, not dependencies of `pip install
fullbleed`. Cargo dependencies are locked separately for the upstream comparator.
The actual container image is recorded; operating-system packages are not a
byte-identical environment lock.

A corpus result applies to its exact engine version, fixtures, fonts, references,
and comparison policy. It does not establish support for all CSS, browser
JavaScript, arbitrary web pages, accessibility standards, or PDF conformance.
Test your own templates with representative data and explicit fonts.

See [CSS coverage](../css-coverage.md) for documented behavior and boundaries, or
the [shared-document renderer comparison](renderer-comparison.md) for PDFs and
timings from three application-style documents. That comparison uses different
versions and inputs; its results should not be combined with this corpus run.
