"""Hook an toàn và tự lint dùng chung cho Gemini CLI (.gemini/settings.json) và Antigravity (.agents/hooks.json).

Cách gọi từ cấu hình hook:
    python scripts/agent_hook.py before
    python scripts/agent_hook.py after

Nhận JSON payload qua stdin (hỗ trợ cả snake_case của Gemini CLI và camelCase của Antigravity):
- before: chặn (trả {"decision": "deny", "reason": "..."}) khi:
    1. Ghi/sửa file bí mật (.env*, *client_secret*.json, config/yt_token.json).
    2. Chạy `git push` lên nhánh `main` (hoặc push không rõ đích khi đang ở `main`).
    3. Chạy lệnh ghi YouTube/TikTok (upload-yt, retitle-yt, comment-yt, tiktok-post) thiếu `--dry-run`.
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


def _is_push_to_main(cmd):
    s = str(cmd or "").strip()
    if not re.search(r"\bgit\s+push\b", s, re.I):
        return False
    if re.search(r"\bgit\s+push\b[^\n;|&]*\bmain\b", s, re.I):
        return True
    if re.search(r":main\b", s, re.I):
        return True
    return False


def _is_unsafe_upload(cmd):
    s = str(cmd or "").strip()
    if not s:
        return False
    hit = next((c for c in WRITE_UPLOAD_CMDS if re.search(rf"\b{re.escape(c)}\b", s)), None)
    if not hit:
        return False
    # Các cờ chỉ đọc / xác thực không ghi nội dung công khai
    if hit == "upload-yt" and re.search(r"--auth\b", s):
        return False
    if hit == "tiktok-post" and re.search(r"--status\b", s):
        return False
    return not bool(re.search(r"--dry-run\b", s))


def check_before(payload):
    """Trả dict quyết định: {"decision": "allow"} hoặc {"decision": "deny", "reason": "..."}."""
    _tool, path, cmd = _extract_fields(payload)
    if _is_secret_path(path):
        return {"decision": "deny", "reason": f"Chặn sửa file bí mật/token: {path}"}
    if cmd:
        if _is_push_to_main(cmd):
            return {"decision": "deny", "reason": "Chặn `git push` lên nhánh main (chỉ đẩy nhánh tính năng)."}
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


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv[0] if argv else "before"
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
    except ValueError:
        payload = {}
    res = check_before(payload) if mode == "before" else run_after(payload)
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
