"""PHẦN F3 (cờ `flag_experiments`) — biết cờ nào thật sự giúp giữ chân.

1. Mỗi dự án ghi `projects/<slug>/production.json`: cờ đang bật, look từng đoạn, dạng kịch bản, số beat tự điền,
   static_share, dead_air, thời gian render, các bậc đã tự hạ (F2) và ô nhập tay số chỉ có trong YouTube Studio
   (`studio_manual.viewed_vs_swiped_away_pct`, chủ kênh tự điền — không bao giờ bị ghi đè).
2. `compare(rows)`: gom video theo từng cờ/đặc điểm, so tỉ lệ xem trung bình, engagedViews/views, viewed vs swiped
   (nếu có) và chỗ rơi người xem (_drop) rơi vào loại shot nào (look, camera.move, beat).
   LUẬT THỐNG KÊ: chỉ kết luận khi MỖI nhóm có ≥ 5 video VÀ ≥ 300 lượt xem cộng dồn. Luôn ghi rõ: gợi ý theo dõi,
   chưa phải chứng minh nhân quả.
3. `storyboard_lessons()`: 3–5 bài học cấp storyboard cho brief storyboard (tiếng Anh, vì brief gửi AI viết kịch bản).
"""
import json
import os
import re
import statistics

from ..core.common import ROOT

PROJECTS = os.path.join(ROOT, "projects")
MIN_VIDEOS = 5
MIN_VIEWS = 300
FEATURES = ("story_film", "motion_director", "chapter_pill", "punch_center", "body_bright", "narrative", "camera.move",
            "dead_air")
DISCLAIMER = ("Đây là GỢI Ý THEO DÕI từ số liệu quan sát, CHƯA PHẢI chứng minh nhân quả "
              "(chủ đề, giờ đăng, tiêu đề… cũng khác nhau).")


def _load(p, default=None):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def enabled(csb=None, ms_cfg=None):
    if ms_cfg is None:
        ms_cfg = _load(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((csb or {}).get("flag_experiments") or ms_cfg.get("flag_experiments"))


# ------------------------------------------------------------------ production.json
def _pct(val):
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", str(val or ""))
    return float(m.group(1)) / 100.0 if m else None


def _sec(val):
    m = re.search(r"\((\d+(?:\.\d+)?)s\)", str(val or ""))
    return float(m.group(1)) if m else None


def flags_on(csb, ms_cfg):
    """Cờ boolean đang bật (storyboard ghi đè motion_system)."""
    out = {}
    for k, v in (ms_cfg or {}).items():
        if isinstance(v, bool):
            out[k] = v
    for k, v in (csb or {}).items():
        if isinstance(v, bool) and k in out:
            out[k] = v
    return sorted(k for k, v in out.items() if v)


def shot_features(csb):
    """Theo từng shot: look, camera.move, beat — để biết người xem rơi ở loại shot nào."""
    rows = []
    for s in (csb or {}).get("shots") or []:
        if not isinstance(s, dict):
            continue
        prm = ((s.get("code") or {}).get("params")) or {}
        cam = prm.get("camera")
        rows.append({"id": s.get("id"), "beat": s.get("beat"),
                     "look": s.get("segment_look") or prm.get("segment_look") or (prm.get("set") and f"set:{prm['set']}"),
                     "camera_move": cam.get("move") if isinstance(cam, dict) else ("keys" if cam else None)})
    return rows


def production_record(csb, ms_cfg, qa_rows=None, code_stats=None, budget=None):
    qa = {r.get("id"): r for r in qa_rows or [] if isinstance(r, dict)}
    shots = shot_features(csb)
    render_sec = sum(float((v or {}).get("sec") or (v or {}).get("render_sec") or 0)
                     for v in (code_stats or {}).values() if isinstance(v, dict)) or None
    return {
        "flags_on": flags_on(csb, ms_cfg),
        "segment_looks": sorted({s["look"] for s in shots if s["look"]}),
        "camera_moves": sorted({s["camera_move"] for s in shots if s["camera_move"]}),
        "narrative": (csb or {}).get("narrative_resolved") or (csb or {}).get("narrative"),
        "season": (csb or {}).get("season_resolved") or (csb or {}).get("season"),
        "auto_beats": len((csb or {}).get("auto_beats") or []),
        "static_share": _pct((qa.get("static_share") or {}).get("value")),
        "dead_air": _pct((qa.get("dead_air") or {}).get("value")),
        "dead_air_sec": _sec((qa.get("dead_air") or {}).get("value")),
        "render_sec": round(render_sec, 1) if render_sec else None,
        "degradations": list((budget or {}).get("degradations") or []),
        "shots": shots,
    }


def write_production(proj, record):
    """Gộp vào production.json; giữ nguyên các khoá khác (preview, render_budget) và ô nhập tay của chủ kênh."""
    p = os.path.join(proj, "production.json")
    data = _load(p, {}) or {}
    manual = data.get("studio_manual") or {}
    data.update(record)
    data["studio_manual"] = {"viewed_vs_swiped_away_pct": manual.get("viewed_vs_swiped_away_pct"),
                             **{k: v for k, v in manual.items() if k != "viewed_vs_swiped_away_pct"}}
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    return p


def record_run(run_obj):
    """Gọi sau QA của pipeline (chỉ khi cờ bật). Không bao giờ làm hỏng pipeline."""
    ms = _load(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    if not enabled(run_obj.csb, ms):
        return None
    qa = _load(os.path.join(run_obj.work, "qa.json"), {}) or {}
    prod = _load(os.path.join(run_obj.proj, "production.json"), {}) or {}
    rec = production_record(run_obj.csb, ms, qa.get("rows"), getattr(run_obj, "code_stats", None),
                            prod.get("render_budget"))
    return write_production(run_obj.proj, rec)


# ------------------------------------------------------------------ so sánh
def production_of(slug):
    return _load(os.path.join(PROJECTS, str(slug or ""), "production.json"), None)


def feature_values(prod):
    """Giá trị từng đặc điểm của một video (list cho đặc điểm nhiều giá trị như camera.move)."""
    on = set(prod.get("flags_on") or [])
    da = prod.get("dead_air")
    return {
        "story_film": "bật" if "story_film" in on else "tắt",
        "motion_director": "bật" if "motion_director" in on else "tắt",
        "chapter_pill": "bật" if "chapter_pill" in on else "tắt",
        "punch_center": "bật" if "punch_center" in on else "tắt",
        "body_bright": "bật" if "body_bright" in on else "tắt",
        "narrative": prod.get("narrative") or "—",
        "camera.move": list(prod.get("camera_moves") or []) or ["(không move)"],
        "dead_air": None if da is None else ("có dead_air" if da > 0 else "không dead_air"),
    }


def _drop_kind(row, prod):
    d = row.get("drop") or {}
    sid = d.get("shot")
    if not sid:
        return None
    sh = next((s for s in prod.get("shots") or [] if s.get("id") == sid), None)
    if not sh:
        return None
    return {"beat": sh.get("beat") or "—", "look": sh.get("look") or "—", "camera_move": sh.get("camera_move") or "—"}


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.mean(xs), 2) if xs else None


def compare(rows, productions=None, min_videos=MIN_VIDEOS, min_views=MIN_VIEWS):
    """rows: dòng analytics (views, engaged, avg_pct, drop, slug). productions: {slug: production} (mặc định đọc đĩa)."""
    prods = {}
    for r in rows or []:
        slug = r.get("slug")
        prod = (productions or {}).get(slug) if productions is not None else production_of(slug)
        if prod:
            manual = (prod.get("studio_manual") or {}).get("viewed_vs_swiped_away_pct")
            prods[slug] = (r, prod, manual)
    out = {"n_videos": len(prods), "min_videos": min_videos, "min_views": min_views, "features": {}}
    for feat in FEATURES:
        groups = {}
        for _slug, (r, prod, manual) in prods.items():
            vals = feature_values(prod)[feat]
            for v in (vals if isinstance(vals, list) else [vals]):
                if v is None:
                    continue
                groups.setdefault(v, []).append((r, prod, manual))
        table = {}
        for v, items in groups.items():
            views = sum(int(r.get("views") or 0) for r, _p, _m in items)
            drops = {}
            for r, p, _m in items:
                k = _drop_kind(r, p)
                if k:
                    key = f"{k['beat']} · {k['look']} · {k['camera_move']}"
                    drops[key] = drops.get(key, 0) + 1
            table[v] = {
                "n": len(items), "views": views,
                "avg_view_pct": _avg([r.get("avg_pct") for r, _p, _m in items]),
                "engaged_ratio": _avg([(r.get("engaged") or 0) / r["views"] for r, _p, _m in items if r.get("views")]),
                "viewed_vs_swiped_pct": _avg([m for _r, _p, m in items]),
                "drop_at": sorted(drops.items(), key=lambda kv: -kv[1])[:3],
                "enough": len(items) >= min_videos and views >= min_views,
            }
        ok = len(table) >= 2 and all(g["enough"] for g in table.values())
        out["features"][feat] = {"groups": table, "conclusive": ok}
    return out


def compare_md(res):
    L = ["# So sánh cờ / đặc điểm ↔ giữ chân người xem (F3)", "",
         f"> {DISCLAIMER}", "",
         f"Dữ liệu: {res['n_videos']} video có production.json. Chỉ kết luận khi MỖI nhóm có ≥ {res['min_videos']} video "
         f"VÀ ≥ {res['min_views']} lượt xem.", ""]
    for feat, f in res["features"].items():
        L.append(f"## {feat}")
        if not f["groups"]:
            L += ["_chưa có video nào_", ""]
            continue
        L += ["| nhóm | video | lượt xem | % xem TB | engaged/views | viewed vs swiped "
              "| người xem rơi ở (beat · look · move) |",
              "|---|---|---|---|---|---|---|"]
        for v, g in sorted(f["groups"].items(), key=lambda kv: -kv[1]["n"]):
            drop = ", ".join(f"{k} ×{n}" for k, n in g["drop_at"]) or "—"
            L.append(f"| {v}{'' if g['enough'] else ' (thiếu mẫu)'} | {g['n']} | {g['views']} | "
                     f"{g['avg_view_pct'] if g['avg_view_pct'] is not None else '—'} | "
                     f"{g['engaged_ratio'] if g['engaged_ratio'] is not None else '—'} | "
                     f"{g['viewed_vs_swiped_pct'] if g['viewed_vs_swiped_pct'] is not None else '—'} | {drop} |")
        if f["conclusive"]:
            best = max(f["groups"].items(), key=lambda kv: kv[1]["avg_view_pct"] or 0)
            L.append(f"\n**Gợi ý theo dõi:** nhóm `{best[0]}` đang có % xem trung bình cao nhất "
                     f"({best[1]['avg_view_pct']}%). Chưa phải chứng minh nhân quả.")
        else:
            L.append("\n_Ẩn kết luận: chưa đủ mẫu (cần mọi nhóm ≥ "
                     f"{res['min_videos']} video và ≥ {res['min_views']} lượt xem)._")
        L.append("")
    return "\n".join(L)


def storyboard_lessons(rows, productions=None, max_items=5, min_videos=MIN_VIDEOS, min_views=MIN_VIEWS):
    """3–5 bài học cấp storyboard (tiếng Anh) — rỗng khi chưa đủ mẫu."""
    res = compare(rows, productions, min_videos, min_views)
    lessons = []
    drops = {}
    for r in rows or []:
        prod = (productions or {}).get(r.get("slug")) if productions is not None else production_of(r.get("slug"))
        if not prod or int(r.get("views") or 0) <= 0:
            continue
        k = _drop_kind(r, prod)
        if k:
            for dim in ("beat", "look", "camera_move"):
                drops.setdefault((dim, k[dim]), 0)
                drops[(dim, k[dim])] += 1
    n_drop = sum(1 for r in rows or [] if (r.get("drop") or {}).get("shot"))
    if n_drop >= min_videos:
        for (dim, val), n in sorted(drops.items(), key=lambda kv: -kv[1])[:3]:
            if n >= 3 and val not in ("—", None):
                name = {"beat": "beat", "look": "look", "camera_move": "camera move"}[dim]
                lessons.append(f"- Viewers most often leave during shots with {name} `{val}` ({n} of {n_drop} videos): "
                               "give those shots a visible change within the first second.")
    for feat, f in res["features"].items():
        if not f["conclusive"]:
            continue
        ranked = sorted(f["groups"].items(), key=lambda kv: -(kv[1]["avg_view_pct"] or 0))
        hi, lo = ranked[0], ranked[-1]
        if (hi[1]["avg_view_pct"] or 0) - (lo[1]["avg_view_pct"] or 0) >= 3:
            lessons.append(f"- `{feat}` = {hi[0]} held viewers better than {lo[0]} ({hi[1]['avg_view_pct']}% vs "
                           f"{lo[1]['avg_view_pct']}% average viewed, ≥{min_videos} videos each) — a signal to track, "
                           "not proof.")
    lessons = lessons[:max_items]
    if len(lessons) < 1:
        return ""
    return "\n".join(["**STORYBOARD LESSONS FROM THIS CHANNEL'S DATA (signals, not proof):**", *lessons])
