// SPDX-License-Identifier: MIT
//! Only the receipt generator sends receipt-dots.txt. Its template is one
//! normal-flow block. The page length comes from layout, before rasterization.
use fullbleed::{Command, Document, FullBleed};

pub const DPI: u32 = 203;
const LIMIT: i64 = 4_096;
const TOO_LONG: &str = "The receipt needs more than one sheet. Use fewer or shorter items.";

fn bottom(doc: &Document, width: i64, height: i64) -> Result<i64, &'static str> {
    let [page] = doc.pages.as_slice() else {
        return Err(TOO_LONG);
    };
    if doc.page_size.width.to_milli_i64() != width
        || doc.page_size.height.to_milli_i64() != height * 1000
    {
        return Err("The receipt stylesheet must leave the page size to the generator.");
    }

    // The pinned crate emits these placement events in thousandths of a point.
    // Python exposes the same data via export_render_time_pagination_trace.
    // Fail closed if an engine update changes the format or layout splits.
    let mut end = 0;
    for command in &page.commands {
        let Command::Meta { key, value } = command else {
            continue;
        };
        if key != "__fb_pagination_event" {
            continue;
        }
        let field = |name| {
            value.split('|').find_map(|part| {
                let (k, v) = part.split_once('=')?;
                (k == name).then_some(v)
            })
        };
        if field("event") != Some("layout") || field("result") != Some("placed") {
            return Err(TOO_LONG);
        }
        let length = |name| {
            field(name)
                .and_then(|v| v.parse::<i64>().ok())
                .filter(|&n| (0..=height * 1000).contains(&n))
                .ok_or("Could not measure the receipt layout.")
        };
        end = end.max(length("placed_y")? + length("placed_h")?);
    }
    if end <= 0 || end > height * 1000 {
        return Err("The receipt did not fit the available space.");
    }
    Ok(end)
}

fn page(css: &str, width: i64, height: i64) -> String {
    format!(
        "{css}\n@page {{ margin: 0; size: {}.{:03}pt {height}pt; }}",
        width / 1000,
        width % 1000
    )
}

pub fn render(
    engine: &FullBleed,
    html: &str,
    css: &str,
    dots: &str,
) -> Result<(Vec<u8>, String), Box<dyn std::error::Error>> {
    let columns = match dots {
        "384" => 384,
        "576" => 576,
        _ => return Err("Choose a 384 or 576 dot printer.".into()),
    };
    let width = (columns * 72_000 + 101) / 203;
    let measure = engine.render_to_document(html, &page(css, width, LIMIT))?;
    let end = bottom(&measure, width, LIMIT)?;
    let height = (end + 999) / 1000;
    let (pdf, glyphs, doc) =
        engine.render_with_glyph_report_and_document(html, &page(css, width, height))?;
    if bottom(&doc, width, height)? != end {
        return Err("The receipt layout changed with the page height.".into());
    }
    if !glyphs.missing().is_empty() {
        return Err("A character is missing from the receipt fonts. Edit the text.".into());
    }
    let report = format!(
        r#"{{"engine":"2.5.51","pages":1,"missing_glyphs":0,"dots":{columns},"height_pt":{height},"dpi":{DPI}}}"#
    );
    Ok((pdf, report))
}
