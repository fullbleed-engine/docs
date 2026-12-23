"""Gate a content publication against a successful full documentation build."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "fullbleed-engine/docs"
BOOTSTRAP_COMMIT = "cef8407689b7b6dec9e31032cf6a1334e3fe9d09"
BOOTSTRAP_FILES = {
    ".github/workflows/docs-content.yml",
    "tools/check_docs_content_scope.py",
    "tools/restore_published_assets.py",
    "tools/test_docs_content_publish.py",
    "tools/published-assets.json",
}
VERSION_LINES = {
    "tools/verify_quickstarts.py": r'(?m)^QUICKSTART_RELEASE = "\d+\.\d+\.\d+"$',
    ".github/workflows/docs.yml": (
        r"(?m)^          output/reference-env/bin/python -m pip install "
        r"--only-binary=:all: fullbleed==\d+\.\d+\.\d+$"
    ),
}


def git(*arguments: str) -> bytes:
    return subprocess.check_output(["git", *arguments], cwd=ROOT)


def validate_run(run: dict, manifest: dict) -> str:
    expected = {
        "id": manifest["source_run"], "head_sha": manifest["source_commit"],
        "status": "completed", "conclusion": "success", "event": "push",
        "head_branch": "main", "path": ".github/workflows/docs.yml",
    }
    for key, value in expected.items():
        if run.get(key) != value:
            raise ValueError(f"Full-build baseline has unexpected {key}")
    if run.get("repository", {}).get("full_name") != REPOSITORY:
        raise ValueError("Full-build baseline belongs to another repository")
    if not re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"]):
        raise ValueError("Invalid source commit")
    return manifest["source_commit"]


def version_only_change(path: str, before: str, after: str) -> bool:
    pattern = VERSION_LINES[path]
    if len(re.findall(pattern, before)) != 1 or len(re.findall(pattern, after)) != 1:
        return False
    return re.sub(pattern, "VERIFIED_QUICKSTART_RELEASE", before) == re.sub(
        pattern, "VERIFIED_QUICKSTART_RELEASE", after
    )


def allowed_change(path: str, baseline: str, before: str | None, after: str | None) -> bool:
    if path == ".github/DOCS_CONTENT_PUBLISHING.md":
        return True
    # The paper-size evidence pins the entire Markdown file, including links.
    # Updating its record under docs/assets needs the full publishing workflow.
    if path == "docs/guides/custom-paper-sizes.md":
        return False
    if path.startswith("docs/") and not path.startswith("docs/assets/") and path.endswith(".md"):
        return True
    if baseline == BOOTSTRAP_COMMIT and path in BOOTSTRAP_FILES and before is None:
        return after is not None
    if path == "tools/published-assets.json" and before is not None and after is not None:
        try:
            old, new = json.loads(before), json.loads(after)
            # main() verifies this new source commit/run against GitHub before
            # inspecting changes. Rehashing assets at the same baseline is rejected.
            return (new["source_commit"] == baseline and old["source_commit"] != baseline
                    and new["source_run"] != old["source_run"]
                    and new["base_url"] == old["base_url"] == "https://docs.fullbleed.dev/"
                    and new["schema"] == old["schema"] == "fullbleed.docs-published-assets.v1")
        except (ValueError, KeyError, TypeError):
            return False
    return (path in VERSION_LINES and before is not None and after is not None
            and version_only_change(path, before, after))


def read_at(commit: str, path: str) -> str | None:
    exists = subprocess.run(["git", "cat-file", "-e", f"{commit}:{path}"], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return git("show", f"{commit}:{path}").decode("utf-8") if exists.returncode == 0 else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-json", type=Path, help="Retained GitHub run response for local checks")
    parser.add_argument("--working-tree", action="store_true", help="Include local edits during preflight")
    parser.add_argument("--out", type=Path, default=Path("output/content-scope.json"))
    args = parser.parse_args()
    manifest = json.loads((ROOT / "tools/published-assets.json").read_bytes())
    run_id = manifest["source_run"]
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("Invalid full-build run ID")
    if args.run_json:
        run = json.loads(args.run_json.read_bytes())
    else:
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "Fullbleed-docs-content"}
        if token := os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = "Bearer " + token
        request = Request(f"https://api.github.com/repos/{REPOSITORY}/actions/runs/{run_id}", headers=headers)
        with urlopen(request, timeout=30) as response:
            run = json.load(response)
    baseline = validate_run(run, manifest)
    head = git("rev-parse", "HEAD").decode().strip()
    if os.environ.get("GITHUB_ACTIONS") == "true":
        if (os.environ.get("GITHUB_REPOSITORY") != REPOSITORY
                or os.environ.get("GITHUB_REF") != "refs/heads/main"
                or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch"
                or os.environ.get("GITHUB_SHA") != head or args.working_tree or args.run_json):
            raise ValueError("Content publication requires a manual run of the exact main commit")
    subprocess.run(["git", "merge-base", "--is-ancestor", baseline, head], cwd=ROOT, check=True)
    arguments = ["diff", "--no-renames", "--name-only", "-z", baseline]
    if not args.working_tree:
        arguments.append(head)
    paths = {p.decode("utf-8") for p in git(*arguments, "--").split(b"\0") if p}
    if args.working_tree:
        paths.update(p.decode("utf-8") for p in git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0") if p)
    rejected = []
    for path in sorted(paths):
        try:
            if args.working_tree:
                current = ROOT / path
                if current.is_symlink():
                    rejected.append(path)
                    continue
                after = current.read_text(encoding="utf-8") if current.is_file() else None
            else:
                mode = git("ls-tree", head, "--", path)
                if mode and not mode.startswith(b"100644 "):
                    rejected.append(path)
                    continue
                after = read_at(head, path)
            before = read_at(baseline, path)
            accepted = allowed_change(path, baseline, before, after)
        except UnicodeDecodeError:
            accepted = False
        if not accepted:
            rejected.append(path)
    if rejected:
        raise SystemExit("Full documentation validation is required for these changes: " + ", ".join(rejected))
    record = {"ok": True, "baseline_run": run_id, "baseline_commit": baseline,
              "head": head, "working_tree": args.working_tree, "changed_paths": sorted(paths),
              "scope": "Documentation Markdown and introductory release pins; compiled assets are reused by checksum."}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
