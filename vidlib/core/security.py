"""PHẦN Y4 — Bảo mật & kiểm soát đầu vào ngoài (`vidlib/core/security.py`).

- `safe_subpath`: chuẩn hoá đường dẫn, chặn path traversal (`..`, ổ đĩa khác, symlink thoát thư mục cho phép).
- `validate_https_url`: chỉ cho phép HTTPS tới danh sách host tin cậy (B0 / API khoa học mở), chặn loopback/private.
- `safe_extract_zip`: giải nén zip có kiểm tra zip-slip, giới hạn số file, tổng dung lượng và đuôi file cho phép.
- `redact_secrets`: ẩn API key / Bearer token trước khi ghi log hay báo cáo.
- `harden_token_permissions`: thu hẹp quyền đọc file token (`config/yt_token.json`, `config/tiktok_token.json`) cho chủ máy.
"""

import os
import re
import subprocess
import urllib.parse
import zipfile
from collections.abc import Iterable

from .common import StudioError

DEFAULT_ALLOWED_HOSTS: frozenset[str] = frozenset({
    "api.polyhaven.com",
    "dl.polyhaven.org",
    "api.si.edu",
    "3d-api.si.edu",
    "api.sketchfab.com",
    "storage.googleapis.com",
    "api.meshy.ai",
    "assets.meshy.ai",
    "en.wikipedia.org",
    "www.wikidata.org",
    "www.ebi.ac.uk",
    "export.arxiv.org",
    "images-api.nasa.gov",
    "raw.githubusercontent.com",
    "cdn.jsdelivr.net",
})

_SECRET_PATTERNS = (
    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._\-+/=]{12,}"), r"\1[REDACTED]"),
    (re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b"), "[REDACTED_GOOGLE_KEY]"),
    (re.compile(r"\bsk-[A-Za-z0-9\-_]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"(?i)(api[_-]?key|token|secret)\s*[:=]\s*['\"]?[A-Za-z0-9._\-+/=]{10,}['\"]?"), r"\1=[REDACTED]"),
)

_BLOCKED_HOSTS = frozenset({"localhost", "127.0.0.1", "0.0.0.0", "::1", "169.254.169.254"})


def safe_subpath(base_dir: str, *parts: str) -> str:
    """Nối đường dẫn và bảo đảm đích nằm gọn bên trong `base_dir` (chống path traversal)."""
    base = os.path.realpath(os.path.abspath(base_dir))
    for p in parts:
        sp = str(p or "")
        if "\x00" in sp:
            raise StudioError("Đường dẫn chứa ký tự null không hợp lệ.")
    target = os.path.realpath(os.path.abspath(os.path.join(base, *[str(p) for p in parts])))
    if target != base and not target.startswith(base + os.sep):
        raise StudioError(f"Chặn đường dẫn vượt ra ngoài thư mục cho phép: {parts!r}")
    return target


def validate_https_url(url: str, allowed_hosts: Iterable[str] | None = None) -> str:
    """Chỉ chấp nhận URL HTTPS hợp lệ thuộc danh sách host cho phép (chặn http/file/loopback)."""
    raw = str(url or "").strip()
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme.lower() != "https":
        raise StudioError(f"Chỉ cho phép tải qua HTTPS, từ chối: {parsed.scheme or '(trống)'}")
    host = (parsed.hostname or "").lower()
    if not host or host in _BLOCKED_HOSTS or host.startswith(("10.", "192.168.", "127.")):
        raise StudioError(f"Host không được phép truy cập: {host or '(trống)'}")
    allow = frozenset(h.lower() for h in allowed_hosts) if allowed_hosts is not None else DEFAULT_ALLOWED_HOSTS
    if allow and host not in allow:
        raise StudioError(f"Host '{host}' không nằm trong danh sách tin cậy.")
    return raw


def safe_extract_zip(
    zip_path: str,
    dest_dir: str,
    *,
    max_files: int = 250,
    max_total_bytes: int = 120_000_000,
    allowed_exts: Iterable[str] | None = None,
) -> list[str]:
    """Giải nén zip an toàn: chặn zip-slip (`../`), giới hạn số file, tổng dung lượng & đuôi cho phép."""
    os.makedirs(dest_dir, exist_ok=True)
    exts = frozenset(e.lower() for e in allowed_exts) if allowed_exts else None
    extracted: list[str] = []
    total_bytes = 0

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = [i for i in zf.infolist() if not i.is_dir()]
        if len(infos) > int(max_files):
            raise StudioError(f"File zip vượt quá giới hạn {max_files} tệp ({len(infos)} tệp).")
        for info in infos:
            total_bytes += int(info.file_size)
            if total_bytes > int(max_total_bytes):
                raise StudioError(f"Tổng dung lượng giải nén vượt ngưỡng {max_total_bytes // 1_000_000} MB.")
            rel = info.filename.replace("\\", "/")
            if rel.startswith("/") or ".." in rel.split("/"):
                raise StudioError(f"Phát hiện zip-slip nguy hiểm trong tệp: {info.filename}")
            if exts is not None and os.path.splitext(rel)[1].lower() not in exts:
                continue
            out_p = safe_subpath(dest_dir, rel)
            os.makedirs(os.path.dirname(out_p), exist_ok=True)
            with zf.open(info, "r") as src, open(out_p, "wb") as dst:
                dst.write(src.read())
            extracted.append(out_p)
    return extracted


def redact_secrets(text: str) -> str:
    """Ẩn toàn bộ khoá API / token nhạy cảm trước khi ghi ra log hoặc báo cáo."""
    out = str(text or "")
    for pat, repl in _SECRET_PATTERNS:
        out = pat.sub(repl, out)
    for env_key in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "ELEVENLABS_API_KEY", "MESHY_API_KEY", "YOUTUBE_API_KEY"):
        val = os.environ.get(env_key, "").strip()
        if len(val) >= 8 and val in out:
            out = out.replace(val, f"[REDACTED_{env_key}]")
    return out


def harden_token_permissions(path: str) -> bool:
    """Thu hẹp quyền đọc file token nhạy cảm về chỉ chủ máy (chmod 0600 trên POSIX; icacls trên Windows)."""
    if not os.path.isfile(path):
        return False
    if os.name == "nt":
        user = os.environ.get("USERNAME", "")
        if not user:
            return False
        res = subprocess.run(
            ["icacls", path, "/inheritance:r", "/grant:r", f"{user}:(R,W)"],
            capture_output=True, text=True, check=False,
        )
        return res.returncode == 0
    os.chmod(path, 0o600)
    return True
