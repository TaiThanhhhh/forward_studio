"""Bìa chỉ dựng lại khi đầu vào đổi (hoặc file bìa bị mất)."""

import os
import tempfile
import unittest
from unittest import mock

from vidlib.pipeline.stages.render import RenderStages
from vidlib.pipeline.run import Run


class _Run(RenderStages):
    fresh, mark = Run.fresh, Run.mark

    def __init__(self, proj):
        self.proj, self.csb, self.trims, self.state = proj, {}, {}, {}
        self.state_path, self.key, self.force = os.path.join(proj, "work", "state.json"), "a", False

    def p(self, *a):
        return os.path.join(self.proj, *a)

    def forced(self, _stage):
        return self.force

    def head(self, *_a):
        pass

    def ingested(self, _sid):
        return None

    def render_inputs_fp(self):
        return self.key


class CoversReuseTest(unittest.TestCase):
    def test_rebuilt_only_when_needed(self):
        with tempfile.TemporaryDirectory(dir=os.getcwd()) as proj:
            for d in ("work", "thumbnails"):
                os.makedirs(os.path.join(proj, d))
            sheet, cover = (os.path.join(proj, "thumbnails", f) for f in ("contact-sheet.png", "A_9x16.png"))

            def make(*_a):
                for f in (sheet, cover):
                    with open(f, "wb") as fh:
                        fh.write(b"x" * 2048)
                return [{"id": "A", "files": [os.path.join("thumbnails", "A_9x16.png")]}], sheet

            r = _Run(proj)
            with mock.patch("vidlib.pipeline.stages.render.thumbs.make_all", side_effect=make) as m:
                r.s_thumbnails()
                r.s_thumbnails()
                self.assertEqual((m.call_count, r.thumbs[0]["id"]), (1, "A"))      # không đổi gì → dùng lại
                r.key = "b"
                r.s_thumbnails()
                self.assertEqual(m.call_count, 2)                                  # storyboard/mã đổi
                os.remove(cover)
                r.s_thumbnails()
                self.assertEqual(m.call_count, 3)                                  # mất file
                r.force = True
                r.s_thumbnails()
                self.assertEqual(m.call_count, 4)                                  # --from/--only thumbnails


if __name__ == "__main__":
    unittest.main()
