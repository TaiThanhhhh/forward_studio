"""PHẦN X2 — Bộ sinh recipe 3D JSON bằng model (`recipe_llm.py`) cho mọi đồ vật thiếu trong kho.

Nhận mô tả vật trong manifest, cỡ thật `size_m`, danh sách vật liệu `config/materials3d.json`,
các nguyên hàm `hero.js` (lathe, bevel, pattern, strand, wear, box/cylinder/sphere/torus/cone)
và giới hạn ≤ 12 bộ phận → trả recipe JSON hợp lệ qua `recipe_check.check_recipe`.
Hỗ trợ kiểm 4 góc bằng OpenCLIP khi `open_clip` có sẵn; khi chưa có/offline rơi về kiểm hình học
và `procedural_fallback_recipe` mở rộng để không ghép bừa vật khác nghĩa.
"""

import json
import os
import re

from . import recipe_check

ALLOWED_PRIMITIVES = ("lathe", "bevel", "pattern", "strand", "box", "cylinder", "sphere", "torus", "cone")
DEFAULT_CLIP_THRESHOLD = 0.22


def build_recipe_prompt(desc, size_m=0.25, prev_errors=None, clip_feedback=None):
    """Dựng prompt ngắn gọn gửi model để sinh recipe JSON ≤ 12 bộ phận."""
    mats = sorted(recipe_check.valid_materials())
    prompt = (
        f"Create a 3D procedural recipe JSON for object: '{desc}' (real size_m ≈ {float(size_m or 0.25):.3f} m).\n"
        f"- Allowed part kinds (`k`): {', '.join(ALLOWED_PRIMITIVES)} (max {recipe_check.MAX_PARTS} parts).\n"
        f"- Allowed `material` values: {', '.join(mats[:24])}.\n"
        "- All parts must touch/connect (no floating parts) and overall bounding span must be within ±30% of size_m.\n"
        "- Optional `wear` (0..1) and `color` hex.\n"
        "- Return ONLY JSON: "
        '{"size_m": <float>, "parts": [{"name": "...", "k": "...", "at": [x,y,z], "material": "..."}]}.'
    )
    if prev_errors:
        prompt += "\nFix previous geometry/schema errors: " + "; ".join(str(e) for e in prev_errors[:4])
    if clip_feedback:
        prompt += (
            f"\nPrevious 4-view visual check scored {clip_feedback:.2f} "
            f"(too low for '{desc}'); make silhouette more recognizable."
        )
    return prompt


def _extract_json_obj(raw):
    if isinstance(raw, dict):
        return raw
    txt = re.sub(r"^```(?:json)?|```$", "", str(raw or "").strip(), flags=re.M).strip()
    a, b = txt.find("{"), txt.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("Phản hồi model không chứa JSON object.")
    return json.loads(txt[a:b + 1])


def _call_llm_raw(prompt, provider="gemini"):
    from . import brief  # noqa: PLC0415
    return brief.ask(provider, prompt)


def openclip_available():
    """Kiểm OpenCLIP cục bộ đã cài và được bật chưa (không tự cài gói)."""
    if os.environ.get("OPENCLIP_ENABLED", "1") == "0":
        return False
    try:
        import open_clip  # noqa: F401, PLC0415
        return True
    except ImportError:
        return False


def score_recipe_4views(recipe, object_name, render_fn=None, clip_fn=None):
    """Render nhanh 4 góc của recipe và chấm OpenCLIP với câu 'a 3D model of <tên vật>'.
    Khi không có OpenCLIP/renderer (offline) trả available=False để giữ luồng chạy trung thực.
    """
    if clip_fn is None and not openclip_available():
        return {"available": False, "score": None, "views": 0}
    if render_fn is None:
        return {"available": False, "score": None, "views": 0}
    imgs = render_fn(recipe, [0, 90, 180, 270])
    if not imgs:
        return {"available": False, "score": None, "views": 0}
    prompt_text = f"a 3D model of {object_name}"
    score = float(clip_fn(imgs, prompt_text))
    return {"available": True, "score": round(score, 4), "views": len(imgs), "prompt": prompt_text}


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


def make_generator(provider=None, llm_fn=None, render_fn=None, clip_fn=None, clip_threshold=DEFAULT_CLIP_THRESHOLD):
    """Tạo `generator_fn(desc, size_m, prev_errors, attempt)` để truyền vào `recipe_check.build_or_retry_recipe`.
    - Nếu có `llm_fn` hoặc `provider` (với API key hợp lệ): gọi model sinh recipe JSON, chấm 4 góc bằng OpenCLIP nếu có.
    - Nếu không có model (chế độ offline): dùng `extended_procedural_recipe` để mọi vật thiếu đều dựng được sạch sẽ.
    """
    has_key = bool(
        llm_fn
        or (provider == "gemini" and os.environ.get("GEMINI_API_KEY"))
        or (provider == "claude" and os.environ.get("ANTHROPIC_API_KEY"))
    )

    def _gen(desc, size_m, prev_errors, attempt):
        if not has_key:
            return extended_procedural_recipe(desc, size_m=size_m)
        clip_fb = None
        last_rec = None
        for _ in range(2):
            prompt = build_recipe_prompt(desc, size_m=size_m, prev_errors=prev_errors, clip_feedback=clip_fb)
            raw = llm_fn(prompt) if llm_fn else _call_llm_raw(prompt, provider=provider or "gemini")
            rec = _extract_json_obj(raw)
            last_rec = rec
            ok, errs = recipe_check.check_recipe(rec, expected_size_m=size_m)
            if not ok:
                prev_errors = errs
                continue
            v = score_recipe_4views(rec, desc, render_fn=render_fn, clip_fn=clip_fn)
            if v["available"] and v["score"] is not None and v["score"] < float(clip_threshold):
                clip_fb = v["score"]
                continue
            return rec
        return last_rec or extended_procedural_recipe(desc, size_m=size_m)

    return _gen


def default_provider():
    """Chọn provider khả dụng theo biến môi trường (None nếu offline)."""
    if os.environ.get("GEMINI_API_KEY"):
        return "gemini"
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "claude"
    return None


def recipe_cache_summary():
    """Thống kê số recipe đã cache trong assets/cache/recipes/."""
    d = recipe_check.CACHE_DIR
    if not os.path.isdir(d):
        return 0
    return sum(1 for f in os.listdir(d) if f.endswith(".json"))
