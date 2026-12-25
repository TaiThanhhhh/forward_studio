"""Một cú máy liền (`storyboard.takes` + `flight`, D-039): cho bộ kiểm thấy từng cảnh như một shot riêng.

Cảnh trong cú máy chỉ ghi {"take": "T1"}; vật, nhãn, máy quay nằm chung ở `takes.T1`. Linter và QA hỏi "cảnh này có vật gì,
máy ở đâu, số nào hiện" nên cần bản tách: vật đang hiện trong cảnh, khoá của riêng cảnh, cỡ cảnh lấy từ chặng bay.
"""
import copy


def scene_of(take, sid, order):
    """Nơi diễn ra cảnh `sid` theo mốc `cuts` gần nhất ở trước nó → (tên nơi, các cảnh liền nhau cùng nơi đó).
    Video một nơi: (None, order)."""
    cuts = [c for c in take.get("cuts") or [] if c["shot"] in order]
    if not cuts:
        return None, list(order)
    cuts.sort(key=lambda c: order.index(c["shot"]))
    k = max((i for i, c in enumerate(cuts) if order.index(c["shot"]) <= order.index(sid)), default=0)
    a = order.index(cuts[k]["shot"]) if k else 0
    b = order.index(cuts[k + 1]["shot"]) if k + 1 < len(cuts) else len(order)
    return cuts[k]["scene"], order[a:b]


def _wipe(take, sid):
    """Chiều vật che lướt (1 = từ phải sang trái, -1 = ngược lại) của lần cắt vào cảnh `sid`; 0 = cắt thẳng."""
    c = next((c for c in take.get("cuts") or [] if c.get("shot") == sid and c.get("via") == "wipe"), None)
    return int(c.get("dir", 1)) if c else 0


def in_scene(take, sid, order):
    """Bản cú máy của riêng nơi chứa cảnh `sid`: phông (`scenes.<tên>` ghi đè cấu hình chung), vật và chặng máy của nơi đó.
    Vật không khai `in` thì có mặt ở mọi nơi."""
    name, run = scene_of(take, sid, order)
    out = {k: v for k, v in take.items() if k not in ("scenes", "cuts")}
    if name is None:
        return out
    here = lambda p: "in" not in p or name in ([p["in"]] if isinstance(p["in"], str) else p["in"])  # noqa: E731
    out.update((take.get("scenes") or {}).get(name) or {})
    out["props"] = [{k: v for k, v in p.items() if k != "in"} for p in take.get("props") or [] if here(p)]
    out["flight"] = [k for k in take.get("flight") or [] if k.get("shot") in run]
    if sid == run[0] and (d := _wipe(take, sid)):          # D-043: cắt giấu — nửa sau của vật lướt qua ống kính
        out["wipe_in"] = d
    after = order.index(run[-1]) + 1
    if sid == run[-1] and after < len(order) and (d := _wipe(take, order[after])):
        out["wipe_out"] = d
    return out


def places(take):
    """Mọi phông cảnh một cú máy dùng: của chính nó và của từng nơi trong `scenes`."""
    return [t["env"] for t in (take, *((take or {}).get("scenes") or {}).values()) if isinstance(t, dict) and t.get("env")]


def scene_errors(sb):
    """Lỗi khai nơi chốn của cú máy: cắt sang nơi chưa khai, vật thuộc nơi không có, nơi không có chặng máy nào."""
    out, order = [], [s.get("id") for s in sb.get("shots") or []]
    for tid, take in (sb.get("takes") or {}).items() if isinstance(sb.get("takes"), dict) else ():
        if not isinstance(take, dict) or not (take.get("cuts") or take.get("scenes")):
            continue
        known, cuts = set(take.get("scenes") or {}), take.get("cuts") or []
        for c in cuts:
            if c.get("shot") not in order or c.get("scene") not in known:
                have = ", ".join(sorted(known))
                out.append(f"takes.{tid}.cuts: {c.get('shot')} → '{c.get('scene')}' sai (nơi đã khai: {have}).")
        for p in take.get("props") or []:
            home = [p["in"]] if isinstance(p.get("in"), str) else p.get("in") or []
            if lost := [n for n in home if n not in known]:
                out.append(f"takes.{tid}: vật '{p.get('id')}' thuộc nơi chưa khai: {', '.join(lost)}.")
        for sid in [c["shot"] for c in cuts if c.get("shot") in order]:
            if take.get("flight") and not in_scene(take, sid, order)["flight"]:
                out.append(f"takes.{tid}: đoạn bắt đầu ở {sid} chưa có mốc máy nào trong `flight`.")
    return out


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
    order = [s["id"] for s in sb.get("shots") or []]
    idx = {s: i for i, s in enumerate(order)}
    take = in_scene(take, sid, order)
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
