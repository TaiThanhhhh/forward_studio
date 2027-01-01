"""D-057 — phần "đạo diễn" của phim Blender: góc máy, nhãn, bìa, âm thanh. Không import bpy.

Mỗi phim có hai file:  scripts/films/<key>.py  (CAMS, COVERS, FOLEY…)  và  engines/closeup/films/<key>.py  (STAGES: người, đồ, chuyển động).
Lời nằm ở scripts/films/text/<key>.json. Ghép và xem thử: `python scripts/films/make.py --help`."""


def at(shot, when, nth=1):
    """Mốc thời gian: `when` = từ đang đọc hoặc phần câu 0..1."""
    return {"shot": shot, **({"word": when, "nth": nth} if isinstance(when, str) else {"u": when})}


def cam(stage, *keys, **kw):
    """Một góc máy: cam("moon", (câu, từ|u, chỗ đặt máy, chỗ nhìn, ống kính mm[, {fstop, roll, focus, nth}]), …, chip=[x, y], hand=1.0, soft=0).

    Chỗ = (x, y, z) mét, hoặc ("hero.eyes", dx, dy, dz) = khớp của người, hoặc ("@ten", dx, dy, dz) = S.track.
    soft=20: mốc theo người đang bước/chạy được lấy trung bình ±20 khung cho máy khỏi nhún; stick=0..1: phần nhún máy giữ lại (cao thì hậu cảnh rung, QA đỏ; cận mặt người chạy nên quay chậm m.slow(0.4, f0)).
    Máy lướt êm qua các mốc rồi cắt sang góc sau; góc sau bắt đầu ở mốc đầu tiên của nó, nên mốc cuối của góc trước chỉ để tính đường lướt."""
    rows = []
    for shot, when, pos, look, lens, *more in keys:
        more = dict(more[0]) if more else {}
        rows.append({**at(shot, when, more.pop("nth", 1)), "pos": list(pos), "look": list(look), "lens": lens, **more})
        if "focus" in rows[-1]:
            rows[-1]["focus"] = list(rows[-1]["focus"])
    return {"stage": stage, "keys": rows, **kw}


def sound(shot, word, name, gain=-8, nth=1):
    """Tiếng động đúng lúc một từ (hoặc u) được đọc. Tên: `python scripts/films/make.py sounds`."""
    return {**at(shot, word, nth), "name": name, "gain": gain}


def rhythm(a, b, name, every, gain=-10):
    """Tiếng lặp đều (bước chân, nhịp thở): từ mốc a = (câu, từ|u) tới b, mỗi `every` giây một lần. Bước chạy ~0.35, bước đi ~0.55."""
    return {**at(*a), "until": at(*b), "name": name, "every": every, "gain": gain}
