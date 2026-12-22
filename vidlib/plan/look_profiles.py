"""PHẦN F3 — cờ theo look: `config/look_profiles.json` khai bộ cờ mỗi look bật.

Áp một lần ở `storyboard.normalize`, ghi cờ vào chính storyboard đã chuẩn hoá nên mọi nơi đọc cờ (plan, render, âm thanh,
QA) thấy cùng một giá trị. Cờ ghi sẵn ở storyboard luôn thắng; look không có profile → không đổi gì.
"""
import os

from ..core.common import CONFIG_DIR, load_json

CFG_PATH = os.path.join(CONFIG_DIR, "look_profiles.json")


def profiles():
    return (load_json(CFG_PATH, {}) or {}).get("profiles") or {}


def flags_for(style):
    """Bộ cờ của một look (id style); không có → {}."""
    return {k: v for k, v in (profiles().get(str(style or "")) or {}).items() if not k.startswith("_")}


def with_auto_style(raw, sb, style, normalize):
    """`style: "auto"` chỉ biết look thật sau `styles.resolve` → chuẩn hoá lại một lần để cờ của look đó có hiệu lực."""
    if sb.get("style") != "auto" or not flags_for(style) or raw.get("style_resolved") == style:
        return sb
    return normalize({**raw, "style_resolved": style})


def apply(sb):
    """Điền cờ của look vào storyboard ở những khoá chưa ghi. Trả danh sách cờ đã điền."""
    style = sb.get("style")
    if style in (None, "", "auto"):
        style = sb.get("style_resolved")
    added = [k for k in flags_for(style) if k not in sb]
    for k, v in flags_for(style).items():
        sb.setdefault(k, v)
    return added
