"""Cử chỉ bị nhịp sau cắt ngang phải tan dần (không giật đầu một khung); khung đen lúc GPU chưa kịp vẽ bị nhận ra."""

import base64
import io
import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

from PIL import Image

from vidlib.common import ROOT
from vidlib.render import coderender
from vidlib.render.coderender import all_black

JS = """
const { stateAt } = await import(process.argv[1]);
const keys = [{ f: 0, mood: 'doubt', act: 'glance_r' }, { f: 15, mood: 'focus' }];
console.log(JSON.stringify(Array.from({ length: 40 }, (_, f) => stateAt(keys, f, 30).act[1])));
"""


def jpg(color, noise=False):
    im = Image.effect_noise((1080, 1920), 90).convert("RGB") if noise else Image.new("RGB", (1080, 1920), color)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=92)
    return b.getvalue()


class TestReactBlend(unittest.TestCase):
    def test_interrupted_act_fades_out(self):
        url = "file:///" + os.path.join(ROOT, "engines", "three", "props", "react.js").replace("\\", "/")
        args = ["node", "--input-type=module", "-e", JS, url]
        out = subprocess.run(args, capture_output=True, text=True, check=True, encoding="utf-8")
        yaw = json.loads(out.stdout)
        self.assertLess(yaw[14], -0.4)                                       # đang liếc
        self.assertLess(max(abs(b - a) for a, b in zip(yaw, yaw[1:], strict=False)), 0.16)    # không khung nào nhảy
        self.assertEqual(yaw[30], 0)

    def test_black_frame_is_recognised(self):
        self.assertTrue(all_black(jpg((0, 0, 0))))
        self.assertFalse(all_black(jpg((40, 60, 90))))
        self.assertFalse(all_black(jpg(None, noise=True)))

    def test_lost_graphics_context_reopens_the_page(self):
        class Page:
            def __init__(self, color):
                self.url = "data:image/jpeg;base64," + base64.b64encode(jpg(color)).decode()

            def evaluate(self, js, args=None):
                return self.url if args else None

            def wait_for_timeout(self, ms):
                pass

            def close(self):
                pass

        def draw(*colors):
            pages = [(Page(c), "gl") for c in colors]
            with tempfile.TemporaryDirectory() as d, mock.patch.object(coderender, "_load", side_effect=pages) as load:
                coderender._draw(None, {"url": "x", "out": d, "frames": [0, 1, 2]}, 0.9, True)
                with open(os.path.join(d, "f0002.jpg"), "rb") as fh:
                    return load.call_count, all_black(fh.read())

        self.assertEqual(draw((0, 0, 0), (40, 60, 90)), (2, False))               # mất card: trang mới vẽ được hình
        self.assertEqual(draw((0, 0, 0), (0, 0, 0)), (2, True))                   # cảnh đen thật: chỉ mở lại một lần


if __name__ == "__main__":
    unittest.main()
