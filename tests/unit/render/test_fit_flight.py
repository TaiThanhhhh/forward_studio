"""Canh khung cho cú máy liền: đẩy vật chính ra khỏi dải tiêu đề và phụ đề mà không đổi khung vô cớ."""

import unittest

from scripts import fit_flight as ff

TITLE = (340, 265, 740, 335)


def rows(box, n=30, step=3):
    return [{"f": f, "box": box, "parts": [box], "labels": []} for f in range(0, n, step)]


class FitFlightTests(unittest.TestCase):
    def test_clear_picture_is_left_alone(self):
        got = ff.watched(rows([300, 420, 780, 1380]), -1, 15, 30)
        self.assertEqual(ff.best(got, TITLE, 1.4)[1:], (1.0, 0))

    def test_subject_under_the_caption_is_moved_or_shrunk(self):
        low = [300, 640, 780, 1600]
        _, m, s = ff.best(ff.watched(rows(low), -1, 15, 30), TITLE, 1.4)
        box = ff.moved(low, m, s)
        self.assertLess(ff.cover(ff.CAPTION, box), 0.05)
        self.assertLess(ff.cover(TITLE, box), 0.05)

    def test_a_key_answers_for_frames_up_to_halfway(self):
        got = ff.watched(rows([0, 0, 9, 9], n=100, step=10), 20, 40, 80)
        self.assertEqual([r["f"] for r, _ in got], [30, 40, 50, 60])
        self.assertEqual(max(got, key=lambda q: q[1])[0]["f"], 40)


if __name__ == "__main__":
    unittest.main()
