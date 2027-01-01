import unittest

from PIL import Image

from vidlib.render import bigwords, bridge

SPEC = {
    "start": 0,
    "marks": {
        "C01": {"at": 0, "n": 60, "words": [
            ["shes", 2], ["walking", 8], ["normally", 16], ["but", 30], ["the", 33], ["ice", 36],
            ["is", 42], ["winning", 46]]},
        "C02": {"at": 60, "n": 40, "words": [["then", 62], ["a", 66], ["penguin", 70], ["strolls", 80], ["past", 88]]},
    },
    "bigs": {"thread": "HER GRIP", "rows": {
        "C01": {"big": ["WALKING NORMALLY", "THE ICE IS WINNING"], "gauge": 0.35, "at": "ice"},
        "C02": {"big": ["THEN A PENGUIN", "STROLLS PAST"], "gauge": 0.05, "at": "penguin"}}},
}


class BigWords(unittest.TestCase):
    def test_words_appear_when_spoken(self):
        first = bigwords.state(SPEC, 12)["lines"]
        self.assertGreater(first[0][0][1], 0)
        self.assertEqual([a for _w, a in first[0][1:] + first[1]], [0.0] * 5)
        self.assertTrue(all(a == 1.0 for r in bigwords.state(SPEC, 54)["lines"] for _w, a in r))

    def test_gauge_slides_at_the_anchor_word(self):
        self.assertAlmostEqual(bigwords.level(SPEC, 65), 0.35)
        self.assertTrue(0.05 < bigwords.level(SPEC, 74) < 0.35)
        self.assertAlmostEqual(bigwords.level(SPEC, 99), 0.05)

    def test_words_not_spoken_follow_their_neighbour(self):
        rows = bigwords.timed("NOT EVEN CLOSE", [("close", 40)], 10)
        self.assertEqual([f for _w, f in rows], [40, 40, 40])

    def test_changing_words_keeps_the_rendered_frames(self):
        spec = {**SPEC, "film": "penguin", "cams": [{"keys": [{"f": 0}]}]}
        self.assertNotIn("bigs", bridge.own_part(spec, 60))

    def test_it_stays_inside_the_frame_and_leaves_the_rest_alone(self):
        im = Image.new("RGB", (540, 960), (120, 130, 140))
        out = bigwords.draw(im.copy(), SPEC, 54)
        self.assertEqual(out.crop((0, 300, 540, 960)).getcolors(), [(540 * 660, (120, 130, 140))])
        for b in bigwords.boxes(SPEC, 54):
            self.assertTrue(b["box"][0] >= 0 and b["box"][2] <= 1080)


if __name__ == "__main__":
    unittest.main()
