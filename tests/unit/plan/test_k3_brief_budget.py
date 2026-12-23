"""Unit test cho PHẦN K3: brief nhẹ hơn, phần tĩnh trước động, điều kiện Flow/Board, JSON path trong linter."""

import unittest

from vidlib.plan import brief, linter


class TestK3BriefBudget(unittest.TestCase):
    def test_brief_is_compact_and_static_comes_before_dynamic(self):
        logs = []
        txt = brief.build(
            "Why do microwaves leave cold spots?",
            "demo-k3",
            plan={"style": "cinema3d-night", "uses_flow": False},
            log=logs.append,
        )
        stats = brief.measure(txt)
        self.assertLess(stats["chars"], 42000, f"brief quá dài: {stats}")
        self.assertFalse(stats["over_budget"], stats)
        self.assertEqual(len(logs), 1)
        self.assertIn("token", logs[0])
        # Phần tĩnh (Static Channel Rules + Schema) phải đứng trước phần động (IDEA) để tận dụng token caching
        self.assertLess(txt.index("Static Channel Rules"), txt.index("**IDEA:**"))
        self.assertLess(txt.index("## 4. Schema"), txt.index("**IDEA:**"))
        # Video không dùng Flow / Board → không nhúng khối Flow và Board
        self.assertNotIn("Evidence-Board Grammar Reference", txt)
        self.assertNotIn("Flow Mode Reference", txt)

    def test_default_look_asks_for_one_continuous_take(self):
        txt = brief.build("Why do cats land on their feet?", "demo-min", plan={"uses_flow": False})
        self.assertIn("ONE CONTINUOUS CAMERA", txt)
        self.assertFalse(brief.measure(txt)["over_budget"])
        old = brief.build("Why do cats land?", "demo-old", plan={"style": "cinema3d-night", "uses_flow": False})
        self.assertNotIn("ONE CONTINUOUS CAMERA", old)

    def test_conditional_board_and_flow_blocks(self):
        b_board = brief.build(
            "Test board",
            "demo-board",
            plan={"style": "board-black", "uses_flow": False, "format_family": "evidence_board_doc"},
        )
        self.assertIn("Evidence-Board Grammar Reference", b_board)
        self.assertNotIn("Flow Mode Reference", b_board)

        b_flow = brief.build(
            "Test flow",
            "demo-flow",
            plan={"style": "chalk", "uses_flow": True},
        )
        self.assertIn("Flow Mode Reference", b_flow)

    def test_linter_json_path_format(self):
        sb = {
            "shots": [{"id": "C01"}, {"id": "C02"}],
            "claims": [{"id": "K1"}],
            "sources": [{"id": "S1"}],
        }
        iss = [
            {"level": "error", "where": "C02", "msg": "Shot quá dài."},
            {"level": "warn", "where": "claim K1", "msg": "Thiếu nguồn."},
            {"level": "warn", "where": "nguồn S1", "msg": "Thiếu URL."},
        ]
        out = linter.format_issues(iss, sb=sb, compact=True)
        self.assertIn("[shots[1]]", out)
        self.assertIn("[claims[0]]", out)
        self.assertIn("[sources[0]]", out)


if __name__ == "__main__":
    unittest.main()
