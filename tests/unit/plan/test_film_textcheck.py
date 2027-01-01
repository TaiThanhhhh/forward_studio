"""D-063: kịch bản phim Blender bị chặn khi lặp lại thói quen của lô 12/2026."""

import copy
import unittest

from scripts.films import textcheck

TS = {t["key"]: t for t in textcheck.batch()}


def reds(t, others=()):
    return [r for r in textcheck.check(t, others) if r[0] == "⛔"]


class TestTextcheck(unittest.TestCase):
    def setUp(self):
        self.t = copy.deepcopy(TS["belly"])

    def broken(self, at, part):
        self.assertTrue(any(r[1] == at and part in r[2] for r in reds(self.t)), reds(self.t))

    def test_batch_is_clean(self):
        for t in TS.values():
            self.assertEqual(reds(t, TS.values()), [], t["key"])

    def test_old_films_are_not_graded(self):
        self.assertNotIn("bike", TS)

    def test_question_opening(self):
        self.t["shots"][0]["vo"] = "Why does a belly flop hurt?"
        self.broken("C01", "câu hỏi")

    def test_not_x_just_y_ending(self):
        self.t["shots"][-1]["vo"] = "One finger isn't much, just enough."
        self.broken(self.t["shots"][-1]["id"], "không phải X")

    def test_number_without_source(self):
        self.t["shots"][7]["claims"] = []
        self.broken("C08", "không gắn nguồn")

    def test_guess_told_as_fact(self):
        t = copy.deepcopy(TS["twitch"])
        t["shots"][6]["vo"] = "They misfire."
        t["shots"][6]["anchor_word"] = "misfire"
        self.assertTrue(any("chưa chắc chắn" in r[2] for r in reds(t)))

    def test_missing_second_surprise_and_fake_inside(self):
        del self.t["second"]
        self.t["shots"][9]["picture"] = "Một quả cầu sáng xanh bay quanh dây thần kinh trong cơ thể người."
        self.broken("C02", "bất ngờ thứ hai")
        self.broken("C10", "quả cầu sáng")


if __name__ == "__main__":
    unittest.main()
