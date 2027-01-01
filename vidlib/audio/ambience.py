"""Tiếng hiện trường cho phim "có hồn" (D-048): nền của từng nơi (mưa, gió, chim, phòng gym, khán đài…) và tiếng bám hình.

Bật cùng `takes.<id>.soul`. Mỗi nơi (`env.kind`) có công thức nền ở config/ambience.json; bước chân lấy đúng lúc chân chạm
đất từ đường `x` của nhân vật; tiếng riêng ghi ở `takes.<id>.foley: [{shot, word | u, name, gain?, pan?, dur?}]` nên rơi đúng
từ đang đọc. Tất cả tổng hợp bằng code (không file bản quyền, không tốn API), tất định theo `seed`. Trả một stem stereo,
mix.py khoá mức."""

import copy
import os

import numpy as np

from ..common import CONFIG_DIR, FPS, db2amp, load_json

CFG = os.path.join(CONFIG_DIR, "ambience.json")


def config():
    return load_json(CFG, {}) or {}


# ── khối dựng tiếng ────────────────────────────────────────────────────────────────
def _band(x, lo, hi, sr, tilt=0.0):
    """Lọc băng thông bằng FFT, `tilt` = dốc phổ (âm: tối dần lên cao)."""
    f = np.fft.rfftfreq(len(x), 1 / sr)
    g = 1 / np.sqrt(1 + (f / hi) ** 6) / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 6)
    if tilt:
        g *= (np.maximum(f, lo) / lo) ** tilt
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def _unit(x):
    return x / (np.sqrt(np.mean(x**2)) + 1e-12)


def _hiss(n, rng, lo, hi, sr, tilt=0.0):
    """Tiếng ồn stereo hai kênh lệch nhau (rộng), RMS = 1."""
    a, b = rng.standard_normal(n), rng.standard_normal(n)
    return np.stack(
        [_unit(_band(0.8 * a + 0.6 * b, lo, hi, sr, tilt)), _unit(_band(0.8 * a - 0.6 * b, lo, hi, sr, tilt))], 1
    )


def _slow(n, rng, hz, sr, lo=0.0, hi=1.0):
    """Đường lên xuống chậm ngẫu nhiên (nội suy cos) trong [lo, hi]."""
    k = max(3, int(n / sr * hz) + 3)
    p, t = rng.uniform(0, 1, k), np.linspace(0, k - 1.001, n)
    i = t.astype(int)
    u = (1 - np.cos((t - i) * np.pi)) / 2
    return lo + (hi - lo) * (p[i] * (1 - u) + p[np.minimum(i + 1, k - 1)] * u)


def _pan(mono, p):
    """p −1 trái … 1 phải, giữ công suất."""
    a = (p + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], 1)


def _room(x, rng, sr, sec=0.7, wet=0.25):
    """Vang phòng: chập với tiếng ồn tắt dần."""
    m = int(sec * sr)
    ir = rng.standard_normal((m, 2)) * np.exp(-6.0 * np.arange(m) / m)[:, None]
    ir /= np.sqrt((ir**2).sum(0))
    n = len(x) + m
    w = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], n) * np.fft.rfft(ir[:, c], n), n) for c in (0, 1)], 1)[: len(x)]
    return x * (1 - wet) + w * wet


def _put(out, x, t, sr):
    i = int(round(t * sr))
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, len(out) - i)]
    out[i : i + len(x)] += x


def _tone(freqs, amps, decays, d, sr):
    t = np.arange(int(d * sr)) / sr
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / k) for f, a, k in zip(freqs, amps, decays))


# ── nền từng nơi ───────────────────────────────────────────────────────────────────
def _chirps(n, rng, sr, every=1.6):
    out, t = np.zeros((n, 2)), rng.uniform(0.1, 0.8)
    while t < n / sr:
        base, k, p, g = rng.uniform(2700, 4800), rng.integers(2, 6), rng.uniform(-0.9, 0.9), rng.uniform(0.25, 1)
        for j in range(k):
            d = rng.uniform(0.05, 0.12)
            m = int(d * sr)
            u = np.arange(m) / m
            f = base * (1 + 0.22 * np.sin(np.pi * u * rng.uniform(0.6, 1.8)) + 0.06 * np.sin(2 * np.pi * 26 * u * d * 10))
            _put(out, _pan(g * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * u) ** 2, p), t + j * (d + 0.05), sr)
        t += every * rng.uniform(0.5, 1.6)
    return _room(out, rng, sr, 1.1, 0.45) * 3


def _murmur(n, rng, sr, voices=9):
    out = np.zeros((n, 2))
    for _ in range(voices):
        syl = np.clip(_slow(n, rng, 5.5, sr, -0.5, 1), 0, 1) * np.clip(_slow(n, rng, 0.5, sr, -0.4, 1), 0, 1)
        f0 = rng.uniform(260, 620)
        out += _pan(_unit(_band(rng.standard_normal(n), f0, f0 * 2.6, sr, -0.6)) * syl, rng.uniform(-0.9, 0.9))
    return _room(_unit(out), rng, sr, 0.9, 0.5)


def _clanks(n, rng, sr, every=2.4):
    out, t = np.zeros((n, 2)), rng.uniform(0.3, 1.2)
    while t < n / sr:
        k = rng.uniform(0.8, 1.25)
        x = _tone(
            [410 * k, 985 * k, 1730 * k, 2610 * k, 3900 * k],
            [1, 0.8, 0.6, 0.35, 0.2],
            [0.09, 0.16, 0.12, 0.08, 0.05],
            0.7,
            sr,
        )
        for j in range(rng.integers(1, 3)):
            _put(out, _pan(x * rng.uniform(0.3, 1) * (0.5**j), rng.uniform(-0.9, 0.9)), t + 0.11 * j, sr)
        t += every * rng.uniform(0.5, 1.7)
    return _room(out, rng, sr, 1.2, 0.6) * 2.2


def _drops(n, rng, sr, rate=46):
    out = np.zeros((n, 2))
    for t in rng.uniform(0, n / sr, int(rate * n / sr)):
        f, d = rng.uniform(1300, 5200), rng.uniform(0.004, 0.018)
        _put(
            out,
            _pan(rng.uniform(0.1, 1) ** 2 * _tone([f, f * 1.7], [1, 0.4], [d, d / 2], 6 * d, sr), rng.uniform(-1, 1)),
            t,
            sr,
        )
    return out * 3


def _hum(n, sr, hz):
    t = np.arange(n) / sr
    x = sum(a * np.sin(2 * np.pi * hz * k * t + k) for k, a in ((1, 1), (2, 0.6), (3, 0.25), (5, 0.12)))
    return np.stack([_unit(x), _unit(np.roll(x, 211))], 1)


def _cars(n, rng, sr, every=5.0):
    out, t = _hiss(n, rng, 90, 1300, sr, -0.5), np.arange(n) / sr
    env, t0 = np.full(n, 0.12), rng.uniform(0, 3)
    while t0 < n / sr:
        env += rng.uniform(0.3, 1) * np.exp(-(((t - t0) / rng.uniform(0.7, 1.4)) ** 2))
        t0 += every * rng.uniform(0.6, 1.5)
    return out * env[:, None]


LAYERS = {
    "rain": lambda n, r, sr: (
        0.75 * _hiss(n, r, 500, 9000, sr, -0.25) * _slow(n, r, 0.6, sr, 0.8, 1.1)[:, None]
        + 0.5 * _hiss(n, r, 60, 380, sr)
        + _drops(n, r, sr)
    ),
    "wind": lambda n, r, sr: (
        _hiss(n, r, 90, 620, sr, -0.3) * _slow(n, r, 0.45, sr, 0.35, 1.2)[:, None]
        + 0.22 * _hiss(n, r, 600, 2400, sr) * (_slow(n, r, 0.5, sr) ** 2)[:, None]
    ),
    "leaves": lambda n, r, sr: _hiss(n, r, 1400, 7000, sr, -0.4) * (_slow(n, r, 0.6, sr) ** 1.5)[:, None],
    "birds": lambda n, r, sr: _chirps(n, r, sr),
    "murmur": lambda n, r, sr: _murmur(n, r, sr),
    "roar": lambda n, r, sr: (
        _room(_hiss(n, r, 260, 2300, sr, -0.5), r, sr, 1.6, 0.5) * _slow(n, r, 0.5, sr, 0.55, 1.2)[:, None]
    ),
    "clanks": lambda n, r, sr: _clanks(n, r, sr),
    "room": lambda n, r, sr: _hiss(n, r, 60, 520, sr, -0.6),
    "fan": lambda n, r, sr: (
        _hiss(n, r, 70, 1100, sr, -0.5) * _slow(n, r, 0.8, sr, 0.85, 1.1)[:, None] + 0.25 * _hum(n, sr, 97)
    ),
    "hum": lambda n, r, sr: _hum(n, sr, 60),
    "cars": lambda n, r, sr: _cars(n, r, sr),
    "water": lambda n, r, sr: _hiss(n, r, 250, 2600, sr, -0.5) * _slow(n, r, 0.9, sr, 0.25, 1.1)[:, None],
}


# ── tiếng động ─────────────────────────────────────────────────────────────────────
def _burst(rng, sr, d, lo, hi, decay, attack=0.002):
    m = int(d * sr)
    t = np.arange(m) / sr
    return _unit(_band(rng.standard_normal(m), lo, hi, sr)) * np.exp(-t / decay) * np.minimum(1, t / attack)


def _drop_tone(sr, f0, f1, d, decay):
    t = np.arange(int(d * sr)) / sr
    return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 28)) / sr) * np.exp(-t / decay)


def _step(rng, sr, thump, lo, hi, hiss, tail):
    k = rng.uniform(0.9, 1.12)
    x = thump * _drop_tone(sr, 150 * k, 62 * k, 0.22, 0.035)
    y = hiss * _burst(rng, sr, 0.22, lo * k, hi * k, tail)
    return x[: len(y)] + y[: len(x)]


def _crunch(rng, sr):
    out = 0.35 * _step(rng, sr, 1, 200, 900, 0.3, 0.03)
    for t in np.sort(rng.uniform(0, 0.13, 14)):
        g = _burst(rng, sr, 0.03, 900, 6000, 0.007) * rng.uniform(0.2, 0.7)
        i = int(t * sr)
        g = g[: len(out) - i]
        out[i : i + len(g)] += g
    return out


def _swell(rng, sr, d, lo, hi, peak=0.6):
    m = int(d * sr)
    u = np.arange(m) / m
    return _unit(_band(rng.standard_normal(m), lo, hi, sr, -0.3)) * np.where(u < peak, u / peak, (1 - u) / (1 - peak)) ** 1.6


def _pad(a, n):
    return np.pad(a, (0, max(0, n - len(a))))[:n]


def _brake(rng, sr, d):
    m = int(d * sr)
    t = np.arange(m) / sr
    u = t / d
    grit = 0.6 + 0.4 * _unit(_band(rng.standard_normal(m), 20, 70, sr))
    x = sum(
        a * np.sin(2 * np.pi * f * (1 - 0.12 * u) * t + p)
        for f, a, p in ((830, 1, 0), (1287, 0.8, 1), (2110, 0.6, 2), (3170, 0.35, 3))
    )
    y = (
        (0.35 * x * grit + 0.8 * _unit(_band(rng.standard_normal(m), 500, 5200, sr)))
        * (1 - u) ** 0.7
        * np.minimum(1, t / 0.01)
    )
    c = _tone([95, 180, 420, 940], [1.6, 1, 0.6, 0.4], [0.12, 0.1, 0.07, 0.05], 0.4, sr)
    y[: len(c)] += c[:m]
    return y


def _splash(rng, sr, d):
    """Thân người đập xuống nước: cú bốp phẳng, nước vỡ, rồi giọt rơi lại lộp độp."""
    m = int(d * sr)
    out = 0.9 * _pad(_drop_tone(sr, 130, 46, 0.35, 0.09), m) + 0.95 * _pad(_burst(rng, sr, 0.10, 700, 7500, 0.018, 0.001), m)
    t = np.arange(m) / sr
    broken = _unit(_band(rng.standard_normal(m), 380, 6200, sr, -0.3))
    out += 0.75 * broken * np.minimum(1, t / 0.03) * np.exp(-t / (0.22 * d))
    for at in rng.uniform(0.25, 0.92, int(46 * d)) * d:
        g = 0.16 * rng.uniform(0.3, 1) * _tone([rng.uniform(600, 2400)], [1], [0.012], 0.05, sr)
        i = int(at * sr)
        out[i : i + len(g)] += g[: max(0, m - i)]
    return out


def _bubbles(rng, sr, d):
    """Bọt khí nghe dưới nước: tiếng ùng ục trầm, tần số trượt lên khi bọt nổi."""
    m = int(d * sr)
    out = 0.35 * _swell(rng, sr, d, 90, 520, 0.25)
    for at in np.sort(rng.uniform(0, 0.85, int(30 * d))) * d:
        n = int(rng.uniform(0.03, 0.09) * sr)
        t = np.arange(n) / sr
        g = np.sin(2 * np.pi * rng.uniform(180, 720) * t * (1 + 2.6 * t)) * np.sin(np.pi * np.arange(n) / n)
        g *= rng.uniform(0.15, 0.6) * (1 - at / d * 0.6)
        i = int(at * sr)
        out[i : i + n] += g[: max(0, m - i)]
    return out


SOUNDS = {
    "splash": lambda r, sr, d: _splash(r, sr, d or 1.5),
    "bubbles": lambda r, sr, d: _bubbles(r, sr, d or 1.6),
    "thud": lambda r, sr, d: (
        _pad(_drop_tone(sr, 150, 48, 0.4, 0.075), int(0.4 * sr))
        + 0.3 * _pad(_burst(r, sr, 0.12, 180, 1500, 0.02), int(0.4 * sr))
    ),
    "step_road": lambda r, sr, d: _step(r, sr, 1.0, 500, 3200, 0.28, 0.022),
    "step_wet": lambda r, sr, d: _step(r, sr, 0.7, 1100, 8000, 0.55, 0.06),
    "step_track": lambda r, sr, d: _step(r, sr, 0.9, 300, 1800, 0.3, 0.03),
    "step_belt": lambda r, sr, d: _step(r, sr, 1.2, 200, 1400, 0.35, 0.04),
    "step_snow": lambda r, sr, d: _crunch(r, sr),
    "breath_in": lambda r, sr, d: _swell(r, sr, d or 0.42, 900, 4200, 0.65) * 0.5,
    "breath_out": lambda r, sr, d: _swell(r, sr, d or 0.55, 450, 2400, 0.25) * 0.7,
    "gasp": lambda r, sr, d: _swell(r, sr, 0.32, 1100, 5200, 0.8),
    "heart": lambda r, sr, d: (
        _pad(_drop_tone(sr, 95, 44, 0.16, 0.06), int(0.5 * sr))
        + np.roll(_pad(0.7 * _drop_tone(sr, 80, 40, 0.16, 0.05), int(0.5 * sr)), int(0.19 * sr))
    ),
    "rush": lambda r, sr, d: _swell(r, sr, d or 2.5, 120, 2600, 0.85),
    "whoosh": lambda r, sr, d: _swell(r, sr, d or 0.45, 300, 3800, 0.55),
    "snap": lambda r, sr, d: (
        _tone([310, 720, 1540, 2890], [1, 0.9, 0.7, 0.5], [0.1, 0.16, 0.1, 0.06], 0.6, sr)
        + _pad(_burst(r, sr, 0.1, 900, 9000, 0.012), int(0.6 * sr))
    ),
    "brake": lambda r, sr, d: _brake(r, sr, d or 0.8),
    "ding": lambda r, sr, d: _tone([1318, 2637, 3954], [1, 0.35, 0.12], [0.45, 0.25, 0.1], 1.4, sr) * 0.5,
    "clank": lambda r, sr, d: _tone(
        [402, 968, 1715, 2590, 3870], [1, 0.8, 0.6, 0.35, 0.2], [0.1, 0.2, 0.14, 0.09, 0.05], 0.8, sr
    ),
    "golf_hit": lambda r, sr, d: (
        _tone([1180, 2360, 3890, 5400], [0.8, 1, 0.6, 0.3], [0.018, 0.03, 0.02, 0.01], 0.3, sr)
        + _pad(0.9 * _burst(r, sr, 0.06, 1500, 9000, 0.006), int(0.3 * sr))
    ),
    "drip": lambda r, sr, d: _tone([r.uniform(700, 1500)], [1], [0.03], 0.15, sr) * np.linspace(0.6, 1, int(0.15 * sr)),
    "squeeze": lambda r, sr, d: _swell(r, sr, d or 0.9, 160, 900, 0.5) + 0.0,
    "power_down": lambda r, sr, d: _drop_tone(sr, 900, 110, 0.5, 0.16),
    "power_up": lambda r, sr, d: (
        _pad(_tone([784], [0.7], [0.12], 0.14, sr), int(0.6 * sr))
        + np.roll(_pad(_tone([1175, 2350], [0.8, 0.2], [0.2, 0.1], 0.45, sr), int(0.6 * sr)), int(0.11 * sr))
    ),
    "cheer": lambda r, sr, d: _swell(r, sr, d or 1.8, 350, 2600, 0.35),
    "shiver": lambda r, sr, d: (
        _swell(r, sr, 0.6, 700, 3800, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * np.arange(int(0.6 * sr)) / sr))
    ),
    "clothes": lambda r, sr, d: _swell(r, sr, d or 0.35, 700, 5200, 0.4),
}


def sound(name, rng, sr, dur=None):
    if name not in SOUNDS:
        raise KeyError(f"ambience: không có tiếng '{name}' (có: {', '.join(sorted(SOUNDS))})")
    x = np.asarray(SOUNDS[name](rng, sr, dur), float)
    k = min(len(x), int(0.01 * sr))
    x[-k:] *= np.linspace(1, 0, k)
    return x / (np.abs(x).max() + 1e-12)


# ── lập lịch theo hình ─────────────────────────────────────────────────────────────
def _curve(keys, shots):
    """Khoá {shot, u, v} → (frame[], giá trị[]) trên trục cả cú máy."""
    pts = [
        (shots[k["shot"]][0] + float(k.get("u") or 0) * (shots[k["shot"]][1] - 1), float(k["v"]))
        for k in keys
        if k.get("shot") in shots and "v" in k
    ]
    pts.sort(key=lambda p: p[0])
    return [p[0] for p in pts], [p[1] for p in pts]


def _place(env):
    """Tên nền tiếng của một nơi: `env.sound` (ghi riêng, vd hầm thử đang phun mưa) hoặc chính `env.kind`."""
    return (env.get("sound") or env.get("kind")) if isinstance(env, dict) else env


def footsteps(prop, shots, runs, gait):
    """Giây (từ đầu cú máy) mỗi lần một bàn chân chạm đất: quãng đường qua bội số nửa sải, chỉ ở các đoạn `runs` có hình."""
    keys = (prop.get("tracks") or {}).get("x")
    if not keys:
        return []
    fr, xs = _curve(keys, shots)
    if len(fr) < 2:
        return []
    out, half = [], float(gait["stride"]) / 2
    for a, b in runs:
        f = np.arange(a, b, 0.25)
        k = np.floor((np.interp(f, fr, xs) + float(prop.get("ph") or 0)) / half)
        out += [float(f[i + 1]) / FPS for i in np.nonzero(np.diff(k) > 0)[0]]
    return out


def plan(sb, tl, vo=None):
    """→ {beds: [(đầu, cuối, nơi)], hits: [(giây, tên, dB, pan, dur)]} hoặc None khi phim không bật `soul`."""
    from ..plan import takes as takeslib  # noqa: PLC0415
    from ..plan import wordsync  # noqa: PLC0415

    cfg, beds, hits = config(), [], []
    for tid, raw in (sb.get("takes") or {}).items():
        if not (isinstance(raw, dict) and raw.get("soul")):
            continue
        order = [s["id"] for s in sb["shots"] if (((s.get("code") or {}).get("params")) or {}).get("take") == tid]
        segs = {s["sid"]: s for s in tl["segments"] if s["sid"] in order}
        order = [s for s in order if s in segs]
        if not order:
            continue
        take = copy.deepcopy(raw)
        wordsync.place_take_words(take, sb["shots"], segs, vo=vo, fps=FPS)
        t0 = min(int(segs[s]["start_f"]) for s in order)
        shots = {s: (int(segs[s]["start_f"]) - t0, int(segs[s]["n"])) for s in order}
        scenes, at = take.get("scenes") or {}, {s: takeslib.scene_of(take, s, order)[0] for s in order}

        def cut(q, shots=shots, t0=t0):
            return (shots[q["shot"]][0] + float(q.get("u") or 0) * (shots[q["shot"]][1] - 1) + t0) / FPS

        if take.get("beds"):  # D-057: phim Blender đổi nơi theo góc máy, kể cả giữa câu
            rows = sorted((cut(q), q["place"]) for q in take["beds"] if q["shot"] in shots)
            end = (max(a + n for a, n in shots.values()) + t0) / FPS
            for (a, kind), b in zip(rows, [r[0] for r in rows[1:]] + [end], strict=True):
                if beds and beds[-1][2] == kind:
                    beds[-1] = (beds[-1][0], b, kind)
                elif b > a:
                    beds.append((a, b, kind))
        for s in [] if take.get("beds") else order:
            env = (scenes.get(at[s]) or {}).get("env") or {}
            kind, a = _place(env), (shots[s][0] + t0) / FPS
            b = a + shots[s][1] / FPS
            if beds and beds[-1][2] == kind:
                beds[-1] = (beds[-1][0], b, kind)
            else:
                beds.append((a, b, kind))
        for p in take.get("props") or []:
            g = (cfg.get("gaits") or {}).get(p.get("type"))
            if not g or p.get("steps") is False:
                continue
            g, where = {**g, **((g.get("run") or {}) if p.get("run") else {})}, p.get("in")
            where = where if isinstance(where, list) else [where]
            runs = [(shots[s][0], shots[s][0] + shots[s][1]) for s in order if at[s] in where]
            rng = np.random.default_rng(len(hits) + 3)
            for i, t in enumerate(footsteps(p, shots, runs, g)):
                f = t * FPS
                sid = next((s for s in order if shots[s][0] <= f < shots[s][0] + shots[s][1]), order[-1])
                env = (scenes.get(at[sid]) or {}).get("env") or {}
                place = (cfg.get("places") or {}).get(_place(env)) or {}
                hits.append(
                    (
                        t + t0 / FPS,
                        g.get("step") or place.get("step") or "step_road",
                        float(g.get("gain", -8)) + rng.uniform(-2, 1),
                        0.12 * (-1) ** i,
                        None,
                    )
                )
                if g.get("breath") and i % 4 in (0, 2):
                    hits.append(
                        (t + t0 / FPS + 0.05, "breath_in" if i % 4 == 0 else "breath_out", float(g["breath"]), 0.0, None)
                    )
        for q in take.get("foley") or []:
            a, n = shots.get(q.get("shot"), (None, 0))
            if a is not None and q.get("every"):  # bước chân, nhịp thở, nhịp máy: lặp đều tới mốc `until`
                t, stop, k = cut(q), cut(q["until"]), 0
                while t < stop:
                    hits.append((t, q["name"], float(q.get("gain", -8)) + (k % 2) * -1.5, 0.12 * (-1) ** k, q.get("dur")))
                    t, k = t + float(q["every"]), k + 1
            elif a is not None:
                hits.append(
                    (
                        (a + float(q.get("u") or 0) * (n - 1) + t0) / FPS,
                        q["name"],
                        float(q.get("gain", -3)),
                        float(q.get("pan", 0)),
                        q.get("dur"),
                    )
                )
    return {"beds": beds, "hits": sorted(hits, key=lambda h: h[0])} if beds else None


def render(pl, n, sr, seed=11):
    """Kế hoạch → stem stereo float32. Nền của hai nơi chuyển nhau trong `fade` giây ngay tại nhát cắt."""
    cfg = config()
    out, fade = np.zeros((n, 2)), float(cfg.get("fade", 0.12))
    for j, (a, b, kind) in enumerate(pl["beds"]):
        place = (cfg.get("places") or {}).get(kind) or (cfg.get("places") or {}).get("default") or {}
        i0, i1 = max(0, int((a - fade) * sr)), min(n, int((b + fade) * sr))
        m = i1 - i0
        if m <= 0:
            continue
        x, rng = np.zeros((m, 2)), np.random.default_rng(seed + 17 * j)
        for name, db in (place.get("bed") or {}).items():
            x += LAYERS[name](m, rng, sr) * db2amp(float(db))
        k = min(m // 2, int(2 * fade * sr))
        env = np.ones(m)
        env[:k] = np.sin(np.linspace(0, np.pi / 2, k))
        env[m - k :] = np.minimum(env[m - k :], np.cos(np.linspace(0, np.pi / 2, k)))
        out[i0:i1] += x * env[:, None]
    base = np.sqrt(np.mean(out**2)) or 1.0
    rng, bank = np.random.default_rng(seed), {}
    for i, (t, name, db, pan, dur) in enumerate(pl["hits"]):
        key = (name, dur, i % 5)  # năm biến thể mỗi tiếng: bước chân không lặp y hệt nhau
        if key not in bank:
            bank[key] = sound(name, np.random.default_rng(seed + i), sr, dur)
        _put(
            out,
            _pan(bank[key] * db2amp(db) * base * float(cfg.get("hit_over_bed", 9)), pan + rng.uniform(-0.05, 0.05)),
            t,
            sr,
        )
    return out.astype(np.float32)
