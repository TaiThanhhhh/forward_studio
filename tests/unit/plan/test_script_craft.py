"""D-043 — nghề viết lời, cắt giấu, gộp dòng QA, đo kênh cùng thể loại."""

import datetime as dt
import json
import os
import shutil
import subprocess
import unittest

from scripts import peers
from vidlib.common import ROOT, load_json
from vidlib.plan import script_craft
from vidlib.plan.takes import in_scene
from vidlib.qa import qagate, runner

GOOD = ["Why do you get dizzy when you stand up?", "Gravity pulls half a liter of blood into your legs.", "So less of it gets back to your heart.",
        "Your brain notices first.", "But sensors in your neck feel the drop.", "Sit up first, then stand."]  # fmt: skip


def board(vos, title="Why You Get Dizzy"):
    return {"title": title, "shots": [{"id": f"C{i + 1:02d}", "vo": v} for i, v in enumerate(vos)]}


class ScriptCraftTest(unittest.TestCase):
    def test_plain_story_passes(self):
        self.assertEqual(script_craft.lint(board(GOOD)), [])

    def test_each_weakness_is_named(self):
        hard = "Approximately seventeen physiological mechanisms simultaneously contribute to orthostatic intolerance in susceptible individuals."
        msgs = " ".join(i["msg"] for i in script_craft.lint(board([hard] + ["Blood stays down."] * 5, "This Is Why")))
        for part in ("lớp", "Câu mở", "con số", "nối nhân quả", "This/These"):
            self.assertIn(part, msgs)
        self.assertTrue(all(i["level"] == "warn" for i in script_craft.lint(board([hard] * 6))))  # nhắc, không chặn

    def test_empty_or_short_boards_are_ignored(self):
        self.assertEqual(script_craft.lint({"shots": []}), [])


class HiddenCutTest(unittest.TestCase):
    take = {"scenes": {"a": {"env": {"kind": "park"}}, "b": {"env": {"kind": "home"}}},
            "cuts": [{"shot": "C01", "scene": "a"}, {"shot": "C03", "scene": "b", "via": "wipe", "dir": -1}],
            "flight": [{"shot": s, "u": 0} for s in ("C01", "C02", "C03", "C04")]}  # fmt: skip

    def test_both_sides_of_the_cut_share_one_wipe(self):
        order = ["C01", "C02", "C03", "C04"]
        got = {s: {k: v for k, v in in_scene(self.take, s, order).items() if k.startswith("wipe")} for s in order}
        self.assertEqual(got, {"C01": {}, "C02": {"wipe_out": -1}, "C03": {"wipe_in": -1}, "C04": {}})

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_camera_maths(self):
        js = """
const M = await import(process.argv[1]), q = JSON.parse(process.argv[2]), N = 90, cam = { pos: [0, 1, 4], look: [0, 1, 0], fov: 30, roll: 0 };
const out = Array.from({ length: N }, (_, f) => M.wipeAt(f, N, { wipe_out: 1 }, q.wipe)), inn = Array.from({ length: N }, (_, f) => M.wipeAt(f, N, { wipe_in: 1 }, q.wipe));
const at = (F) => M.operator(cam, F, 900, 30, q.operator).pos, gap = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
let step = 0, far = 0; for (let F = 0; F < 900; F++) { step = Math.max(step, gap(at(F), at(F + 1))); far = Math.max(far, gap(at(F), cam.pos)); }
console.log(JSON.stringify({ last: out[N - 1], first: inn[0], quiet: out[10], step, far, loop: gap(at(0), at(900)), off: M.operator(cam, 5, 900, 30, null) === cam,
  sub: [2, 13.9, 14, 60, 900].map((p) => M.subframes(p, q.shutter)) }));"""
        r = subprocess.run(["node", "--input-type=module", "-e", js, "file:///" + os.path.join(ROOT, "engines", "three", "cinematography.js").replace(os.sep, "/"),
                            json.dumps(load_json(os.path.join(ROOT, "config", "minimal_studio.json"))["cinema"])], capture_output=True, text=True, encoding="utf-8")  # fmt: skip
        self.assertEqual(r.returncode, 0, r.stderr[-600:])
        d = json.loads(r.stdout)
        self.assertAlmostEqual(d["last"]["x"], -d["first"]["x"], places=6)  # hai nửa đối xứng: vật che đi đều qua điểm cắt
        self.assertLess(abs(d["last"]["x"]), 0.2)  # che kín đúng lúc đổi nơi
        self.assertIsNone(d["quiet"])
        self.assertLess(d["loop"], 1e-9)  # khung cuối nối khung đầu
        self.assertLess(d["step"], 0.004)  # trôi, không rung
        self.assertGreater(d["far"], 0.01)
        self.assertTrue(d["off"])
        self.assertEqual(d["sub"][:2], [1, 1])
        self.assertGreaterEqual(d["sub"][2], 3)
        self.assertEqual(d["sub"][4], 14)


class QaFoldTest(unittest.TestCase):
    def test_passed_format_rows_fold_and_failures_stay(self):
        rows = {"kích thước": ("1080x1920", True), "fps": ("29", False), "codec": ("h264", True), "quyền: font:Inter": ("OFL", None),
                "quyền: sfx:lạ": ("x — chưa có trong rights/ledger.json", None), "chuyển động": ("70%", True)}  # fmt: skip
        out = qagate.fold(rows, runner.resolve_id)
        self.assertEqual(out["fps"], ("29", False))
        self.assertIn("quyền: sfx:lạ", out)
        self.assertEqual(out["định dạng tệp (hình, màu, tiếng)"], ("2 mục đạt", True))
        self.assertIn("font:Inter", out["quyền: nguồn dùng trong video"][0])
        self.assertEqual(len(out), 5)


class PeersTest(unittest.TestCase):
    def test_each_channel_is_compared_with_itself(self):
        def vids(k, n=20):
            return [
                {
                    "id": str(i),
                    "title": "Why it falls" if i % 2 else "It falls",
                    "sec": 30,
                    "views": k * (20 if i % 2 else 10),
                    "at": "2026-01-01",
                }
                for i in range(n)
            ]

        rows = peers.rated({"big": vids(1000), "small": vids(1), "tiny": vids(1, 5)}, today=dt.date(2026, 12, 25))
        self.assertEqual({r["channel"] for r in rows}, {"big", "small"})
        n, x, lo, hi = peers.lift(rows, peers.TRAITS["mở bằng Why"])
        self.assertEqual((n, round(x, 2), round(lo, 2), round(hi, 2)), (20, 2.0, 2.0, 2.0))


if __name__ == "__main__":
    unittest.main()
