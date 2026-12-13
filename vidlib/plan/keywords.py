"""Từ khoá có thật: gợi ý tự hoàn thành của ô tìm kiếm YouTube — thay cho "lượng tìm kiếm/tháng" do AI đoán.

Một cụm từ xuất hiện trong gợi ý = có đủ người gõ nó để YouTube gợi ý (không có số tuyệt đối; YouTube không công bố).
Dùng ở bước ý tưởng (`ideas.json → search_phrase` của ý tưởng vai trò "search") và lệnh
`python studio.py keywords "<chủ đề>"` (danh sách đuôi dài + câu hỏi thật để đặt tiêu đề).

Endpoint công khai KHÔNG chính thức (suggestqueries, ds=yt) — có thể đổi/ngừng bất cứ lúc nào: lỗi mạng/định dạng → None
("không biết"), không bao giờ chặn pipeline. Chỉ gửi cụm từ khoá (không dữ liệu cá nhân, không tên kênh). Cache 7 ngày
ở `.cache/suggest.json` (gitignored) để không gọi lặp.
"""
import json
import os
import time
import urllib.parse
import urllib.request

from ..common import ROOT

URL = "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=en&q="
CACHE = os.path.join(ROOT, ".cache", "suggest.json")
TTL = 7 * 86400
QUESTION = ("why", "how", "what", "does", "is", "can", "do", "should", "when")


def _load():
    try:
        with open(CACHE, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _save(c):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    tmp = CACHE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(c, fh, ensure_ascii=False)
    os.replace(tmp, CACHE)


def suggest(q, timeout=5.0, cache=None):
    """Gợi ý của YouTube cho q → [chuỗi] (có thể rỗng) · None nếu không gọi được."""
    q = " ".join(str(q or "").lower().split())
    if not q:
        return []
    c = _load() if cache is None else cache
    hit = c.get(q)
    if hit and time.time() - hit.get("t", 0) < TTL:
        return list(hit.get("s") or [])
    try:
        req = urllib.request.Request(URL + urllib.parse.quote(q), headers={"User-Agent": "Mozilla/5.0 (studio)"})
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 — https cố định ở trên
            data = json.loads(r.read().decode("utf-8", "replace"))
        out = [str(x) for x in (data[1] if isinstance(data, list) and len(data) > 1 else [])]
    except (OSError, ValueError, IndexError, TypeError):
        return None
    c[q] = {"t": time.time(), "s": out}
    if cache is None:
        _save(c)
    return out


def demand(phrase, timeout=5.0):
    """Có người gõ cụm này không? Hỏi gợi ý cho cả cụm rồi bớt dần từ cuối (≥ 2 từ); khớp khi một gợi ý chứa ≥ 80% từ
    nội dung của cụm → {"seen": True/False/None, "match": gợi ý khớp | None, "suggestions": [...]}."""
    from .. import seo  # noqa: PLC0415
    words = str(phrase or "").lower().split()
    if len(words) < 2:
        return {"seen": None, "match": None, "suggestions": []}
    c = _load()
    seen_any, sugg = False, []
    for n in range(len(words), 1, -1):
        s = suggest(" ".join(words[:n]), timeout, cache=c)
        if s is None:
            continue
        seen_any = True
        sugg = sugg or s
        m = next((x for x in s if seo.covers(phrase, x, 0.8)), None)
        if m:
            _save(c)
            return {"seen": True, "match": m, "suggestions": s}
    if seen_any:
        _save(c)
    return {"seen": False if seen_any else None, "match": None, "suggestions": sugg}


def expand(seed, timeout=5.0):
    """Danh sách từ khoá thật quanh một chủ đề: gợi ý cho seed + các dạng câu hỏi (why/how/what/does/is …) →
    {"seed": [...], "questions": [...]} (đã bỏ trùng). Rỗng nếu không gọi được."""
    seed = " ".join(str(seed or "").lower().split())
    c = _load()
    base = suggest(seed, timeout, cache=c) or []
    qs = []
    for w in QUESTION:
        for x in suggest(f"{w} {seed}", timeout, cache=c) or []:
            if x not in qs and x not in base:
                qs.append(x)
    _save(c)
    return {"seed": base, "questions": qs}


def main(argv):
    """python studio.py keywords "<chủ đề>" [--check "<cụm>"] — từ khoá thật từ gợi ý tìm kiếm YouTube."""
    import argparse  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py keywords")
    ap.add_argument("seed", nargs="?", help="chủ đề / từ khoá gốc (tiếng Anh), vd \"sore muscles\"")
    ap.add_argument("--check", metavar="CỤM", help="kiểm một cụm cụ thể có người gõ không")
    a = ap.parse_args(argv)
    if a.check:
        d = demand(a.check)
        lab = {True: "CÓ người gõ", False: "chưa thấy trong gợi ý", None: "không gọi được YouTube"}[d["seen"]]
        print(f"“{a.check}”: {lab}" + (f" — khớp “{d['match']}”" if d["match"] else ""))
        for s in d["suggestions"][:8]:
            print(f"   · {s}")
        return 0 if d["seen"] is not False else 1
    if not a.seed:
        ap.print_help()
        return 2
    r = expand(a.seed)
    if not r["seed"] and not r["questions"]:
        print("✖ Không lấy được gợi ý từ YouTube (mạng hoặc endpoint đổi) — thử lại sau.")
        return 1
    print(f"Gợi ý tìm kiếm YouTube cho “{a.seed}” (cụm người ta thật sự gõ; không có số lượt tìm):")
    for s in r["seed"]:
        print(f"   · {s}")
    if r["questions"]:
        print("Dạng câu hỏi (dùng làm tiêu đề/primary_keyword cho video vai trò \"search\"):")
        for s in r["questions"][:25]:
            print(f"   ? {s}")
    return 0
