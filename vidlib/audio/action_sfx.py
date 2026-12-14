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

    return _enforce_rate_limit(raw, max_per_sec=max_per_sec)


def plan_storyboard_sfx(sb, tl=None, fps=30):
    """Sinh toàn bộ danh sách tiếng theo động tác cho cả storyboard, đảm bảo ≤ 3 tiếng/giây toàn cục."""
    cfg = load_config()
    max_per_sec = int(cfg.get("max_sfx_per_sec") or 3)
    all_ev = []
    t = 0.0
    for sh in (sb or {}).get("shots") or []:
        if not isinstance(sh, dict):
            continue
        dur = float(sh.get("target_sec") or 3.0)
        all_ev.extend(plan_shot_sfx(sh, t_start=t, dur_sec=dur, fps=fps))
        t += dur
    return _enforce_rate_limit(all_ev, max_per_sec=max_per_sec)
