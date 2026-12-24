"""Unit test cho PHẦN K2: .geminiignore, lệnh tra cứu ngắn trong studio.py và scripts/gates.py."""

import contextlib
import glob
import io
import json
import os
import unittest

from scripts import gates
import studio
from vidlib.common import ROOT, load_json


class TestK2Tools(unittest.TestCase):
    def test_geminiignore_exists_and_python_still_reads_files(self):
        p = os.path.join(ROOT, ".geminiignore")
        self.assertTrue(os.path.isfile(p))
        with open(p, encoding="utf-8") as fh:
            txt = fh.read()
        for entry in ("vendor/", "config/assets3d.json", "config/set_dressing.json", "qa/visreg/", "assets/fonts/",
                      "projects/*/out/"):
            self.assertIn(entry, txt)
        # Code Python vẫn đọc được các file bị .geminiignore bình thường
        self.assertIsInstance(load_json(os.path.join(ROOT, "config", "assets3d.json"), {}), dict)
        self.assertIsInstance(load_json(os.path.join(ROOT, "config", "set_dressing.json"), {}), dict)
        self.assertIsInstance(load_json(os.path.join(ROOT, "vendor", "SOURCES.json"), {}), dict)

    def test_config_get_cli(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = studio.main(["config", "get", "pace.hook_sec"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue()), 2.5)

        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            rc2 = studio.main(["config", "get", "story_film"])
        self.assertEqual(rc2, 0)
        self.assertIs(json.loads(buf2.getvalue()), False)

    def test_dressing_list_cli(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = studio.main(["dressing", "list"])
        self.assertEqual(rc, 0)
        self.assertIn("home_kitchen", buf.getvalue())

        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            rc2 = studio.main(["dressing", "list", "--location", "home_kitchen"])
        self.assertEqual(rc2, 0)
        self.assertIn("home_kitchen", buf2.getvalue())

    def test_assets_search_limit(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = studio.main(["assets", "search", "bottle", "--limit", "3"])
        self.assertEqual(rc, 0)
        item_lines = [ln for ln in buf.getvalue().splitlines() if "model:" in ln and not ln.startswith('"')]
        self.assertLessEqual(len(item_lines), 3)

    def test_gates_error_truncation_and_summary(self):
        noisy = "\n".join(["...s..."] + [f"ERR line {i}" for i in range(40)])
        errs = gates.extract_error_lines(noisy, max_lines=20)
        self.assertEqual(len(errs), 20)
        self.assertEqual(errs[0], "ERR line 0")
        self.assertIn("877 tests (OK)", gates.summarize_output("unittest", 0, "Ran 877 tests in 12.3s\nOK"))

    def test_parallel_lanes_run_every_test_file_once(self):
        lanes = gates.plan_lanes(gates.build_gates())
        cmds = [cmd for lane in lanes for name, _p, cmd in lane if name == "unittest"]
        for f in glob.glob(os.path.join(ROOT, "tests", "**", "test_*.py"), recursive=True):
            rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
            hits = sum(1 for c in cmds if rel[:-3].replace("/", ".") in c or any(rel.startswith(f"{a}/") for a in c))
            self.assertEqual(hits, 1, rel)
        self.assertEqual({name for lane in lanes for name, _p, _c in lane}, {n for n, _ in gates.build_gates()})

    def test_failed_part_fails_the_whole_gate(self):
        ok = {"name": "unittest", "ok": True, "rc": 0, "sec": 1.0, "line": "[PASS] · 3 tests (OK)", "errors": []}
        bad = {**ok, "ok": False, "rc": 1, "line": "[FAIL] · 4 tests (FAIL)", "errors": ["FAIL: x"]}
        res = gates.merge("unittest", [ok, bad])
        self.assertFalse(res["ok"])
        self.assertIn("7 tests (FAIL)", res["line"])
        self.assertEqual(res["errors"], ["FAIL: x"])


if __name__ == "__main__":
    unittest.main()
