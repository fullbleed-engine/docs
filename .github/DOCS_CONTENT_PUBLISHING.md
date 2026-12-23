# Publishing documentation content

Use **Publish documentation content** (`docs-content.yml`) for documentation
Markdown and the introductory Python release pin. The workflow runs manually
on `main`. Normal pushes still run the full `docs.yml` pipeline.

The smaller job checks its changes against a successful `docs.yml` push on
`main`, recorded in `tools/published-assets.json`. It accepts documentation
Markdown outside `docs/assets`, this runbook, and exact release-literal changes
in the introductory verifier and its full-workflow install step. It rejects
engine code, downloadable templates, stylesheets, dependency changes, and other
verifier changes. The initial addition of this publishing path is explicitly
scoped to the existing `cef8407689b7b6dec9e31032cf6a1334e3fe9d09` baseline.

Use the full workflow for changes to `docs/guides/custom-paper-sizes.md`.
The record in `docs/assets/print-sizes/verification.json` includes a hash of
the entire guide, even when only a link changes. Run
`python -I tools/verify_print_sizes.py --update-reference` in a clean checkout
with the versions pinned in the full workflow. Review the two cards and their
previews, preserve the review for unchanged images, and rerun the verifier
without `--update-reference` before publishing.

Before publishing:

1. Run `python tools/test_docs_content_publish.py` and
   `python tools/check_docs_content_scope.py --working-tree`.
2. Run the remaining checks in `docs-content.yml`: restore the pinned generated
   assets, execute the introductory examples with their declared public wheel,
   build MkDocs strictly, materialize the existing CSS evidence, and check the
   finished site's paths, anchors, and metadata. Inspect changed guides in a
   browser, including a narrow viewport.
3. For changes accepted by this path, include `[skip ci]` in the commit and
   merge messages to avoid automatically starting the full native build.
   Follow any required branch checks; this workflow does not override them.
4. Run **Publish documentation content** on `main` and confirm that its build
   and GitHub Pages deployment both succeed. Check the published pages.

The generated WASM/browser files are fetched from their published URLs and
checked against recorded byte counts and SHA-256 hashes. This job does not
compile them or regenerate downloadable projects. The CSS explorer keeps its
existing release-pinned evidence and recorded failures. The introductory
examples are tested independently with their declared public Python wheel.

If generated assets change, use the full pipeline first. Refresh the asset
manifest from that successful Pages deployment, recording its matching source
commit and full workflow run. A manifest refresh must move to another verified
full-build baseline; changing hashes at the same baseline is rejected. If a
published asset is missing or no longer matches its checksum, publication
stops until the baseline is refreshed. Changes to the publishing tools after
bootstrap also require full validation.

The smaller workflow uploads its scope, asset, and quickstart verification
records for 14 days. It uses the existing Pages environment and preserves the
IndexNow ownership file.
