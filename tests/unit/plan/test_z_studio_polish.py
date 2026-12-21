"""Unit tests cho PHẦN Z — Hoàn thiện kiểu studio: giọng (Z1), âm thanh không gian (Z2), LUT (Z3), siêu mẫu (Z4)."""

import os
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

from vidlib.audio import sound_space, vo
from vidlib.core.wav import write_wav
from vidlib.render import grade_lut, supersample


class TestPartZStudioPolish(unittest.TestCase):
    def test_z1_pronunciation_and_voice_chain_ffmpeg(self):
        out_txt = vo.apply_pronunciation("CO2 reaches 4000 ppm in the ISS near alveoli at 37 °C.")
        self.assertIn("C O two", out_txt)
        self.assertIn("parts per million", out_txt)
        self.assertIn("al-VEE-oh-ly", out_txt)
        self.assertIn("degrees Celsius", out_txt)

        # Kiểm phát âm với mock whisper (lệch từ → VÀNG)
        chk_ok = vo.check_pronunciation_whisper(
            "dummy.wav", "Carbon dioxide climbs around the astronaut",
            transcribe_fn=lambda _p: "carbon dioxide climbs around the astronaut",
        )
        self.assertTrue(chk_ok.ok)
        chk_bad = vo.check_pronunciation_whisper(
            "dummy.wav", "Leidenfrost trigeminal peritoneum alveoli",
            transcribe_fn=lambda _p: "apple banana orange",
        )
        self.assertFalse(chk_bad.ok)
        self.assertEqual(chk_bad.severity, "yellow")

        # Chạy thật ffmpeg voice_chain trên 1.2 giây sóng giọng tổng hợp
        sr = 48000
        t = np.arange(int(sr * 1.2), dtype=np.float32) / sr
        sig = (0.35 * np.sin(2 * np.pi * 220 * t) + 0.12 * np.sin(2 * np.pi * 3200 * t)
               + 0.08 * np.sin(2 * np.pi * 40 * t)).astype(np.float32)
        with tempfile.TemporaryDirectory() as tmp:
            w_in = os.path.join(tmp, "raw.wav")
            w_out = os.path.join(tmp, "proc.wav")
            write_wav(w_in, np.stack([sig, sig], 1), sr)
            rep = vo.apply_voice_chain_wav(w_in, w_out)
            self.assertTrue(os.path.isfile(w_out))
            self.assertIsNotNone(rep["before_lufs"])
            self.assertIsNotNone(rep["after_lufs"])
            self.assertIn("highpass=f=80", rep["filter"])

    def test_z2_panning_reverb_room_tone_and_jl_cuts(self):
        sr = 48000
        mono = np.zeros(4800, dtype=np.float32)
        mono[100:200] = 0.8
        left = sound_space.pan_stereo(mono, x_norm=-0.8)
        right = sound_space.pan_stereo(mono, x_norm=0.8)
        self.assertGreater(float(np.abs(left[:, 0]).sum()), float(np.abs(left[:, 1]).sum()))
        self.assertGreater(float(np.abs(right[:, 1]).sum()), float(np.abs(right[:, 0]).sum()))

        rev = sound_space.apply_shell_reverb(left, sr, shell="interior")
        dry = sound_space.apply_shell_reverb(left, sr, shell="outdoor")
        # interior có đuôi vang sau sample 1200, outdoor khô không có
        self.assertGreater(float(np.abs(rev[1200:]).sum()), float(np.abs(dry[1200:]).sum()))

        rt = sound_space.generate_room_tone(0.5, sr, shell="inside_body", seed=7)
        self.assertEqual(rt.shape, (24000, 2))
        self.assertGreater(float(np.abs(rt).max()), 0.0)

        sb_shots = [
            {"id": "C01", "location": "kitchen", "transition_in": "cut"},
            {"id": "C02", "location": "lab", "transition_in": "cut"},
            {"id": "C03", "location": "lab", "role": "twist", "transition_in": "tape_stop"},
            {"id": "C04", "location": "lab", "transition_in": "morph_cut"},
        ]
        jls = sound_space.plan_jl_cuts(sb_shots, fps=30)
        targets = [x["to_shot"] for x in jls]
        self.assertIn("C02", targets)
        self.assertIn("C04", targets)
        self.assertNotIn("C03", targets)

    def test_z3_cube_lut_dither_and_grade_jump(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "night.cube")
            grade_lut.write_cube_lut(p, mode="night_stage", size=17)
            with open(p, encoding="utf-8") as fh:
                txt = fh.read()
            self.assertIn("LUT_3D_SIZE 17", txt)

        im = Image.new("RGB", (180, 320), (30, 38, 52))
        graded = grade_lut.apply_lut_image(im, mode="night_stage", dither=True, seed=3)
        self.assertEqual(graded.size, im.size)
        self.assertGreater(float(np.abs(np.asarray(graded, float) - np.asarray(im, float)).mean()), 0.5)

        csb = {"shots": [
            {"id": "C01", "location": "lab"},
            {"id": "C02", "location": "lab"},
        ]}
        chk_ok = grade_lut.check_grade_jump({"C01": im, "C02": graded}, csb=csb)
        self.assertTrue(chk_ok.ok)
        bright_jump = Image.new("RGB", (180, 320), (220, 120, 40))
        chk_bad = grade_lut.check_grade_jump({"C01": im, "C02": bright_jump}, csb=csb)
        self.assertFalse(chk_bad.ok)
        self.assertEqual(chk_bad.severity, "yellow")

    def test_z4_supersample_budget_lanczos_and_edge_alias(self):
        hook = {"id": "C01", "code": {"scene": "stage", "params": {}}}
        diag = {"id": "C02", "code": {"scene": "process", "params": {}}}
        plain = {"id": "C03", "code": {"scene": "stage", "params": {}}}
        self.assertTrue(supersample.should_supersample(hook, idx=0, budget_exceeded=True))
        self.assertTrue(supersample.should_supersample(diag, idx=1, budget_exceeded=False))
        self.assertFalse(supersample.should_supersample(diag, idx=1, budget_exceeded=True))
        self.assertFalse(supersample.should_supersample(plain, idx=2, budget_exceeded=False))

        self.assertEqual(supersample.supersample_dims(1080, 1920), (1620, 2880))
        hi = Image.new("RGB", (540, 540), (12, 16, 24))
        ImageDraw.Draw(hi).line([(40, 40), (500, 480)], fill=(242, 244, 248), width=6)
        lo = supersample.downscale_lanczos(hi, (360, 360))
        chk = supersample.check_edge_alias([lo])
        self.assertEqual(chk.id, "edge_alias")
        self.assertIsInstance(chk.ok, bool)


if __name__ == "__main__":
    unittest.main()
