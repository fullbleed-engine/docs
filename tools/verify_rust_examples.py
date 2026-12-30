"""Compile the documented Rust examples and compare their actual document output."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import tempfile
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/rust"
EVIDENCE = EXAMPLES / "verification"
ASSETS = ROOT / "docs/assets"


def run(args, cwd=ROOT):
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, encoding="utf-8")
    if result.returncode:
        raise SystemExit(f"{' '.join(args)} failed:\n{result.stdout}\n{result.stderr}")
    return result


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


guide = (ROOT / "docs/getting-started/rust.md").read_text(encoding="utf-8")
hello = (EXAMPLES / "src/hello.rs").read_text(encoding="utf-8").strip()
assert re.findall(r"```rust\n(.*?)\n```", guide, re.S)[0].strip() == hello
home = (ROOT / 'docs/index.md').read_text(encoding='utf-8')
home_code = re.findall(r'```rust\n(.*?)```', home, re.S)
assert len(home_code) == 1 and dedent(home_code[0]).strip() == hello, 'Homepage Rust example differs from the compiled source.'
run(["cargo", "fmt", "--manifest-path", str(EXAMPLES / "Cargo.toml"), "--check"])
run(["cargo", "build", "--release", "--locked", "--manifest-path", str(EXAMPLES / "Cargo.toml")])
suffix = ".exe" if os.name == "nt" else ""
bin_dir = EXAMPLES / "target/release"
hello_dir = EVIDENCE / "hello"
hello_dir.mkdir(parents=True, exist_ok=True)
run([str(bin_dir / ("hello" + suffix))], hello_dir)
assert (hello_dir / "invoice.pdf").read_bytes().startswith(b"%PDF-1.7")

playground = json.loads((ASSETS / "playground/verification.json").read_text())
metadata = json.loads(run(["cargo", "metadata", "--format-version", "1", "--locked", "--manifest-path", str(EXAMPLES / "Cargo.toml")]).stdout)
core = next(package for package in metadata["packages"] if package["name"] == "fullbleed")
assert core["source"].startswith("registry+")
# The native starter and browser SDK have independent release schedules.
# Keep the playground's engine in the evidence and require identical actual
# fixture PDFs and PNGs below, even when the package versions differ.
assert playground["ok"] and playground["engine"]
features = sorted(next(node for node in metadata['resolve']['nodes'] if node['id'] == core['id'])['features'])
assert features == ['svg_raster']
# The downloadable project keeps its own Cargo.lock. Compile the shared
# first-PDF snippet again with the version readers install from the guide.
quickstart = re.search(r"^cargo add fullbleed@=(\d+\.\d+\.\d+) --features svg_raster$", guide, re.M)[1]
assert re.findall(r"cargo add fullbleed@=(\d+\.\d+\.\d+) --features svg_raster", home) == [quickstart]
with tempfile.TemporaryDirectory(prefix="invoice-demo-") as tmp:
    project = Path(tmp)
    run(["cargo", "init", "--vcs", "none", "--name", "invoice-demo", "--bin"], project)
    run(["cargo", "add", f"fullbleed@={quickstart}", "--features", "svg_raster"], project)
    (project / "src/main.rs").write_text(hello + "\n", encoding="utf-8")
    run(["cargo", "run", "--locked", "--release", "--target-dir", str(EXAMPLES / "target")], project)
    pdf = (project / "invoice.pdf").read_bytes()
    assert pdf.startswith(b"%PDF-1.7")
    (hello_dir / "quickstart.pdf").write_bytes(pdf)
report = {
    "ok": True,
    "engine": core["version"],
    "playground_engine": playground["engine"],
    "engine_features": features,
    "preview_source": "finalized_pdf",
    "rustc": run(["rustc", "--version"]).stdout.strip(),
    "platform": os.name,
    "hello_pdf_sha256": sha256(hello_dir / "invoice.pdf"),
    "quickstart_engine": quickstart,
    "quickstart_pdf_sha256": sha256(hello_dir / "quickstart.pdf"),
    "documented_hello_matches_source": True,
    "homepage_snippet_matches_compiled_source": True,
    "fixtures": [],
    "excluded_local_asset_fixtures": [],
}
for fixture in playground["fixtures"]:
    name = fixture["name"]
    if fixture["source_files"].get("local_assets"):
        # This quickstart replays bundled-font examples. Imported-asset cases
        # are checked by the playground's native adapter and exported projects.
        report["excluded_local_asset_fixtures"].append({
            "name": name, "reason": "Requires imported assets outside this bundled-font quickstart's inputs"})
        continue
    output = EVIDENCE / name
    # Replay the actual playground inputs, including its ordinary-output notice label.
    prepared = ROOT / "playground/verification"
    html_path = prepared / fixture["source_files"]["html"]
    css_path = prepared / fixture["source_files"]["css"]
    assert sha256(html_path) == fixture["source_files"]["html_sha256"]
    assert sha256(css_path) == fixture["source_files"]["css_sha256"]
    result = run([
        str(bin_dir / ("from-files" + suffix)),
        str(html_path),
        str(css_path),
        str(ASSETS / "playground/fonts"),
        str(output),
    ])
    expected_pages = fixture["pages"]
    assert f"Rendered {expected_pages} page(s)" in result.stdout
    hashes = {"document.pdf": sha256(output / "document.pdf")}
    assert hashes["document.pdf"] == fixture["hashes"]["output.pdf"], name
    for index in range(1, expected_pages + 1):
        file = f"page-{index}.png"
        hashes[file] = sha256(output / file)
        assert hashes[file] == fixture["hashes"][file], f"{name}/{file}"
    report["fixtures"].append({
        "name": name, "pages": expected_pages,
        "matches_playground_pdf_and_pngs": True, "sha256": hashes,
    })
layout_cases = [case for release in ['2.5.22', '2.5.24']
                for case in json.loads((ROOT / f'tools/starter-engine-{release}.json').read_text(encoding='utf-8'))['cases']]
expected_names = {'invoice', 'invoice-edited', 'report', 'notice', 'ticket', 'linear-gradient',
                  'translucent-gradient', 'hard-radial-gradient', 'standard-fonts'} | {case['name'] for case in layout_cases}
pagination = json.loads((ROOT / 'tools/playground-fixtures/pagination.json').read_text(encoding='utf-8'))
expected_names |= {case['name'] for case in pagination['cases']}
quotations = json.loads((ROOT / 'tools/playground-fixtures/generated-quotes-2.5.38.json').read_text(encoding='utf-8'))
assert len(quotations['cases']) == 41
expected_names |= {'quote-' + case['name'] for case in quotations['cases']}
decorations = json.loads((ROOT / 'tools/playground-fixtures/text-decorations-2.5.40.json').read_text(encoding='utf-8'))
assert len(decorations['cases']) == 16
expected_names |= {'decoration-' + case['name'] for case in decorations['cases']}
radial = json.loads((ROOT / 'tools/playground-fixtures/radial-gradient-endpoints-2.5.43.json').read_text(encoding='utf-8'))
assert radial['referenceVersion'] == '2.5.43' and len(radial['cases']) == 12
expected_names |= {'radial-endpoint-' + case['name'] for case in radial['cases']}
assert len(expected_names) == 99
counters = json.loads((ROOT / 'tools/playground-fixtures/generated-counters-2.5.50.json').read_text(encoding='utf-8'))
assert len(counters['cases']) == 5
expected_names |= {case['name'] for case in counters['cases']}
assert len(expected_names) == 104
font_cascade = json.loads((ROOT / 'tools/playground-fixtures/font-cascade-2.5.51.json').read_bytes())
assert len(font_cascade['cases']) == 13
expected_names |= {case['name'] for case in font_cascade['cases']}
assert len(expected_names) == 117
assert {fixture['name'] for fixture in report['fixtures']} == expected_names
preformatted = json.loads((ROOT / 'tools/playground-fixtures/preformatted-whitespace-2.5.41.json').read_text(encoding='utf-8'))
excluded_names = {'preformatted-' + case['name'] for case in preformatted['cases']}
assert len(excluded_names) == 17
page_font_path = ROOT / 'tools/playground-fixtures/page-margin-fonts-2.5.48.json'
page_fonts = json.loads(page_font_path.read_text(encoding='utf-8'))
assert len(page_fonts['cases']) == 8
page_font_names = {f'page-font-{case["name"]}-{kind}' for case in page_fonts['cases'] for kind in ['control', 'alias']}
assert len(page_font_names) == 16
excluded_names |= page_font_names
# This older quickstart registers only its four bundled fonts. Require the
# separate native/WASI and actual exported-project checks for imported fonts.
font_checks = json.loads((ASSETS / 'playground/page-font-verification.json').read_text(encoding='utf-8'))
assert font_checks['ok'] and font_checks['engine'] == playground['engine']
assert font_checks['fixtureSha256'] == sha256(page_font_path)
required_pairs = {(mode, case['name']) for mode in ['wasi', 'python', 'node'] for case in page_fonts['cases']}
assert len(font_checks['pairs']) == 24
assert {(pair['mode'], pair['name']) for pair in font_checks['pairs']} == required_pairs
playground_fonts = {fixture['name']: fixture for fixture in playground['fixtures'] if fixture['name'] in page_font_names}
assert set(playground_fonts) == page_font_names
for pair in font_checks['pairs']:
    for kind in ['control', 'alias']:
        assert pair['pdfSha256'] == playground_fonts[f'page-font-{pair["name"]}-{kind}']['hashes']['output.pdf']
assert {fixture['name'] for fixture in report['excluded_local_asset_fixtures']} == excluded_names
assert len(report['fixtures']) == len(expected_names)
assert len(playground['fixtures']) == len(expected_names) + len(excluded_names)
(EVIDENCE / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
