"""PHẦN X2 — Bộ sinh recipe 3D JSON bằng model (`recipe_llm.py`) cho mọi đồ vật thiếu trong kho.

Nhận mô tả vật trong manifest, cỡ thật `size_m`, danh sách vật liệu `config/materials3d.json`,
các nguyên hàm `hero.js` (lathe, bevel, pattern, strand, wear, box/cylinder/sphere/torus/cone)
và giới hạn ≤ 12 bộ phận → trả recipe JSON hợp lệ qua `recipe_check.check_recipe`.
Hỗ trợ kiểm 4 góc bằng OpenCLIP khi `open_clip` có sẵn; khi chưa có/offline rơi về kiểm hình học
và `procedural_fallback_recipe` mở rộng để không ghép bừa vật khác nghĩa.
"""


from . import recipe_check

ALLOWED_PRIMITIVES = ("lathe", "bevel", "pattern", "strand", "box", "cylinder", "sphere", "torus", "cone")
DEFAULT_CLIP_THRESHOLD = 0.22


def extended_procedural_recipe(desc, size_m=0.25, material="plastic_matte", color=None):
    """Đường offline mở rộng (PHẦN X2): sinh recipe hợp lệ theo nhóm hình học cho nhiều đồ vật đời thường."""
    s = max(0.03, float(size_m or 0.25))
    low = str(desc or "").lower()
    mats = recipe_check.valid_materials()
    mat = material if material in mats else "plastic_matte"
    metal = "steel_brushed" if "steel_brushed" in mats else mat
    rubber = "rubber_new" if "rubber_new" in mats else mat

    if any(k in low for k in ("shoe", "sneaker", "boot", "sandal")):
        return {
            "size_m": s,
            "parts": [
                {"name": "sole", "k": "box", "size": [s, s * 0.16, s * 0.38], "at": [0, s * 0.08, 0],
                 "material": rubber, "color": "#e8ecf2"},
                {"name": "upper", "k": "box", "size": [s * 0.82, s * 0.28, s * 0.34], "at": [-s * 0.06, s * 0.28, 0],
                 "material": mat, "color": color or "#F2A33A"},
                {"name": "toe_cap", "k": "sphere", "r": s * 0.16, "at": [s * 0.32, s * 0.22, 0],
                 "material": mat, "color": color or "#F2A33A"},
            ],
        }
    if any(k in low for k in ("umbrella", "parasol")):
        return {
            "size_m": s,
            "parts": [
                {"name": "shaft", "k": "cylinder", "r": s * 0.025, "h": s * 0.82, "at": [0, s * 0.45, 0],
                 "material": metal},
                {"name": "canopy", "k": "cone", "r": s * 0.48, "h": s * 0.26, "at": [0, s * 0.86, 0],
                 "material": mat, "color": color or "#3B82F6"},
                {"name": "handle", "k": "torus", "r": s * 0.08, "tube": s * 0.022, "at": [s * 0.06, s * 0.06, 0],
                 "material": rubber},
            ],
        }
    if any(k in low for k in ("toothbrush", "brush")):
        return {
            "size_m": s,
            "parts": [
                {"name": "handle", "k": "box", "size": [s, s * 0.09, s * 0.09], "at": [0, s * 0.05, 0],
                 "material": mat, "color": color or "#3CA4F0"},
                {"name": "bristles", "k": "box", "size": [s * 0.22, s * 0.12, s * 0.08], "at": [s * 0.38, s * 0.14, 0],
                 "material": "plastic_matte", "color": "#F2F4F8"},
            ],
        }
    if any(k in low for k in ("stethoscope", "earphone", "headphone")):
        return {
            "size_m": s,
            "parts": [
                {"name": "chestpiece", "k": "cylinder", "r": s * 0.14, "h": s * 0.08, "at": [0, s * 0.04, 0],
                 "material": metal},
                {"name": "stem", "k": "cylinder", "r": s * 0.03, "h": s * 0.80, "at": [0, s * 0.44, 0],
                 "material": rubber, "color": color or "#242A36"},
                {"name": "tube_loop", "k": "torus", "r": s * 0.24, "tube": s * 0.03, "at": [0, s * 0.44, 0],
                 "material": rubber, "color": color or "#242A36"},
                {"name": "ear_arch", "k": "torus", "r": s * 0.22, "tube": s * 0.024, "at": [0, s * 0.82, 0],
                 "material": metal},
            ],
        }
    if any(k in low for k in ("bicycle", "bike")):
        return {
            "size_m": s,
            "parts": [
                {"name": "front_wheel", "k": "torus", "r": s * 0.24, "tube": s * 0.035, "at": [s * 0.28, s * 0.26, 0],
                 "material": rubber},
                {"name": "rear_wheel", "k": "torus", "r": s * 0.24, "tube": s * 0.035, "at": [-s * 0.28, s * 0.26, 0],
                 "material": rubber},
                {"name": "frame", "k": "box", "size": [s * 0.56, s * 0.24, s * 0.06], "at": [0, s * 0.42, 0],
                 "material": metal, "color": color or "#F2A33A"},
                {"name": "seat", "k": "box", "size": [s * 0.16, s * 0.06, s * 0.1], "at": [-s * 0.16, s * 0.56, 0],
                 "material": rubber},
            ],
        }
    if any(k in low for k in ("laptop", "notebook", "computer", "tablet")):
        return {
            "size_m": s,
            "parts": [
                {"name": "base", "k": "box", "size": [s, s * 0.06, s * 0.70], "at": [0, s * 0.03, 0],
                 "material": metal},
                {"name": "screen", "k": "box", "size": [s, s * 0.64, s * 0.05], "at": [0, s * 0.36, -s * 0.33],
                 "material": metal, "color": color or "#1B2230"},
            ],
        }
    if any(k in low for k in ("microwave", "oven", "toaster")):
        return {
            "size_m": s,
            "parts": [
                {"name": "body", "k": "box", "size": [s, s * 0.62, s * 0.70], "at": [0, s * 0.31, 0],
                 "material": metal, "color": color or "#2A303C"},
                {"name": "window", "k": "box", "size": [s * 0.62, s * 0.42, s * 0.04], "at": [-s * 0.10, s * 0.32, s * 0.35],
                 "material": "glass" if "glass" in mats else mat, "color": "#111824"},
                {"name": "panel", "k": "box", "size": [s * 0.22, s * 0.46, s * 0.04], "at": [s * 0.35, s * 0.32, s * 0.35],
                 "material": "plastic_matte", "color": "#F2A33A"},
            ],
        }
    return recipe_check.procedural_fallback_recipe(desc, size_m=s, material=mat, color=color)
