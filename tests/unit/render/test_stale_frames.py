"""Khung hình cũ không được dùng lại khi job của shot đã đổi.

Lỗi 25/12/2026: job three không ghi `engine` nên không ai kiểm."""

import os
import tempfile
import unittest

from vidlib.common import save_json
from vidlib.render import coderender, codeshot


class StaleFramesTest(unittest.TestCase):
    def test_changed_job_means_frames_are_missing(self):
        with tempfile.TemporaryDirectory() as proj:
            d = codeshot.frames_dir(proj, "C01")
            os.makedirs(d)
            jp = os.path.join(codeshot.code_dir(proj, "C01"), "job.json")
            for extra in ({}, {"engine": "html"}):                  # job three không có trường engine, job html thì có
                job = {"scene": "stage", "frames": 2, "params": {"a": 1}, **extra}
                save_json(jp, job)
                for f in range(2):
                    open(os.path.join(d, f"f{f:04d}.jpg"), "wb").close()
                with open(os.path.join(d, "_job.hash"), "w", encoding="utf-8") as fh:
                    fh.write(coderender.job_hash(job))
                self.assertTrue(codeshot.have_all(proj, "C01", 2))
                save_json(jp, {**job, "params": {"a": 2}})
                self.assertFalse(codeshot.have_all(proj, "C01", 2))
            os.remove(os.path.join(d, "_job.hash"))
            self.assertFalse(codeshot.have_all(proj, "C01", 2))


if __name__ == "__main__":
    unittest.main()
