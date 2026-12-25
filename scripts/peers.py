"""Đo Short của các kênh cùng thể loại: kiểu tiêu đề, độ dài nào vượt trung vị của CHÍNH kênh đó (docs/PLAYBOOK.md mục 2).

  python scripts/peers.py [@kênh …] [--out reports/peers.json] [--from reports/peers.json]

Chỉ đọc số liệu công khai (YouTube Data API, khoảng 10 đơn vị mỗi kênh trên hạn mức 10.000 mỗi ngày);
`--from` phân tích lại tệp đã lưu.
"""

import argparse
import datetime as dt
import os
import random
import re
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vidlib.common import load_json, save_json  # noqa: E402

PEERS = """
zackdfilms TheActionLab MinutePhysics MinuteEarth kurzgesagt CleoAbram
veritasium hashemalghaili BranchEducation AsapSCIENCE primalspace physicsgirl
"""
MAX_SEC, MIN_AGE_DAYS, MIN_SHORTS = 62, 14, 15
EMOJI = re.compile("[\U0001f300-\U0001faff\u2600-\u27bf]")


def bare(title):
    return re.sub(r"#\S+", "", EMOJI.sub("", title)).strip()


def has(pattern):
    return lambda v: bool(re.search(pattern, bare(v["title"]).lower()))


TRAITS = {
    "câu hỏi": has(r"\?"),
    "mở bằng Why": has(r"^why\b"),
    "mở bằng How": has(r"^how\b"),
    "mở bằng What if": has(r"^what (if|would|happens if)\b"),
    "tự thử (I, my, we)": has(r"\b(i|i'm|my|we)\b"),
    "mở bằng This/These": has(r"^th(is|ese)\b"),
    "phá niềm tin": has(r"\b(not|never|don't|doesn't|isn't|myth|wrong|actually|can't|won't)\b"),
    "you/your": has(r"\byou"),
    "cơ thể": has(
        r"\b(body|brain|blood|heart|skin|muscles?|bones?|eyes?|stomach|lungs?|nerves?|teeth|sleep|human|foot|feet|hands?|ears?)\b"
    ),
    "có số": has(r"\d"),
    "có emoji": lambda v: bool(EMOJI.search(v["title"])),
    "≤ 4 chữ": lambda v: len(bare(v["title"]).split()) <= 4,
    "≥ 9 chữ": lambda v: len(bare(v["title"]).split()) >= 9,
    "≤ 35 giây": lambda v: v["sec"] <= 35,
}


def fetch(handles, log=print):
    from vidlib.publish import analytics  # noqa: PLC0415

    yt, _ = analytics.services(log=log)
    out = {}
    for h in handles:
        got = yt.channels().list(part="snippet,contentDetails", forHandle=h).execute().get("items")
        if not got:
            log(f"  · không thấy kênh {h}")
            continue
        uploads, ids, page = got[0]["contentDetails"]["relatedPlaylists"]["uploads"], [], None
        for _ in range(5):
            r = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50, pageToken=page).execute()
            ids += [i["contentDetails"]["videoId"] for i in r["items"]]
            page = r.get("nextPageToken")
            if not page:
                break
        rows = []
        for k in range(0, len(ids), 50):
            part_ids = ids[k : k + 50]
            for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(part_ids)).execute()["items"]:
                rows.append(
                    {
                        "id": v["id"],
                        "title": v["snippet"]["title"],
                        "sec": analytics._iso_dur(v["contentDetails"]["duration"]),
                        "views": int(v["statistics"].get("viewCount", 0)),
                        "at": v["snippet"]["publishedAt"][:10],
                    }
                )
        out[h] = rows
    return out


def rated(data, today=None):
    """Mỗi Short kèm `x` = lượt xem chia trung vị của chính kênh nó; bỏ bài mới đăng và kênh quá ít bài."""
    limit = str((today or dt.date.today()) - dt.timedelta(days=MIN_AGE_DAYS))
    out = []
    for h, vids in data.items():
        s = [v for v in vids if v["sec"] and v["sec"] <= MAX_SEC and v["at"] < limit and v["views"]]
        if len(s) >= MIN_SHORTS:
            mid = st.median(v["views"] for v in s)
            out += [{**v, "channel": h, "x": v["views"] / mid} for v in s]
    return out


def lift(rows, test, rounds=400, seed=1):
    """(số bài, tỉ lệ trung vị có/không, cận dưới, cận trên 90 %)."""
    a, b = [r["x"] for r in rows if test(r)], [r["x"] for r in rows if not test(r)]
    if len(a) < 12 or len(b) < 12:
        return len(a), None, None, None
    rnd = random.Random(seed)
    boot = sorted(st.median(rnd.choices(a, k=len(a))) / st.median(rnd.choices(b, k=len(b))) for _ in range(rounds))
    return len(a), st.median(a) / st.median(b), boot[int(rounds * 0.05)], boot[int(rounds * 0.95)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("handles", nargs="*")
    ap.add_argument("--out", default=os.path.join(ROOT, "reports", f"peers-{dt.date.today()}.json"))
    ap.add_argument("--from", dest="src")
    a = ap.parse_args(argv)
    data = load_json(a.src) if a.src else fetch([h.lstrip("@") for h in a.handles] or PEERS.split())
    if not a.src:
        save_json(a.out, data)
    rows = rated(data)
    print(f"{len(rows)} Short của {len({r['channel'] for r in rows})} kênh")
    for name, test in TRAITS.items():
        n, x, lo, hi = lift(rows, test)
        print(f"  {name:20} {n:4} bài  " + (f"×{x:.2f} ({lo:.2f}–{hi:.2f})" if x else "quá ít"))
    print("Vượt trung vị kênh nhiều nhất:")
    for r in sorted(rows, key=lambda r: -r["x"])[:15]:
        print(f"  ×{r['x']:<6.1f} {r['sec']:3}s {r['channel'][:16]:17} {r['title'][:80]}")


if __name__ == "__main__":
    main()
