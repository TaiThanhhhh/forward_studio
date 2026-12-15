"""PHẦN B4 — Kiểm tra công thức dựng vật (recipe JSON), retry tối đa 2 lần, và cache theo hash mô tả."""
import hashlib
import json
import math
import os

from ..common import ROOT, load_json, save_json

CACHE_DIR = os.path.join(ROOT, "assets", "cache", "recipes")
MATERIALS_PATH = os.path.join(ROOT, "config", "materials3d.json")
MAX_PARTS = 12
ALLOWED_KINDS = frozenset({"lathe", "bevel", "pattern", "strand", "box", "cylinder", "sphere", "torus", "cone"})


def valid_materials():
    raw = load_json(MATERIALS_PATH, {}) or {}
    return set((raw.get("materials") or {}).keys()) | set((raw.get("living") or {}).keys())    # E2: + preset sống


def _part_bbox(pt):
    at = pt.get("at") or [0.0, 0.0, 0.0]
    cx, cy, cz = float(at[0]), float(at[1]), float(at[2])
    k = str(pt.get("k") or "box").lower()
    if k == "box":
        sz = pt.get("size") or [0.16, 0.16, 0.16]
        hx, hy, hz = float(sz[0]) * 0.5, float(sz[1]) * 0.5, float(sz[2]) * 0.5
    elif k == "sphere":
        r = float(pt.get("r", 0.1))
        hx = hy = hz = r
    elif k in ("cylinder", "cone"):
        r = max(float(pt.get("r", 0.08)), float(pt.get("rt", 0.0)), float(pt.get("rb", 0.0)))
        h = float(pt.get("h", 0.2)) * 0.5
        hx, hy, hz = r, h, r
    elif k == "torus":
        r = float(pt.get("r", 0.12)) + float(pt.get("tube", 0.025))
        hx, hy, hz = r, float(pt.get("tube", 0.025)), r
    elif k == "lathe" and isinstance(pt.get("profile"), list) and pt["profile"]:
        rs = [float(q[0]) for q in pt["profile"]]
        ys = [float(q[1]) for q in pt["profile"]]
        mr = max(rs)
        return ([cx - mr, cy + min(ys), cz - mr], [cx + mr, cy + max(ys), cz + mr])
    elif k == "bevel" and isinstance(pt.get("shape") or pt.get("pts"), list):
        pts = pt.get("shape") or pt.get("pts")
        xs = [float(q[0]) for q in pts]
        ys = [float(q[1]) for q in pts]
        hd = float(pt.get("depth", 0.04)) * 0.5
        return ([cx + min(xs), cy + min(ys), cz - hd], [cx + max(xs), cy + max(ys), cz + hd])
    else:
        hx = hy = hz = 0.08
    sc = pt.get("scale", 1.0)
    if isinstance(sc, list) and len(sc) == 3:
        hx *= abs(float(sc[0]))
        hy *= abs(float(sc[1]))
        hz *= abs(float(sc[2]))
    elif isinstance(sc, (int, float)):
        hx *= abs(float(sc))
        hy *= abs(float(sc))
        hz *= abs(float(sc))
    return ([cx - hx, cy - hy, cz - hz], [cx + hx, cy + hy, cz + hz])


def _boxes_touch(a, b, tol=0.025):
    return all(a[0][i] - tol <= b[1][i] and b[0][i] - tol <= a[1][i] for i in range(3))


def check_recipe(recipe, expected_size_m=None):
    """Kiểm công thức recipe JSON:
    - 1..12 bộ phận, loại hình học hợp lệ
    - mọi material có trong config/materials3d.json
    - cỡ tổng trong ±30% expected_size_m (nếu có)
    - không bộ phận lơ lửng (mọi bộ phận tạo thành 1 thành phần liên thông)
    Trả về (ok, errors).
    """
    errs = []
    if not isinstance(recipe, dict):
        return False, ["recipe phải là object JSON."]
    parts = recipe.get("parts")
    if not isinstance(parts, list) or not parts:
        return False, ["recipe thiếu danh sách parts."]
    if len(parts) > MAX_PARTS:
        errs.append(f"số bộ phận {len(parts)} > giới hạn {MAX_PARTS}.")

    mats = valid_materials()
    boxes = []
    for i, pt in enumerate(parts):
        if not isinstance(pt, dict):
            errs.append(f"part[{i}] không phải object.")
            continue
        k = str(pt.get("k") or "").lower()
        if k not in ALLOWED_KINDS:
            errs.append(f"part[{i}]: loại '{k}' không hợp lệ.")
        m = pt.get("material")
        if not m or (mats and m not in mats):
            errs.append(f"part[{i}]: material '{m}' không có trong config/materials3d.json.")
        boxes.append(_part_bbox(pt))

    # Kiểm cỡ tổng ±30%
    tgt = expected_size_m or recipe.get("size_m")
    if boxes and tgt and float(tgt) > 0:
        lo = [min(b[0][i] for b in boxes) for i in range(3)]
        hi = [max(b[1][i] for b in boxes) for i in range(3)]
        cur = max(hi[i] - lo[i] for i in range(3))
        if cur <= 1e-6 or abs(cur - float(tgt)) / float(tgt) > 0.30 + 1e-6:
            errs.append(f"cỡ tổng {cur:.3f}m lệch > ±30% cỡ thật {float(tgt):.3f}m.")

    # Kiểm liên thông (không bộ phận lơ lửng)
    if len(boxes) > 1:
        visited = {0}
        queue = [0]
        while queue:
            u = queue.pop()
            for v in range(len(boxes)):
                if v not in visited and _boxes_touch(boxes[u], boxes[v]):
                    visited.add(v)
                    queue.append(v)
        if len(visited) < len(boxes):
            floating = [i for i in range(len(boxes)) if i not in visited]
            errs.append(f"có {len(floating)} bộ phận lơ lửng không nối vào vật (index: {floating}).")

    return (len(errs) == 0), errs


def cache_key(desc, size_m=None):
    raw = f"{str(desc or '').strip().lower()}|{round(float(size_m or 0), 3)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def load_cached(desc, size_m=None, cache_dir=CACHE_DIR):
    p = os.path.join(cache_dir, f"{cache_key(desc, size_m)}.json")
    return load_json(p, None) if os.path.isfile(p) else None


def save_cached(desc, recipe, size_m=None, cache_dir=CACHE_DIR):
    os.makedirs(cache_dir, exist_ok=True)
    p = os.path.join(cache_dir, f"{cache_key(desc, size_m)}.json")
    save_json(p, recipe)
    return p


def procedural_fallback_recipe(desc, size_m=0.25, material="plastic_matte", color=None):
    """Sinh recipe hình học đơn giản hợp lệ (cho vật hình học cơ bản hoặc chế độ offline).
    `color` = màu của vật trong manifest; None → màu mặc định theo dạng vật (tổ ong vàng sáp, bình xanh…)."""
    s = max(0.02, float(size_m or 0.25))
    low = str(desc or "").lower()
    mats = valid_materials()
    mat = material if material in mats else "plastic_matte"

    if any(k in low for k in ("hex", "comb", "honeycomb", "cell")):
        # Tổ ong lục giác thật bằng bevel + pattern 7 ô nối khít
        r = s * 0.22
        pts = [[round(r * math.cos(i * math.pi / 3), 4), round(r * math.sin(i * math.pi / 3), 4)] for i in range(6)]
        parts = [{"name": "center_cell", "k": "bevel", "shape": pts, "depth": s * 0.35, "at": [0, 0, 0],
                  "material": mat, "color": color or "#e5a324"}]
        step = r * 1.68
        for i in range(6):
            ang = i * math.pi / 3 + math.pi / 6
            parts.append({
                "name": f"ring_cell_{i}",
                "k": "bevel",
                "shape": pts,
                "depth": s * 0.35,
                "at": [round(math.cos(ang) * step, 4), round(math.sin(ang) * step, 4), 0],
                "material": mat,
                "color": color or "#e5a324",
            })
        return {"size_m": s, "parts": parts, "slots": {"top": [0, s * 0.45, 0], "inside": [0, 0, 0]}}

    if any(k in low for k in ("drop", "droplet", "bead", "blob", "tear")):
        # Giọt (sáp, nước, mồ hôi): lathe hình giọt lệ, đáy tròn, chóp nhọn
        r = s * 0.36
        prof = [[0.001, 0.0], [r * 0.55, s * 0.04], [r * 0.92, s * 0.18], [r, s * 0.34], [r * 0.82, s * 0.52],
                [r * 0.48, s * 0.74], [r * 0.16, s * 0.92], [0.001, s]]
        part = {"name": "drop", "k": "lathe", "profile": [[round(a, 4), round(b, 4)] for a, b in prof],
                "at": [0, 0, 0], "material": mat, "color": color or "#e8b04a"}
        return {"size_m": s, "parts": [part], "slots": {"top": [0, s, 0]}}

    if any(k in low for k in ("bottle", "flask", "jar", "cup", "mug", "thermometer")):
        r = s * 0.22
        return {
            "size_m": s,
            "parts": [
                {
                    "name": "body",
                    "k": "lathe",
                    "profile": [[0.001, 0], [r, 0], [r, s * 0.72], [r * 0.52, s * 0.86], [r * 0.52, s]],
                    "at": [0, 0, 0],
                    "material": mat,
                    "color": color or "#4ea8de",
                },
                {
                    "name": "cap",
                    "k": "cylinder",
                    "r": r * 0.58,
                    "h": s * 0.14,
                    "at": [0, s * 0.96, 0],
                    "material": "plastic_matte",
                    "color": "#20242c",
                },
            ],
            "parts_inside": [
                {"name": "liquid", "k": "cylinder", "r": r * 0.85, "h": s * 0.55, "at": [0, s * 0.3, 0],
                 "material": "water", "color": "#5cb8ff"}
            ],
            "slots": {"top": [0, s, 0], "inside": [0, s * 0.4, 0]},
        }

    # Vật khối chuẩn kèm chân đế nối liền
    return {
        "size_m": s,
        "parts": [
            {"name": "base", "k": "cylinder", "r": s * 0.35, "h": s * 0.25, "at": [0, s * 0.125, 0],
             "material": mat, "color": color or "#c4cbd6"},
            {"name": "body", "k": "sphere", "r": s * 0.42, "at": [0, s * 0.55, 0],
             "material": mat, "color": color or "#c4cbd6"},
        ],
        "slots": {"top": [0, s, 0]},
    }


def build_or_retry_recipe(desc, size_m, generator_fn=None, max_retries=2, cache_dir=CACHE_DIR, material="plastic_matte"):
    """Kiểm cache → gọi generator_fn (tối đa 1 + max_retries lần) → kiểm check_recipe; lỗi hết thì trả fallback card2d."""
    cached = load_cached(desc, size_m, cache_dir=cache_dir)
    if cached:
        ok, _ = check_recipe(cached, expected_size_m=size_m)
        if ok:
            return {"ok": True, "source": "recipe_cache", "recipe": cached, "errors": []}

    last_errs = []
    if callable(generator_fn):
        for attempt in range(max_retries + 1):
            rec = generator_fn(desc, size_m, last_errs, attempt)
            ok, errs = check_recipe(rec, expected_size_m=size_m)
            if ok:
                save_cached(desc, rec, size_m, cache_dir=cache_dir)
                return {"ok": True, "source": "recipe", "recipe": rec, "errors": [], "attempts": attempt + 1}
            last_errs = errs
        return {"ok": False, "source": "card2d_fallback", "recipe": None, "errors": last_errs}

    # Offline / không có LLM generator: sinh recipe hình học cơ bản rồi kiểm nghiêm ngặt
    rec = procedural_fallback_recipe(desc, size_m=size_m, material=material)
    ok, errs = check_recipe(rec, expected_size_m=size_m)
    if ok:
        save_cached(desc, rec, size_m, cache_dir=cache_dir)
        return {"ok": True, "source": "recipe", "recipe": rec, "errors": []}
    return {"ok": False, "source": "card2d_fallback", "recipe": None, "errors": errs}


def format_recipe_summary(rec):
    return json.dumps({"parts": len((rec or {}).get("parts") or []), "size_m": (rec or {}).get("size_m")})
