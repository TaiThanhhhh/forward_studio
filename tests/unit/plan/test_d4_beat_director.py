"""Unit tests for PHẦN D4: beat_director auto-beats, twist reaction hold, beat_coverage, and dead_air."""

import unittest

import numpy as np

from vidlib.plan import beat_director


class TestD4BeatDirector(unittest.TestCase):
    def test_direct_beats_fills_actions_twist_hold_and_object_reactions(self):
        sb = {
            "motion_director": True,
            "shots": [
                {
                    "id": "C01",
                    "vo": "A runner sprints along the track holding a bottle.",
                    "target_sec": 3.5,
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "props": [
                                {"id": "runner", "type": "creature", "species": "adult"},
                                {"id": "bottle", "type": "recipe"},
                            ],
                        },
                    },
                },
                {
                    "id": "C02",
                    "vo": "But turns out water sloshing in your stomach pulls downward.",
                    "target_sec": 3.5,
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "props": [
                                {"id": "runner", "type": "creature", "species": "adult"},
                                {"id": "stomach", "type": "body", "focus": "stomach"},
                            ],
                        },
                    },
                },
            ],
        }
        res = beat_director.direct_beats(sb)
        self.assertTrue(len(res["auto_beats"]) >= 4)
        self.assertEqual(res["shots"][0]["code"]["params"]["props"][0]["gait"], "run")
        # Twist reaction with 6-8 frame hold
        twists = [b for b in res["auto_beats"] if b["kind"] == "twist_reaction"]
        self.assertTrue(twists)
        self.assertIn(twists[0]["hold_frames"], (6, 7, 8))
        # Stomach gets fill_level action on slosh
        stomach_acts = res["shots"][1]["code"]["params"]["props"][1].get("prop_actions") or []
        self.assertTrue(any(a["action"] == "fill_level" for a in stomach_acts))
        # beat_coverage passes
        chk = beat_director.check_beat_coverage(res)
        self.assertTrue(chk.ok)

    def test_beat_coverage_flags_empty_shot_and_dead_air_detects_static_span(self):
        empty_sb = {
            "shots": [{
                "id": "C01",
                "vo": "Nothing moves at all.",
                "code": {"scene": "stage", "params": {"props": [{"id": "box", "type": "ball"}]}},
            }],
        }
        chk_bc = beat_director.check_beat_coverage(empty_sb)
        self.assertFalse(chk_bc.ok)
        self.assertEqual(chk_bc.severity, "yellow")

        frozen = [np.full((192, 108, 3), 40, dtype=np.uint8) for _ in range(12)]
        chk_da = beat_director.check_dead_air_visual(frozen, sample_fps=4.0)
        self.assertEqual(chk_da.severity, "red")                         # không được hạ xuống vàng để qua cổng
        self.assertFalse(chk_da.ok)


if __name__ == "__main__":
    unittest.main()
