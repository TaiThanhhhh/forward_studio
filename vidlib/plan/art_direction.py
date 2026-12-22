"""PHẦN H5 + H8 — Bộ chỉ đạo hình ảnh (art_direction):
- H2: gắn kế hoạch bảng màu (`color_script.plan_color_script`) vào storyboard.
- H5: tự chọn ~1/4 số shot quay qua vật tiền cảnh thật (`foreground_prop`) từ `config/art_direction.json`.
- H8: vòng chỉ đạo hình (`run_director_visual_loop`, tối đa 2 vòng) nhận báo cáo H1–H3 và sửa đúng shot bị chê.
"""

import copy
import hashlib
import os

from ..common import ROOT, load_json
from . import color_rules, color_script, transitions

CFG_PATH = os.path.join(ROOT, "config", "art_direction.json")


def enabled(sb, ms=None):
    if isinstance(sb, dict) and "art_direction" in sb:
        return bool(sb.get("art_direction"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("art_direction", False))


def cfg():
    return load_json(CFG_PATH, {}) or {}


def assign_foreground_framing(sb):
    """H5: chọn ~1/4 số shot 3D ngoài đời (không phải hook/inside) quay qua vật tiền cảnh thật có mờ nhẹ."""
    if color_rules.applies(sb):                      # PHẦN M1: look tối giản giữ khung trống, không chèn tiền cảnh
        return []
    c = cfg()
    fg_cfg = c.get("foreground_framing") or {}
    atmo = c.get("atmosphere_by_shell") or {}
    target_share = float(fg_cfg.get("target_share", 0.25))
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    eligible = []
    for idx, sh in enumerate(shots):
        if idx == 0:
            continue
        code = sh.get("code") or {}
        if (code.get("engine") or "three") != "three":
            continue
        P = code.get("params") or {}
        if P.get("inside_view") or P.get("cutaway") or str(P.get("set") or "") in ("black", "inside_body"):
            continue
        shell = str(P.get("shell") or (P.get("location_spec") or {}).get("shell") or "interior").lower()
        props = (atmo.get(shell) or {}).get("foreground_props") or []
        if props:
            eligible.append((idx, sh, shell, props))
    if not eligible:
        return []
    want = max(1, int(round(len(shots) * target_share)))
    step = max(1, len(eligible) // max(1, want))
    assigned = []
    for k in range(0, len(eligible), step):
        if len(assigned) >= want:
            break
        idx, sh, shell, props = eligible[k]
        if not isinstance(sh.get("code"), dict):          # shot Flow / chưa có code: không có gì để thêm tiền cảnh
            continue
        P = sh["code"].setdefault("params", {})
        if P.get("foreground_prop"):
            assigned.append(sh.get("id", f"C{idx + 1:02d}"))
            continue
        h = int(hashlib.sha256(f"{sh.get('id', idx)}|{shell}".encode()).hexdigest()[:8], 16)
        P["foreground_prop"] = props[h % len(props)]
        P["foreground_side"] = "left" if (h % 2 == 0) else "right"
        P["art_direction"] = True
        assigned.append(sh.get("id", f"C{idx + 1:02d}"))
    return assigned


def apply_art_direction(sb, ms=None):
    """Áp đầy đủ H2 (color script) + H5 (tiền cảnh thật) lên storyboard khi cờ `art_direction` bật."""
    if not isinstance(sb, dict) or not enabled(sb, ms=ms):
        return sb
    color_script.plan_color_script(sb, apply_to_shots=True)
    assign_foreground_framing(sb)
    return sb


def _apply_shot_fix(sh, issues, round_idx=1):
    """Áp sửa cụ thể cho 1 shot từ danh sách lỗi H1 (`issues`) — không chạm VO/facts."""
    applied = []
    code = sh.setdefault("code", {})
    P = code.setdefault("params", {})
    codes = {i.get("code") for i in (issues or [])}

    if "squint_fail" in codes or "hook_composition_low" in codes:
        rig = P.get("light_rig")
        if isinstance(rig, str):
            rig = {"name": rig}
        elif not isinstance(rig, dict):
            rig = {"name": "rim_macro"}
        rig["rim_mult"] = round(float(rig.get("rim_mult", 1.0)) + 0.35 * round_idx, 2)
        P["light_rig"] = rig
        applied.append("tăng đèn rim tách vật chính")

    if "tight_headroom" in codes or "excess_headroom" in codes or "caption_band_crowded" in codes:
        fr = P.setdefault("frame", {}) if isinstance(P.get("frame"), dict) else {}
        if "tight_headroom" in codes:
            fr["headroom"] = round(max(0.16, float(fr.get("headroom", 0.14)) + 0.06), 2)
            fr["margin"] = round(max(1.18, float(fr.get("margin", 1.15)) + 0.08), 2)
            applied.append("tăng headroom & lùi máy 8%")
        if "excess_headroom" in codes:
            fr["headroom"] = 0.14
            fr["margin"] = round(max(1.04, float(fr.get("margin", 1.15)) - 0.08), 2)
            applied.append("giảm headroom & kéo máy gần hơn")
        if "caption_band_crowded" in codes:
            fr["footroom"] = round(max(0.32, float(fr.get("footroom", 0.28)) + 0.05), 2)
            applied.append("tăng footroom né vùng phụ đề Zone C")
        P["frame"] = fr

    if "clutter" in codes or "competing_focus" in codes:
        # Bớt đồ bày biện nền thừa hoặc làm mờ hậu cảnh nhẹ
        props = P.get("props")
        if isinstance(props, list):
            kept = []
            removed = 0
            for pr in props:
                if isinstance(pr, dict) and pr.get("role") == "dressing" and removed < 3:
                    removed += 1
                    continue
                kept.append(pr)
            if removed:
                P["props"] = kept
                applied.append(f"bớt {removed} vật nền rối")
        dof = P.setdefault("dof", {}) if isinstance(P.get("dof"), dict) else {}
        dof["cinf"] = min(2.2, max(float(dof.get("cinf", 0.0)), 1.6))
        P["dof"] = dof
        applied.append("làm mềm hậu cảnh (DOF)")

    if "focal_placement" in codes or "weak_silhouette" in codes:
        fr = P.setdefault("frame", {}) if isinstance(P.get("frame"), dict) else {}
        fr["azim"] = float(fr.get("azim", 12)) + (14 if round_idx == 1 else -10)
        P["frame"] = fr
        applied.append("đổi góc 3/4 làm rõ hình bóng & điểm nhìn")

    return applied


def _fix_axis_breaks(sb):
    """H8/H3: tự sửa hướng `travel` bị đảo trục 180° không có chủ đích."""
    fixed = []
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    for i in range(1, len(shots)):
        da = transitions._entity_motion_dir(shots[i - 1])
        db = transitions._entity_motion_dir(shots[i])
        for eid in set(da).intersection(db):
            if da[eid] * db[eid] < 0:
                props = ((shots[i].get("code") or {}).get("params") or {}).get("props") or []
                for pr in props:
                    if not isinstance(pr, dict):
                        continue
                    pid = str(pr.get("manifest_ref") or pr.get("ref") or pr.get("id") or pr.get("species") or "").lower()
                    if pid == eid and "travel" in pr:
                        tv = pr["travel"]
                        if isinstance(tv, (int, float)):
                            pr["travel"] = -float(tv)
                            fixed.append(f"{shots[i].get('id', '?')}: đảo lại travel {eid} theo trục 180°")
                        elif isinstance(tv, dict) and isinstance(tv.get("dir"), list) and tv["dir"]:
                            tv["dir"][0] = -float(tv["dir"][0])
                            fixed.append(f"{shots[i].get('id', '?')}: đảo lại dir {eid} theo trục 180°")
    return fixed


def run_director_visual_loop(sb, evaluate_fn, max_rounds=2):
    """PHẦN H8 — Vòng chỉ đạo hình (tối đa `max_rounds=2` vòng):
    `evaluate_fn(sb)` trả `(comp_reports: list[dict], extra_checks: list[Check])`.
    Mỗi vòng đọc báo cáo H1–H3, sửa đúng shot bị chê, đánh giá lại và ghi lịch sử trước/sau.
    """
    cur = copy.deepcopy(sb)
    history = []
    for rnd in range(max_rounds + 1):
        comp_reports, extra_checks = evaluate_fn(cur)
        ax_chk = transitions.check_axis_180(cur)
        el_chk = transitions.check_eyeline_lead(cur)
        bad_comp = [r for r in comp_reports if not r.get("ok") or r.get("issues")]
        avg_score = round(
            sum(float(r.get("score", 0.0)) for r in comp_reports) / max(1, len(comp_reports)), 3,
        ) if comp_reports else 1.0
        history.append({
            "round": rnd,
            "avg_composition_score": avg_score,
            "per_shot": {r["shot_id"]: r["score"] for r in comp_reports},
            "axis_ok": ax_chk.ok,
            "eyeline_ok": el_chk.ok,
            "fixes_applied": [],
        })
        if (not bad_comp and ax_chk.ok and el_chk.ok) or rnd >= max_rounds:
            break
        fixes = []
        by_id = {sh.get("id"): sh for sh in (cur.get("shots") or []) if isinstance(sh, dict)}
        for r in bad_comp:
            sh = by_id.get(r["shot_id"])
            if sh:
                acts = _apply_shot_fix(sh, r.get("issues") or [], round_idx=rnd + 1)
                if acts:
                    fixes.append(f"{r['shot_id']}: {', '.join(acts)}")
        if not ax_chk.ok:
            fixes.extend(_fix_axis_breaks(cur))
        history[-1]["fixes_applied"] = fixes
        if not fixes:
            break
    return cur, history
