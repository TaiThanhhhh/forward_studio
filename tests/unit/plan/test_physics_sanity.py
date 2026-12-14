"""Unit tests for VIỆC 8 — physics_sanity lint warnings, auto-fix, and real_sizes lookup."""
import unittest

from vidlib.plan.cinema_lint import apply_physics_sanity, lint_physics_sanity, lookup_real_size


class TestPhysicsSanity(unittest.TestCase):
    def _sample_sb(self):
        return {
            "shots": [
                {
                    "id": "C01",
                    "target_sec": 4.0,
                    "code": {
                        "engine": "three",
                        "scene": "stage",
                        "params": {
                            "set": "street",
                            "props": [
                                {
                                    "id": "thrown_ball",
                                    "type": "ball",
                                    "at": [0, 0.5, 0],
                                    "keys": [
                                        {"u": 0.0, "at": [0, 0.5, 0]},
                                        {"u": 0.45, "at": [1.0, 2.2, 0]},
                                        {"u": 1.0, "at": [2.0, 0.2, 0]},
                                    ],
                                },
                                {
                                    "id": "floating_box",
                                    "type": "box",
                                    "at": [0.5, 0.18, 0],
                                },
                                {
                                    "id": "car",
                                    "type": "model:fire_truck",
                                    "at": [-2.0, 0.0, 0],
                                    "keys": [
                                        {"u": 0.0, "at": [-2.0, 0.0, 0]},
                                        {"u": 1.0, "at": [3.0, 0.0, 0]},
                                    ],
                                },
                            ],
                        },
                    },
                }
            ]
        }

    def test_lint_flags_thrown_floating_smooth_move_and_missing_model_size(self):
        issues = lint_physics_sanity(self._sample_sb())
        msgs = " | ".join(i["msg"] for i in issues)
        self.assertIn("[P1]", msgs)
        self.assertIn("[P2]", msgs)
        self.assertIn("[P3]", msgs)
        self.assertIn("[P4]", msgs)
        self.assertTrue(all(i["level"] == "warn" for i in issues))

    def test_apply_physics_sanity_fixes_all_issues_and_sets_real_size(self):
        fixed = apply_physics_sanity(self._sample_sb())
        props = {p["id"]: p for p in fixed["shots"][0]["code"]["params"]["props"]}
        self.assertIn("body", props["thrown_ball"])
        self.assertEqual(props["floating_box"]["at"][1], 0.0)
        self.assertEqual(props["car"]["h"], 3.2)
        eases = [k.get("ease") for k in props["car"]["keys"][1:]]
        self.assertEqual(eases[0], "easeIn")
        self.assertEqual(eases[-1], "easeOut")
        # After auto-fix, physics sanity warnings should drop to 0
        self.assertEqual(lint_physics_sanity(fixed), [])

    def test_lookup_real_size_table(self):
        self.assertEqual(lookup_real_size("model:fire_truck_vintage"), 3.2)
        self.assertEqual(lookup_real_size("model:adult_male"), 1.72)
        self.assertEqual(lookup_real_size("model:lightbulb_1901"), 0.11)


if __name__ == "__main__":
    unittest.main()
