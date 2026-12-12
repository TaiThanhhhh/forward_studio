"""Bước 5 — Quét vidlib/ và engines/ đảm bảo easing chỉ định nghĩa duy nhất ở lib/motion."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORBIDDEN = re.compile(r"^\s*def\s+(_ease|ease_|_spring|smooth\b)", re.MULTILINE)
EXCLUDED_SUFFIXES = (
    os.path.join("engines", "remotion", "src", "motion.ts"),
)


class NoDuplicateEasingTests(unittest.TestCase):
    def test_no_duplicate_easing_definitions(self):
        hits = []
        for root_dir in ("vidlib", "engines"):
            base = os.path.join(ROOT, root_dir)
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [d for d in dirnames if d not in ("node_modules", "__pycache__", "out")]
                for fn in filenames:
                    if not fn.endswith(".py"):
                        continue
                    path = os.path.join(dirpath, fn)
                    rel = os.path.relpath(path, ROOT)
                    if any(rel.endswith(s) for s in EXCLUDED_SUFFIXES):
                        continue
                    with open(path, encoding="utf-8") as fh:
                        src = fh.read()
                    for m in FORBIDDEN.finditer(src):
                        line = src[:m.start()].count("\n") + 1
                        hits.append(f"{rel}:{line}: {m.group(0).strip()}")
        self.assertEqual(hits, [], f"Phát hiện hàm easing trùng ngoài lib/motion: {hits}")


if __name__ == "__main__":
    unittest.main()
