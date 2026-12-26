"""Canh khung cho cú máy liền: chỉnh `dist` và điểm nhìn của từng mốc để tiêu đề và phụ đề không đè vật chính (D-041).

  python scripts/fit_flight.py <slug> [--rounds 3] [--check]      # --check: chỉ đo, không ghi

Đo bằng chính hộp vật thể engine ghi (không vẽ khung nào, không cần phông cảnh) theo thời lượng thật của
`work/timeline.json` (chưa có giọng đọc thì theo `target_sec`). Ghi thẳng vào `storyboard.json`, nên chạy sau khi sinh nó.
Mốc máy khai được `fit` = trần lùi máy riêng: 0 = giữ nguyên (máy đang che một lần cắt nhảy), 1 = chỉ dời hình lên xuống.
"""

import argparse
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vidlib.common import load_json, save_json  # noqa: E402

W, H = 1080, 1920
TITLE = (265, 335)  # tiêu đề chương
CAPTION = (140, 1431, 940, 1569)  # cột chữ phụ đề, đã cộng lề
ZOOM = [1 + 0.03 * i for i in range(14)]  # lùi máy tối đa 39%
SHIFT = range(-260, 341, 20)  # hạ/nâng hình (điểm ảnh)
FAR = 0.55  # khung ở giữa hai mốc chỉ nghe theo mốc này chừng ấy (máy đang rời đi)


def cover(box, b):
    x0, y0, x1, y1 = box
    return max(0, min(x1, b[2]) - max(x0, b[0])) * max(0, min(y1, b[3]) - max(y0, b[1])) / max(1e-6, (x1 - x0) * (y1 - y0))


def moved(b, m, s):
    """Hộp sau khi lùi máy m lần rồi hạ hình s điểm ảnh (gần đúng: co quanh tâm khung)."""
    x0, y0, x1, y1 = (c + (v - c) / m for v, c in zip(b, (W / 2, H / 2, W / 2, H / 2)))
    return [x0, y0 + s, x1, y1 + s]


def hidden(title_box, row, m=1.0, s=0.0):
    """Tỉ lệ diện tích tiêu đề có vật thể nằm dưới."""
    return sum(cover(title_box, moved(p, m, s)) for p in row.get("parts") or [])


def watched(rows, lo, at, hi):
    """[(khung, sức kéo 0..1)] mọi khung mốc `at` còn chi phối: tới giữa đường sang mốc trước (`lo`) và sau (`hi`)."""
    out = []
    for r in rows:
        gap = max(1.0, (at - lo if r["f"] < at else hi - at) / 2)
        far = abs(r["f"] - at) / gap
        if far <= 1:
            out.append((r, 1 - (1 - FAR) * far))
    return out or [(min(rows, key=lambda r: abs(r["f"] - at)), 1.0)] if rows else []


def cost(rows, title_box, zoom, shift):
    """Tiền phạt của một cách canh: chữ đè vật (nặng), phụ đề đè vật bám (vừa), đổi khung nhiều (nhẹ)."""
    t = c = cut = tag = 0.0
    for r, pull in rows:
        m, s = 1 + (zoom - 1) * pull, shift * pull
        for lb in r.get("labels") or []:  # nhãn giữ cỡ trên hình, chỉ dời chỗ theo vật nó chú thích
            q = moved([(lb["box"][0] + lb["box"][2]) / 2, (lb["box"][1] + lb["box"][3]) / 2] * 2, m, s)
            hx, hy = (lb["box"][2] - lb["box"][0]) / 2, (lb["box"][3] - lb["box"][1]) / 2
            q = [q[0] - hx, q[1] - hy, q[2] + hx, q[3] + hy]
            tag += max(cover(q, (0, 190, W, 365)), cover(q, CAPTION)) + (q[0] < 30 or q[2] > W - 30)
        if title_box:
            t += max(0.0, hidden(title_box, r, m, s) - 0.03)
        q = moved(r["box"], m, s)
        c += max(0.0, cover(CAPTION, q) - 0.03)
        cut += max(0.0, 350 - q[1]) / 400 if q[3] - q[1] < 1150 else 0.0
    n = max(1, len(rows))
    clash = 12 * min(1.0, t / n) + (4 if t > 0 else 0) + (6 * tag + 9 * c + 1.5 * cut) / n + (2 if c > 0 else 0)
    return clash + 2.2 * (zoom - 1) + abs(shift) / 500


def best(rows, title_box, most):
    tried = ((cost(rows, title_box, m, s), m, s) for m in ZOOM if m <= max(1, most) + 1e-6 for s in SHIFT)
    return min(tried, key=lambda q: (round(q[0], 4), q[1], abs(q[2])))


def shift_key(key, m, s):
    """Áp (lùi m, hạ hình s px) vào một mốc máy: dời điểm nhìn theo trục đứng của khung hình."""
    dist = float(key.get("dist", 4)) * m
    el, az = math.radians(key.get("elev", 14)), math.radians(key.get("azim", 0))
    d = s * 2 * dist * math.tan(math.radians(key.get("fov", 30)) / 2) / H
    up = (-math.sin(el) * math.sin(az), math.cos(el), -math.sin(el) * math.cos(az))
    name = "look_offset" if key.get("of") else "look"
    base = key.get(name) or [0, 0, 0]
    return {**key, "dist": round(dist, 3), name: [round(v + d * u, 4) for v, u in zip(base, up)]}


def boxes(sb, segs, sids, words=None):
    """{shot: subject_boxes} — dựng cảnh không phông rồi hỏi engine."""
    from engines import adapter  # noqa: PLC0415
    from vidlib.render import coderender, codeshot  # noqa: PLC0415

    shots = {s["id"]: s for s in sb["shots"]}

    def one(sid):
        p = {**codeshot.take_shot(sb, shots[sid], segs, locked=words)["code"]["params"], "story_film": True}
        p.pop("env", None)
        if isinstance(p.get("soul"), dict):  # bóng nắng, phản chiếu, lá bay không đổi chỗ vật nào: bỏ khi đo cho nhanh
            p["soul"] = {**p["soul"], "place": False}
        work = os.path.join("qa", "_fit", f"{sb['slug'][:24]}_{sid}")  # máy chủ của engine chỉ đọc file trong repo
        spec = adapter.ShotSpec(
            sid=sid, engine="three", scene="stage", params=p, frames=segs[sid]["n"], fps=30, width=W, height=H,
            style=sb["style"], work=work,
        )
        return coderender.meta(adapter.get("three").job(spec)).get("subject_boxes") or []

    with ThreadPoolExecutor(3) as ex:
        return dict(zip(sids, ex.map(one, sids)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("slug")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    from vidlib import storyboard  # noqa: PLC0415
    from vidlib.plan import wordsync  # noqa: PLC0415
    from vidlib.plan.takes import scene_of  # noqa: PLC0415
    from vidlib.render import hud  # noqa: PLC0415

    proj = os.path.join(ROOT, "projects", a.slug)
    path = os.path.join(proj, "storyboard.json")
    raw = load_json(path, None)
    tl = {s["sid"]: s for s in (load_json(os.path.join(proj, "work", "timeline.json"), {}) or {}).get("segments") or []}
    words = wordsync.locked_marks(os.path.join(proj, "work"))
    zoom = [1.0] * len(raw["takes"]["T1"]["flight"])  # tổng đã lùi
    got, stale = {}, None  # chỉ đo lại cảnh thuộc nơi có mốc máy vừa đổi
    for it in range(a.rounds + 1):
        sb = storyboard.normalize({**raw, "style_resolved": raw["style"]})
        segs, f = {}, 0
        for s in sb["shots"]:
            n = int(tl[s["id"]]["n"]) if s["id"] in tl else int(s["target_sec"] * 30)
            segs[s["id"]] = {"start_f": f, "n": n}
            f += n
        sids = list(segs)
        got.update(boxes(sb, segs, [s for s in sids if stale is None or s in stale], words))
        title = {}
        for sid in sids:
            text = hud.resolve_chapter_step(sb, sb["story_hud"], sid)["text"] or ""
            half = min(0.41 * W, 20 * len(text))
            title[sid] = (W / 2 - half, TITLE[0], W / 2 + half, TITLE[1]) if text else None
        over = [r for sid in sids for r in got[sid] if title[sid] and hidden(title[sid], r) > 0.05]
        caps = [r for sid in sids for r in got[sid] if cover(CAPTION, r["box"]) > 0.12]
        total = max(1, sum(len(v) for v in got.values()))
        print(f"  vòng {it}: tiêu đề đè hình {len(over) / total:.0%} · phụ đề đè vật bám {len(caps) / total:.0%} số khung")
        clear = stale == set() or (it > 0 and len(over) + len(caps) < 0.02 * total)
        if a.check or it == a.rounds or clear:
            for sid in sids:  # còn đè ở đâu: khoảng u của cảnh
                n = max(1, segs[sid]["n"] - 1)
                hit = {
                    "tiêu đề": [r["f"] / n for r in got[sid] if title[sid] and hidden(title[sid], r) > 0.05],
                    "phụ đề": [r["f"] / n for r in got[sid] if cover(CAPTION, r["box"]) > 0.12],
                }
                for name, u in hit.items():
                    if u:
                        print(f"    {sid} {name}: u {min(u):.2f}–{max(u):.2f} ({len(u)}/{len(got[sid])} khung)")
            break
        wordsync.place_take_words(raw["takes"], raw["shots"], segs, locked=words)  # mốc máy ghi theo từ → có `u` để căn
        flight = raw["takes"]["T1"]["flight"]
        out = []
        for i, k in enumerate(flight[:-1]):
            at = k["u"] * (segs[k["shot"]]["n"] - 1)
            beside = [q["u"] * (segs[k["shot"]]["n"] - 1) for q in flight if q["shot"] == k["shot"]]
            lo = max((x for x in beside if x < at), default=-1.0)  # mốc liền trước trong cùng cảnh; không có thì tới mép
            hi = min((x for x in beside if x > at), default=2.0 * segs[k["shot"]]["n"])
            rows = watched(got[k["shot"]], 2 * lo - at if lo < 0 else lo, at, hi)
            _, m, s = (
                best(rows, title[k["shot"]], float(k.get("fit", 1.4)) / zoom[i]) if rows and k.get("fit") != 0 else (0, 1, 0)
            )
            step = 1.0 if it == 0 else 0.7  # các vòng sau chỉ đi một phần để không dao động
            m = 1 + (m - 1) * step
            zoom[i] *= m
            out.append(shift_key(k, m, s * step) if (m, s) != (1, 0) else k)
        same = {k["shot"] for k, new in zip(flight, out) if new is not k}
        stale = {s for m in same for s in scene_of(sb["takes"]["T1"], m, sids)[1]}
        close = {k: flight[-1][k] for k in ("shot", "u", "of", "subject") if k in flight[-1]}  # khung cuối = khung đầu
        raw["takes"]["T1"]["flight"] = [*out, {**out[0], **close}]
    if not a.check:
        save_json(path, raw)
        print(f"✔ {path}")


if __name__ == "__main__":
    main()
