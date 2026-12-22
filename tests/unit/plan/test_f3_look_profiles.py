"""PHẦN F3 — cờ theo look + Z2/Z3/Z4 được nối thật vào render (cờ bật phải đổi đầu ra, cờ tắt không đổi gì)."""
import copy
import os
import re
import tempfile
import unittest
from unittest import mock

import numpy as np

from vidlib import codeshot
from vidlib.audio import sound_space, stems
from vidlib.core.common import ROOT, load_json
from vidlib.plan import look_profiles, storyboard
from vidlib.render import budget, grade_lut


def _sb(style, **extra):
    shot = {"id": "C01", "vo": "Water boils.", "beat": "hook", "target_sec": 2,
            "code": {"engine": "html", "scene": "scene", "params": {"actors": [{"icon": "cup", "x": 0.9, "y": 0.5}],
                                                                    "backdrop": {"kind": "kitchen"}}}}
    second = copy.deepcopy(shot) | {"id": "C02"}
    return {"topic": "t", "title": "t", "language": "en", "style": style, "shots": [shot, second], **extra}


class TestLookProfiles(unittest.TestCase):
    def test_profile_fills_missing_flags_and_storyboard_wins(self):
        out = storyboard.normalize(_sb("detail-dark", unified_grade=False))
        self.assertTrue(out["story_film"] and out["voice_chain"] and out["chapter_pill"])
        self.assertFalse(out["unified_grade"])                                    # cờ riêng của storyboard thắng

    def test_baseline_look_and_unknown_look_get_nothing(self):
        for style in ("cinema3d-night", "plate-night", "auto"):
            sb = {"style": style}
            self.assertEqual(look_profiles.apply(sb), [])
            self.assertEqual(sb, {"style": style})

    def test_every_profile_flag_is_known_and_read_by_production_code(self):
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {})
        src = ""
        for top in ("vidlib", "engines"):
            for dp, dn, fns in os.walk(os.path.join(ROOT, top)):
                dn[:] = [d for d in dn if d not in ("node_modules", "__pycache__")]  # bỏ thư viện ngoài
                if os.sep + "qa" in dp:
                    continue
                for fn in fns:
                    if fn.endswith((".py", ".js")) and fn != "look_profiles.py":
                        with open(os.path.join(dp, fn), encoding="utf-8") as fh:
                            src += fh.read()
        for style in look_profiles.profiles():
            flags = look_profiles.flags_for(style)
            self.assertTrue(os.path.exists(os.path.join(ROOT, "styles", f"{style}.json")), style)
            for flag in flags:
                self.assertIn(flag, ms, f"{style}: cờ lạ {flag}")
                self.assertTrue(re.search(rf"[\"']{flag}[\"']|\.{flag}\b", src), f"{style}: không code nào đọc cờ {flag}")


class TestStableInputs(unittest.TestCase):
    def test_no_random_hash_seeds(self):
        """`hash(str)` đổi mỗi lần chạy → cùng storyboard ra hình khác; phải dùng crc32/sha."""
        for rel in ("plan/diegetic.py", "plan/season.py"):
            with open(os.path.join(ROOT, "vidlib", *rel.split("/")), encoding="utf-8") as fh:
                self.assertNotRegex(fh.read(), r"[^\w.]hash\(", rel)

    def test_title_number_is_not_proven_by_coordinates(self):
        from vidlib.qa import policy  # noqa: PLC0415
        sb = {"shots": [{"vo": "It is hot.", "code": {"params": {"at": [0, 46, 0]}}}], "claims": []}
        self.assertNotIn(46.0, policy._spoken_nums(sb))


class TestStudioPolishWired(unittest.TestCase):
    def test_z3_grade_follows_flag_order(self):
        self.assertTrue(grade_lut.enabled({}, {"unified_grade": True}))
        self.assertFalse(grade_lut.enabled({"unified_grade": False}, {"unified_grade": True}))
        with open(os.path.join(ROOT, "vidlib", "render", "composer.py"), encoding="utf-8") as fh:
            self.assertIn("grade_lut.enabled(sb)", fh.read())

    def test_z4_supersample_reaches_the_job_only_when_on(self):
        with tempfile.TemporaryDirectory() as proj:
            sb = storyboard.normalize(_sb("cinema3d-night"))
            jobs = {}
            for on in (False, True):
                sb["supersample_text"] = on
                for sh in sb["shots"]:
                    jobs[on, sh["id"]] = load_json(codeshot.job_for(proj, sb, sh, 30, "cinema3d-night"), {})
            self.assertNotIn("supersample", jobs[False, "C01"])
            self.assertEqual(jobs[True, "C01"]["supersample"], 1.5)               # hook luôn siêu mẫu
            self.assertNotIn("supersample", jobs[True, "C02"])                    # cảnh minh hoạ thường: không tốn thêm
        b = budget.Budget(cfg={"max_sec_per_video_sec": 1})
        b.applied = ["pathtrace_off"]
        job = {"shot": "C05", "supersample": 1.5}
        self.assertIn("supersample", b.apply(job))
        self.assertNotIn("supersample", job)

    def test_z2_sound_space_changes_the_sfx_stem_only_when_on(self):
        tl = {"duration": 2.0, "segments": [{"sid": "C01", "start_f": 0, "n": 30}, {"sid": "C02", "start_f": 30, "n": 30}]}
        beep = np.stack([np.sin(np.linspace(0, 300, 4800))] * 2, 1).astype(np.float32) * 0.3
        got = {}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(stems.sfxlib, "load", return_value=beep), \
                mock.patch.object(stems, "write_wav", lambda p, a, sr: got.__setitem__(os.path.basename(p), a.copy())):
            for on in (False, True):
                sb = {**_sb("cinema3d-night"), "sound_space": on}
                stems.build_stems(d, sb, tl, None, [(0.2, "pop")], None, d)
                got[on] = got.pop("sfx.wav")
        self.assertAlmostEqual(float(np.abs(got[False][:, 0] - got[False][:, 1]).max()), 0.0)
        seg = got[True][9600:14400]
        self.assertGreater(np.abs(seg[:, 1]).mean(), np.abs(seg[:, 0]).mean() * 1.5)   # vật bên phải → nghe bên phải
        self.assertGreater(float(np.abs(got[True][-6000:]).max()), 0.0)                 # room tone chạy nền
        self.assertLess(float(np.abs(got[True][-6000:]).max()), 0.05)

    def test_z2_shell_follows_the_place(self):
        def shell(**p):
            return sound_space.shell_of({"code": {"params": p}})
        got = [shell(backdrop={"kind": "kitchen"}), shell(set="track"), shell(set="street"), shell(inside_view=True)]
        self.assertEqual(got, ["interior", "outdoor", "street", "inside_body"])


if __name__ == "__main__":
    unittest.main()
