"""PHẦN M5 — luật màu cố định toàn kênh cho look tối giản (`config/color_rules.json`).

Một video: tối đa 1 màu nhấn + 2 màu ý nghĩa; mọi thứ khác trắng/xám. Lint đọc màu khai trong storyboard (token hoặc mã
hex) ngay lúc soạn, trước khi dựng; `vidlib/qa/checks/minimal.py` đo lại trên khung đã dựng.
"""

import os
import re

from ..core.common import CONFIG_DIR, load_json

CFG_PATH = os.path.join(CONFIG_DIR, "color_rules.json")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_COLOR_KEYS = {"color", "accent", "text_color"}


def rules():
    return load_json(CFG_PATH, {}) or {}


def applies(sb):
    return str((sb or {}).get("style_resolved") or (sb or {}).get("style") or "") in (rules().get("looks") or [])


def identity_colors(sb):
    """Look này dùng màu để GỌI TÊN vật (đường 45° luôn xanh, 38° luôn cam) → màu nhấn có mặt từ đầu, không chờ đáp án."""
    return applies(sb) and rules().get("identity_from_start") is True


def _lab(hex_color):
    rgb = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    xyz = (
        (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047,
        0.2126 * r + 0.7152 * g + 0.0722 * b,
        (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883,
    )
    x, y, z = [v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116 for v in xyz]
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def classify(color, cfg=None):
    """Tên vai trò của một màu: 'accent' | 'mean_a' | 'mean_b' | 'neutral' | None (màu ngoài luật)."""
    cfg = cfg or rules()
    c = str(color or "").strip()
    c = (cfg.get("aliases") or {}).get(c, c)
    if not c or c in (cfg.get("neutral_tokens") or []):
        return "neutral"
    named = {(cfg.get("accent") or {}).get("token", "accent"): (cfg.get("accent") or {}).get("hex")}
    named.update({k: v.get("hex") for k, v in (cfg.get("meaning") or {}).items()})
    if c in named:
        return c
    if not HEX.match(c):
        return None
    for k, h in named.items():
        if h and h.lower() == c.lower():
            return k
    _l, a, b = _lab(c)
    return "neutral" if (a * a + b * b) ** 0.5 <= float(cfg.get("neutral_chroma_max", 22)) else None


def used(shot):
    """[(đường dẫn, màu)] khai trong tham số 3D/html của shot."""
    out = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in _COLOR_KEYS and isinstance(v, str):
                    out.append((f"{path}.{k}", v))
                elif isinstance(v, (dict, list)) and k not in ("color_plan", "inside_colors", "halo", "floor"):
                    walk(v, f"{path}.{k}" if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{v.get('id') or i}]" if isinstance(v, dict) else f"{path}[{i}]")

    walk((shot.get("code") or {}).get("params") or {}, "")
    return out


def lint(sb):
    """ĐỎ khi dùng màu ngoài luật hoặc quá số màu cho phép trong một shot."""
    if not applies(sb):
        return []
    cfg, out = rules(), []
    for s in sb.get("shots") or []:
        if not isinstance(s, dict):
            continue
        roles, sid = set(), s.get("id", "?")
        for path, c in used(s):
            role = classify(c, cfg)
            if role is None:
                out.append(
                    {
                        "level": "error",
                        "where": sid,
                        "msg": f"[M5] {path} = '{c}' không có trong config/color_rules.json — "
                        "dùng accent, mean_a, mean_b hoặc màu trắng/xám.",
                    }
                )
            elif role != "neutral":
                roles.add(role)
        meaning = roles - {(cfg.get("accent") or {}).get("token", "accent")}
        if len(meaning) > int(cfg.get("max_meaning", 2)):
            out.append(
                {
                    "level": "error",
                    "where": sid,
                    "msg": f"[M5] {len(meaning)} màu ý nghĩa trong một shot (tối đa {cfg.get('max_meaning', 2)}).",
                }
            )
    return out
