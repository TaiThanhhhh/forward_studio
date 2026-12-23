"""Một cú máy liền (`storyboard.takes` + `flight`, D-039): cho bộ kiểm thấy từng cảnh như một shot riêng.

Cảnh trong cú máy chỉ ghi {"take": "T1"}; vật, nhãn, máy quay nằm chung ở `takes.T1`. Linter và QA hỏi "cảnh này có vật gì,
máy ở đâu, số nào hiện" nên cần bản tách: vật đang hiện trong cảnh, khoá của riêng cảnh, cỡ cảnh lấy từ chặng bay.
"""
import copy


def _order(k, idx):
    return idx.get(k.get("shot"), 0), float(k.get("u") or 0)


def _shown(prop, sid, idx):
    """Vật có hiện (dù một lúc) trong cảnh `sid` không — theo khoá `visible` và `opacity` nối tiếp qua cả cú máy."""
    now = {"visible": prop.get("visible", True), "opacity": prop.get("opacity", 1)}
    here, inside = idx[sid], []
    for k in sorted(prop.get("keys") or [], key=lambda k: _order(k, idx)):
        s, u = _order(k, idx)
        if s < here or (s == here and u <= 0.02):
            now.update({a: k[a] for a in now if a in k})
        elif s == here:
            inside.append(k)
    for k in [{}, *inside]:
        now.update({a: k[a] for a in now if a in k})
        if now["visible"] and float(now["opacity"]) > 0.02:
            return True
    return False


def shot_params(sb, shot):
    """Tham số thật của cảnh: bản tách nếu cảnh nằm trong một cú máy `flight`, còn lại trả nguyên params."""
    p = ((shot.get("code") or {}).get("params")) or {}
    take = (sb.get("takes") or {}).get(p.get("take")) if isinstance(p, dict) and isinstance(sb.get("takes"), dict) else None
    if not isinstance(take, dict) or not take.get("flight"):
        return p
    sid = shot["id"]
    idx = {s["id"]: i for i, s in enumerate(sb.get("shots") or [])}
    out = {k: v for k, v in copy.deepcopy(take).items() if k not in ("flight", "props")}
    out.update({k: v for k, v in p.items() if k != "take"})
    out["props"] = []
    for pr in take.get("props") or []:
        if _shown(pr, sid, idx):
            keys = [{a: b for a, b in k.items() if a != "shot"} for k in pr.get("keys") or [] if k.get("shot", sid) == sid]
            out["props"].append({**{a: b for a, b in copy.deepcopy(pr).items() if a != "visible"}, "keys": keys})
    legs = [k for k in take["flight"] if k.get("shot") == sid]
    if legs:
        leg = legs[-1]
        out["camera"] = {"move": "flight", **{k: leg[k] for k in ("look", "dist", "elev", "azim") if k in leg}}
        if leg.get("of"):
            out["camera"]["of"] = f"{leg['of']}:{leg.get('index', '')}"
    return out


def view(sb):
    """Bản sao storyboard với mọi cảnh của cú máy đã tách; không có cú máy `flight` thì trả nguyên `sb`."""
    if not isinstance(sb, dict) or not any(isinstance(t, dict) and t.get("flight") for t in _all(sb)):
        return sb
    out = {**sb, "shots": []}
    for s in sb.get("shots") or []:
        p = shot_params(sb, s) if isinstance(s, dict) else None
        same = p is None or p is ((s.get("code") or {}).get("params"))
        out["shots"].append(s if same else {**s, "code": {**s["code"], "params": p}})
    return out


def _all(sb):
    t = sb.get("takes")
    return list(t.values()) if isinstance(t, dict) else []
