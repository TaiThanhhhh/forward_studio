"""Bìa cảnh 3D: chữ nằm trên đầu nhân vật, không che mặt."""

import json
import os
import tempfile
import unittest

from PIL import Image

from vidlib.render import thumbs


class CoverSubjectTest(unittest.TestCase):
    def _proj(self, d, rows):
        shot = os.path.join(d, "work", "code", "C01")
        os.makedirs(shot)
        with open(os.path.join(shot, "meta.json"), "w", encoding="utf-8") as f:
            json.dump({"subject_boxes": rows}, f)
        return d

    def test_nearest_frame_and_clipped_to_picture(self):
        rows = [{"f": 0, "box": [0, 0, 10, 10], "parts": [[0, 0, 10, 10]]},
                {"f": 30, "box": [400, 500, 600, 900], "parts": [[400, 420, 600, 700], [350, 700, 1300, 2100]]}]
        with tempfile.TemporaryDirectory() as d:
            g = thumbs._box_geom(self._proj(d, rows), "C01", 28, (1080, 1920))
            self.assertEqual(g["box"], [350, 420, 1080, 1920])
            self.assertEqual(g["head"][1], 420)
            self.assertIsNone(thumbs._box_geom(d, "C09", 0, (1080, 1920)))

    def test_blender_face_box_leaves_room_for_hair(self):
        rows = [{"f": 0, "box": [500, 400, 600, 500], "parts": [[500, 400, 600, 500]], "solid": True}]
        with tempfile.TemporaryDirectory() as d:
            g = thumbs._box_geom(self._proj(d, rows), "C01", 0, (1080, 1920))
        self.assertEqual(g["box"], [500, 400, 600, 500])
        self.assertAlmostEqual(g["head"][1], 345)

    def test_head_lands_below_the_words(self):
        geom = {"box": [380, 420, 700, 1700], "head": [540, 420], "zmax": 1.12}
        _img, mp, z = thumbs._vertical_place(Image.new("RGB", (1080, 1920)), {}, (1080, 1920), geom, 620)
        self.assertGreaterEqual(mp(540, 420)[1], 620)
        self.assertLessEqual(z, 1.12)


if __name__ == "__main__":
    unittest.main()
