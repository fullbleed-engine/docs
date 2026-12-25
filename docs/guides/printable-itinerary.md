---
title: Create a printable itinerary from JSON with Python and CSS
description: Print a one-page A5 schedule with six stops, aligned labels and a footer that follows the last row. Download the editable HTML, CSS and Python example.
---

# Print a ride itinerary from JSON

Give riders a card with meeting times, distances and a regrouping point. The
same template can hold a walking tour, a workshop schedule or a delivery route.

[Download the project](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-ride-card.zip){ .md-button .md-button--primary }
[Open the PDF](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-ride-card.pdf){ .md-button }

[![A5 Cedar Loop card with six stops from 07:30 to 10:10, distances in kilometres and a regrouping note.](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-ride-card.png){ width="420" }](https://github.com/fullbleed-engine/fullbleed-official/releases/download/v2.5.62/fullbleed-2.5.62-ride-card.pdf)

To edit just the HTML, [print the card from a terminal](html-to-pdf-cli.md#print-a-six-stop-itinerary)
or [load the Docker image](docker-html-to-pdf.md). Continue below to generate
the stops from JSON.

## Make a card

Extract the ZIP and open the folder containing `render.py`. In a
[Python virtual environment](../getting-started/installation.md#use-a-virtual-environment),
install the wheel and run the script.

```sh
python -m pip install -i https://docs.fullbleed.dev/simple fullbleed==2.5.62
python render.py
```

Open `output/route.png` to check the 144 dpi preview. Print `output/route.pdf`
on A5 paper at actual size. The script uses the bundled Inter font and runs
offline after installation.

## Change the stops

Replace `stops.json` with the following shorter ride. Each entry contains the
meeting time, place name and distance from the start.

```json
[
  ["08:00", "Market square", "0.0"],
  ["08:35", "Mill & bridge", "9.0"],
  ["09:10", "Market square", "18.0"]
]
```

Change the title, distance badge and regrouping note in `card.html`. Run
`python render.py` again. The note moves up to follow the third row. Python
escapes the data before inserting it, so the ampersand prints as written.

The example limits the list to six stops. Keep place names short and check
the preview after editing them. For a schedule that needs several pages,
use a [table with repeating headers](pandas-to-pdf.md).

## Let the list grow

A minimum height gives short schedules space. For longer lists, the column
must grow to fit the rows before the footer. The following rules in
`print.css` give the itinerary and its inner list a vertical layout.

```css
.itinerary, .list { display: flex; flex-direction: column; }
.itinerary { min-height: 205px; }
.list, .stops { flex: 1; }
.stops { overflow: auto; }
```

With no fixed column height, Fullbleed 2.5.62 uses the content size to
resolve the percentage basis in `flex: 1`. A fixed height can still clip
content. A printed page has no scrollbar, so check the last row and the
footer in the PDF.

## Align labels of different heights

The date has more padding than the other labels. An inline block around
each label lets its text share a baseline with the next one. The flex box
inside the label centres its contents.

```css
.badges > span { display: inline-block; margin-right: 8px; }
.badges > span > span { display: flex; align-items: center; padding: 5px 12px; }
.badges > .date > span { padding: 9px 13px; }
```

Try increasing the date padding by two pixels. The labels keep their shared
text baseline. To adapt this card to another format, see
[custom paper sizes](custom-paper-sizes.md).
