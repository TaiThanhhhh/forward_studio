"""Vòng 28 (WP-1) — Look-dev 3 mức (far / mid / macro) cho từng vật hero 3D.

    python scripts/hero_lookdev.py [tire,bulb,...] [--out qa/round28/hero] [--style cinema3d-night]

Mỗi hero dựng 3 khung hình (far / mid / macro), đo thời gian render/frame và ghép tờ so sánh
`qa/round28/hero/<tên>.jpg` để kiểm bằng mắt trước khi khoá hình.
"""
import argparse
import os
import shutil
import sys
import time

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vidlib import codeshot, coderender  # noqa: E402

TEST = os.path.join(ROOT, "projects", "_hero_lookdev")

def _spot(at, color, intensity, angle=35):
    return {"type": "spot", "at": at, "look_at": "h", "color": color,
            "intensity": intensity, "angle": angle, "shadow": True}


def _pt(at, color, intensity):
    return {"type": "point", "at": at, "color": color, "intensity": intensity}


# Góc máy far / mid / macro riêng cho từng hero theo kích thước thật của vật
HERO_SPECS = {
    "tire": {
        "base": {"r": 0.34, "width": 0.22, "hairs": 360},
        "lights": [
            _spot([0.15, 0.95, -0.55], "#ff9e44", 14, 36),
            _pt([-0.55, 0.52, 0.65], "#8cb4ff", 1.6),
            _pt([0.55, 0.48, -0.45], "#ff7a28", 2.4),
        ],
        "views": {
            "far": {"pos": [0.55, 0.26, 1.05], "look": [0, 0.02, 0], "fov": 36},
            "mid": {"pos": [0.32, 0.44, 0.48], "look": [0, 0.28, 0], "fov": 34,
                    "dof": {"focus": 0.56, "cinf": 12}},
            "macro": {"pos": [0.22, 0.41, 0.25], "look": [-0.04, 0.355, 0.0], "fov": 28,
                      "dof": {"focus": 0.35, "cinf": 26, "near": 1.6}},
        },
    },
    "bolt": {
        "base": {"r": 0.045, "len": 0.22},
        "lights": [_spot([0.4, 0.6, 0.4], "#ffe8cc", 10, 35), _pt([-0.4, 0.2, -0.4], "#74a8ff", 2.0)],
        "views": {
            "far": {"pos": [0.35, 0.22, 0.65], "look": [0, 0.02, 0], "fov": 36},
            "mid": {"pos": [0.22, 0.14, 0.36], "look": [0, 0.02, 0], "fov": 32},
            "macro": {"pos": [0.13, 0.07, 0.18], "look": [0, 0.0, 0], "fov": 28,
                      "dof": {"focus": 0.23, "cinf": 18}},
        },
    },
    "coin": {
        "base": {"r": 0.12, "thick": 0.018},
        "lights": [_spot([0.35, 0.55, 0.45], "#ffe2b0", 12, 32), _pt([-0.45, 0.15, -0.35], "#6ea8ff", 2.4)],
        "views": {
            "far": {"pos": [0.35, 0.16, 0.62], "look": [0, 0, 0], "fov": 36},
            "mid": {"pos": [0.20, 0.10, 0.34], "look": [0, 0, 0], "fov": 32},
            "macro": {"pos": [0.14, 0.04, 0.16], "look": [0.06, 0, 0], "fov": 28,
                      "dof": {"focus": 0.18, "cinf": 20}},
        },
    },
    "phone": {
        "base": {"w": 0.145, "h": 0.30, "d": 0.016, "hero": True},
        "lights": [_spot([-0.4, 0.6, 0.5], "#dce8ff", 12, 35), _pt([0.45, 0.25, -0.4], "#ffa858", 2.5)],
        "views": {
            "far": {"pos": [-0.36, 0.18, -0.68], "look": [0, 0.02, 0], "fov": 36},
            "mid": {"pos": [-0.22, 0.12, -0.40], "look": [0, 0.04, 0], "fov": 32},
            "macro": {"pos": [-0.14, 0.11, -0.20], "look": [-0.03, 0.08, -0.01], "fov": 28,
                      "dof": {"focus": 0.22, "cinf": 18}},
        },
    },
    "bulb": {
        "base": {"s": 0.24, "hot": 0.9},
        "lights": [_spot([0.4, 0.6, -0.4], "#ffbc78", 10, 36), _pt([-0.45, 0.15, 0.5], "#8cb8ff", 1.6)],
        "views": {
            "far": {"pos": [0.36, 0.16, 0.72], "look": [0, 0.02, 0], "fov": 36},
            "mid": {"pos": [0.22, 0.12, 0.42], "look": [0, 0.03, 0], "fov": 32},
            "macro": {"pos": [0.13, 0.10, 0.22], "look": [0, 0.07, 0], "fov": 28,
                      "dof": {"focus": 0.26, "cinf": 18}},
        },
    },
    "ice_cube": {
        "base": {"s": 0.22},
        "lights": [_spot([0.35, 0.65, -0.45], "#9fd4ff", 14, 35), _pt([-0.4, 0.2, 0.5], "#ffe0b8", 2.0)],
        "views": {
            "far": {"pos": [0.42, 0.28, 0.68], "look": [0, 0, 0], "fov": 36},
            "mid": {"pos": [0.26, 0.18, 0.42], "look": [0, 0, 0], "fov": 32},
            "macro": {"pos": [0.17, 0.12, 0.24], "look": [0, 0, 0], "fov": 28,
                      "dof": {"focus": 0.30, "cinf": 18}},
        },
    },
    "water_drop": {
        "base": {"r": 0.11},
        "lights": [_spot([0.3, 0.65, -0.4], "#bfe6ff", 14, 34), _pt([-0.4, 0.15, 0.45], "#ffd29e", 2.0)],
        "views": {
            "far": {"pos": [0.34, 0.15, 0.62], "look": [0, 0.03, 0], "fov": 36},
            "mid": {"pos": [0.22, 0.10, 0.38], "look": [0, 0.03, 0], "fov": 32},
            "macro": {"pos": [0.16, 0.07, 0.26], "look": [0, 0.02, 0], "fov": 28,
                      "dof": {"focus": 0.21, "cinf": 12}},
        },
    },
    "muscle_fiber": {
        "base": {"r": 0.14, "len": 0.42},
        "lights": [_spot([0.4, 0.55, 0.45], "#ffd8c4", 12, 36), _pt([-0.4, 0.3, -0.45], "#7ea8ff", 2.4)],
        "views": {
            "far": {"pos": [0.46, 0.22, 0.72], "look": [0, 0, 0], "fov": 36},
            "mid": {"pos": [0.30, 0.14, 0.44], "look": [0.04, 0, 0], "fov": 32},
            "macro": {"pos": [0.22, 0.08, 0.24], "look": [0.12, 0, 0], "fov": 28,
                      "dof": {"focus": 0.27, "cinf": 20}},
        },
    },
    "bone_section": {
        "base": {"r": 0.12, "h": 0.36},
        "lights": [_spot([0.45, 0.65, 0.55], "#ffe8c8", 4.2, 36), _pt([-0.45, 0.25, -0.4], "#7aa4ff", 1.4)],
        "views": {
            "far": {"pos": [0.18, 0.24, 0.72], "look": [0, 0, 0], "fov": 36},
            "mid": {"pos": [0.14, 0.16, 0.42], "look": [0, 0, 0], "fov": 32},
            "macro": {"pos": [0.10, 0.10, 0.25], "look": [0, 0.02, 0], "fov": 28,
                      "dof": {"focus": 0.22, "cinf": 14}},
        },
    },
}


def render_hero(name, out_dir, style="cinema3d-night"):
    spec = HERO_SPECS[name]
    os.makedirs(out_dir, exist_ok=True)
    panels = []
    timings = {}
    for detail in ("far", "mid", "macro"):
        vw = spec["views"][detail]
        sid = f"H_{name.upper()}_{detail.upper()}"
        params = {
            "set": "black",
            "void_ok": True,
            "props": [{"id": "h", "type": name, "detail": detail, "at": [0, 0, 0], **spec["base"]}],
            "lights": spec["lights"],
            "camera": [{"u": 0, "pos": vw["pos"], "look": vw["look"], "fov": vw["fov"]}],
            **({"dof": vw["dof"]} if vw.get("dof") else {}),
        }
        job = codeshot.job_for(TEST, {}, {"id": sid, "code": {"scene": "stage", "params": params}}, 4, style)
        fdir = codeshot.frames_dir(TEST, sid)
        if os.path.isdir(fdir):
            shutil.rmtree(fdir)
        t0 = time.perf_counter()
        coderender.render(job, fdir, [0, 1], workers=1, log=lambda _m: None)
        dt = time.perf_counter() - t0
        timings[detail] = round(dt / 2, 3)
        im = Image.open(os.path.join(fdir, "f0000.jpg")).convert("RGB")
        panels.append((detail, im))

    pw, ph = 360, 640
    sheet = Image.new("RGB", (pw * 3 + 24, ph + 44), (8, 10, 14))
    dr = ImageDraw.Draw(sheet)
    for idx, (det, im) in enumerate(panels):
        x0 = 6 + idx * (pw + 6)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x0, 36))
        dr.text((x0 + 10, 10), f"{name} · {det} ({timings[det]:.2f}s/f)", fill=(235, 240, 248))
    dst = os.path.join(out_dir, f"{name}.jpg")
    sheet.save(dst, quality=92)
    return dst, timings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="?", default=",".join(HERO_SPECS.keys()))
    ap.add_argument("--out", default=os.path.join("qa", "round28", "hero"))
    ap.add_argument("--style", default="cinema3d-night")
    a = ap.parse_args()
    names = [x.strip() for x in a.names.split(",") if x.strip()]
    for n in names:
        dst, tm = render_hero(n, os.path.join(ROOT, a.out), a.style)
        print(f"{n:14s} -> {os.path.relpath(dst, ROOT)}  {tm}", flush=True)


if __name__ == "__main__":
    main()
