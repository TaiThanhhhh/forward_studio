"""Vòng 16 (PR-11) — giới hạn bitrate khi nén và ảnh bìa lấy từ final.mp4."""
import os
import tempfile
import unittest
from unittest import mock

from PIL import Image

from vidlib import encode, thumbs


class EncodeAndThumbTests(unittest.TestCase):
    def test_master_args_carry_crf_and_maxrate(self):
        args = encode.video_args("master", 30, crf=19, maxrate="10M")
        self.assertIn("-crf", args)
        self.assertEqual(args[args.index("-crf") + 1], "19")
        self.assertIn("-maxrate", args)
        self.assertEqual(args[args.index("-maxrate") + 1], "10M")
        self.assertEqual(args[args.index("-bufsize") + 1], "20M")

    def test_thumbs_background_falls_back_to_final_mp4_before_placeholder(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "out"), exist_ok=True)
            mp4 = os.path.join(d, "out", "final.mp4")
            with open(mp4, "wb") as fh:
                fh.write(b"\x00" * 4096)
            fake_img = Image.new("RGB", (1080, 1920), (18, 22, 26))
            sb = {
                "shots": [
                    {"id": "C01", "beat": "hook", "start_frame": {"file": "frames/C01.png"}},
                ]
            }
            v = {"id": "T1", "archetype": "before_disaster", "file": "thumbnails/bg_T1.png"}
            with (
                mock.patch("vidlib.common.probe", return_value={"duration": 30.0}),
                mock.patch.object(thumbs, "_frame_at", return_value=fake_img),
            ):
                im, src = thumbs.background(d, sb, v, (1080, 1920), {}, lambda _: None)
            self.assertEqual(im.size, (1080, 1920))
            self.assertTrue(src.startswith("final "), f"expected final.mp4 frame source, got {src}")


if __name__ == "__main__":
    unittest.main()
