"""Tests for VIỆC 6 — outro mode loop_frame matches frame 0 and passes check_loop_match."""
import os
import tempfile
import unittest

import cv2
import numpy as np

from engines import adapter
from vidlib.common import ROOT
from vidlib.pipeline.stages.text import build_loop_frame_outro
from vidlib.qa import lightcheck
from vidlib.qa.checks.loop import check_loop_match


class TestLoopFrameOutro(unittest.TestCase):
    def test_build_loop_frame_outro_mirrors_shot_one_and_strips_next_card(self):
        sb = {
            "outro": {"enabled": True, "mode": "loop_frame", "teaser": "Next topic"},
            "shots": [
                {
                    "id": "C01",
                    "beat": "hook",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "tabletop",
                            "props": [
                                {
                                    "id": "hero",
                                    "type": "bulb",
                                    "at": [0, 0.3, 0],
                                    "keys": [
                                        {"u": 0.0, "rot": [0, -15, 0]},
                                        {"u": 1.0, "rot": [0, 30, 0]},
                                    ],
                                }
                            ],
                            "camera": [
                                {"u": 0.0, "pos": [0, 0.5, 1.4], "look": [0, 0.3, 0], "fov": 42},
                                {"u": 1.0, "pos": [0.4, 0.5, 1.8], "look": [0, 0.3, 0], "fov": 42},
                            ],
                            "overlay2d": [{"of": "hero", "text": "HOOK"}],
                        },
                    },
                }
            ],
        }
        oshot = build_loop_frame_outro(sb)
        self.assertIsNotNone(oshot)
        self.assertEqual(oshot["id"], "OUTRO")
        self.assertEqual(oshot["code"]["scene"], "stage")
        self.assertNotIn("overlay2d", oshot["code"]["params"])
        # Final key of OUTRO must match u=0 of Shot 1
        self.assertEqual(oshot["code"]["params"]["props"][0]["keys"][-1]["rot"], [0, -15, 0])
        self.assertEqual(oshot["code"]["params"]["camera"][-1]["pos"], [0, 0.5, 1.4])

    def test_loop_frame_render_passes_check_loop_match(self):
        sb = {
            "outro": {"enabled": True, "mode": "loop_frame"},
            "shots": [
                {
                    "id": "C01",
                    "beat": "hook",
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "black",
                            "void_ok": True,
                            "light_rig": "three_point",
                            "props": [{"id": "h", "type": "bulb", "at": [0, 0.35, 0]}],
                            "camera": [
                                {"u": 0.0, "pos": [0, 0.5, 1.4], "look": [0, 0.35, 0], "fov": 42},
                                {"u": 1.0, "pos": [0.3, 0.6, 1.9], "look": [0, 0.35, 0], "fov": 42},
                            ],
                        },
                    },
                }
            ],
        }
        oshot = build_loop_frame_outro(sb)
        os.makedirs(os.path.join(ROOT, "qa"), exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="_tmp_loop_", dir=os.path.join(ROOT, "qa")) as td:
            eng = adapter.get("three")
            j1 = eng.job(adapter.ShotSpec(
                sid="C01", engine="three", scene="stage",
                params=sb["shots"][0]["code"]["params"],
                frames=4, fps=30, width=270, height=480, style="cinema3d-night",
                work=os.path.join(td, "c01"), beat="hook",
            ))
            jo = eng.job(adapter.ShotSpec(
                sid="OUTRO", engine="three", scene="stage",
                params=oshot["code"]["params"],
                frames=4, fps=30, width=270, height=480, style="cinema3d-night",
                work=os.path.join(td, "outro"), beat="outro",
            ))
            im0, _ = lightcheck.render_with_mask(j1, frame=0)
            im_end, _ = lightcheck.render_with_mask(jo, frame=3)
            mp4 = os.path.join(td, "loop.mp4")
            vw = cv2.VideoWriter(mp4, cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (270, 480))
            for im in (im0, im_end):
                bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
                vw.write(bgr)
            vw.release()
            chk = check_loop_match(mp4, loop_enabled=True, min_ssim=0.6)
            self.assertTrue(chk.ok, f"Expected loop_match pass, got {chk}")


if __name__ == "__main__":
    unittest.main()
