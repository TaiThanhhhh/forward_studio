"""PHẦN F2 — không file mã nào vượt 1.200 dòng (trừ vendor, mã sinh tự động và kho lưu trữ scripts/archive)."""
import os
import subprocess
import unittest

from engines.js_source import js_files, js_source
from vidlib.core.common import ROOT

MAX_LINES = 1200
SKIP = ("vendor/", "scripts/archive/", "engines/remotion/node_modules/")
EXTS = (".py", ".js", ".mjs", ".ts", ".tsx", ".css", ".html")


class TestFileSize(unittest.TestCase):
    def test_no_source_file_over_limit(self):
        ls = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", check=True).stdout.splitlines()
        big = {}
        for rel in ls:
            path = os.path.join(ROOT, rel)
            if rel.endswith(EXTS) and not rel.startswith(SKIP) and os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    n = sum(1 for _ in fh)
                if n > MAX_LINES:
                    big[rel] = n
        self.assertEqual(big, {}, f"File quá {MAX_LINES} dòng, hãy tách theo việc: {big}")

    def test_split_modules_keep_their_entry(self):
        for parts in (("html", "beats.js"), ("three", "props.js"), ("three", "hero.js"), ("three", "creatures.js"),
                      ("three", "cinema.js"), ("three", "scenes", "stage.js")):
            files = js_files(*parts)
            self.assertGreater(len(files), 1, parts)
            self.assertTrue(files[0].endswith(parts[-1]))
            with open(files[0], encoding="utf-8") as fh:
                entry = fh.read()
            for f in files[1:]:
                name = f"{parts[-1][:-3]}/{os.path.basename(f)}"
                self.assertTrue(name in entry or name.split("/")[1] in js_source(*parts), f"{name} không được dùng")


if __name__ == "__main__":
    unittest.main()
