"""Smoke render test for VIỆC 2 — auto frame_fill camera increases hero_area."""
import os
import tempfile
import unittest

from engines import adapter
from vidlib.common import ROOT
from vidlib.qa import lightcheck


class TestFrameFillCamera(unittest.TestCase):
    def test_frame_fill_flag_increases_hero_area(self):
        os.makedirs(os.path.join(ROOT, "qa"), exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="_tmp_ff_", dir=os.path.join(ROOT, "qa")) as td:
            base_params = {
                "set": "black",
                "void_ok": True,
                "light_rig": "three_point",
                "props": [
                    {"id": "hero_ball", "type": "bulb", "role": "hero", "at": [0, 0.4, 0]},
                ],
                "camera": [
                    {"u": 0.0, "pos": [0, 0.6, 5.2], "look": [0, 0.4, 0], "fov": 44},
                    {"u": 1.0, "pos": [0, 0.6, 5.2], "look": [0, 0.4, 0], "fov": 44},
                ],
            }
            eng = adapter.get("three")
            spec_off = adapter.ShotSpec(
                sid="FF_OFF", engine="three", scene="stage", params=dict(base_params),
                frames=4, fps=30, width=270, height=480, style="cinema3d-night",
                work=os.path.join(td, "off"), beat="setup",
            )
            spec_on = adapter.ShotSpec(
                sid="FF_ON", engine="three", scene="stage",
                params={**base_params, "frame_fill": True, "fill": 0.60},
                frames=4, fps=30, width=270, height=480, style="cinema3d-night",
                work=os.path.join(td, "on"), beat="setup",
            )
            j_off = eng.job(spec_off)
            j_on = eng.job(spec_on)
            im_off, m_off = lightcheck.render_with_mask(j_off, frame=0)
            im_on, m_on = lightcheck.render_with_mask(j_on, frame=0)
            met_off = lightcheck.measure_frame(im_off, mask=m_off, ignore_subtitle_band=True)
            met_on = lightcheck.measure_frame(im_on, mask=m_on, ignore_subtitle_band=True)
            self.assertGreater(
                met_on["hero_area"], met_off["hero_area"] * 1.8,
                f"frame_fill ON ({met_on['hero_area']}) should substantially exceed OFF ({met_off['hero_area']})",
            )


if __name__ == "__main__":
    unittest.main()
