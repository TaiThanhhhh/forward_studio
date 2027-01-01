"""Bộ đo người chìm vào đồ vật: gộp số đo của nhiều khung."""
import unittest

from scripts.films import touch


class Deepest(unittest.TestCase):
    def test_keeps_worst_frame_per_pair_and_skips_errors(self):
        row = {"stage": "a", "who": "max", "part": "kneeR", "thing": "desk", "n": 20}
        rows = [{**row, "f": 1, "cm": 2.0}, {**row, "f": 9, "cm": 24.2}, {**row, "thing": "chair", "f": 3, "cm": 5.0}]
        got = touch.deepest([*rows, {"stage": "b", "f": 0, "error": "x"}])
        self.assertEqual([(r["thing"], r["f"]) for r in got], [("desk", 9), ("chair", 3)])


if __name__ == "__main__":
    unittest.main()
