"""Unit tests for PHẦN C4: chapter pill HUD, color switch at answer_shot, and leak check."""

import unittest

from PIL import Image

from vidlib.qa.checks.question_arc import check_question_arc
from vidlib.render import hud


class TestC4ChapterPill(unittest.TestCase):
    def _sample_sb(self, leak=False):
        return {
            "chapter_pill": True,
            "question_arc": {
                "question": "Why do runners get side stitches?",
                "wrong_guess": "Low oxygen cramps",
                "micro": [
                    {"shot": "C02", "closes": "Myth", "opens": "Then why riders too?"},
                    {"shot": "C03", "closes": "Bounce", "opens": "What rubs inside?"},
                ],
                "answer_shot": "C04",
                "answer_keywords": ["peritoneum"],
                "bonus": "Slow exhales stop the rubbing fast.",
            },
            "story_hud": {
                "kind": "chapter",
                "style": "pill",
                "steps": [
                    {"shot": "C01", "text": "THE STITCH"},
                    {"shot": "C02", "text": "PERITONEUM RUB" if leak else "THE MYTH"},
                    {"shot": "C03", "text": "THE BOUNCE"},
                    {"shot": "C04", "text": "THE REAL CAUSE"},
                ],
            },
            "shots": [
                {"id": "C01", "vo": "Why do runners get side stitches?", "target_sec": 2.0},
                {"id": "C02", "vo": "Everyone blames cramps.", "target_sec": 4.0},
                {"id": "C03", "vo": "Even riders feel it.", "target_sec": 4.0},
                {"id": "C04", "vo": "Turns out the peritoneum rubs.", "target_sec": 3.0},
                {"id": "C05", "vo": "Slow your breath to stop it.", "target_sec": 2.0},
            ],
        }

    def test_pill_interpolates_steps_and_flips_accent_at_answer_shot(self):
        sb = self._sample_sb()
        tl = {"segments": [{"sid": s["id"], "start_f": i * 60, "n": 60} for i, s in enumerate(sb["shots"])]}
        h1 = hud.interpolate_story_hud(sb, tl, sb["shots"][0], tl["segments"][0])
        h4 = hud.interpolate_story_hud(sb, tl, sb["shots"][3], tl["segments"][3])
        self.assertEqual(h1["text"], "THE STITCH")
        self.assertEqual(h1["border_color"], "#9FB4FF")
        self.assertFalse(h1["is_answer"])
        self.assertEqual(h4["text"], "THE REAL CAUSE")
        self.assertEqual(h4["border_color"], "#F2A33A")
        self.assertTrue(h4["is_answer"])

        # Tắt cờ chapter_pill → trả về None (không đổi baseline cũ)
        sb["chapter_pill"] = False
        self.assertIsNone(hud.interpolate_story_hud(sb, tl, sb["shots"][0], tl["segments"][0]))

    def test_draw_chapter_pill_renders_in_zone_a(self):
        base = Image.new("RGBA", (1080, 1920), (15, 18, 25, 255))
        out = hud.draw_chapter_pill_rgba(base, "THE MYTH", frame_in_step=6, is_answer=False)
        self.assertEqual(out.size, (1080, 1920))
        # Vùng Zone A (y 260..310) có điểm ảnh đổi màu so với nền gốc
        diff_px = sum(1 for x in range(340, 740, 4) if out.getpixel((x, 285)) != base.getpixel((x, 285)))
        self.assertGreater(diff_px, 20)

    def test_question_arc_blocks_answer_leak_in_chapter_steps(self):
        chk_ok = check_question_arc(self._sample_sb(leak=False))
        self.assertTrue(chk_ok.ok, chk_ok.value)
        chk_leak = check_question_arc(self._sample_sb(leak=True))
        self.assertFalse(chk_leak.ok)
        self.assertIn("story_hud.steps", chk_leak.value)


if __name__ == "__main__":
    unittest.main()
