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


def board(key):
    t, f = text(key), film(key)
    old = load_json(os.path.join(ROOT, "projects", t["old_slug"], "storyboard.json"))
    sb = {k: copy.deepcopy(v) for k, v in old.items() if k not in ("story_hud", "color_script", "style_resolved", "voice_resolved", "narrative_resolved", "length_profile", "long_reason", "cues")}
    shots = t["shots"]
    sb.update(slug=slug(key), topic=t["topic"], title=t["titles"][0], hook=shots[0]["vo"], sources=t["sources"], claims=t["claims"], voice="auto")
    sb["voice_resolved"] = {"id": "forward-narrator", "name": "forward narrator", "auto_pick": True}   # một giọng của kênh; thiếu dòng này nhịp đọc bị tính lại theo kiểu cũ
    sb["shots"] = []
    wps = float(pace_cfg()["program_wps"])
    for r in shots:
        s = take_shot(r["id"], r["beat"], r["story_beat"], r["vo"], round(len(r["vo"].split()) / wps + 0.1, 1), r.get("claims") or [], r.get("anchor_word"))
        sb["shots"].append(s)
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
    yt = sb["publish"]["youtube_shorts"]
    yt.update(titles=t["titles"], description=t["description"], pinned_comment=t["pinned_comment"])
    if t.get("tags"):
        yt["tags"] = t["tags"]
    sb["publish"].update(titles=t["titles"][:1], description=t["description"].split("\n\nSources")[0])
    soul = {**(((old["takes"].get("T1") or {}).get("soul")) or {}), "place": True}
    man = {"id": "man", "type": "seat_person", "at": [0, 0, 0], "clips": ["stand_up"], "chair": False}
    cams = getattr(f, "CAMS", None)
    man["tracks"] = {"cuts": events(shots, cams)}
    take = {"set": "black", "floor": {"y": -0.2, "radius": 15}, "halo_of": "man", "shadow_ext": 5.2, "env": {"kind": "home", "spot": "rug", "at": [0, 0, 0]}, "glide": True, "soul": soul,
            "props": [man, *(chip(i, r) for i, r in enumerate(shots) if r.get("chip"))], "flight": orbit(shots, cams), "foley": copy.deepcopy(list(getattr(f, "FOLEY", [])))}  # fmt: skip
    if cams:
        beds = getattr(f, "SOUNDS", {})
        take["beds"] = [{**{k: v for k, v in c["keys"][0].items() if k in ("shot", "word", "nth", "u")}, "place": beds.get(c["stage"], "default")} for c in cams]
        take["blender"] = {"film": key, "marks": marks(shots), "cams": copy.deepcopy(cams), **({"exposure": f.EXPOSURE} if hasattr(f, "EXPOSURE") else {})}
    sb["takes"] = {"T1": take}
    path = os.path.join(ROOT, "projects", sb["slug"], "storyboard.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_json(path, sb)
    return path


def studio(*args):
    return subprocess.run([sys.executable, "studio.py", "video", *args, "--yes", "--no-open", "--look-ok"], cwd=ROOT, check=False).returncode


def voices(names):
    """Đọc lần lượt nhiều phim trong một lần giữ card, xong thì trả bộ nhớ card cho Blender."""
    from vidlib.render import gpuslot  # noqa: PLC0415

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
    home = os.path.join(ROOT, "projects", slug(key), "work", "code")
    for p in glob.glob(os.path.join(home, "*", "blend", "stamp.json")):
        sid = os.path.basename(os.path.dirname(os.path.dirname(p)))
        if sid in shots:
            shutil.rmtree(os.path.dirname(p), ignore_errors=True)
        else:
            save_json(p, {"stamp": "keep"})
    return studio(slug(key), "--from", "code")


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
    return redo(key, shots) if a.cmd == "redo" else studio(slug(key))


if __name__ == "__main__":
    sys.exit(main())
