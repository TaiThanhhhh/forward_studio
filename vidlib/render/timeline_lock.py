"""PHẦN U5 (cờ `shot_cache`) — khoá thời lượng từng shot: work/timeline_lock.json.

Lần dựng đầu ghi lại số khung + mốc từ (tính từ đầu shot) của từng shot. Lần sau, shot có lời đọc và nhịp dự kiến không
đổi thì giữ đúng số khung và mốc từ đã khoá, miễn lệch không quá một khung (làm tròn vị trí cắt). Nhờ vậy đổi lời một câu
chỉ làm lại shot của câu đó; các shot sau chỉ dời chỗ khi nối. Lệch lớn hơn một khung là thay đổi thật → khoá lại theo mới.
"""
import hashlib
import json
import os

from ..common import FPS, load_json, save_json

TOL_F = 1
TOL_SEC = 1.6 / FPS


def path_of(work):
    return os.path.join(work, "timeline_lock.json")


def _sig(sb, vo, k):
    """Chữ ký nhịp của shot k: lời đọc cả câu chứa nó + tỉ lệ chia câu cho các shot."""
    line = next((ln for ln in (vo or {}).get("lines") or [] if k in ln["shots"]), None)
    ids = line["shots"] if line else [k]
    data = [[sb["shots"][i].get("vo"), sb["shots"][i].get("target_sec")] for i in ids]
    return hashlib.sha1(json.dumps([data, ids.index(k)], ensure_ascii=False).encode()).hexdigest()[:12]


def _words(vo, t0, n):
    """[từ] của lời đọc bắt đầu trong shot (tham chiếu tới chính dict của vo để sửa tại chỗ)."""
    a, b = t0 - 0.5 / FPS, t0 + (n - 0.5) / FPS
    return [w for w in vo_words(vo) if a <= float(w["start"]) < b]


def vo_words(vo):
    if not vo:
        return []
    if vo.get("words"):
        return vo["words"]
    return [w for ln in vo.get("lines") or [] for w in ln.get("words") or []]


def make(tl, sb, vo):
    out = {}
    for s in tl["segments"]:
        if s["sid"] == "OUTRO":
            continue
        t0 = s["start_f"] / FPS
        out[s["sid"]] = {"n": s["n"], "sig": _sig(sb, vo, s["index"]),
                         "words": [[w.get("w"), round(w["start"] - t0, 4), round(w["end"] - t0, 4)]
                                   for w in _words(vo, t0, s["n"])]}
    return out


def apply(work, tl, sb, vo, log=None):
    """Áp khoá vào timeline + mốc từ (tại chỗ). Trả {giữ: [sid], đổi: [sid]} rồi ghi lại khoá."""
    old = (load_json(path_of(work), {}) or {}).get("shots") or {}
    kept, moved, at = [], [], 0
    for s in tl["segments"]:
        lk, t0 = old.get(s["sid"]), s["start_f"] / FPS
        end = s["start_f"] + s["n"]                            # mốc hết shot theo lời đọc: khoá không được trôi xa mốc này
        if (lk and lk["sig"] == _sig(sb, vo, s["index"]) and abs(lk["n"] - s["n"]) <= TOL_F
                and abs(at + lk["n"] - end) <= TOL_F):
            ws = _words(vo, t0, s["n"])
            new0 = at / FPS
            same = len(ws) == len(lk["words"]) and all(
                w.get("w") == q[0] and abs(w["start"] - t0 - q[1]) <= TOL_SEC and abs(w["end"] - t0 - q[2]) <= TOL_SEC
                for w, q in zip(ws, lk["words"]))
            s["start_f"], s["n"], s["dur"] = at, lk["n"], round(lk["n"] / FPS, 4)
            if same:
                for w, q in zip(ws, lk["words"]):
                    w["start"], w["end"] = new0 + q[1], new0 + q[2]
            kept.append(s["sid"])
        else:
            s["start_f"], s["n"] = at, end - at if s["sid"] != "OUTRO" else s["n"]
            s["dur"] = round(s["n"] / FPS, 4)
            if s["sid"] != "OUTRO":
                moved.append(s["sid"])
        at = s["start_f"] + s["n"]
    tl["frames"], tl["duration"] = at, round(at / FPS, 3)
    save_json(path_of(work), {"_doc": "U5: số khung + mốc từ đã khoá của từng shot", "shots": make(tl, sb, vo)})
    if log and old and moved:
        log(f"  · timeline_lock: giữ {len(kept)} shot · đổi thời lượng/lời: {', '.join(moved)}")
    return {"kept": kept, "moved": moved}
