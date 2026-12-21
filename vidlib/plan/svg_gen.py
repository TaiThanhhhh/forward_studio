"""PHẦN V5 — Tự sinh icon 2D SVG theo bộ luật style kênh khi thư viện chưa có hình.

Luồng:
  1. Kiểm kho `assets/registry/2d/<id>.json` (nếu có dùng lại).
  2. Model/generator vẽ SVG theo bảng màu vai kênh (ink/hot/cold/accent/dim), nét đều, không chữ/logo.
  3. Lint style SVG (số màu ≤ 5, độ dày nét đều, kích thước hợp lệ, không `<text>`/`<tspan>`, không brand_blocklist).
  4. Đổi SVG → `parts` qua `userassets.svg_to_parts` (SVGO + engines/html/svgimport.js).
  5. Lint `parts` + render preview PNG → lưu `assets/registry/2d/<id>.json` chờ duyệt trong manifest sheet.
  6. Thử tối đa `max_retries` (mặc định 2) lần trước khi rơi về giấy cắt dự phòng (`card2d_fallback`).
"""

import hashlib
import os
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw

from ..common import ROOT, channel, load_json, save_json
from ..core import userassets

REGISTRY_2D_DIR = os.path.join(ROOT, "assets", "registry", "2d")
ALLOWED_ROLES = {"ink", "hot", "cold", "accent", "dim", "bg"}
ROLE_HEX = {
    "ink": "#F2F4F8",
    "hot": "#FF3B30",
    "cold": "#9FB4FF",
    "accent": "#F2A33A",
    "dim": "#7A8496",
    "bg": "#0B0E14",
}
COLOR_ATTR_RE = re.compile(r'\b(?:fill|stroke)\s*=\s*["\']([^"\']+)["\']', re.I)
STROKE_W_RE = re.compile(r'\bstroke-width\s*=\s*["\']([\d.]+)(?:px)?["\']', re.I)
SHAPE_TAGS = {"path", "circle", "rect", "ellipse", "polygon", "polyline", "line"}
FORBIDDEN_TAGS = {"text", "tspan", "textPath", "image", "script", "foreignObject"}


def _safe_id(name):
    return re.sub(r"[^a-z0-9_-]+", "_", str(name or "icon").lower()).strip("_") or "icon"


def build_svg_prompt(concept_id, description, prev_errors=None):
    """Prompt ngắn gọn đúng luật style kênh để đưa cho model vẽ SVG."""
    base = (
        f"Draw a clean flat-vector SVG icon for '{concept_id}' ({description}). "
        "Rules: viewBox='0 0 128 128', simple geometric shapes only (path/circle/rect/line/polygon), "
        "at most 4 colors from channel roles (ink #F2F4F8, accent #F2A33A, hot #FF3B30, cold #9FB4FF, dim #7A8496), "
        "uniform stroke-width (4 to 6), NO <text>/<tspan>, NO letters/numbers, NO brand logos or watermarks. "
        "Return ONLY raw <svg>...</svg>."
    )
    if prev_errors:
        base += " Fix previous lint issues: " + "; ".join(prev_errors[:4])
    return base


def lint_svg_style(svg_text, max_colors=5):
    """Kiểm style của chuỗi SVG trước khi chuyển sang parts."""
    errs = []
    raw = str(svg_text or "").strip()
    if "<svg" not in raw.lower():
        return ["Thiếu thẻ gốc <svg>."]

    low = raw.lower()
    blocklist = (channel().get("seo") or {}).get("brand_blocklist") or []
    for brand_name in blocklist:
        if brand_name and brand_name.lower() in low:
            errs.append(f"Chứa tên thương hiệu/kênh bị cấm: '{brand_name}'.")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as ex:
        return [f"SVG XML không hợp lệ: {ex}"]

    tag_name = root.tag.rsplit("}", 1)[-1].lower()
    if tag_name != "svg":
        errs.append("Thẻ gốc phải là <svg>.")

    vb = root.attrib.get("viewBox") or root.attrib.get("viewbox")
    w_attr, h_attr = root.attrib.get("width"), root.attrib.get("height")
    if not vb and not (w_attr and h_attr):
        errs.append("Thiếu viewBox hoặc kích thước width/height.")
    elif vb:
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", vb)]
        if len(nums) != 4 or nums[2] <= 0 or nums[3] <= 0 or nums[2] > 2048 or nums[3] > 2048:
            errs.append(f"viewBox kích thước không hợp lệ: '{vb}'.")

    shapes = 0
    for el in root.iter():
        t = el.tag.rsplit("}", 1)[-1]
        if t in FORBIDDEN_TAGS or t.lower() in {"text", "tspan", "script", "image", "foreignobject"}:
            errs.append(f"Cấm dùng thẻ <{t}> (không đặt chữ/ảnh nhúng/script trong icon).")
        if t.lower() in SHAPE_TAGS:
            shapes += 1
    if shapes == 0:
        errs.append("SVG không có hình khối hình học nào.")

    colors = set()
    for col in COLOR_ATTR_RE.findall(raw):
        c = col.strip().lower()
        if c and c not in ("none", "transparent", "currentcolor", "inherit"):
            colors.add(c)
    if len(colors) > max_colors:
        errs.append(f"Quá nhiều màu ({len(colors)} > tối đa {max_colors}).")

    widths = [float(w) for w in STROKE_W_RE.findall(raw) if float(w) > 0]
    if widths:
        if min(widths) < 0.5 or max(widths) > 20:
            errs.append(f"Độ dày nét ngoài khoảng hợp lý [0.5, 20]: {widths[:4]}.")
        elif max(widths) / max(min(widths), 1e-6) > 3.5:
            errs.append(f"Độ dày nét không đều ({min(widths):.1f}–{max(widths):.1f}).")

    return errs


def lint_parts_style(parts):
    """Kiểm danh sách `parts` sau svgimport."""
    errs = []
    if not isinstance(parts, list) or not parts:
        return ["Danh sách parts rỗng."]
    if len(parts) > 80:
        errs.append(f"Quá nhiều mảnh ({len(parts)} > 80) — cần hình khối đơn giản hơn.")
    for idx, p in enumerate(parts):
        if not isinstance(p, dict) or p.get("k") not in ("circle", "rect", "poly", "line", "arc"):
            errs.append(f"Mảnh #{idx} có kiểu '{(p or {}).get('k')}' không hợp lệ.")
            break
        role = p.get("role")
        if role and role not in ALLOWED_ROLES and not str(role).startswith("#"):
            errs.append(f"Mảnh #{idx} dùng vai màu lạ '{role}'.")
            break
    return errs


def _color_to_role(col):
    c = str(col or "").strip().lower()
    if c in ("#f2a33a", "#ffd23f", "orange", "gold"):
        return "accent"
    if c in ("#ff3b30", "#ff4d3d", "red"):
        return "hot"
    if c in ("#9fb4ff", "#3ca4f0", "blue", "cyan"):
        return "cold"
    if c in ("#7a8496", "#8e8e93", "gray", "grey"):
        return "dim"
    return "ink"


def simple_svg_to_parts(svg_text):
    """Bộ chuyển SVG hình học cơ bản thuần Python (dùng dự phòng offline khi không chạy Edge headless)."""
    root = ET.fromstring(svg_text.strip())
    vb = root.attrib.get("viewBox") or "0 0 128 128"
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", vb)]
    vx, vy, vw, vh = (nums if len(nums) == 4 else [0.0, 0.0, 128.0, 128.0])
    scale = max(vw, vh, 1.0) / 2.0
    cx, cy = vx + vw / 2.0, vy + vh / 2.0

    def nx(v):
        return round((float(v) - cx) / scale, 3)

    def ny(v):
        return round((float(v) - cy) / scale, 3)

    parts = []
    for el in root.iter():
        t = el.tag.rsplit("}", 1)[-1].lower()
        role = _color_to_role(el.attrib.get("fill") or el.attrib.get("stroke"))
        fill = (el.attrib.get("fill") or "").strip().lower() != "none"
        if t == "circle":
            parts.append({
                "k": "circle",
                "x": nx(el.attrib.get("cx", cx)),
                "y": ny(el.attrib.get("cy", cy)),
                "r": round(float(el.attrib.get("r", 10)) / scale, 3),
                "role": role,
                "fill": fill,
            })
        elif t == "rect":
            parts.append({
                "k": "rect",
                "x": nx(el.attrib.get("x", 0)),
                "y": ny(el.attrib.get("y", 0)),
                "w": round(float(el.attrib.get("width", 20)) / scale, 3),
                "h": round(float(el.attrib.get("height", 20)) / scale, 3),
                "role": role,
                "fill": fill,
            })
        elif t == "line":
            parts.append({
                "k": "line",
                "pts": [
                    [nx(el.attrib.get("x1", 0)), ny(el.attrib.get("y1", 0))],
                    [nx(el.attrib.get("x2", 0)), ny(el.attrib.get("y2", 0))],
                ],
                "role": role,
            })
        elif t in ("polygon", "polyline"):
            coords = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", el.attrib.get("points", ""))]
            pts = [[nx(coords[i]), ny(coords[i + 1])] for i in range(0, len(coords) - 1, 2)]
            if pts:
                parts.append({"k": "poly" if t == "polygon" else "line", "pts": pts, "role": role, "fill": fill})
    return {"parts": parts, "stats": {"bytes_in": len(svg_text), "bytes_svgo": len(svg_text), "subpaths": len(parts),
                                      "points": len(parts) * 4}}


def render_parts_preview(parts, out_png, size=256):
    """Vẽ ảnh xem trước 256×256 của icon 2D từ `parts` để đưa vào trang duyệt manifest."""
    im = Image.new("RGB", (size, size), (14, 16, 22))
    dr = ImageDraw.Draw(im)
    mid = size / 2.0
    sc = size * 0.42
    for p in parts or []:
        col = ROLE_HEX.get(p.get("role"), p.get("role") if str(p.get("role", "")).startswith("#") else "#F2F4F8")
        fill = col if p.get("fill", True) is not False else None
        k = p.get("k")
        if k == "circle":
            cx, cy = mid + float(p.get("x", 0)) * sc, mid + float(p.get("y", 0)) * sc
            r = max(2.0, abs(float(p.get("r", 0.3))) * sc)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=col, width=3)
        elif k == "rect":
            x0 = mid + float(p.get("x", -0.3)) * sc
            y0 = mid + float(p.get("y", -0.3)) * sc
            x1 = x0 + float(p.get("w", 0.6)) * sc
            y1 = y0 + float(p.get("h", 0.6)) * sc
            dr.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=fill, outline=col, width=3)
        elif k in ("poly", "line") and p.get("pts"):
            pts = [(mid + float(q[0]) * sc, mid + float(q[1]) * sc) for q in p["pts"]]
            if k == "poly" and len(pts) >= 3:
                dr.polygon(pts, fill=fill, outline=col)
            elif len(pts) >= 2:
                dr.line(pts, fill=col, width=4)
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im.save(out_png)
    return out_png


def generate_or_retry_2d(
    concept_id,
    description,
    generator_fn=None,
    converter_fn=None,
    registry_dir=None,
    max_retries=2,
    use_browser=True,
    motion_base_dirs=None,
):
    """Sinh + kiểm style + đổi parts + lưu `assets/registry/2d/<id>.json`.
    W6: ưu tiên kiểm kho Lottie/Rive có giấy phép thương mại trước khi sinh SVG mới.
    Thử tối đa 2 lần rồi mới rơi về giấy cắt dự phòng.
    """
    from ..core import motion_assets  # noqa: PLC0415

    cid = _safe_id(concept_id)
    ma = motion_assets.search_motion_asset(f"{concept_id} {description}", base_dirs=motion_base_dirs)
    if ma:
        return {"ok": True, "id": cid, "source": ma["source"], "motion_asset": ma}
    reg_dir = registry_dir or REGISTRY_2D_DIR
    reg_json = os.path.join(reg_dir, f"{cid}.json")
    if os.path.isfile(reg_json):
        cached = load_json(reg_json, None)
        if isinstance(cached, dict) and cached.get("parts"):
            return {"ok": True, "id": cid, "source": "registry_2d", "path": reg_json, "parts": cached["parts"],
                    "preview": cached.get("preview")}

    if generator_fn is None:
        return {"ok": False, "id": cid, "source": "card2d_fallback", "errors": ["Chưa cung cấp generator_fn sinh SVG."]}

    conv = converter_fn or (userassets.svg_to_parts if use_browser else simple_svg_to_parts)
    last_errors = []
    for attempt in range(1, max(1, int(max_retries)) + 1):
        svg_text = generator_fn(cid, description, list(last_errors), attempt)
        errs = lint_svg_style(svg_text)
        if errs:
            last_errors = errs
            continue
        try:
            res = conv(svg_text)
        except Exception as ex:  # noqa: BLE001
            last_errors = [f"svgimport lỗi: {ex}"]
            continue
        parts = (res or {}).get("parts") or []
        p_errs = lint_parts_style(parts)
        if p_errs:
            last_errors = p_errs
            continue

        os.makedirs(reg_dir, exist_ok=True)
        prev_png = os.path.join(reg_dir, f"{cid}.png")
        render_parts_preview(parts, prev_png)
        record = {
            "id": cid,
            "description": description,
            "source": "svg_gen",
            "license": "channel-original",
            "approved": False,
            "attempts": attempt,
            "sha256": hashlib.sha256(svg_text.encode("utf-8")).hexdigest(),
            "stats": (res or {}).get("stats") or {},
            "preview": os.path.relpath(prev_png, ROOT) if prev_png.startswith(ROOT) else prev_png,
            "parts": parts,
        }
        save_json(reg_json, record)
        return {"ok": True, "id": cid, "source": "svg_gen", "path": reg_json, "parts": parts,
                "preview": prev_png, "attempts": attempt}

    return {"ok": False, "id": cid, "source": "card2d_fallback", "errors": last_errors}
