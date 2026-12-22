"""Hook an toàn và tự lint dùng chung cho Gemini CLI (.gemini/settings.json), Antigravity (.agents/hooks.json)
và Claude Code (.claude/settings.json, thêm cờ `--claude` để trả đúng định dạng PreToolUse/PostToolUse).

Cách gọi từ cấu hình hook:
    python scripts/agent_hook.py before
    python scripts/agent_hook.py after
    python scripts/agent_hook.py before --claude

Nhận JSON payload qua stdin (hỗ trợ cả snake_case của Gemini CLI và camelCase của Antigravity):
- before: chặn (trả {"decision": "deny", "reason": "..."}) khi:
    1. Ghi/sửa file bí mật (.env*, *client_secret*.json, config/yt_token.json) bằng công cụ sửa file hoặc bằng shell.
    2. Chạy `git push` lên nhánh `main` (hoặc push không rõ đích khi đang ở `main`), hoặc merge vào `main`.
    3. Chạy lệnh ghi YouTube/TikTok (upload-yt, retitle-yt, comment-yt, tiktok-post) thiếu `--dry-run` ở CHÍNH lệnh đó.
    4. Xoá thư mục cấu hình AI (.agents, .gemini, .claude).
- after: nếu vừa ghi/sửa file `.py`, chạy `python -m ruff check --fix <file>` và chỉ in lỗi còn lại.
"""

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_PATTERNS = (
    re.compile(r"(?:^|[\\/])\.env(?:\.[^\\/]*)?$", re.I),
    re.compile(r"client_secret[^\\/]*\.json$", re.I),
    re.compile(r"(?:^|[\\/])config[\\/]yt_token\.json$", re.I),
    re.compile(r"(?:^|[\\/])yt_token\.json$", re.I),
)

WRITE_UPLOAD_CMDS = ("upload-yt", "retitle-yt", "comment-yt", "tiktok-post")


def _extract_fields(payload):
    """Lấy (tool_name, file_path, command) từ payload bất kể snake_case hay camelCase."""
    if not isinstance(payload, dict):
        return "", "", ""
    tool = str(payload.get("tool_name") or payload.get("toolName") or payload.get("tool") or "").strip()
    inp = payload.get("tool_input") or payload.get("toolInput") or payload.get("input") or payload.get("args") or {}
    if not isinstance(inp, dict):
        inp = {}
    path = str(
        inp.get("file_path")
        or inp.get("filePath")
        or inp.get("Path")
        or inp.get("path")
        or inp.get("target_file")
        or ""
    ).strip()
    cmd = str(
        inp.get("command")
        or inp.get("CommandLine")
        or inp.get("cmd")
        or ""
    ).strip()
    return tool, path, cmd


def _is_secret_path(path):
    norm = str(path or "").replace("\\", "/").strip()
    if not norm:
        return False
    return any(rx.search(norm) for rx in SECRET_PATTERNS)


SEGMENT_SPLIT = re.compile(r"&&|\|\||[;|&\n]")
AI_DIR = r"(?:\.[\\/])?\.(?:agents|gemini|claude)(?=$|[\s\\/\"'])"
DELETE_CMD = re.compile(r"(?:^|\s)(?:rm|rmdir|rd|del|Remove-Item|ri)\s", re.I)
SHELL_WRITE = re.compile(
    r">>?\s*(?P<redir>[^\s;|&<>]+)|"
    r"(?:^|\s)(?:tee|cp|copy|mv|move|rm|del|Set-Content|Add-Content|Out-File|Copy-Item|Move-Item|Remove-Item)\s(?P<args>.*)",
    re.I,
)


def _segments(cmd):
    """Tách một dòng lệnh thành từng lệnh con, để cờ của lệnh này không che cho lệnh khác."""
    return [s.strip() for s in SEGMENT_SPLIT.split(str(cmd or "")) if s.strip()]


def _current_branch():
    try:
        r = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True, timeout=10)
        return (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _git_args(seg, verb):
    """Tham số sau `git … <verb>` trong một lệnh con, hoặc None nếu không phải lệnh đó."""
    m = re.search(rf"\bgit\b(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+{verb}\b(?P<rest>.*)", seg, re.I)
    return [a.strip("\"'") for a in m.group("rest").split()] if m else None


def _branch_after(seg, branch):
    """Nhánh đang đứng sau một lệnh switch/checkout (bỏ qua dạng khôi phục file)."""
    for verb in ("switch", "checkout"):
        args = _git_args(seg, verb)
        if args and "--" not in args:
            names = [a for a in args if not a.startswith("-")]
            if names:
                return names[0]
    return branch


def _targets_main(cmd, branch=None):
    """Lý do chặn nếu lệnh push lên `main` hoặc merge vào `main`, ngược lại chuỗi rỗng."""
    if not re.search(r"\bgit\b", str(cmd or "")):
        return ""
    cur = _current_branch() if branch is None else branch
    for seg in _segments(cmd):
        cur = _branch_after(seg, cur)
        args = _git_args(seg, "push")
        if args is not None and "--dry-run" not in args and "-n" not in args:
            if "--all" in args or "--mirror" in args:
                return "Chặn `git push --all/--mirror` (kéo theo nhánh main)."
            refs = [a for a in args if not a.startswith("-")][1:]
            dests = [r.lstrip("+").split(":")[-1].replace("refs/heads/", "") for r in refs] or ["HEAD"]
            if any(d == "main" or (d in ("HEAD", "@", "") and cur == "main") for d in dests):
                return "Chặn `git push` lên nhánh main (chỉ đẩy nhánh tính năng)."
        args = _git_args(seg, "merge")
        if args is not None and cur == "main" and not {"--abort", "--quit"} & set(args):
            return "Chặn merge vào main (chủ kênh tự merge)."
    return ""


def _is_unsafe_upload(cmd):
    """Có lệnh con nào ghi lên YouTube/TikTok mà bản thân nó không có `--dry-run` không."""
    for seg in _segments(cmd):
        hit = next((c for c in WRITE_UPLOAD_CMDS if re.search(rf"studio(?:\.py)?[\"']?\s+{re.escape(c)}\b", seg)), None)
        if not hit or re.search(r"--dry-run\b", seg):
            continue
        if hit == "upload-yt" and re.search(r"--auth\b", seg):       # chỉ đăng nhập, không ghi nội dung công khai
            continue
        if hit == "tiktok-post" and re.search(r"--status\b", seg):
            continue
        return True
    return False


def _shell_secret_path(cmd):
    """File bí mật bị ghi/chép/xoá bằng shell (chuyển hướng, cp, Set-Content…)."""
    for seg in re.split(r"&&|\|\||[;|\n]", str(cmd or "")):
        for m in SHELL_WRITE.finditer(seg):
            for tok in str(m.group("redir") or m.group("args") or "").split():
                if _is_secret_path(tok.strip("\"'")):
                    return tok.strip("\"'")
    return ""


def _deletes_ai_dir(cmd):
    return any(DELETE_CMD.search(" " + s) and re.search(r"(?:^|[\s\"'\\/])" + AI_DIR + r"[\\/]?[\"']?(?:\s|$)", s)
               for s in _segments(cmd))


def check_before(payload):
    """Trả dict quyết định: {"decision": "allow"} hoặc {"decision": "deny", "reason": "..."}."""
    _tool, path, cmd = _extract_fields(payload)
    if _is_secret_path(path):
        return {"decision": "deny", "reason": f"Chặn sửa file bí mật/token: {path}"}
    if cmd:
        why = _targets_main(cmd)
        if why:
            return {"decision": "deny", "reason": why}
        secret = _shell_secret_path(cmd)
        if secret:
            return {"decision": "deny", "reason": f"Chặn ghi/xoá file bí mật bằng shell: {secret}"}
        if _deletes_ai_dir(cmd):
            return {"decision": "deny", "reason": "Chặn xoá thư mục cấu hình AI (.agents, .gemini, .claude)."}
        if _is_unsafe_upload(cmd):
            return {
                "decision": "deny",
                "reason": "Chặn lệnh đăng/sửa YouTube hoặc TikTok thiếu `--dry-run` (đăng thật chủ kênh tự chạy).",
            }
    return {"decision": "allow"}


def run_after(payload):
    """Chạy `ruff check --fix` đúng file .py vừa ghi/sửa; chỉ in lỗi còn lại (nếu có)."""
    _tool, path, _cmd = _extract_fields(payload)
    if not path or not path.lower().endswith(".py"):
        return {"decision": "allow"}
    full = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return {"decision": "allow"}
    proc = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--fix", full],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        out = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        lines = [ln for ln in out.splitlines() if ln.strip()][:20]
        return {"decision": "allow", "systemMessage": "\n".join(lines)}
    return {"decision": "allow"}


def to_claude(res, mode):
    """Đổi kết quả sang định dạng hook của Claude Code; None = không có ý kiến (theo luồng xin quyền bình thường)."""
    if mode == "before":
        if res.get("decision") != "deny":
            return None
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": res.get("reason", "")}}
    msg = res.get("systemMessage")
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}} if msg else None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    claude = "--claude" in argv
    argv = [a for a in argv if a != "--claude"]
    mode = argv[0] if argv else "before"
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace").strip()
    try:
        payload = json.loads(raw) if raw else {}
    except ValueError:
        payload = {}
    res = check_before(payload) if mode == "before" else run_after(payload)
    if claude:
        res = to_claude(res, mode)
    if res is not None:
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
