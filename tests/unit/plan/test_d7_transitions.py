"""Unit tests for PHẦN D7: transition selection rules and cut_jump QA check."""

import unittest

from vidlib.plan import transitions


class TestD7Transitions(unittest.TestCase):
    def test_transition_rules_and_callback_camera_reuse(self):
        sb = {
            "shots": [
                {"id": "C01", "vo": "A runner starts fast.", "location": "loc:track",
                 "code": {"params": {"camera": {"move": "push_in", "azim": 15}, "props": [{"id": "r", "at": [0, 0, 0]}]}}},
                {"id": "C02", "vo": "But suddenly a sharp pain hits.", "location": "loc:track",
                 "code": {"params": {"props": [{"id": "r", "at": [0.1, 0, 0]}]}}},
                {"id": "C03", "vo": "Inside the abdomen the membrane rubs.", "location": "loc:inside",
                 "code": {"params": {"inside_view": True, "props": [{"id": "b", "type": "body", "focus": "peritoneum"}]}}},
                {"id": "C04", "vo": "Back on the track the runner slows.", "location": "loc:track", "callback_of": "C01",
                 "code": {"params": {"props": [{"id": "r", "at": [0.05, 0, 0]}]}}},
            ],
        }
        transitions.apply_transition_rules(sb)
        self.assertEqual(sb["shots"][1]["transition_in"], "whip_match")
        self.assertEqual(sb["shots"][2]["transition_in"], "zoom_through")
        self.assertEqual(sb["shots"][3]["transition_in"], "cut")
        self.assertEqual(sb["shots"][3]["code"]["params"]["camera"], sb["shots"][0]["code"]["params"]["camera"])
        self.assertTrue(transitions.check_cut_jump(sb).ok)

    def test_cut_jump_flags_large_shift_in_same_location(self):
        sb = {
            "shots": [
                {"id": "C01", "location": "loc:track", "code": {"params": {"props": [{"id": "r", "at": [-1.2, 0, 0]}]}}},
                {"id": "C02", "location": "loc:track", "code": {"params": {"props": [{"id": "r", "at": [1.4, 0, 0]}]}}},
            ],
        }
        chk = transitions.check_cut_jump(sb)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")


if __name__ == "__main__":
    unittest.main()
