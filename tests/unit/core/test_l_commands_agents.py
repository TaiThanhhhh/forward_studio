"""Unit tests cho PHẦN L — Lệnh tùy chỉnh Gemini (.gemini/commands/*.toml), subagent L2/L3 và /video bỏ Flow."""

import os
import tomllib
import unittest

from vidlib.common import ROOT


class TestPartLCommandsAndAgents(unittest.TestCase):
    def test_l1_seven_gemini_toml_commands_valid(self):
        cmd_dir = os.path.join(ROOT, ".gemini", "commands")
        expected = ("idea", "make", "direct", "review", "ship", "review-diff", "commit-pr")
        for name in expected:
            p = os.path.join(cmd_dir, f"{name}.toml")
            self.assertTrue(os.path.isfile(p), f"Thiếu lệnh {p}")
            with open(p, "rb") as fh:
                data = tomllib.load(fh)
            self.assertTrue(data.get("description"), f"{name}.toml thiếu description")
            self.assertTrue(data.get("prompt"), f"{name}.toml thiếu prompt")
            self.assertIn("{{args}}", data["prompt"], f"{name}.toml thiếu {{args}}")
        # /ship bắt buộc chỉ chạy --dry-run
        with open(os.path.join(cmd_dir, "ship.toml"), "rb") as fh:
            ship = tomllib.load(fh)["prompt"]
        self.assertIn("--dry-run", ship)

    def test_l1_claude_video_command_removed_flow_branch(self):
        p = os.path.join(ROOT, ".claude", "commands", "video.md")
        with open(p, encoding="utf-8") as fh:
            txt = fh.read()
        self.assertNotIn("waiting_clips", txt)
        self.assertNotIn("Veo 3.1", txt)
        self.assertIn("studio.py make", txt)
        self.assertIn("--dry-run", txt)

    def test_l2_l3_subagents_present_with_guardrails(self):
        ag_dir = os.path.join(ROOT, ".gemini", "agents")
        for name in ("director.md", "harsh-viewer.md", "fact-checker.md"):
            p = os.path.join(ag_dir, name)
            self.assertTrue(os.path.isfile(p), f"Thiếu subagent {p}")
        with open(os.path.join(ag_dir, "director.md"), encoding="utf-8") as fh:
            d_txt = fh.read()
        self.assertIn("max_turns:", d_txt)
        self.assertIn("tối đa 2 vòng", d_txt.lower())
        self.assertIn("studio.py learn", d_txt)
        with open(os.path.join(ag_dir, "fact-checker.md"), encoding="utf-8") as fh:
            fc_txt = fh.read()
        self.assertIn("gemini-2.5-flash", fc_txt)
        self.assertIn("Chỉ đọc", fc_txt)
        # Vẫn giữ nguyên bản .claude/agents/harsh-viewer.md cho Claude Code
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".claude", "agents", "harsh-viewer.md")))


if __name__ == "__main__":
    unittest.main()
