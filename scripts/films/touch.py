"""Người có chìm vào đồ vật không: python scripts/films/touch.py <key> [sân khấu …]. Mã thoát 1 nếu có chỗ lún.

Dựng từng sân khấu, đo 4 khung mỗi góc máy, không render, không đụng card. Nước, kính, cỏ, tóc không tính là vật đặc."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from scripts.films import make  # noqa: E402
from vidlib.common import load_json, save_json  # noqa: E402
from vidlib.plan import wordsync  # noqa: E402
from vidlib.render import bridge, codeshot, gpuslot  # noqa: E402

JOBS = 3                                                                           # nhiều nhất; `gpuslot.jobs` tự bớt khi RAM ít


def deepest(rows):
    """Mỗi cặp bộ phận – đồ vật chỉ giữ khung lún sâu nhất, sâu trước nông sau."""
    out = {}
    for r in (r for r in rows if "error" not in r):
        k = (r["stage"], r["who"], r["part"], r["thing"])
        if k not in out or (r["cm"] < out[k]["cm"] if r.get("lens") else r["cm"] > out[k]["cm"]):   # ống kính: gần nhất là xấu nhất
            out[k] = r
    return sorted(out.values(), key=lambda r: -r["cm"])


def unanswered(rows, shots, segs, whole=True):
    """D-070: mỗi sự kiện phải được mọi thứ quanh nó đáp lại, và sự kiện ghi trong kịch bản phải có thật trong cảnh → [dòng báo lỗi]."""
    part = {"body": "thân người hoặc con vật không phản ứng", "matter": "không có gì văng ra (nước, bụi, tuyết, mảnh)", "surface": "mặt đất, mặt nước không đổi",
            "witness": "người đứng quanh không để ý", "cloth": "quần áo, tóc không bay"}
    out = [f"⛔ {r['stage']} khung {r['f']}: sự kiện {r['event']} thiếu {r['lack']}: {part[r['lack']]}" for r in rows if r.get("lack")]
    if whole:
        for s in shots:
            for kind in s.get("events") or ():
                own = next((q for q in segs if q["sid"] == s["id"]), None)
                if own and not any(r.get("event") == kind and own["start_f"] - 15 <= r["f"] < own["start_f"] + own["n"] + 15 for r in rows):
                    out.append(f"⛔ {s['id']}: kịch bản có {kind} nhưng cảnh không phát sự kiện này (events.happen)")
    return out


BODY = ("build", "age", "skin", "hair", "hairdo", "beard", "glasses", "face", "size", "scale")


def changed(rows):
    """Một nhân vật phải giữ nguyên người và đồ mặc ở mọi sân khấu → [dòng báo lỗi]. Thay đồ có lý do thì ghi `"change": "lý do"` trong look; đổi mặt, da, tóc thì không bao giờ được."""
    first, out = {}, []
    for r in sorted((r for r in rows if "worn" in r), key=lambda r: r["f"]):
        for who, look in r["worn"].items():
            at, old = first.setdefault(who, (r["stage"], look))
            keys = [k for k in sorted({*old, *look}) if k != "change" and (old.get(k) or None) != (look.get(k) or None) and (k in BODY or not look.get("change"))]
            if keys:
                out.append(f"⛔ {who} ở {r['stage']} khác {at}: " + ", ".join(f"{k} {old.get(k)} → {look.get(k)}" for k in keys))
    return out


def main(key, *only):
    os.chdir(ROOT)
    slug = make.slug(key)
    proj, home = f"projects/{slug}", os.path.join("qa", "_fit", slug)
    os.makedirs(home, exist_ok=True)
    sb, segs = load_json(f"{proj}/storyboard.json"), load_json(f"{proj}/work/timeline.json")["segments"]
    by = {s["sid"]: s for s in segs}
    shot = next(s for s in sb["shots"] if s["id"] in by)
    prm = codeshot.take_shot(sb, shot, by, locked=wordsync.locked_marks(f"{proj}/work/"))["code"]["params"]
    spec = bridge.spec_of({**prm, "story_film": True})
    base = {k: spec[k] for k in ("cams", "act", "total", "film", "marks") if spec.get(k)}
    names, runs, rows, broken = list(only) or list(dict.fromkeys(c["stage"] for c in spec["cams"])), [], [], 0
    with gpuslot.turn("touch"):
        n_jobs = min(gpuslot.jobs(JOBS), len(names))
        for i in range(n_jobs):
            src, out = os.path.join(home, f"touch{i}.json"), os.path.join(home, f"touch_out{i}.json")
            save_json(src, {**base, "only": names[i::n_jobs]})
            if os.path.exists(out):
                os.remove(out)
            runs.append((out, subprocess.Popen([bridge.blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", "engines/closeup/touch.py", "--", src, out],
                                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=bridge.GENTLE)))
        with ThreadPoolExecutor(len(runs)) as pool:                                    # đọc chữ của mọi Blender cùng lúc: ống đầy là Blender đứng chờ
            logs = list(pool.map(lambda r: r[1].communicate()[0], runs))
    for (out, p), log in zip(runs, logs, strict=True):
        if p.returncode:
            print("\n".join(log.splitlines()[-10:]))
            return 1
        rows += load_json(out)
    for r in [r for r in rows if "error" in r]:
        broken += 1
        print(f"⛔ {r['stage']}: {r['error']}")
    other = changed(rows)
    print(*other, sep="\n", end="\n" if other else "")
    rows = [r for r in rows if "worn" not in r]
    lost = unanswered(rows, load_json(f"scripts/films/text/{key}.json").get("shots", []), segs, whole=not only)
    print(*lost, sep="\n", end="\n" if lost else "")
    worst = deepest([r for r in rows if "event" not in r])
    for r in worst:
        sid = next((s["sid"] for s in segs if s["start_f"] <= r["f"] < s["start_f"] + s["n"]), "?")
        if r.get("lens"):
            print(f"⛔ {sid} {r['stage'][:14]:14} khung {r['f']:4} · {r['who']} đi sát ống kính ({r['part']} cách {r['cm']:.0f} cm): che kín hình, dời máy hoặc lối đi")
            continue
        if r.get("pop"):
            print(f"⛔ {sid} {r['stage'][:14]:14} khung {r['f']:4} · {r['who']} nhảy {r['cm'] / 100:.1f} m giữa cảnh: cho hiện hoặc giấu đúng khung cắt")
            continue
        print(f"⛔ {sid} {r['stage'][:14]:14} khung {r['f']:4} · {r['who']} · {r['part']:7} lún {r['cm']:4.1f} cm vào {r['thing']} ({r['n']} điểm)")
    print(f"{len(names)} sân khấu · {len(worst)} chỗ lún · {len(lost)} sự kiện chưa đủ · {len(other)} người đổi dạng · {broken} sân khấu hỏng")
    return 1 if worst or lost or broken or other else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
