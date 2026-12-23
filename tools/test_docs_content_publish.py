"""Protect the content-only boundary and published-asset integrity checks."""
import hashlib
import json
import unittest

from check_docs_content_scope import BOOTSTRAP_COMMIT, allowed_change, validate_run
from restore_published_assets import BASE_URL, validate_manifest, verified_bytes


class ContentPublicationTests(unittest.TestCase):
    def test_content_does_not_admit_assets_dependencies_or_native_source(self):
        self.assertTrue(allowed_change("docs/getting-started/quickstart.md", "a"*40, "old", "new"))
        for path in ["docs/assets/starter/README.md", "docs/assets/app.js", "playground/engine/src/lib.rs",
                     "requirements.txt", "mkdocs.yml", "tools/verify_quickstarts.py", ".github/workflows/docs.yml"]:
            with self.subTest(path=path):
                self.assertFalse(allowed_change(path, "a"*40, "old", "new"))

    def test_paper_guide_link_edits_require_new_evidence(self):
        old = "# Paper sizes\n"
        updated = old + "[Mailing labels](mailing-labels.md)\n"
        self.assertFalse(allowed_change("docs/guides/custom-paper-sizes.md", "a"*40, old, updated))
        self.assertTrue(allowed_change("docs/guides/photos-to-pdf.md", "a"*40, old, updated))

    def test_only_introductory_version_literal_may_change(self):
        before='import fullbleed\nQUICKSTART_RELEASE = "2.5.51"\nmain()\n'
        after=before.replace('2.5.51','2.5.52')
        self.assertTrue(allowed_change("tools/verify_quickstarts.py", "a"*40, before, after))
        self.assertFalse(allowed_change("tools/verify_quickstarts.py", "a"*40, before, after+'run_native_build()\n'))
        before='jobs:\n          output/reference-env/bin/python -m pip install --only-binary=:all: fullbleed==2.5.51\n'
        after=before.replace('2.5.51','2.5.52')
        self.assertTrue(allowed_change(".github/workflows/docs.yml", "a"*40, before, after))
        self.assertFalse(allowed_change(".github/workflows/docs.yml", "a"*40, before, after+'extra: build\n'))

    def test_bootstrap_exception_is_limited_to_initial_additions(self):
        path='.github/workflows/docs-content.yml'
        self.assertTrue(allowed_change(path, BOOTSTRAP_COMMIT, None, "new"))
        self.assertFalse(allowed_change(path, "a"*40, None, "new"))
        self.assertFalse(allowed_change(path, BOOTSTRAP_COMMIT, "old", "new"))

    def test_only_a_successful_main_push_of_full_workflow_is_a_baseline(self):
        manifest={"source_commit":"a"*40,"source_run":42}
        run={"id":42,"head_sha":"a"*40,"status":"completed","conclusion":"success",
             "event":"push","head_branch":"main","path":".github/workflows/docs.yml",
             "repository":{"full_name":"fullbleed-engine/docs"}}
        self.assertEqual(validate_run(run,manifest),"a"*40)
        for key,value in [("event","pull_request"),("conclusion","failure"),("head_branch","feature"),
                          ("head_sha","b"*40),("path",".github/workflows/docs-content.yml")]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate_run({**run,key:value},manifest)
        with self.assertRaises(ValueError):
            validate_run({**run,"repository":{"full_name":"someone/else"}},manifest)

    def manifest(self):
        return {"schema":"fullbleed.docs-published-assets.v1","base_url":BASE_URL,
                "source_commit":"a"*40,"source_run":42,
                "files":[{"path":"assets/playground/fullbleed.wasm","bytes":3,
                          "sha256":hashlib.sha256(b'abc').hexdigest()}]}

    def test_integrity_checks_reject_tampered_and_truncated_assets(self):
        manifest=self.manifest()
        item=validate_manifest(manifest)[0]
        verified_bytes(b'abc',item)
        for body in [b'ab',b'abd',b'abcd']:
            with self.subTest(body=body),self.assertRaises(ValueError):
                verified_bytes(body,item)

    def test_asset_refresh_must_move_to_another_verified_full_build(self):
        old=self.manifest()
        new=self.manifest()
        old['source_commit']='b'*40
        old['source_run']=41
        self.assertTrue(allowed_change('tools/published-assets.json','a'*40,json.dumps(old),json.dumps(new)))
        self.assertFalse(allowed_change('tools/published-assets.json','c'*40,json.dumps(old),json.dumps(new)))
        changed=self.manifest(); changed['files'][0]['sha256']='c'*64
        self.assertFalse(allowed_change('tools/published-assets.json','a'*40,json.dumps(new),json.dumps(changed)))

    def test_asset_manifest_rejects_escape_duplicate_external_and_oversized_paths(self):
        for path in ['../secret','assets/playground/../../../secret','/assets/playground/x',
                     'assets//playground/x','assets/playground/./x','assets/playground/x?secret',
                     'https://elsewhere.test/x','assets/showcase/invoice.pdf']:
            manifest=self.manifest(); manifest['files'][0]['path']=path
            with self.subTest(path=path),self.assertRaises(ValueError):
                validate_manifest(manifest)
        manifest=self.manifest(); manifest['files']*=2
        with self.assertRaises(ValueError):
            validate_manifest(manifest)
        manifest=self.manifest(); manifest['base_url']='https://elsewhere.test/'
        with self.assertRaises(ValueError):
            validate_manifest(manifest)
        manifest=self.manifest(); manifest['files'][0]['bytes']=33*1024*1024
        with self.assertRaises(ValueError):
            validate_manifest(manifest)


if __name__ == '__main__':
    unittest.main()
