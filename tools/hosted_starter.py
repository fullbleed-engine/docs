"""Build a second, site-only entry point from the exact standalone starter."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess


def fingerprints(root):
    return {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}


def verify_runtime(standalone, shared):
    # Compare the entire distribution, including fonts, licenses and worker
    # metadata. A version number alone doesn't identify the same build.
    files = fingerprints(standalone)
    if not {'worker.js', 'engine.wasm', 'build.json', 'fonts/Inter-Variable.ttf'} <= files.keys():
        raise ValueError(f'Incomplete standalone runtime in {standalone}')
    if files != fingerprints(shared):
        raise ValueError(f'Starter runtime differs from {shared}. Build the matching browser starter first.')
    return sum((standalone / name).stat().st_size for name in files)


def install_hosted_demo(project, demo, node, env):
    runtime = project / 'dist/fullbleed'
    shared = demo.parent / 'browser-demo/fullbleed'
    shared_bytes = verify_runtime(runtime, shared)
    # Resolve Vite and all plugins from this starter's locked install. Keep
    # the standalone dist, ZIP, sources and online editor completely intact.
    script = Path(__file__).with_name('build_hosted_demo.mjs')
    subprocess.run([node, '--input-type=module'], input=script.read_bytes(),
                   cwd=project, env=env, check=True)
    hosted = project / 'hosted'
    shutil.copyfile(project / 'dist/favicon.svg', hosted / 'favicon.svg')
    if (hosted / 'fullbleed').exists() or not (hosted / 'index.html').is_file():
        raise ValueError('Unexpected hosted starter layout')
    files = fingerprints(hosted)
    if demo.exists():
        if fingerprints(demo) != files:
            raise ValueError(f'Use a clean output directory for {demo}')
    else:
        shutil.copytree(hosted, demo)
    return dict(runtime='assets/browser-demo/fullbleed/', shared_bytes=shared_bytes, files=files)
