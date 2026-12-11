"""Vòng 28 (WP-2) — Contact sheet kiểm 5 preset `light_rig` + đo `lightcheck` kèm mặt nạ phẳng (`renderMask`).

    python scripts/lightrigs_sheet.py [--out qa/round28/wp2/lightrigs-sheet.jpg]
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vidlib import codeshot, lightcheck  # noqa: E402

TEST = os.path.join(ROOT, "projects", "_hero_lookdev")
RIGS = ("three_point", "rim_macro", "product_soft", "practical_night", "silhouette")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join("qa", "round28", "wp2", "lightrigs-sheet.jpg"))
    ap.add_argument("--style", default="cinema3d-night")
    a = ap.parse_args()

    out_path = os.path.join(ROOT, a.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    panels = []
    for rig in RIGS:
        params = {
            "set": "black",
            "void_ok": True,
            "light_rig": rig,
            "light_sweep": {"u": [0.2, 0.8], "intensity": 3.5} if rig == "product_soft" else None,
            "props": [
                {"id": "t", "type": "tire", "detail": "macro", "r": 0.34, "width": 0.22, "hairs": 380, "at": [0, 0, 0]},
            ],
            "camera": [
                {"u": 0, "pos": [0.24, 0.42, 0.26], "look": [-0.04, 0.355, 0.0], "fov": 28},
                {"u": 1, "pos": [0.18, 0.41, 0.24], "look": [-0.04, 0.355, 0.0], "fov": 28},
            ],
            "dof": {"focus": 0.36, "cinf": 22, "near": 1.4},
        }
        if params["light_sweep"] is None:
            del params["light_sweep"]
        sid = f"LR_{rig.upper()}"
        job = codeshot.job_for(TEST, {}, {"id": sid, "code": {"scene": "stage", "params": params}}, 10, a.style)
        rgb, mask = lightcheck.render_with_mask(job, frame=5)
        m = lightcheck.measure_frame(rgb, mask=mask, black_min=0.35)
        msg, ok = lightcheck.verdict(m)
        print(f"{rig:16s} ok={ok}  {msg}", flush=True)
        panels.append((rig, rgb, m, ok))

    pw, ph = 324, 576
    sheet = Image.new("RGB", (pw * len(panels) + 12 * (len(panels) + 1), ph + 64), (8, 10, 14))
    dr = ImageDraw.Draw(sheet)
    for i, (rig, im, m, ok) in enumerate(panels):
        x0 = 12 + i * (pw + 12)
        sheet.paste(im.resize((pw, ph), Image.Resampling.LANCZOS), (x0, 56))
        col = (120, 235, 160) if ok else (245, 195, 85)
        dr.text((x0 + 6, 8), f"{rig} ({'OK' if ok else 'WARN'})", fill=col)
        dr.text(
            (x0 + 6, 28),
            f"blk {m['bg_black_ratio']:.0%} · ctr {m['hero_bg_contrast']:.0f} · rim {m['rim_luma']:.0f}",
            fill=(220, 226, 236),
        )
    sheet.save(out_path, quality=92)
    print("saved ->", os.path.relpath(out_path, ROOT))


if __name__ == "__main__":
    main()
