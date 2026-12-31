---
title: Running headers and footnotes in Python PDFs
description: Print a long HTML table with the current section name, repeat column headings, switch to landscape for a summary and keep notes with their calls.
---

# Give a long table a running header

Pick up page 4 of the [shorebird survey](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.68/shorebirds.pdf).
The first record is `S-028`. Which site does it belong to?
Look above the column headings. **Salt flats** comes from the section
that started on the previous page.

[Download the editable project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.68/fullbleed-2.5.68-shorebirds.zip){ .md-button .md-button--primary }
[Open the five-page PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.68/shorebirds.pdf){ .md-button }

## Print 120 observations

Extract the ZIP into a new folder. With Python 3.10 or newer, run these
commands in that folder. The [Fullbleed wheel index](../getting-started/installation.md#wheel-index)
provides the engine and the typeface used by the report.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.68
python survey.py
```

Open `shorebirds.pdf`. Pages 1 and 3 introduce the two sites. The tables
continue on pages 2 and 4. The last page turns sideways to compare
six scans across both sites. All readings are fictional.

In [survey.py](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.68/examples/shorebirds/survey.py), change
the first Dunlin count in `OBSERVATIONS` from `23` to `24`. Run the script again.
The first reading changes, so the 06:30 change on page 1 becomes `-7`.
The 06:00 total on page 5 rises from 251 to 252.

## Show the section name on continuation pages

Each site is a single `section` with a `data-site` attribute, a heading and a
table. Keep the column labels in `thead` so the renderer can repeat them
when the body crosses a page break.

```css
.chapter + .chapter {
  break-before: page;
}
.chapter {
  string-set: site attr(data-site);
}

@page {
  size: A4;
  margin: 52pt 42pt 45pt;
  @top-right {
    content: string(site, first-except);
  }
  @bottom-right {
    content: counter(page) " / "
             counter(pages);
  }
}
```

`string-set` records a value when the section starts. On that page
`first-except` leaves the margin header empty because the large heading
already names the site. On subsequent pages the margin shows the stored
name. The renderer chooses the table break from the available height.

<a href="https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.68/shorebirds.pdf#page=2"><img src="../../assets/shorebirds/continuation.png" width="590" style="display:block;object-fit:cover;object-position:top;aspect-ratio:3/1" alt="Top of page 2 with North inlet above the repeated headings and record N-028"></a>

For an invoice batch, use the customer or statement period as the
attribute. Keep the value on the enclosing section so a repeated table
heading cannot replace it.

## Turn the last page sideways

Use a named page for a wide comparison. The summary has its own margin
heading while the page counter continues from the detail pages.

```css
.summary {
  page: recap;
  break-before: page;
}
@page recap {
  size: A4 landscape;
  margin: 48pt 42pt 46pt;
  @top-right {
    content: "Survey summary";
  }
  @footnote {
    border-top: 0.7pt solid #28635f;
    padding-top: 6pt;
  }
}
```

## Keep the notes with their calls

In the last paragraph, put each note in a `span` immediately after the
words it explains. The document supplies the text. Fullbleed supplies
the number in the paragraph and the matching marker below.

```html
<p class="legend">
  Read the counts by scan<span>A bird
  seen again in a later scan counts
  in both scans.</span>
</p>
```

```css
.legend span {
  float: footnote;
  margin-right: 0.5em;
}
.legend span {
  footnote-display: inline;
  footnote-policy: line;
}
```

Two short notes can share a line. The right margin leaves half an em
between one note and the next number. When the next note needs more room,
Fullbleed reserves a second line. The `line` policy keeps the line containing
the call with its note when the page runs out of room.

[![Landscape summary with the 08:00 peak of 350 and three notes on two lines](../assets/shorebirds/summary.png)](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.68/shorebirds.pdf#page=5)

The [PDF regression test](https://github.com/fullbleed-engine/fullbleed-official/blob/v2.5.68/tests/test_fullbleed_shorebirds.py)
checks the printed page sizes, headers, 120 ordered IDs, totals and notes.
For a report of your own, check the first and last ID of each group and
the labels at the top of each continuation page.
