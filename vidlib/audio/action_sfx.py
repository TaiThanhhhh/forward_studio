"""PHẦN D6 — Lập lịch tiếng theo động tác (bước chân khớp pha gait, thở gấp, nước óc ách, cọ xát, count_stack, foley E6).

Luật:
  - Khớp frame/thời điểm với sự kiện; dùng âm tổng hợp sẵn có trong `vidlib/audio/sfx.py`.
  - Tối đa 3 tiếng mỗi giây (`max_sfx_per_sec = 3`).
  - Tiếng lặp (bước chân, thở, óc ách) đặt nhỏ hơn (`gain_db` thấp) và đánh dấu `duck_under_vo: True` cho `mix.lock`.
"""

import os

from ..common import ROOT, load_json

CFG_PATH = os.path.join(ROOT, "config", "action_sfx.json")


def load_config():
    return load_json(CFG_PATH, {}) or {}


def _enforce_rate_limit(events, max_per_sec=3):
    """Giữ tối đa `max_per_sec` tiếng trong MỌI cửa sổ 1 giây trượt [t-1, t] (ưu tiên tiếng chính trước tiếng lặp)."""
    ordered = sorted(events, key=lambda e: (float(e["t"]), 1 if e.get("repeating") else 0))
    kept = []
    for ev in ordered:
        t = float(ev["t"])
        in_win = [k for k in kept if 0.0 <= (t - float(k["t"])) < 1.0 - 1e-6]
        if len(in_win) >= int(max_per_sec):
            continue
        kept.append(ev)
    return kept


def plan_shot_sfx(shot, t_start=0.0, dur_sec=None, fps=30):
    """Sinh danh sách sự kiện SFX [{t, frame, sfx, gain_db, repeating, duck_under_vo, reason}] cho 1 shot."""
    cfg = load_config()
    actions_cfg = cfg.get("actions") or {}
    surfaces = cfg.get("surfaces") or {}
    max_per_sec = int(cfg.get("max_sfx_per_sec") or 3)
    dur = max(0.5, float(dur_sec if dur_sec is not None else (shot.get("target_sec") or 3.0)))
    params = ((shot.get("code") or {}).get("params") or {})
    props = params.get("props") or []
    surf_key = str(params.get("set") or "default").lower()
    surf = surfaces.get(surf_key) or surfaces.get("default") or {"human": "thud", "horse": "thunk", "gain_db": -16.0}

    raw = []
    for pr in props:
        if not isinstance(pr, dict):
            continue
        pt = str(pr.get("type") or "").lower()
        sp = str(pr.get("species") or "").lower()
        gait = str(pr.get("gait") or "").lower()

        # 1. Bước chân khớp pha chạm đất của gait (người vs ngựa, theo mặt đường)
        if gait in ("run", "jog", "walk", "trot"):
            ac = actions_cfg.get(gait) or actions_cfg.get("run") or {}
            cadence = float(ac.get("cadence_hz") or 2.0)
            is_horse = sp == "horse" or pt == "horse"
            sfx_name = surf.get("horse" if is_horse else "human", ac.get("sfx", "thud"))
            step_dt = 1.0 / max(0.5, cadence)
            t_cur = step_dt * 0.45
            while t_cur < dur - 0.08:
                raw.append({
                    "t": round(t_start + t_cur, 3),
                    "frame": int(round((t_start + t_cur) * fps)),
                    "sfx": sfx_name,
                    "gain_db": float(surf.get("gain_db", ac.get("gain_db", -16.0))),
                    "repeating": True,
                    "duck_under_vo": True,
                    "reason": f"footstep_{'horse' if is_horse else 'human'}_{surf_key}",
                })
                t_cur += step_dt

        # 2. Cơ thể sinh lý (B5): dạ dày sóng sánh nước & màng bụng cọ xát
        if pt == "body":
            focus = str(pr.get("focus") or "").lower()
            if focus == "stomach":
                ac = actions_cfg.get("fill_level") or {}
                cad = float(ac.get("cadence_hz") or 1.4)
                t_cur = 0.35
                while t_cur < dur - 0.15:
                    raw.append({
                        "t": round(t_start + t_cur, 3),
                        "frame": int(round((t_start + t_cur) * fps)),
                        "sfx": ac.get("sfx", "splash"),
                        "gain_db": float(ac.get("gain_db", -14.0)),
                        "repeating": True,
                        "duck_under_vo": True,
                        "reason": "stomach_slosh",
                    })
                    t_cur += 1.0 / max(0.5, cad)
            elif focus == "peritoneum":
                ac = actions_cfg.get("peritoneum_rub") or {}
                raw.append({
                    "t": round(t_start + 0.4, 3),
                    "frame": int(round((t_start + 0.4) * fps)),
                    "sfx": ac.get("sfx", "scrape"),
                    "gain_db": float(ac.get("gain_db", -15.0)),
                    "repeating": True,
                    "duck_under_vo": True,
                    "reason": "peritoneum_friction",
                })

        # 3. Động tác prop (D3 & E4/E6 foley)
        for pa in pr.get("prop_actions") or []:
            if not isinstance(pa, dict):
                continue
            aname = str(pa.get("action") or pa.get("verb") or "").lower()
            ac = actions_cfg.get(aname)
            if not ac:
                continue
            u0 = float((pa.get("at") or {}).get("u", pa.get("u", 0.2)))
            if aname == "count_stack":
                cnt = max(2, min(8, int(pa.get("count") or 5)))
                span = min(dur - u0 * dur, float(pa.get("dur_sec") or 1.5))
                for k in range(cnt):
                    tk = t_start + u0 * dur + (k / max(1, cnt)) * span
                    raw.append({
                        "t": round(tk, 3),
                        "frame": int(round(tk * fps)),
                        "sfx": ac.get("alt_sfx", "ting") if k == cnt - 1 else ac.get("sfx", "pop"),
                        "gain_db": float(ac.get("gain_db", -10.0)),
                        "repeating": False,
                        "duck_under_vo": True,
                        "reason": f"count_stack_{k + 1}",
                    })
            else:
                tk = t_start + u0 * dur
                raw.append({
                    "t": round(tk, 3),
                    "frame": int(round(tk * fps)),
                    "sfx": ac.get("sfx", "pop"),
                    "gain_db": float(ac.get("gain_db", -12.0)),
                    "repeating": bool(ac.get("repeating", False)),
                    "duck_under_vo": bool(ac.get("duck_under_vo", True)),
                    "reason": f"prop_action_{aname}",
                })

    # 4. E5/E6 foley: nhìn xuyên / cắt mở / zoom micro (params.reveals[]) — tiếng đặt đúng mốc bắt đầu u0
    for rv in params.get("reveals") or []:
        if not isinstance(rv, dict):
            continue
        rname = str(rv.get("type") or "").lower()
        ac = actions_cfg.get(rname)
        if not ac:
            continue
        u = rv.get("u")
        u0 = float(u[0]) if isinstance(u, list) and u else 0.15
        tk = t_start + u0 * dur
        raw.append({
            "t": round(tk, 3),
            "frame": int(round(tk * fps)),
            "sfx": ac.get("sfx", "snap"),
            "gain_db": float(ac.get("gain_db", -12.0)),
            "repeating": bool(ac.get("repeating", False)),
            "duck_under_vo": bool(ac.get("duck_under_vo", True)),
            "reason": f"reveal_{rname}",
        })

    return _enforce_rate_limit(raw, max_per_sec=max_per_sec)


def plan_storyboard_sfx(sb, tl=None, fps=30):
    """Sinh toàn bộ danh sách tiếng theo động tác cho cả storyboard, đảm bảo ≤ 3 tiếng/giây toàn cục.
    Có `tl` (timeline thật) thì dùng mốc bắt đầu/độ dài từng segment; không có thì cộng dồn `target_sec`."""
    cfg = load_config()
    max_per_sec = int(cfg.get("max_sfx_per_sec") or 3)
    segs = {s.get("sid"): s for s in ((tl or {}).get("segments") or []) if isinstance(s, dict)}
    all_ev = []
    t = 0.0
    for sh in (sb or {}).get("shots") or []:
        if not isinstance(sh, dict):
            continue
        seg = segs.get(sh.get("id"))
        if seg is not None:
            t0, dur = int(seg.get("start_f", 0)) / float(fps), int(seg.get("n", 0)) / float(fps)
        else:
            t0, dur = t, float(sh.get("target_sec") or 3.0)
        all_ev.extend(plan_shot_sfx(sh, t_start=t0, dur_sec=max(0.5, dur), fps=fps))
        t = t0 + dur
    return _enforce_rate_limit(all_ev, max_per_sec=max_per_sec)


def _voice_active(vo, t, win=0.06, thr=0.02):
    """Lời đọc có đang nói ở giây t không (đỉnh biên độ cửa sổ ±win so với đỉnh toàn bài)."""
    a = (vo or {}).get("audio") if isinstance(vo, dict) else None
    sr = (vo or {}).get("sr") if isinstance(vo, dict) else None
    if a is None or not sr or not len(a):
        return False
    import numpy as np  # noqa: PLC0415

    mono = np.abs(np.asarray(a, dtype=np.float32))
    if mono.ndim > 1:
        mono = mono.max(axis=1)
    i0, i1 = max(0, int((t - win) * sr)), min(len(mono), int((t + win) * sr))
    if i1 <= i0:
        return False
    peak = float(mono.max()) or 1.0
    return float(mono[i0:i1].max()) > thr * peak


def merge_into_cues(existing, events, vo=None, max_per_sec=None, duck_db=None):
    """Gộp sự kiện D6 vào bảng cue trộn âm `[(giây, tên)]` của pipeline.

    - Trần `max_sfx_per_sec` tính CẢ cue sẵn có (chuyển cảnh, text_fx, cue engine): tiếng động tác chỉ chen vào
      cửa sổ 1 s còn chỗ.
    - Trả về (cues_mới, gains) với gains[(round(t, 2), tên)] = dB cộng thêm (≤ 0) để `stems.build_stems` đặt mức:
      mức đích `gain_db` của config so với mức thư viện `sfx.level_db`, và tiếng `duck_under_vo` bị hạ thêm
      `duck_db` (config/mix.json → ducking.duck_db) khi lời đọc đang nói.
    """
    from . import sfx as sfxlib  # noqa: PLC0415

    cfg = load_config()
    cap = int(max_per_sec or cfg.get("max_sfx_per_sec") or 3)
    if duck_db is None:
        # tuần 27 (R14): `from . import mix` trả về HÀM stems.mix (gói vidlib.audio `from .stems import *` che module
        # con `mix`) → AttributeError ở stage audio mỗi khi motion_director bật. Import thẳng hàm cfg của module.
        from .mix import cfg as mix_cfg  # noqa: PLC0415

        duck_db = float(((mix_cfg() or {}).get("ducking") or {}).get("duck_db", 6.0))
    base = [(float(t), str(n)) for t, n in (existing or [])]
    times = sorted(t for t, _n in base)
    added, gains = [], {}
    for ev in sorted(events or [], key=lambda e: (float(e["t"]), 1 if e.get("repeating") else 0)):
        t = float(ev["t"])
        if sum(1 for x in times if abs(x - t) < 0.5) >= cap:
            continue
        name = str(ev.get("sfx") or "pop")
        off = min(0.0, float(ev.get("gain_db", sfxlib.level_db(name))) - float(sfxlib.level_db(name)))
        if ev.get("duck_under_vo") and _voice_active(vo, t):
            off -= abs(duck_db)
        added.append((round(t, 3), name))
        gains[(round(t, 2), name)] = round(off, 2)
        times.append(t)
        times.sort()
    return base + added, gains
