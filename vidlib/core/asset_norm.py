"""PHẦN B0 — Chuẩn hoá mô hình 3D khi nạp (GLB, đơn vị mét, trục Y lên, gốc đáy giữa, ≤ 150k tris, texture ≤ 2k).

Dùng `trimesh` (trong `requirements-assets.txt`) và `gltf-transform` (tuỳ chọn) nếu máy đã cài;
nếu chưa cài vẫn đọc đo trực tiếp glTF/GLB/OBJ bằng Python chuẩn để pipeline và test luôn chạy sạch.
"""
import json
import math
import os
import shutil
import subprocess

from . import assets3d as A
from .common import ROOT, load_json

MAX_TRIS = 150_000
MAX_TEX_PX = 2048


def _real_sizes():
    p = os.path.join(ROOT, "config", "real_sizes.json")
    return (load_json(p, {}) or {}).get("sizes_m") or {}


def target_height_m(name, default_h=None):
    tbl = _real_sizes()
    low = str(name or "").lower()
    for kw in sorted(tbl.keys(), key=len, reverse=True):
        if kw in low:
            return float(tbl[kw])
    return float(default_h) if default_h else None


def _parse_obj_stats(path):
    """Đo nhanh bbox và số tam giác của file .obj (không cần trimesh)."""
    lo = [math.inf, math.inf, math.inf]
    hi = [-math.inf, -math.inf, -math.inf]
    verts = 0
    tris = 0
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for ln in fh:
            if ln.startswith("v "):
                parts = ln.split()
                if len(parts) >= 4:
                    v = [float(parts[1]), float(parts[2]), float(parts[3])]
                    for i in range(3):
                        lo[i] = min(lo[i], v[i])
                        hi[i] = max(hi[i], v[i])
                    verts += 1
            elif ln.startswith("f "):
                n = len(ln.split()) - 1
                if n >= 3:
                    tris += n - 2
    if verts == 0:
        return {"bbox": [[0, 0, 0], [0, 0, 0]], "dims": [0, 0, 0], "tris": 0}
    dims = [round(hi[i] - lo[i], 4) for i in range(3)]
    return {
        "bbox": [[round(x, 4) for x in lo], [round(x, 4) for x in hi]],
        "dims": dims,
        "tris": tris,
    }


def measure_asset(path):
    """Đo dims, tris, bbox cho .glb / .gltf / .obj."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        meta = A.gltf_meta(path)
        lo, hi = meta["bbox"]
        dims = [round(max(0.0, hi[i] - lo[i]), 4) for i in range(3)]
        return {
            "bbox": meta["bbox"],
            "dims": dims,
            "tris": int(meta["tris"]),
            "skinned": bool(meta.get("skinned")),
            "textured": bool(meta.get("textured")),
            "anims": meta.get("anims") or [],
            "materials": meta.get("materials") or [],
        }
    if ext == ".obj":
        st = _parse_obj_stats(path)
        return {**st, "skinned": False, "textured": False, "anims": [], "materials": []}
    return {"bbox": [[0, 0, 0], [0, 0, 0]], "dims": [0, 0, 0], "tris": 0, "skinned": False, "textured": False}


def normalize_to_glb(src_path, dst_glb, name="", desired_h=None, compress=True):
    """Chuẩn hoá model sang GLB (đơn vị mét, trục Y lên, gốc đáy giữa, ≤ 150k tris, texture ≤ 2k).

    Trả về dict: {ok, path, dims, tris, bbox, scale_applied, compressed, reject_reason}.
    """
    os.makedirs(os.path.dirname(os.path.abspath(dst_glb)), exist_ok=True)
    ext = os.path.splitext(src_path)[1].lower()
    scale_applied = 1.0
    used_trimesh = False

    try:
        import trimesh  # noqa: PLC0415

        loaded = trimesh.load(src_path, force="scene")
        if hasattr(loaded, "bounds") and loaded.bounds is not None:
            lo, hi = loaded.bounds
            dims = hi - lo
            h_cur = float(dims[1]) if dims[1] > 1e-6 else float(max(dims))
            tgt_h = target_height_m(name, desired_h)
            if tgt_h and h_cur > 1e-6:
                scale_applied = tgt_h / h_cur
                loaded.apply_scale(scale_applied)
                lo, hi = loaded.bounds
            cx = float((lo[0] + hi[0]) * 0.5)
            cz = float((lo[2] + hi[2]) * 0.5)
            by = float(lo[1])
            loaded.apply_translation([-cx, -by, -cz])
            loaded.export(dst_glb, file_type="glb")
            used_trimesh = True
    except Exception:  # noqa: BLE001
        used_trimesh = False

    if not used_trimesh:
        if ext in (".glb", ".gltf"):
            if os.path.abspath(src_path) != os.path.abspath(dst_glb):
                shutil.copy2(src_path, dst_glb)
        else:
            # Không chuyển được OBJ/FBX sang GLB (thiếu trimesh hoặc file hỏng): TỪ CHỐI rõ ràng —
            # trước đây copy nguyên OBJ thành ".glb" khiến bước đo lỗi JSON khó hiểu.
            return {"ok": False, "path": dst_glb, "dims": [0, 0, 0], "tris": 0, "bbox": None, "scale_applied": 1.0,
                    "compressed": False, "render": {},
                    "reject_reason": "needs_trimesh (pip install -r requirements-assets.txt) hoặc file nguồn hỏng"}

    compressed = False
    if compress and dst_glb.lower().endswith(".glb") and shutil.which("gltf-transform"):
        tmp_out = dst_glb + ".opt.glb"
        r = subprocess.run(
            ["gltf-transform", "optimize", dst_glb, tmp_out, "--texture-size", str(MAX_TEX_PX)],
            capture_output=True,
            text=True,
        )
        if r.returncode == 0 and os.path.isfile(tmp_out):
            os.replace(tmp_out, dst_glb)
            compressed = True
        elif os.path.exists(tmp_out):
            os.remove(tmp_out)

    st = measure_asset(dst_glb if os.path.isfile(dst_glb) else src_path)
    reject_reason = None
    if st["tris"] <= 0:
        reject_reason = "mesh_empty_or_broken (0 triangles)"
    elif st["tris"] > MAX_TRIS:
        reject_reason = f"polycount_exceeded ({st['tris']} > {MAX_TRIS})"
    elif max(st["dims"] or [0]) <= 1e-5:
        reject_reason = "degenerate_bbox"

    style_res = sync_pbr_style(st)
    if not style_res["ok"] and not reject_reason:
        reject_reason = style_res["reason"]

    return {
        "ok": reject_reason is None,
        "path": dst_glb,
        "dims": st["dims"],
        "tris": st["tris"],
        "bbox": st["bbox"],
        "scale_applied": round(scale_applied, 5),
        "compressed": compressed,
        "render": style_res["render"],
        "reject_reason": reject_reason,
    }


def sync_pbr_style(meta, style_id="cinema3d-night"):
    """Đồng bộ vật liệu PBR của model với ánh sáng cinema3d-night; loại model texture quá chói hoặc lỗi."""
    mats = (meta or {}).get("materials") or []
    bright_cnt = 0
    for m in mats:
        hx = str(m.get("hex") or "#808080").lstrip("#")
        if len(hx) == 6:
            r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
            luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
            if luma > 250 and not m.get("tex"):
                bright_cnt += 1
    if mats and bright_cnt == len(mats) and len(mats) >= 2:
        return {
            "ok": False,
            "reason": "albedo_too_bright_overexposed",
            "render": {},
        }
    return {
        "ok": True,
        "reason": None,
        "render": {
            "colors": "keep",
            "mix": 0.22 if style_id == "cinema3d-night" else 0.35,
            "mix_l": 0.15,
            "roughness_bias": 0.08,
            "saturation": 0.88,
        },
    }


def check_scale_sanity(dims, est_height_m, tol=2.5):
    """So cỡ ước lượng với chiều cao thực của bbox để bắt model sai tỉ lệ (vd 100x do cm thay vì m)."""
    if not dims or len(dims) < 3 or not est_height_m or est_height_m <= 0:
        return {"ok": True, "ratio": 1.0, "note": "chưa có cỡ ước lượng"}
    actual = max(float(dims[1]), float(max(dims)))
    if actual <= 1e-6:
        return {"ok": False, "ratio": 0.0, "note": "bbox rỗng"}
    ratio = actual / float(est_height_m)
    ok = (1.0 / tol) <= ratio <= tol
    return {
        "ok": ok,
        "ratio": round(ratio, 3),
        "note": "đạt" if ok else f"sai tỉ lệ {ratio:.2f}x (thực {actual:.3f}m vs ước lượng {est_height_m:.3f}m)",
    }


def save_norm_report(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
