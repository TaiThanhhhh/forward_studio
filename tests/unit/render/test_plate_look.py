"""Mục 5.1 & 8.2 — Kiểm tra brand/motion_system.json, style plate-night và shader Bản khắc sáng."""
import json
import os
import shutil
import subprocess
import unittest

from vidlib import textstyle
from vidlib.common import ROOT


class PlateNightLookTests(unittest.TestCase):
    def test_brand_motion_system_tokens(self):
        path = os.path.join(ROOT, "brand", "motion_system.json")
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as fh:
            ms = json.load(fh)
        self.assertEqual(ms["signature_style"], "minimal-studio")
        self.assertEqual(ms["fallback_style"], "plate-night")
        self.assertLessEqual(len(ms["transitions"]), 3)
        self.assertGreaterEqual(ms["plate"]["hatch_period_px"], 6.0)
        self.assertEqual(ms["plate"]["boil_every_frames"], 2)
        self.assertLessEqual(ms["plate"]["accent_max_area_share"], 0.10)

    def test_plate_night_style_loads(self):
        st = textstyle.load_style("plate-night")
        self.assertTrue(st.get("code_only"))
        self.assertEqual(st["world"]["look3d"]["kind"], "plate")
        self.assertGreaterEqual(st["world"]["look3d"]["hatchPeriodPx"], 6.0)

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_plate_shader_spec_in_js(self):
        r = subprocess.run(
            [
                "node", "--input-type=module", "-e",
                "import { PLATE_SPEC, PLATE_FRAGMENT_SHADER } from './engines/three/looks/plate.js';"
                "console.log(JSON.stringify({spec: PLATE_SPEC, hasSobel: PLATE_FRAGMENT_SHADER.includes('gradDepth'),"
                "hasHatch: PLATE_FRAGMENT_SHADER.includes('0.75'), hasRing: PLATE_FRAGMENT_SHADER.includes('ringOn')}));",
            ],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout.strip())
        self.assertGreaterEqual(out["spec"]["hatchPeriodPx"], 6.0)
        self.assertEqual(out["spec"]["boilStepFrames"], 2)
        self.assertEqual(out["spec"]["lumaThresholds"], [0.35, 0.45, 0.6, 0.75])
        self.assertLessEqual(out["spec"]["accentMaxShare"], 0.10)
        self.assertTrue(out["hasSobel"])
        self.assertTrue(out["hasHatch"])
        self.assertTrue(out["hasRing"])


if __name__ == "__main__":
    unittest.main()
