"""Unit test cho PHẦN K4 & K5: kiểm frontmatter toàn bộ .agents/skills và thử từng nhánh hook."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import agent_hook
from vidlib.common import ROOT

EXPECTED_SKILLS = (
    "black-lab-toon",
    "blender-film",
    "config-rules",
    "html-engine",
    "niche-research",
    "plan-rules",
    "ponytail",
    "publish-safety",
    "qa-rules",
    "season-theme",
    "story-film",
    "three-engine",
)


class TestK4SkillsAndK5Hooks(unittest.TestCase):
    def test_all_skills_have_valid_frontmatter_and_line_limit(self):
        base = os.path.join(ROOT, ".agents", "skills")
        for name in EXPECTED_SKILLS:
            p = os.path.join(base, name, "SKILL.md")
            self.assertTrue(os.path.isfile(p), f"Thiếu skill {name}")
            with open(p, encoding="utf-8") as fh:
                txt = fh.read()
            lines = txt.splitlines()
            self.assertTrue(txt.startswith("---\n"), f"{name}: thiếu frontmatter YAML")
            self.assertIn(f"name: {name}", txt)
            self.assertIn("description:", txt)
            self.assertLessEqual(len(lines), 300, f"{name}: {len(lines)} dòng > 300")

    def test_hook_before_denies_secrets_push_main_and_live_upload(self):
        self.assertEqual(
            agent_hook.check_before({"tool_name": "write_file", "tool_input": {"file_path": ".env"}})["decision"],
            "deny",
        )
        self.assertEqual(
            agent_hook.check_before(
                {"toolName": "edit_file", "toolInput": {"Path": "config/yt_client_secret.json"}}
            )["decision"],
            "deny",
        )
        self.assertEqual(
            agent_hook.check_before(
                {"tool_name": "replace", "tool_input": {"file_path": "config/yt_token.json"}}
            )["decision"],
            "deny",
        )
        self.assertEqual(
            agent_hook.check_before(
                {"tool_name": "run_shell_command", "tool_input": {"command": "git push origin main"}}
            )["decision"],
            "deny",
        )
        self.assertEqual(
            agent_hook.check_before(
                {"toolName": "run_command", "toolInput": {"CommandLine": "python studio.py upload-yt demo"}}
            )["decision"],
            "deny",
        )
        # Các thao tác an toàn vẫn được cho phép
        self.assertEqual(
            agent_hook.check_before(
                {"toolName": "run_command", "toolInput": {"CommandLine": "python studio.py upload-yt demo --dry-run"}}
            )["decision"],
            "allow",
        )
        self.assertEqual(
            agent_hook.check_before(
                {"tool_name": "run_shell_command", "tool_input": {"command": "git push origin feat/season-niche-geo"}}
            )["decision"],
            "allow",
        )

    def test_hook_cli_before_and_after_ruff_fix(self):
        # Thử chạy thật qua CLI stdin/stdout cho before (deny)
        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "agent_hook.py"), "before"],
            input=json.dumps({"tool_name": "write_file", "tool_input": {"file_path": ".env.local"}}),
            text=True,
            capture_output=True,
            cwd=ROOT,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["decision"], "deny")

        # Thử chạy thật after: file .py có import thừa được ruff --fix dọn sạch
        with tempfile.TemporaryDirectory() as tmp:
            py_f = os.path.join(tmp, "sample.py")
            with open(py_f, "w", encoding="utf-8") as fh:
                fh.write("import os\n\nx = 1\n")
            proc2 = subprocess.run(
                [sys.executable, os.path.join(ROOT, "scripts", "agent_hook.py"), "after"],
                input=json.dumps({"tool_name": "write_file", "tool_input": {"file_path": py_f}}),
                text=True,
                capture_output=True,
                cwd=ROOT,
            )
            self.assertEqual(proc2.returncode, 0)
            self.assertEqual(json.loads(proc2.stdout)["decision"], "allow")
            with open(py_f, encoding="utf-8") as fh:
                fixed = fh.read()
            self.assertNotIn("import os", fixed)

    def test_hook_blocks_shell_bypasses(self):
        def dec(cmd, branch="feat/x"):
            with mock.patch.object(agent_hook, "_current_branch", return_value=branch):
                return agent_hook.check_before({"tool_input": {"command": cmd}})["decision"]

        for cmd in (
            "git push origin HEAD:main", "git push origin +feat/x:refs/heads/main", "git push --all origin",
            "git -c a=b push origin main", "git switch main && git merge feat/x", "git checkout main; git push",
            "python studio.py upload-yt x; echo --dry-run", "python studio.py tiktok-post x && ls --dry-run",
            "echo x > config/yt_token.json", "cp a.json config/yt_client_secret.json", "echo K=1 >> .env",
            "Set-Content -Path .env -Value x", "rm -rf .agents", "Remove-Item -Recurse .gemini", "rm -rf ./.claude/",
        ):
            self.assertEqual(dec(cmd), "deny", cmd)
        for cmd in ("git push", "git push origin HEAD", "git merge feat/x"):
            self.assertEqual(dec(cmd, "main"), "deny", cmd)
            self.assertEqual(dec(cmd, "feat/x"), "allow", cmd)
        for cmd in (
            "git push -u origin feat/main-menu", "git switch -c feat/y main", "git merge --abort",
            "grep upload-yt studio.py",
            "python studio.py upload-yt x --dry-run", "python studio.py upload-yt --auth", "cat .agents/hooks.json",
            "rm -f .claude/skills/tmp/x.md", "git checkout main -- docs/a.md && git push origin feat/x",
        ):
            self.assertEqual(dec(cmd), "allow", cmd)

    def test_hook_claude_output_format(self):
        def run(payload):
            return subprocess.run(
                [sys.executable, os.path.join(ROOT, "scripts", "agent_hook.py"), "before", "--claude"],
                input=json.dumps(payload).encode(), capture_output=True, cwd=ROOT).stdout.decode("utf-8")

        out = json.loads(run({"tool_name": "Write", "tool_input": {"file_path": ".env"}}))["hookSpecificOutput"]
        self.assertEqual((out["hookEventName"], out["permissionDecision"]), ("PreToolUse", "deny"))
        self.assertTrue(out["permissionDecisionReason"])
        self.assertEqual(run({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "")

    def test_claude_skill_pointers_match_source(self):
        for name in EXPECTED_SKILLS:
            heads = []
            for base in (".agents", ".claude"):
                with open(os.path.join(ROOT, base, "skills", name, "SKILL.md"), encoding="utf-8") as fh:
                    heads.append(fh.read().split("\n---\n")[0])
            self.assertEqual(heads[0], heads[1], f"{name}: phần đầu .claude/skills lệch .agents/skills")

    def test_hook_configs_are_valid_json(self):
        for rel in (os.path.join(".gemini", "settings.json"), os.path.join(".agents", "hooks.json"),
                    os.path.join(".claude", "settings.json")):
            p = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(p))
            with open(p, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertIsInstance(data, dict)


if __name__ == "__main__":
    unittest.main()
