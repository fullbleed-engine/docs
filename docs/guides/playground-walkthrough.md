---
title: Customize an invoice in the playground
description: "Watch a short Fullbleed walkthrough: edit an invoice with HTML and CSS, download the PDF, and run the exported Node.js project locally."
---

# Customize an invoice in the playground

Start with the Northstar invoice in the [free playground](../playground.md).
Change its recipient and heading color, download the PDF, then take the editable
project into your own workflow. No account is needed to try it.

<video id="invoice-walkthrough" controls preload="none" playsinline width="1920" height="1080" style="display:block;width:100%;height:auto;aspect-ratio:16/9" poster="../../assets/walkthroughs/invoice-20261102/poster.png" aria-label="Customize a Fullbleed invoice with HTML and CSS" aria-describedby="invoice-walkthrough-note">
  <source src="../../assets/walkthroughs/invoice-20261102/walkthrough.mp4" type="video/mp4">
  <track kind="captions" src="../../assets/walkthroughs/invoice-20261102/captions.vtt" srclang="en" label="English">
  Your browser cannot play this video. Read the transcript below or download the MP4.
</video>
<p id="invoice-walkthrough-note">A silent walkthrough with on-screen instructions and optional English captions. <a href="#transcript">Read the transcript</a> or <a href="../../assets/walkthroughs/invoice-20261102/walkthrough.mp4" download>download the MP4</a>.</p>

## Transcript

The recording uses the fictional **Northstar invoice** example.

1. Open the [playground](../playground.md) and wait for the first PDF preview.
2. In the **HTML** editor, change `Maple &amp; Finch` to `Willow &amp; Finch`.
3. Select **CSS** and add this rule at the end:

    ```css
    .invoice h1 { color: #b14d2e; }
    ```

4. Choose **Render PDF**. The preview now shows the new recipient and a terracotta
   **INVOICE** heading.
5. Choose **Download PDF** to save the finished invoice.
6. Expand **Files and projects**, select **Node.js**, and choose **Download project**.
   You can also choose Python when exporting your own project.

## Edit a workshop ticket

[Open Paper & Ink](../playground.md#ticket){ .md-button .md-button--primary }
[View the PDF](../assets/playground/ticket.pdf){ .md-button }

[![Workshop pass for Paper & Ink, Saturday at 10:30 AM in Studio 4, seat 08.](../assets/playground/ticket.png)](../playground.md#ticket)

The ticket prints on a **6 × 2½ inch** page. It uses a small inline SVG for
the flower and a dashed border to separate the seat stub.

1. Open the ticket. The preview appears as soon as Fullbleed finishes rendering.
2. Choose **Select seat 08** and type `09`. In **CSS**, change the
   orange `aside` background from `#ff6b43` to `#ffc65b`.
3. Choose **Render PDF** or press Ctrl+Enter (⌘+Enter on Mac).
   Check the yellow stub and seat number, then choose **Download PDF**.

To reuse your design, expand **Files and projects**. Choose Python or Node.js
and select **Download project**. Extract the ZIP and follow `README.txt`.
The print files are `input.html` and `style.css`. To keep editing in the
browser, use **Open saved project** with the original ZIP.

## Share a ticket

<a id="pg-ticket" href="https://docs.fullbleed.dev/playground/#code-v1-eJxlUttu00AQ_ZVRKlEJNdibtGniWBZBMdQoTUqSPiDKw9q7G6_qei3bpS2I7-KdL2P24pDAi707c2bmnDP7pRc-UFlGdyVA2PCslcpe8JpzyngdbZN5fLNaLWD26Xa2Tm6v4VWZNtUUvO6wmG1j2MTrJN6EnqvqepBoJlpew5V6rBvMki5TRQtaYqaEFlOgBLQ5h3teVCBUzZs29KoOK5RCZPR-nYA_gY-3i27y71_diUyCof9_eLlab6_gJonXoee6GKneodaQNpJxN2w2v062sFrGbjaT3yJ_HHr6b0MfZotFvP5s-3Sloed87J313lZ0x-EHNPI7D-B84FctkDF-p_BA650sA_CnkNLsflerx5IFcOKPhux8MIWfd-VrrEzVcx-rZbkL8FyjoX0MHZUjMlXsBcFClW0ARE9JtKNTyFShauwqhLhkqcFqdohlsqkK-hKAKPizSTgjMPckWZsHMCQDzbSijJn5A3NFpN3sGVgfz8BId_P7VutYQ839ictdjrRGF8i14C1W9JuKZqYl-adjTrBNR5oycZFxmyd7eefIwiNvCJzOr2HDaylgbrWc_rWFjNADH4auvSVq7DQWtqoys6FRhWRwMhpMBuO0K3fp8YF4F_JdPydYL955RXwN14Hc6bV71pGj_QqRDsfMxi2ZgguEoypgtMk5278Bjem8OAi1_Lnt00LuUGfGzZ51-Ijp0M7eU8U3uzfw0hgIp-94ShtY8kd-aJzmYR9V7-sfuKhOJA"><img src="../../assets/playground/aquarium.png" alt="After Hours aquarium ticket with a peach stub for gallery 08" width="560" height="240"><br><strong>Open the editable ticket in the playground →</strong></a>

The link contains the HTML and CSS for this ticket. Try changing the title
and the color of the stub.

1. Review the source, then choose **Render PDF**. The ticket has a 420 × 180 pt page and a perforated stub.
2. In **HTML**, change *After Hours* to *Moonlight*. In **CSS**, change the stub color from `#ffb38d` to `#ffdb75`.
3. Render again. Choose **Share** and **Copy link**. Open the link in another tab and render your version.

Each link carries a snapshot of the code. Anyone with the link can read it.
Use sample names and data, especially when sharing a layout question in
[GitHub Discussions](https://github.com/fullbleed-engine/fullbleed-official/discussions).
To include local images or fonts, send the project ZIP privately instead.

## Edit the ticket in VS Code

[Preview HTML, print CSS and Markdown in VS Code](vscode-pdf.md) with the same extension.

[Download the VSIX](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/fullbleed-markdown-pdf.vsix){ .md-button .md-button--primary }
[SHA-256 sums](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/SHA256SUMS.txt)

1. In desktop VS Code 1.101 or newer, open **Extensions** and choose
   **… → Install from VSIX…**. Select the downloaded file. Its filename
   keeps the original Markdown extension ID.
2. Run **Fullbleed: Open Playground Link…** in the Command Palette.
   Paste the link you copied above and review the two unsaved tabs.
   To start offline, run **Fullbleed: Try the HTML PDF Sample** instead.
3. From the HTML tab run **Fullbleed: Preview HTML as PDF**. Change the
   title or stub color. The preview follows edits in both tabs.
   Compare the [original PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ticket.pdf) with the
   [edited PDF](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/moonlight.pdf).
4. Choose **Save PDF…** to keep the result, or **Copy link…** to open
   your revision in the playground. Remove any private data before sharing.

For your own HTML, use **+ CSS** to select a stylesheet, follow an open
CSS editor or start a new one. The two editors stay paired while both
remain open. Use `@page` for paper size and margins. Select local images
with **+ Images** and reference them as `assets/logo.png`. Playground links
carry only source text. Use the PDF to share a result with selected files.

[See the preview controls](https://github.com/fullbleed-engine/fullbleed-node/releases/download/vscode-v0.3.0/ticket-preview-dark.png) ·
[Print a Markdown file](markdown-pdf.md#convert-markdown-to-pdf-in-vs-code)

## Continue locally

Use **Node.js 22 or newer**. Extract the Node.js project ZIP and open a terminal in
the extracted folder. Run:

```bash
npm ci --ignore-scripts
npm run render
```

The renderer writes `output/document.pdf` and `output/preview/page-1.png`.
Edit `input.html` or `style.css`, then run `npm run render` again.
The ZIP includes the fonts, licenses, dependency lockfile, and renderer.

For application data and reusable templates, continue with the
[Node.js quickstart](../getting-started/node.md). For a Python export, follow the
commands in [Keep building](../playground.md#keep-building).
