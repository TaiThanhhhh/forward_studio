"""PHẦN Y1/Y2/Y5 — Lớp truy cập cấu hình duy nhất có cache theo mtime và log cấu trúc 1 dòng.

Thay thế việc đọc lặp lại từ đĩa (`brand/motion_system.json`, `config/channel.json`, `styles/*.json`…)
ở nhiều module trong `vidlib/`. Cache tự vô hiệu hoá ngay khi `mtime_ns` hoặc kích thước file thay đổi.
"""

import json
import os
from typing import Any

ROOT: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_DIR: str = os.path.join(ROOT, "config")
BRAND_DIR: str = os.path.join(ROOT, "brand")
STYLES_DIR: str = os.path.join(ROOT, "styles")

_CACHE: dict[str, tuple[int, int, Any]] = {}


def load_cached_json(path: str, default: Any = None) -> Any:
    """Đọc JSON có cache theo `(mtime_ns, size)`; chỉ đọc lại đĩa khi file thực sự đổi."""
    ap = os.path.abspath(path)
    try:
        st = os.stat(ap)
    except OSError:
        return default
    sig = (st.st_mtime_ns, st.st_size)
    hit = _CACHE.get(ap)
    if hit is not None and hit[0] == sig[0] and hit[1] == sig[1]:
        return hit[2]
    try:
        with open(ap, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return default
    _CACHE[ap] = (sig[0], sig[1], data)
    return data


def clear_cache() -> None:
    """Xoá cache cấu hình (dùng trong test khi sửa file tạm)."""
    _CACHE.clear()


def motion_system() -> dict[str, Any]:
    """Đọc `brand/motion_system.json` (có cache theo mtime)."""
    val = load_cached_json(os.path.join(BRAND_DIR, "motion_system.json"), {})
    return val if isinstance(val, dict) else {}


def motion_flag(name: str, default: bool = False, sb: dict[str, Any] | None = None) -> bool:
    """Tra 1 cờ tính năng: ưu tiên storyboard nếu khai rõ, không thì lấy từ `brand/motion_system.json`."""
    if isinstance(sb, dict) and name in sb:
        return bool(sb.get(name))
    return bool(motion_system().get(name, default))


def channel_config() -> dict[str, Any]:
    """Đọc `config/channel.json` (có cache theo mtime)."""
    val = load_cached_json(os.path.join(CONFIG_DIR, "channel.json"), {})
    return val if isinstance(val, dict) else {}


def style_config(style_id: str) -> dict[str, Any]:
    """Đọc `styles/<style_id>.json` (có cache theo mtime)."""
    val = load_cached_json(os.path.join(STYLES_DIR, f"{style_id}.json"), {})
    return val if isinstance(val, dict) else {}


def format_log_event(event: str, **fields: Any) -> str:
    """PHẦN Y5 — Định dạng sự kiện log có cấu trúc 1 dòng (JSON gọn, không rò rỉ bí mật)."""
    from . import security  # noqa: PLC0415

    payload: dict[str, Any] = {"event": str(event)}
    for k, v in fields.items():
        payload[str(k)] = security.redact_secrets(v) if isinstance(v, str) else v
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
