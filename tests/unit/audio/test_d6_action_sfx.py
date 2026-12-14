"""Unit tests for PHẦN D6: phase-locked action_sfx (footsteps, slosh, count_stack, <=3/s rate cap, ducking)."""

import unittest

from vidlib.audio import action_sfx, sfx


class TestD6ActionSfx(unittest.TestCase):
    def test_footsteps_slosh_count_stack_and_max_3_per_sec(self):
        sb = {
            "shots": [
                {
                    "id": "C01",
                    "target_sec": 3.0,
                    "code": {
                        "params": {
                            "set": "park_track",
                            "props": [
                                {"id": "runner", "type": "creature", "species": "adult", "gait": "run"},
                                {"id": "horse", "type": "creature", "species": "horse", "gait": "trot"},
                            ],
                        },
                    },
                },
                {
                    "id": "C02",
                    "target_sec": 3.0,
                    "code": {
                        "params": {
                            "set": "black",
                            "props": [
                                {"id": "body", "type": "body", "focus": "stomach"},
                                {
                                    "id": "stack",
                                    "type": "recipe",
                                    "prop_actions": [{"action": "count_stack", "count": 4, "u": 0.1}],
                                },
                            ],
                        },
                    },
                },
            ],
        }
        evs = action_sfx.plan_storyboard_sfx(sb)
        self.assertTrue(len(evs) >= 6)
        # Mọi tên sfx đều tồn tại trong bộ tổng hợp sfx.py
        for e in evs:
            self.assertIn(e["sfx"], sfx.DESCRIPTIONS)
            self.assertTrue(e["duck_under_vo"])
        # Kiểm tra giới hạn tối đa 3 tiếng trong mọi cửa sổ 1 giây [t, t+1s)
        for e in evs:
            cnt = sum(1 for x in evs if 0.0 <= (x["t"] - e["t"]) < 1.0 - 1e-6)
            self.assertLessEqual(cnt, 3)
        # Có cả bước chân, nước óc ách (splash) và pop/ting cho count_stack
        reasons = {e["reason"] for e in evs}
        self.assertTrue(any("footstep" in r for r in reasons))
        self.assertIn("stomach_slosh", reasons)
        self.assertTrue(any("count_stack" in r for r in reasons))


if __name__ == "__main__":
    unittest.main()
