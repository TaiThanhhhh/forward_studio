"""Vòng 28 (WP-3 + DỪNG 1) — Dựng `tire-probe-after.jpg`, tờ so sánh 3 cột (trước / sau / tham chiếu) và kiểm WP-3."""
import os
import shutil
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vidlib import codeshot, coderender, lightcheck  # noqa: E402
from vidlib.common import save_json  # noqa: E402

TEST = os.path.join(ROOT, "projects", "_hero_lookdev")


def render_stop1():
    probe_dir = os.path.join(ROOT, "qa", "round28", "probe")
    os.makedirs(probe_dir, exist_ok=True)

    # Cảnh macro mặt gai lốp + râu cao su bằng nâng cấp WP-1 (hero tire + PBR),
    # WP-2 (light_rig rim_macro giữ cao su màu than chì + viền sợi phát sáng cam), WP-3 (lens 50mm + macro DOF)
    spec = {
        "style": "cinema3d-night",
        "shots": [
            {
                "name": "tire-probe-after",
                "frames": 60,
                "stills": [28],
                "params": {
                    "set": "black",
                    "void_ok": True,
                    "light_rig": {
                        "name": "rim_macro",
                        "target": "tire",
                        "key_color": "#dce4f4",
                        "key_mult": 0.92,
                        "fill_color": "#c8d8f0",
                        "fill_mult": 2.4,
                        "rim_a_color": "#ff8e2c",
                        "rim_b_color": "#ff9e44",
                        "rim_mult": 1.35,
                        "env": 0.72,
                        "exposure": 0.94,
                        "fog_exp": 0.036,
                        "fog_color": "#050609",
                        "volumetric": True,
                        "vol_color": "#ff9438",
                        "vol_opacity": 0.02,
                    },
                    "props": [
                        {
                            "id": "tire",
                            "type": "tire",
                            "detail": "macro",
                            "r": 0.36,
                            "width": 0.25,
                            "tread_count": 56,
                            "hairs": 210,
                            "hair_len": 0.044,
                            "hair_r": 0.00145,
                            "hair_bend": 0.22,
                            "material": "rubber_new",
                            "hair_material": "rubber_hair",
                            "rim_hub": False,
                            "at": [0, 0, 0],
                        }
                    ],
                    "camera": [
                        {"u": 0, "pos": [0.27, 0.432, 0.25], "look": [-0.05, 0.402, -0.02], "lens": 50},
                        {"u": 1, "pos": [0.21, 0.425, 0.22], "look": [-0.05, 0.404, -0.02], "lens": 50, "ease": "sine"},
                    ],
                    "dof": {"focus": 0.33, "aperture": 2.8, "lens": 50, "near": 1.45},
                },
            }
        ],
    }
    save_json(os.path.join(probe_dir, "tire-probe-after.json"), spec)

    sh = spec["shots"][0]
    shot_cfg = {"id": "R28_TIRE_AFTER", "code": {"scene": "stage", "params": sh["params"]}}
    job = codeshot.job_for(TEST, {}, shot_cfg, 60, spec["style"])
    rgb, mask = lightcheck.render_with_mask(job, frame=28, out_dir=None)
    after_path = os.path.join(probe_dir, "tire-probe-after.jpg")
    rgb.save(after_path, quality=95)
    m = lightcheck.measure_frame(rgb, mask=mask, black_min=0.35)
    msg, ok = lightcheck.verdict(m)
    print(f"STOP1 tire-probe-after: ok={ok}  {msg}", flush=True)

    # Ghép tờ so sánh 3 cột: TRƯỚC | SAU WP-1..3 | THAM CHIẾU
    now_path = os.path.join(probe_dir, "tire-probe-now.jpg")
    ref_path = os.path.join(probe_dir, "reference-ad.jpg")
    im_now = Image.open(now_path).convert("RGB")
    im_ref = Image.open(ref_path).convert("RGB")
    rw, rh = im_ref.size
    im_ref_crop = im_ref.crop((int(rw * 0.54), int(rh * 0.27), int(rw * 0.96), int(rh * 0.69)))

    pw, ph = 540, 960
    sheet = Image.new("RGB", (pw * 3 + 48, ph + 68), (8, 10, 14))
    dr = ImageDraw.Draw(sheet)
    cols = [
        ("TRUOC (tire-probe-now)", im_now, (230, 145, 110)),
        ("SAU WP-1..WP-3 (tire-probe-after)", rgb, (125, 235, 165)),
        ("THAM CHIEU (crop ben phai)", im_ref_crop, (240, 210, 120)),
    ]
    for i, (title, im, color) in enumerate(cols):
        x0 = 12 + i * (pw + 12)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x0, 56))
        dr.text((x0 + 12, 18), title, fill=color)
    cmp_path = os.path.join(probe_dir, "tire-compare.jpg")
    sheet.save(cmp_path, quality=93)
    print("saved ->", os.path.relpath(cmp_path, ROOT))


def render_wp3_sheet():
    out_dir = os.path.join(ROOT, "qa", "round28", "wp3")
    os.makedirs(out_dir, exist_ok=True)
    tire_prop = {"id": "t", "type": "tire", "detail": "macro", "r": 0.34, "width": 0.22, "hairs": 220, "rim_hub": False}
    cases = [
        ("macro_slide_lens85", {
            "set": "black", "void_ok": True, "light_rig": "rim_macro",
            "props": [tire_prop],
            "camera": {"move": "macro_slide", "of": "t", "lens": 85, "aperture": 2.4, "dist": 0.42},
        }, 15),
        ("focus_pull_rack", {
            "set": "black", "void_ok": True, "light_rig": "three_point",
            "props": [
                {"id": "front", "type": "bolt", "detail": "macro", "at": [-0.14, 0, 0.22]},
                {"id": "back", "type": "bulb", "detail": "macro", "at": [0.14, 0, -0.22], "hot": 0.9},
            ],
            "camera": {
                "move": "rack", "of": "front", "lens": 50, "aperture": 2.0, "dist": 0.65,
                "focus_pull": [{"u": 0, "focus": "prop:front"}, {"u": 1, "focus": "prop:back", "ease": "sine"}],
            },
        }, 28),
        ("explode_bulb", {
            "set": "black", "void_ok": True, "light_rig": "product_soft",
            "props": [{"id": "b", "type": "bulb", "detail": "mid", "s": 0.26, "hot": 0.9}],
            "camera": {"move": "orbit_slow", "of": "b", "lens": 50, "dist": 1.15, "angle": 65},
            "explode": {
                "of": "b", "axis": "y", "spread": 0.12, "u": [0.1, 0.9],
                "labels": [{"part": 0, "text": "Glass globe"}, {"part": 1, "text": "Edison base"}],
            },
        }, 16),
    ]
    panels = []
    for name, params, frame in cases:
        sid = f"WP3_{name.upper()}"
        job = codeshot.job_for(TEST, {}, {"id": sid, "code": {"scene": "stage", "params": params}}, 30, "cinema3d-night")
        fd = codeshot.frames_dir(TEST, sid)
        if os.path.isdir(fd):
            shutil.rmtree(fd)
        coderender.render(job, fd, [frame], workers=1, log=lambda _m: None)
        panels.append((name, Image.open(os.path.join(fd, f"f{frame:04d}.jpg")).convert("RGB")))

    pw, ph = 360, 640
    sheet = Image.new("RGB", (pw * 3 + 24, ph + 44), (8, 10, 14))
    dr = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(panels):
        x0 = 6 + i * (pw + 6)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x0, 36))
        dr.text((x0 + 10, 10), name, fill=(235, 240, 248))
    dst = os.path.join(out_dir, "wp3-lens-explode.jpg")
    sheet.save(dst, quality=92)
    print("saved ->", os.path.relpath(dst, ROOT))


if __name__ == "__main__":
    render_stop1()
    render_wp3_sheet()
