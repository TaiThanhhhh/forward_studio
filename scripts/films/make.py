"""D-057 — làm một phim Blender từ lời (text/<key>.json), góc máy (<key>.py) và sân khấu (engines/closeup/films/<key>.py).

    python scripts/films/make.py board  hammer                  ghép storyboard → projects/<slug>-3d/
    python scripts/films/make.py voice  hammer traffic          đọc giọng + chốt khung từng từ (cần VoiceStudio mở, giữ cả card)
    python scripts/films/make.py words  hammer                  in khung bắt đầu của từng từ
    python scripts/films/make.py stills hammer [C03 C04] [--n 3] [--scale 35]     ảnh thử → qa/_fit/<slug>/tam.jpg
    python scripts/films/make.py draft  hammer [C03 …]          bản nháp có tiếng → qa/_fit/<slug>/nhap.mp4
    python scripts/films/make.py final  hammer                  dựng thật + QA
    python scripts/films/make.py redo   hammer C05 C07          chỉ dựng lại các cảnh này, cảnh khác giữ khung cũ dù mã phim đã đổi
    python scripts/films/make.py sounds                         tên tiếng động và nền tiếng"""

import argparse
import contextlib
import copy
import glob
import importlib
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from scripts.sample_minimal_studio import take_shot  # noqa: E402
from vidlib.common import load_json, pace_cfg, save_json  # noqa: E402

TEXT = os.path.join(ROOT, "scripts", "films", "text")
CHIP = {"size": 0.042}


def keys():
    return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(TEXT, "*.json")))


def text(key):
    return load_json(os.path.join(TEXT, f"{key}.json"))


def slug(key):
    return text(key)["old_slug"] + "-3d"


def film(key):
    """File đạo diễn; chưa có thì None (vẫn đọc giọng được)."""
    if not os.path.exists(os.path.join(ROOT, "scripts", "films", f"{key}.py")):
        return None
    return importlib.import_module(f"scripts.films.{key}")


def plain(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def marks(shots):
    """Mọi từ của mọi câu thành mốc: sân khấu hỏi "từ này bắt đầu ở khung nào" bằng S.f(câu, từ, nth)."""
    out = []
    for s in shots:
        seen = {}
        for w in s["vo"].split():
            for q in [plain(w)] if plain(w) else []:
                seen[q] = seen.get(q, 0) + 1
                out.append({"shot": s["id"], "word": w.strip(".,?!:;\"'"), "nth": seen[q]})
    return out


def chip(i, row):
    sid, c = row["id"], row["chip"]
    a = {"shot": sid, "word": c["word"], "nth": int(c.get("nth", 1))}
    keep = {"shot": sid, "u": 0.985}
    return {"id": f"chip{i}", "type": "label_chip", "visible": False, "reveal": 0, "opacity": 0, "of": "man", "index": "head",
            "anchor_offset": [0, 0.33, 0], "text": c["text"], "side": "up", **CHIP,
            "keys": [{**a, "reveal": 0, "opacity": 0, "visible": True}, {**a, "offset": 0.22, "reveal": 1, "opacity": 1},
                     {**keep, "opacity": 1}, {"shot": sid, "u": 0.995, "opacity": 0}, {"shot": sid, "u": 0.999, "visible": False}]}  # fmt: skip


def events(shots, cams):
    """Mốc hình đổi thật của phim: mọi mốc máy quay Blender. Chưa có góc máy (mới đọc giọng) thì ba mốc tạm mỗi câu."""
    if not cams:
        return [{"shot": s["id"], "u": u, "v": 0} for s in shots for u in (0.15, 0.5, 0.85)]
    return [{**{q: k[q] for q in ("shot", "word", "nth", "u") if q in k}, "v": 0} for c in cams for k in c["keys"]]


def orbit(shots, cams):
    """Máy three.js chỉ còn để dựng nhãn, nhưng giữ đúng thời điểm của từng góc máy Blender để phép kiểm nhịp hình đo đúng phim."""
    out = []
    for i, s in enumerate(shots):
        a = -34 + 23 * i
        mine = [{q: k[q] for q in ("word", "nth", "u") if q in k} for c in cams or [] for k in c["keys"] if k["shot"] == s["id"]]
        rows = [{"u": 0}, *[m for m in mine if m.get("u") not in (0, 1)], {"u": 0.98}]
        for j, m in enumerate(rows):
            d = 9 * j
            out.append({"shot": s["id"], **m, "subject": "man", "subject_index": "head", "look": [0.0, 0.9, 0.0], "dist": 2.2 + 0.25 * (i % 3), "elev": 8 + 3 * (i % 4), "azim": (a + d) % 360 - 180, "fov": 34})
    return out


def bigs(t):
    """D-071: thang đo xuyên phim và chữ lớn hai dòng, dán lên khung ở `vidlib/render/bigwords.py`."""
    if not t.get("hold"):
        return {}
    rows = {s["id"]: {"big": s["big"], "gauge": s.get("gauge"), "at": s.get("anchor_word")} for s in t["shots"] if s.get("big")}
    return {"bigs": {"thread": t["hold"]["thread"], "rows": rows}}


def _pos_xyz(p):
    if isinstance(p, (list, tuple)) and len(p) == 4 and isinstance(p[0], str):
        return p[0], float(p[1]), float(p[2]), float(p[3])
    if isinstance(p, (list, tuple)) and len(p) >= 3:
        return None, float(p[0]), float(p[1]), float(p[2])
    return None, 0.0, 0.0, 1.5


def _cam_preset(c):
    keys = c.get("keys") or []
    if not keys:
        return "wide_establish"
    lenses = [float(k.get("lens") or 35) for k in keys]
    min_l, max_l = min(lenses), max(lenses)
    p0 = _pos_xyz(keys[0].get("pos"))
    p1 = _pos_xyz(keys[-1].get("pos"))
    l0 = _pos_xyz(keys[0].get("look"))
    dist = sum((p0[i] - l0[i]) ** 2 for i in (1, 2, 3)) ** 0.5 if p0[0] == l0[0] else 99.0
    if c.get("lamp") or max_l >= 45 or (".eyes" in str(l0[0] or "") and max_l >= 38) or dist < 1.15:
        return "ecu_macro"
    if len(keys) >= 2 and abs(lenses[-1] - lenses[0]) >= 4:
        return "dolly_zoom"
    low = (p0[0] is None and p0[3] <= 0.75) or (p0[0] is not None and p0[3] <= 0.38)
    moved = len(keys) >= 2 and any(abs(p1[i] - p0[i]) > 0.05 for i in (1, 2, 3))
    if low and moved:
        return "tracking_low"
    if low or min_l <= 26:
        return "low_hero"
    if 32 <= max_l < 45 and p0[0] is not None:
        return "over_shoulder"
    return "wide_establish" if min_l <= 30 else "tracking_low"


def _cams_by_shot(cams):
    out = {}
    for c in cams or ():
        for k in c.get("keys") or ():
            sid = k.get("shot")
            if sid:
                lst = out.setdefault(sid, [])
                if c not in lst:
                    lst.append(c)
    return out


_INSIDE_TOKENS = ("body", "inside", "micro", "cell", "nerve", "vein", "axon", "ion", "ear", "canal")
_PIVOT_RE = re.compile(r"^\s*(but|yet|instead|then|stranger|still|except|however)\b", re.I)
_MEASURE_RE = re.compile(
    r"\b(study|percent|test|seconds?|minutes?|hours?|days?|weeks?|degrees?|mph|times?|faster|slower)\b",
    re.I,
)

ARCHETYPES = {
    "gains": "visceral_anatomy",
    "hammer": "myth_autopsy",
    "habit": "ticking_clock",
    "skydive": "one_object_odyssey",
    "traffic": "forensic_dossier",
    "downhill": "visceral_anatomy",
    "throwing": "editorial_clash",
    "dizzy": "one_object_odyssey",
    "skater": "forensic_dossier",
    "elevator": "myth_autopsy",
    "arms": "visceral_anatomy",
    "tug": "editorial_clash",
    "bike": "myth_autopsy",
    "rain": "editorial_clash",
    "cramp": "visceral_anatomy",
    "golf": "forensic_dossier",
    "veins": "one_object_odyssey",
    "phone": "ticking_clock",
    "mile": "visceral_anatomy",
    "treadmill": "editorial_clash",
    "mosquito": "one_object_odyssey",
}


def _is_inside(sid, by_shot, sounds):
    cs = by_shot.get(sid) or []
    if not cs:
        return False
    c = cs[0]
    st = str(c.get("stage") or "").lower()
    bed = str((sounds or {}).get(c.get("stage"), "")).lower()
    in_bed = bed in ("body", "inside", "micro", "cell", "tunnel")
    return bool(c.get("lamp") or in_bed or any(t in st for t in _INSIDE_TOKENS))


def _assign_transitions(shots_sb, raw_shots, by_shot, sounds, answer_shot):
    chosen = {}
    used_idx = []

    def _ok(i):
        return i > 0 and all(abs(i - j) >= 2 for j in used_idx)

    for i, r in enumerate(raw_shots):
        if r.get("transition_in") and r["transition_in"] != "cut" and i > 0:
            chosen[i] = r["transition_in"]
            used_idx.append(i)

    n_iris = sum(1 for v in chosen.values() if v == "iris_match")
    for i, s in enumerate(shots_sb):
        if n_iris >= 2:
            break
        if i in chosen or not _ok(i):
            continue
        if not _is_inside(shots_sb[i - 1]["id"], by_shot, sounds) and _is_inside(s["id"], by_shot, sounds):
            chosen[i] = "iris_match"
            used_idx.append(i)
            n_iris += 1

    n_whip = sum(1 for v in chosen.values() if v == "whip_match")
    for i, s in enumerate(shots_sb):
        if n_whip >= 2:
            break
        if i in chosen or not _ok(i):
            continue
        is_rehook = s.get("story_beat") in ("rehook", "wrong_guess")
        is_pivot = bool(_PIVOT_RE.search(s.get("vo") or ""))
        if is_rehook or (is_pivot and i >= max(2, len(shots_sb) // 4)):
            chosen[i] = "whip_match"
            used_idx.append(i)
            n_whip += 1
            if n_whip >= 2 or len(chosen) >= 4:
                break

    if len(chosen) < 2:
        ans_i = next((i for i, s in enumerate(shots_sb) if s["id"] == answer_shot), None)
        mech_i = next(
            (i for i, s in enumerate(shots_sb) if s.get("story_beat") == "mechanism" and i not in chosen and _ok(i)),
            None,
        )
        cands = (
            (mech_i, "iris_match"),
            (ans_i, "iris_match"),
            (max(1, len(shots_sb) // 2), "whip_match"),
            (max(1, len(shots_sb) // 3), "whip_match"),
        )
        for cand_i, kind in cands:
            if len(chosen) >= 2:
                break
            if cand_i is not None and cand_i not in chosen and _ok(cand_i):
                chosen[cand_i] = kind
                used_idx.append(cand_i)
    if len(chosen) < 2:
        for i in range(1, len(shots_sb)):
            if len(chosen) >= 2:
                break
            if i not in chosen and _ok(i):
                chosen[i] = "whip_match" if "whip_match" not in chosen.values() else "iris_match"
                used_idx.append(i)

    for i, s in enumerate(shots_sb):
        if i in chosen:
            s["transition_in"] = chosen[i]


def _assign_sfx(shots_sb, raw_shots, by_shot, sounds, answer_shot):
    inside_n = 0
    twist_done = False
    ans_i = next((i for i, s in enumerate(shots_sb) if s["id"] == answer_shot), None)
    for i, (s, r) in enumerate(zip(shots_sb, raw_shots)):
        if r.get("sfx"):
            s["sfx"] = copy.deepcopy(r["sfx"])
            continue
        cues = []
        vo = s.get("vo") or ""
        anchor = s.get("anchor_word") or (vo.rstrip(".?!").split()[-1] if vo.split() else "")
        tr = s.get("transition_in")
        if i == 0:
            cues.append("sub_drop")
        else:
            if r.get("chip") and r["chip"].get("word"):
                cues.append({"name": "pop", "at": f"vo:{r['chip']['word']}"})
            if _is_inside(s["id"], by_shot, sounds):
                nm = "neural_pulse" if inside_n % 2 == 0 else "heartbeat"
                inside_n += 1
                cues.append({"name": nm, "at": f"vo:{anchor}"} if anchor else nm)
            elif s["id"] == answer_shot or s.get("beat") == "payoff":
                cues.append("sting_low" if s["id"] == answer_shot else "hit")
            elif s.get("beat") == "twist" and not twist_done:
                cues.append("sub_drop")
                twist_done = True
            elif ans_i is not None and i == ans_i - 1:
                cues.append("riser")
            elif s.get("story_beat") in ("wrong_guess", "rehook") or _PIVOT_RE.search(vo):
                cues.append("thud" if tr in ("iris_match", "whip_match") else "whoosh_soft")
            elif _MEASURE_RE.search(vo) and anchor:
                cues.append({"name": "tick", "at": f"vo:{anchor}"})
            elif s.get("beat") == "escalate" and i % 2 == 1:
                cues.append("whoosh_soft")
        s["sfx"] = cues[:2]


def board(key):
    t, f = text(key), film(key)
    old = load_json(os.path.join(ROOT, "projects", t.get("template") or t["old_slug"], "storyboard.json"))   # phim mới hẳn: mượn khung của phim `template`
    drop_keys = (
        "story_hud", "color_script", "style_resolved", "voice_resolved", "narrative_resolved",
        "length_profile", "long_reason", "cues", "archetype_resolved", "format_family_resolved",
    )
    sb = {k: copy.deepcopy(v) for k, v in old.items() if k not in drop_keys}
    shots = t["shots"]
    sb.update(slug=slug(key), topic=t["topic"], title=t["titles"][0], hook=shots[0]["vo"], sources=t["sources"], claims=t["claims"], voice="auto")
    sb["voice_resolved"] = {"id": "forward-narrator", "name": "forward narrator", "auto_pick": True}   # một giọng của kênh; thiếu dòng này nhịp đọc bị tính lại theo kiểu cũ
    sb["hook_fit"] = True                                                      # câu mở đầu nói xong trong `pace.hook_sec`, câu sau giữ nguyên mốc
    arch = getattr(f, "ARCHETYPE", None) or ARCHETYPES.get(key)
    if arch:
        sb["archetype"] = arch
    sb["format_family"] = "cinema_3d_film"
    sb["shots"] = []
    wps = float(pace_cfg()["program_wps"])
    for r in shots:
        s = take_shot(r["id"], r["beat"], r["story_beat"], r["vo"], round(len(r["vo"].split()) / wps + 0.1, 1), r.get("claims") or [], r.get("anchor_word"))
        if r.get("say"):                                                       # D-070: cảm xúc riêng của câu
            s["say"] = r["say"]
        sb["shots"].append(s)
    cams = getattr(f, "CAMS", None)
    beds = getattr(f, "SOUNDS", {})
    by_shot = _cams_by_shot(cams)
    for s in sb["shots"]:
        cs = by_shot.get(s["id"]) or []
        if cs:
            s["camera_preset"] = _cam_preset(cs[0])
    ans_shot = (t.get("question_arc") or {}).get("answer_shot")
    if cams:
        _assign_transitions(sb["shots"], shots, by_shot, beds, ans_shot)
    _assign_sfx(sb["shots"], shots, by_shot, beds, ans_shot)
    sb["format"]["target_sec"] = round(sum(s["target_sec"] for s in sb["shots"]))
    if t.get("long_reason"):
        sb["long_reason"] = t["long_reason"]
    arc, prev = copy.deepcopy(t["question_arc"]), t["question_arc"]["question"]
    for m in arc.get("micro") or []:
        if "opens" not in m:
            q = m.pop("question", "")
            m.update(closes=prev, opens=q)
            prev = q
    arc.setdefault("takeaway", (old.get("question_arc") or {}).get("takeaway"))
    if arc["takeaway"] and arc["takeaway"].get("shot") not in {s["id"] for s in shots} or t.get("takeaway"):
        arc["takeaway"] = t.get("takeaway")
    now = next((s["id"] for s in shots if s["story_beat"] == "takeaway"), None)
    if arc.get("takeaway") and now:
        arc["takeaway"]["shot"] = now
    sb["question_arc"] = {k: v for k, v in arc.items() if v}
    covers = getattr(f, "COVERS", ())
    for i, v in enumerate(sb["thumbnail"]["variants"]):
        q = t["thumbnails"][min(i, len(t["thumbnails"]) - 1)]
        c = covers[i] if i < len(covers) else (q["shot"], 0.6, 1.0)
        v.update(text=q["text"], why=q.get("why") or v.get("why"), frame={"shot": c[0], "u": c[1]}, zoom=c[2])
        if q.get("number"):                                                    # số trên bìa phải nói về đúng hình của bìa đó
            v["number"] = q["number"]
        elif t.get("template"):                                                # phim mượn khung: bỏ con số và kiểu bìa của phim cũ (từng ra "180 MPH", "VS" sai phim)
            v.pop("number", None)
            v["archetype"] = "big_number" if i == 2 and any(c.isdigit() for c in q["text"]) else "before_disaster"
    if t.get("template"):                                                      # đừng mang lời tả hình của phim cho mượn khung sang
        sb.setdefault("story", {})["lead"] = key
        for v in sb["thumbnail"]["variants"]:
            v.pop("bg_prompt", None), v.pop("bg_prompt_vertical", None)
    yt = sb["publish"]["youtube_shorts"]
    yt.update(titles=t["titles"], description=t["description"], pinned_comment=t["pinned_comment"])
    if t.get("tags"):
        yt["tags"] = t["tags"]
    yt.update(t.get("yt") or {})
    sb["publish"].update(titles=t["titles"][:1], description=t["description"].split("\n\nSources")[0], **(t.get("publish") or {}))
    soul = {**(((old["takes"].get("T1") or {}).get("soul")) or {}), "place": True}
    man = {"id": "man", "type": "seat_person", "at": [0, 0, 0], "clips": ["stand_up"], "chair": False}
    cams = getattr(f, "CAMS", None)
    man["tracks"] = {"cuts": events(shots, cams)}
    take = {"set": "black", "floor": {"y": -0.2, "radius": 15}, "halo_of": "man", "shadow_ext": 5.2, "env": {"kind": "home", "spot": "rug", "at": [0, 0, 0]}, "glide": True, "soul": soul,
            "props": [man, *(chip(i, r) for i, r in enumerate(shots) if r.get("chip"))], "flight": orbit(shots, cams), "foley": copy.deepcopy(list(getattr(f, "FOLEY", [])))}  # fmt: skip
    if cams:
        beds = getattr(f, "SOUNDS", {})
        take["beds"] = [{**{k: v for k, v in c["keys"][0].items() if k in ("shot", "word", "nth", "u")}, "place": beds.get(c["stage"], "default")} for c in cams]
        take["blender"] = {"film": key, "credits": ["100style"], "marks": marks(shots), "cams": copy.deepcopy(cams), **({"exposure": f.EXPOSURE} if hasattr(f, "EXPOSURE") else {}), **({"real": f.REAL} if hasattr(f, "REAL") else {}), **bigs(t)}
    sb["takes"] = {"T1": take}
    path = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_json(path, sb)
    return path


def studio(*args):
    return subprocess.run([sys.executable, "studio.py", "video", *args, "--yes", "--no-open", "--look-ok"], cwd=ROOT, check=False).returncode


def voices(names):
    """Đọc lần lượt nhiều phim trong một lần giữ card, xong thì trả bộ nhớ card cho Blender."""
    from scripts.films import textcheck  # noqa: PLC0415
    from vidlib.render import gpuslot  # noqa: PLC0415

    if any(text(k).get("batch") for k in names) and textcheck.report([k for k in names if text(k).get("batch")]):
        print("chưa đọc giọng: sửa các dòng ⛔ trong kịch bản trước (D-063)")
        return True
    bad = []
    with gpuslot.slot("all"):
        try:
            for k in names:
                board(k)
                free_card()   # mô hình nghe mốc từ của phim trước còn trên card thì mô hình đọc phải tràn sang RAM
                if studio(slug(k), "--only", "voice"):
                    bad.append(k)
        finally:
            free_card()
    for k in names:
        if k not in bad and studio(slug(k), "--only", "assemble"):
            bad.append(k)
    print("đọc xong:", ", ".join(k for k in names if k not in bad) or "không phim nào", "| lỗi:", ", ".join(bad) or "không")
    return bool(bad)


def free_card():
    """Bảo VoiceStudio gỡ mô hình khỏi card; nó tự nạp lại lần đọc sau."""
    import json  # noqa: PLC0415
    import urllib.request  # noqa: PLC0415

    api = "http://127.0.0.1:3900/model/"
    with contextlib.suppress(OSError, ValueError):
        for m in json.load(urllib.request.urlopen(api + "loaded", timeout=20)).get("models", []):
            with contextlib.suppress(OSError):
                urllib.request.urlopen(urllib.request.Request(api + "unload/" + m["id"], method="POST"), timeout=60).read()


def preview(key, shots, n, scale, samples):
    board(key)
    cmd = [sys.executable, os.path.join("scripts", "blender_film.py"), slug(key), "--scale", str(scale), "--samples", str(samples)]
    return subprocess.run([*cmd, *(["--stills", str(n)] if n else []), *(["--shots", *shots] if shots else [])], cwd=ROOT, check=False).returncode


def redo(key, shots):
    """Nhận lại khung cũ của các cảnh không nằm trong `shots`: ghi dấu mới cho chúng rồi dựng như thường."""
    proj = os.path.join(ROOT, "projects", slug(key))
    home = os.path.join(proj, "work", "code")
    for sid in sorted(os.listdir(home)) if os.path.isdir(home) else ():
        d = os.path.join(home, sid)
        if not os.path.isdir(d):
            continue
        if sid in shots:
            for sub in ("blend", "frames"):
                shutil.rmtree(os.path.join(d, sub), ignore_errors=True)
            for p in glob.glob(os.path.join(proj, "work", "shots", f"{sid}*")):
                with contextlib.suppress(OSError):
                    os.remove(p)
        else:
            sp = os.path.join(d, "blend", "stamp.json")
            if os.path.exists(sp):
                save_json(sp, {"stamp": "keep"})
    return studio(slug(key), "--from", "code")


def tried(key):
    """Bản thử nhanh đã sạch và mới hơn mọi file của phim? Đợt 12/2026 nhiều phim dựng thật vài giờ rồi mới bị chặn vì rung."""
    p = os.path.join(ROOT, "qa", "_fit", slug(key), "thu.json")
    code = [*glob.glob(os.path.join(ROOT, "engines", "closeup", "films", f"{key}*.py")), os.path.join(ROOT, "scripts", "films", f"{key}.py"), os.path.join(TEXT, f"{key}.json")]
    fresh = os.path.exists(p) and os.path.getmtime(p) >= max(os.path.getmtime(f) for f in code if os.path.exists(f))
    if not fresh:
        return False
    d = load_json(p)
    return not d.get("bad") and {s["id"] for s in text(key)["shots"]} <= set(d["shots"])   # chỉ thử vài cảnh thì chưa tính


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("board", "voice", "words", "stills", "draft", "final", "redo", "sounds"))
    ap.add_argument("what", nargs="*")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--scale", type=int, default=35)
    ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    os.chdir(ROOT)
    with contextlib.suppress(AttributeError):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "sounds":
        from vidlib.audio import ambience  # noqa: PLC0415

        print("tiếng:", ", ".join(sorted(ambience.SOUNDS)), "\nnền nơi chốn:", ", ".join(ambience.config()["places"]))
        return 0
    if a.cmd == "voice":
        return voices(a.what or keys())
    if a.cmd == "board":
        print("\n".join(board(k) for k in a.what or keys()))
        return 0
    key, shots = a.what[0], a.what[1:]
    if a.cmd == "words":
        from vidlib.plan import wordsync  # noqa: PLC0415

        work = os.path.join("projects", slug(key), "work")
        said = wordsync.locked_marks(work)
        for s in load_json(os.path.join(work, "timeline.json"))["segments"]:
            row = said.get(s["sid"]) or []
            print(s["sid"], f"khung {s['start_f']}–{s['start_f'] + s['n']} ({s['n']})", " ".join(f"{w['w']}@{round(w['start'] * 30)}" for w in row))
        return 0
    if a.cmd in ("stills", "draft"):
        return preview(key, shots, a.n if a.cmd == "stills" else 0, a.scale, a.samples)
    board(key)
    if a.cmd == "final" and text(key).get("batch") and not tried(key):
        print(f"chưa dựng thật: chạy `python scripts/films/precheck.py {key}` cho hết ⛔ trước (D-063)")
        return 2
    if a.cmd == "final" and str(text(key).get("batch") or "") > "2027-01-08" and not os.path.exists(os.path.join("qa", "_fit", slug(key), "dang.jpg")):
        print(f"chưa dựng thật: chưa chụp dáng mốc để xem, chạy `python scripts/films/poses.py {key}` (D-067)")
        return 2
    return redo(key, shots) if a.cmd == "redo" else studio(slug(key))


if __name__ == "__main__":
    sys.exit(main())
