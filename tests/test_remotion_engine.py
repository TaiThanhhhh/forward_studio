"""Unit tests cho engine thứ năm Remotion (WP-R, D-028-0)."""
import json
import os
import re
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _strip_ts_comments(src):
    return re.sub(r"//[^\n]*|/\*[\s\S]*?\*/", "", src)


class TestRemotionEngine(unittest.TestCase):
    def test_scenes_and_theme_from_style(self):
        from engines import adapter, remotion

        eng = adapter.get("remotion")
        sc = eng.scenes()
        req_beats = (
            "kinetic_words", "lift3d", "stat_card",
            "recipe:sheen_sweep", "recipe:spotlight_hero", "recipe:depth_layers",
        )
        for req in req_beats:
            self.assertIn(req, sc)
        theme = remotion.theme_for_style("cinema3d-night")
        self.assertEqual(theme["styleId"], "cinema3d-night")
        self.assertTrue(os.path.exists(os.path.join(ROOT, "assets", "fonts", theme["fontMainFile"])))

    def test_job_and_props_valid(self):
        from engines import adapter

        eng = adapter.get("remotion")
        with tempfile.TemporaryDirectory() as td:
            spec = adapter.ShotSpec(
                sid="R01",
                engine="remotion",
                scene="kinetic_words",
                params={"kicker": "TEST", "weight_split": [["that", "light"], ["escaped.", "bold"]]},
                frames=45,
                fps=30,
                width=1080,
                height=1920,
                style="cinema3d-night",
                work=td,
            )
            jp = eng.job(spec)
            self.assertTrue(os.path.exists(jp))
            j = adapter.load_job(jp)
            self.assertEqual(j["engine"], "remotion")
            self.assertEqual(j["composition"], "kinetic-words")
            self.assertTrue(os.path.exists(j["props_path"]))
            meta = eng.meta(jp)
            self.assertIn("TEST", meta["texts"])
            self.assertIn("that escaped.", meta["texts"])

    def test_engine_of_fallback_to_html_when_node_missing(self):
        from engines import remotion
        from vidlib import codeshot

        shot_shared = {
            "id": "C01", "mode": "code",
            "code": {"engine": "remotion", "scene": "fact", "params": {"text": "Hi"}},
        }
        with mock.patch.object(remotion, "available", return_value=False):
            self.assertEqual(codeshot.engine_of(shot_shared, "cinema3d-night"), "html")

        shot_rem = {"id": "C02", "mode": "code", "code": {"engine": "remotion", "scene": "kinetic_words", "params": {}}}
        with mock.patch.object(remotion, "available", return_value=True):
            self.assertEqual(codeshot.engine_of(shot_rem, "cinema3d-night"), "remotion")

    def test_remotion_sources_deterministic(self):
        src_dir = os.path.join(ROOT, "engines", "remotion", "src")
        for dp, _, fns in os.walk(src_dir):
            for fn in fns:
                if fn.endswith((".ts", ".tsx")):
                    with open(os.path.join(dp, fn), encoding="utf-8") as fh:
                        code = _strip_ts_comments(fh.read())
                    self.assertNotIn("Math.random(", code, fn)
                    self.assertNotIn("Date.now(", code, fn)

    def test_motion_ts_parity_with_python_lib_motion(self):
        from engines import remotion
        import lib.motion as M

        if not remotion.node_version():
            self.skipTest("Node.js not available")
        # Đánh giá các hàm easing trong motion.ts bằng node (strip type annotations nhẹ để chạy trực tiếp không cần build)
        ts_path = os.path.join(ROOT, "engines", "remotion", "src", "motion.ts")
        ts_url = "file:///" + ts_path.replace("\\", "/")
        js_check = (
            f"import({json.dumps(ts_url)}).then((M) => {{"
            "const ts=[0,0.1,0.25,0.5,0.75,1];"
            "const keys=['smooth','easeOut','easeIn','back','anticip','spring','linear',"
            "'bounceOut','elastic','expoOut','circOut','sine','backIn','steps'];"
            "const out={}; for(const k of keys) out[k]=ts.map(t=>M[k](t));"
            "console.log(JSON.stringify(out)); });"
        )
        r = subprocess.run(
            ["node", "--experimental-strip-types", "--input-type=module", "-e", js_check],
            capture_output=True, text=True, check=True, timeout=15,
        )
        got = json.loads(r.stdout)
        py_map = {
            "smooth": M.smooth,
            "easeOut": M.ease_out,
            "easeIn": M.ease_in,
            "back": M.back,
            "anticip": M.anticip,
            "spring": M.spring,
            "linear": M.linear,
            "bounceOut": M.bounce_out,
            "elastic": M.elastic,
            "expoOut": M.expo_out,
            "circOut": M.circ_out,
            "sine": M.sine,
            "backIn": M.back_in,
            "steps": M.steps,
        }
        ts = [0, 0.1, 0.25, 0.5, 0.75, 1]
        for k, fn in py_map.items():
            for t, v_js in zip(ts, got[k]):
                self.assertAlmostEqual(v_js, fn(t), places=6, msg=f"{k}({t})")

    def test_rights_ledger_records_remotion_pending(self):
        with open(os.path.join(ROOT, "rights", "ledger.json"), encoding="utf-8") as fh:
            led = json.load(fh)
        self.assertEqual(led["decisions"].get("remotion_license"), "pending")
        self.assertTrue(any(a.get("id") == "lib:remotion" for a in led.get("assets") or []))


if __name__ == "__main__":
    unittest.main()
