"""Guard the byte comparison that allows the demos to share one runtime."""
from pathlib import Path
import shutil
import tempfile
import unittest

from hosted_starter import verify_runtime


class SharedRuntimeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src, self.shared = (Path(temp.name) / name for name in ('src', 'shared'))
        (self.src / 'fonts').mkdir(parents=True)
        for name in ('engine.wasm', 'worker.js', 'build.json', 'fonts/Inter-Variable.ttf', 'LICENSE.txt'):
            (self.src / name).write_bytes(name.encode())
        shutil.copytree(self.src, self.shared)

    def test_identical_files(self):
        total = sum(path.stat().st_size for path in self.src.rglob('*') if path.is_file())
        self.assertEqual(verify_runtime(self.src, self.shared), total)

    def test_same_version_and_size_with_different_engine(self):
        (self.shared / 'engine.wasm').write_bytes(b'ENGINE.WASM')
        with self.assertRaises(ValueError):
            verify_runtime(self.src, self.shared)

    def test_incomplete_matching_trees(self):
        for root in (self.src, self.shared):
            (root / 'worker.js').unlink()
        with self.assertRaises(ValueError):
            verify_runtime(self.src, self.shared)

    def test_missing_notice_or_extra_font(self):
        for name in ('LICENSE.txt', 'fonts/Another.ttf'):
            with self.subTest(name=name):
                path = self.shared / name
                if path.exists():
                    path.unlink()
                else:
                    path.write_bytes(b'font')
                with self.assertRaises(ValueError):
                    verify_runtime(self.src, self.shared)
                if (self.src / name).exists():
                    shutil.copyfile(self.src / name, path)


if __name__ == '__main__':
    unittest.main()
