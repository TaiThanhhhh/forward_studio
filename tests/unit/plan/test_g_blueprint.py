"""Unit tests cho PHẦN G — camera_momentum (G3)."""

import unittest


from vidlib.plan import camera_momentum, transitions


class TestPartGBlueprint(unittest.TestCase):
    def test_g3_camera_momentum_velocity_continuity_and_cut_jump_preserved(self):
        sb = {
            "camera_momentum": True,
            "shots": [
                {"id": "C01", "location": "lab", "duration": 2.0, "code": {"engine": "three", "params": {
                    "camera": [{"u": 0.0, "pos": [0, 1.5, 4.0], "look": [0, 1.0, 0]},
                               {"u": 1.0, "pos": [0, 1.5, 3.0], "look": [0, 1.0, 0]}],
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
                {"id": "C02", "location": "lab", "duration": 2.0, "transition_in": "cut",
                 "code": {"engine": "three", "params": {
                    "camera": {"move": "push_in"},
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
                {"id": "C03", "location": "street", "duration": 2.0, "transition_in": "cut",
                 "code": {"engine": "three", "params": {
                    "camera": {"move": "push_in"},
                    "props": [{"id": "hero", "type": "coin", "at": [0, 0.8, 0]}],
                }}},
            ],
        }
        camera_momentum.apply_camera_momentum(sb, fps=30, carry_frames=10)
        cc2 = sb["shots"][1]["code"]["params"].get("camera_carry")
        self.assertIsNotNone(cc2)
        self.assertAlmostEqual(cc2["v_pos"][2], -0.5, places=3)
        # Khác nơi chốn → KHÔNG áp camera_carry
        self.assertNotIn("camera_carry", sb["shots"][2]["code"]["params"])

        self.assertTrue(transitions.check_cut_jump(sb).ok)


if __name__ == "__main__":
    unittest.main()
