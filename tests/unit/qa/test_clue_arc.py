"""Unit tests for PHẦN C3: question_arc.clue planting QA check."""

import copy
import unittest

from vidlib.qa.checks.question_arc import check_question_clue


class TestClueArc(unittest.TestCase):
    def _base_sb(self):
        return {
            "question_arc": {
                "question": "Why do runners get side stitches?",
                "answer_shot": "C04",
                "clue": {"prop": "obj:peritoneum", "shots": ["C01", "C03"]},
            },
            "shots": [
                {"id": "C01", "vo": "Why do runners get sharp side stitches?",
                 "code": {"params": {"props": [{"id": "runner"}, {"ref": "obj:peritoneum", "id": "peritoneum"}]}}},
                {"id": "C02", "vo": "Most people blame cramps or low oxygen.",
                 "code": {"params": {"props": [{"id": "lungs"}]}}},
                {"id": "C03", "vo": "Even riders bouncing on horses feel the exact same stab.",
                 "code": {"params": {"props": [{"id": "horse"}, {"ref": "obj:peritoneum", "id": "peritoneum"}]}}},
                {"id": "C04", "vo": "Turns out two layers of peritoneum rub together.",
                 "code": {"params": {"props": [{"ref": "obj:peritoneum", "id": "peritoneum"}]}}},
            ],
        }

    def test_clue_passes_when_planted_and_unspoken_before_answer(self):
        chk = check_question_clue(self._base_sb())
        self.assertTrue(chk.ok)
        self.assertEqual(chk.severity, "green")

    def test_clue_yellow_when_missing_in_shot_1(self):
        sb = copy.deepcopy(self._base_sb())
        sb["shots"][0]["code"]["params"]["props"] = [{"id": "runner"}]
        chk = check_question_clue(sb)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")
        self.assertIn("shot đầu", chk.value)

    def test_clue_yellow_when_name_leaked_in_early_vo(self):
        sb = copy.deepcopy(self._base_sb())
        sb["shots"][2]["vo"] = "Here the peritoneum starts hurting already."
        chk = check_question_clue(sb)
        self.assertFalse(chk.ok)
        self.assertEqual(chk.severity, "yellow")
        self.assertIn("lộ tên manh mối", chk.value)


if __name__ == "__main__":
    unittest.main()
