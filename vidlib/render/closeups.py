"""D-051 — cận cảnh dựng sẵn (Blender/Cycles) cắt vào đúng cụm từ đang đọc.

Thư viện: `config/closeups.json` (clip nào hợp từ nào) + khung ảnh ở `assets/lib/closeups/<clip>/f0000.jpg…` (dựng bằng
`python scripts/closeups.py`). Storyboard bật bằng `takes.<id>.closeups`:
    [{clip, from: {shot, word}, to: {shot, word, edge}}]   — `plan()` tự điền danh sách này từ lời đọc.
Lúc dựng, khung trong cửa sổ được chép từ thư viện, engine three không phải vẽ."""
import copy
import hashlib
import os
import re
import shutil

from ..common import FPS, ROOT, StudioError, load_json

LIB = os.path.join(ROOT, "assets", "lib", "closeups")
MIN_SEC = 0.7        # ngắn hơn: mắt chưa kịp nhận ra vật
FULL = 75            # độ dài thiết kế của một clip (khung); thư viện chỉ dựng tới khung mà phim cần


def config():
    return load_json(os.path.join(ROOT, "config", "closeups.json"), {}) or {}


def frames_of(clip):
    d = os.path.join(LIB, clip)
    return sorted(f for f in os.listdir(d) if re.fullmatch(r"f\d{4}\.jpg", f)) if os.path.isdir(d) else []


def version(clip, a=0, b=FULL):
    """Vân tay các khung [a, b) của clip: dựng lại clip thì cảnh dùng nó được dựng lại, thêm khung về sau thì không."""
    d = os.path.join(LIB, clip)
    sizes = "".join(f"{f}{os.path.getsize(os.path.join(d, f))}" for f in frames_of(clip)[a:b])
    return hashlib.sha1(sizes.encode()).hexdigest()[:10]


def windows(items, sid, n):
    """Danh sách đã đặt mốc (`u`) → cửa sổ khung [a, b) của riêng cảnh `sid`, không chồng nhau (thiếu clip: `fill` báo)."""
    out = []
    for it in items or []:
        a, b = it.get("from") or {}, it.get("to") or {}
        if a.get("shot") != sid:
            continue
        if b.get("shot", sid) != sid:
            raise StudioError(f"{sid}: cận cảnh '{it.get('clip')}' phải nằm gọn trong một cảnh.")
        fa, fb = round(float(a.get("u", 0)) * (n - 1)), round(float(b.get("u", 1)) * (n - 1)) + 1
        fa, fb = (0 if fa <= 3 else fa), (n if fb >= n - 4 else fb)        # không để lại vài khung lẻ ở hai đầu cảnh
        if out:
            fa = max(fa, out[-1]["b"])
        if fb - fa >= round(MIN_SEC * FPS * 0.7):
            at = int(it.get("at") or 0)
            v = version(it["clip"], at, min(FULL, at + fb - fa))
            out.append({"clip": it["clip"], "a": fa, "b": fb, "v": v, "at": at})
    return out


def needed(sb, work):
    """{clip: số khung phải có} theo mốc giọng thật của phim (chạy sau bước giọng, trước khi canh khung)."""
    from ..plan import wordsync  # noqa: PLC0415

    segs = {s["sid"]: s for s in load_json(os.path.join(work, "timeline.json"), {})["segments"]}
    out = {}
    for take in (sb.get("takes") or {}).values():
        items = copy.deepcopy(take.get("closeups") or [])
        wordsync.place_take_words(items, sb["shots"], segs, locked=wordsync.locked_marks(work), fps=FPS)
        for sid in {i["from"]["shot"] for i in items}:
            for w in windows(items, sid, int(segs[sid]["n"])):
                out[w["clip"]] = max(out.get(w["clip"], 0), min(FULL, w["at"] + w["b"] - w["a"] + 2))
    return out


def source_index(w, f, total):
    """Khung f của phim → khung của clip: chạy đúng tốc độ, cửa sổ dài hơn clip thì chậm lại cho vừa."""
    avail = max(1, FULL - w["at"])
    return min(total - 1, w["at"] + int((f - w["a"]) * min(1.0, avail / max(1, w["b"] - w["a"]))))


def fill(job, out_dir, frames):
    """Chép khung cận cảnh vào thư mục khung của cảnh (bỏ qua khung đã có)."""
    for w in (job.get("params") or {}).get("closeups") or []:
        names, end = frames_of(w["clip"]), min(FULL, w["at"] + w["b"] - w["a"])
        if len(names) < end:
            raise StudioError(f"Cận cảnh '{w['clip']}' mới có {len(names)}/{end} khung — chạy: "
                              "python scripts/closeups.py --film <slug>")
        for f in frames:
            dst = os.path.join(out_dir, f"f{f:04d}.jpg")
            if w["a"] <= f < w["b"] and not os.path.exists(dst):
                shutil.copyfile(os.path.join(LIB, w["clip"], names[source_index(w, f, len(names))]), dst)


# ------------------------------------------------------------------ tự chọn theo lời đọc
def _labels_at(take, sid):
    """Từ mà một nhãn chữ bắt đầu hiện trong cảnh: cận cảnh không được che lúc nhãn đang được đọc."""
    out = set()
    for p in take.get("props") or []:
        if p.get("type") == "label_chip":
            keys = [k for k in p.get("keys") or [] if k.get("shot") == sid and k.get("word") and k.get("visible")]
            out |= {str(k["word"]).lower() for k in keys}
    return out


def plan(sb, tid="T1", avoid=()):
    """Điền `takes.<tid>.closeups`: cụm từ nào nhắc tới một thứ có clip thì cắt vào clip đó. Mục viết tay được giữ."""
    from ..core.lang import phrase_chunks  # noqa: PLC0415

    take, cfg = sb["takes"][tid], config()
    hand = [c for c in take.get("closeups") or [] if not c.get("auto")]
    held, clips, used = {c["from"]["shot"] for c in hand}, cfg.get("clips") or {}, [c["clip"] for c in hand]
    topic = f"{sb.get('slug', '')} {sb.get('topic', '')}".lower()
    auto = []
    for i, sh in enumerate(sb["shots"]):
        sid, words = sh["id"], str(sh.get("vo") or "").split()
        if sid in held or not words or i == len(sb["shots"]) - 1:          # câu cuối về lại bối cảnh để nối vòng lặp
            continue
        shown, pos = _labels_at(take, sid), 0
        for ch in phrase_chunks([{"w": w} for w in words], max_words=5):
            text, first, pos = " ".join(w["w"] for w in ch).lower(), pos, pos + len(ch)
            if (i == 0 and first == 0) or any(re.sub(r"\W", "", w["w"]).lower() in shown for w in ch):
                continue
            hits = [(len(m.group(0)), name) for name, c in clips.items() if name not in used and name not in avoid
                    and (not c.get("topic") or re.search(c["topic"], topic))
                    for m in [re.search(c["words"], text) if c.get("words") else None] if m]
            if not hits or len(ch) < 2:
                continue
            name = max(hits)[1]
            used.append(name)
            auto.append({"clip": name, "auto": True, "from": _mark(sid, words, first),
                         "to": {**_mark(sid, words, pos - 1), "edge": "end"}})
    order = {s["id"]: k for k, s in enumerate(sb["shots"])}
    take["closeups"] = sorted(hand + auto, key=lambda c: order[c["from"]["shot"]])
    return take["closeups"]


def cut(sb, sid, phrase, clip, at=0):
    """Mục viết tay: cắt vào `clip` đúng lúc đọc `phrase` (đoạn liền trong câu của `sid`); at = khung đầu của clip."""
    words = str(next(s for s in sb["shots"] if s["id"] == sid)["vo"]).split()
    norm = lambda ws: [re.sub(r"[^\w']", "", w).lower() for w in ws]  # noqa: E731
    want, have = norm(phrase.split()), norm(words)
    i = next((k for k in range(len(have) - len(want) + 1) if have[k:k + len(want)] == want), None)
    if i is None:
        raise StudioError(f"{sid}: câu đọc không có cụm '{phrase}'.")
    last = _mark(sid, words, i + len(want) - 1)
    return {"clip": clip, "at": at, "from": _mark(sid, words, i), "to": {**last, "edge": "end"}}


def _mark(sid, words, i):
    """Mốc {shot, word, nth} của từ thứ i trong câu."""
    norm = [re.sub(r"^\W+|\W+$", "", w).lower() for w in words]
    return {"shot": sid, "word": norm[i], "nth": 1 + sum(1 for w in norm[:i] if w == norm[i])}


def credits(sb):
    """Dòng ghi công bắt buộc cho clip, hoặc cả phim Blender (D-055), dùng dữ liệu CC BY."""
    cfg, out = config(), []
    for take in ((sb or {}).get("takes") or {}).values():
        used = [((cfg.get("clips") or {}).get(c["clip"]) or {}).get("credit") for c in take.get("closeups") or []]
        for key in used + (["bodyparts3d", *((take["blender"].get("credits")) or [])] if take.get("blender") else []):
            line = (cfg.get("credits") or {}).get(key)
            if line and line not in out:
                out.append(line)
    return out
