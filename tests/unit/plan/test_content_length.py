"""D-050: độ dài theo nội dung và lớp nâng cấp chung cho kịch bản cũ."""

import unittest

from scripts import relive
from scripts.sample_minimal_studio import during, take_shot
from vidlib.plan import pace


def _film():
    vos = ["Why does it fall so fast?", "You would guess it is heavy.", "But the air pushes back harder."]
    return {
        "slug": "demo", "length_profile": "short", "format": {"target_sec": 29}, "claims": [], "sources": [],
        "shots": [take_shot(f"C0{i}", "x", *q, 2) for i, q in enumerate(zip(["hook", "setup", "answer"], vos), 1)],
        "question_arc": {"answer_shot": "C03"},
        "takes": {"T1": {
            "props": [
                {"id": "man", "type": "seat_person", "tracks": {"rise": [relive.key("C02", 0, 0), relive.key("C03", 1, 1)]}},
                during("tag", "label_chip", ("C03", 0.5, "C03", 0.99), text="AIR"),
            ],
            "flight": [{"shot": s, "u": u, "dist": 4} for s, u in (("C01", 0), ("C03", 0.5), ("C03", 1))],
        }},
    }  # fmt: skip


class TestContentLength(unittest.TestCase):
    def test_window_follows_the_words(self):
        sb = {"story_film": True, "shots": [{"id": f"C{i:02d}", "vo": " ".join(["word"] * 9)} for i in range(12)]}
        c = pace.apply(sb, {"name": "short"})
        self.assertLess(c["min_sec"], c["target_sec"])
        self.assertGreater(c["max_sec"], c["target_sec"])
        self.assertAlmostEqual(c["target_sec"], 108 / 2.7, delta=3)

    def test_new_line_renumbers_everything(self):
        sb = relive.insert(_film(), [("C02", "setup", "evidence", "Gravity pulls on both.", (), "Gravity")])
        self.assertEqual([s["id"] for s in sb["shots"]], ["C01", "C02", "C03", "C04"])
        self.assertEqual(sb["question_arc"]["answer_shot"], "C04")
        self.assertEqual([k["shot"] for k in sb["takes"]["T1"]["props"][0]["tracks"]["rise"]], ["C03", "C04"])
        self.assertEqual(sb["takes"]["T1"]["flight"][-1]["shot"], "C04")

    def test_layer_is_automatic(self):
        sb = relive.remake(_film(), look={"skin": "#A86F4C"})
        take = sb["takes"]["T1"]
        self.assertNotIn("length_profile", sb)
        self.assertTrue(take["soul"]["place"])
        self.assertEqual({k["shot"] for k in take["props"][0]["react"]}, {"C01", "C02", "C03"})
        first = take["props"][1]["keys"][0]
        self.assertIn(first["word"], sb["shots"][2]["vo"].lower())
        self.assertNotIn("u", first)


if __name__ == "__main__":
    unittest.main()
