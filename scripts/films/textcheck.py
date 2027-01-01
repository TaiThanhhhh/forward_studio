"""D-063 — chấm kịch bản phim Blender TRƯỚC khi đọc giọng: các thói quen lô 12/2026 đã lặp lại nay bị chặn tự động.

    python scripts/films/textcheck.py belly twitch        chấm các phim này
    python scripts/films/textcheck.py                     chấm mọi phim có trường `batch`

⛔ = phải sửa (make.py voice từ chối đọc) · ⚠ = nên xem lại. Phim cũ không có `batch` thì không bị chấm."""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from vidlib.common import load_json, pace_cfg  # noqa: E402

TEXT = os.path.join(ROOT, "scripts", "films", "text")
SECONDS = {"short": (43, 58), "long": (68, 88)}                     # D-056, nới 2–3 giây vì đây mới là ước tính theo số từ
ASK = re.compile(r"^(why|how|what|can|could|should|does|do|is|are)\b", re.I)
JUST = re.compile(r"(\b(not|never|no)\b|n't\b).*\b(just|only)\b|\bjust\b.*(\b(not|never)\b|n't\b)", re.I)
HEDGE = re.compile(r"\b(may|might|could|can|suspect|seems?|some|guess|probably|possibly|think|don't know|nobody knows|for sure|clue|up to|usually|likely|said|if so)\b", re.I)
EXPLAIN = re.compile(r"^(because|that's because|the reason|it's because|when your|inside)\b", re.I)
FAKE = re.compile(r"quả (cầu|bóng) sáng|vòng sáng|vòng hào quang|ruy băng|dải sáng|ống trơn|mũi tên", re.I)
SURE = {"established"}


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def has(word, vo):
    return " ".join(words(word)) in " ".join(words(vo))


def check(t, others=()):
    """[(mức, chỗ, lỗi)] của một kịch bản. others: các kịch bản cùng lô, để bắt lối mở và lối kết lặp nhau."""
    out, S = [], t["shots"]
    bad = lambda at, why: out.append(("⛔", at, why))  # noqa: E731
    warn = lambda at, why: out.append(("⚠", at, why))  # noqa: E731
    claims = {c["id"]: c for c in t["claims"]}
    srcs = {s["id"] for s in t["sources"]}

    # --- 10 giây đầu: chỗ người xem rời nhiều nhất
    if not t.get("silent"):
        bad("C01", "thiếu `silent`: tắt tiếng thì khung đầu kể được gì?")
    if ASK.match(S[0]["vo"]):
        bad("C01", "mở bằng câu hỏi như 18 trên 21 phim cũ → mở bằng chuyện đang xảy ra, để câu hỏi cho C03")
    if len(words(S[0]["vo"])) > 13:
        bad("C01", f"câu mở {len(words(S[0]['vo']))} từ, tối đa 13")
    wps, at, early = float(pace_cfg()["program_wps"]), 0.0, []
    for s in S:
        if 2.5 <= at <= 7.0:
            early.append(s)
        at += len(words(s["vo"])) / wps + 0.1
    for s in early:
        if EXPLAIN.match(s["vo"]):
            bad(s["id"], "giải thích ngay ở giây 3–7; chỗ này phải là cú bất ngờ thứ hai")
    if not t.get("second") or t["second"].get("shot") not in {s["id"] for s in S[1:4]}:
        bad("C02", "thiếu `second`: cú bất ngờ thứ hai nằm ở cảnh nào (C02–C04), trái với điều vừa đoán ra sao?")
    if S[0]["place"] == S[1]["place"] == S[2]["place"]:
        bad("C03", "ba cảnh đầu cùng một nơi: giây 4–7 phải đổi hẳn nơi hoặc cỡ cảnh")

    # --- độ dài, nhịp câu
    lo, hi = SECONDS[t["length"]]
    if not lo <= at <= hi:
        bad("cả phim", f"khoảng {at:.0f} giây, phim {t['length']} cần {lo}–{hi}")
    for s in S:
        if len(words(s["vo"])) > 16:
            bad(s["id"], f"câu {len(words(s['vo']))} từ, tối đa 16")
    if len({s["place"] for s in S}) < 4:
        bad("cả phim", "ít hơn 4 nơi quay")

    # --- câu kết, câu lặp
    if JUST.search(S[-1]["vo"]):
        bad(S[-1]["id"], "kết kiểu “không phải X, chỉ là Y” như phần đông phim cũ → kết bằng một hình ảnh mới")
    n = sum(bool(JUST.search(s["vo"])) for s in S)
    if n > 1:
        warn("cả phim", f"{n} câu kiểu “không phải X, chỉ là Y”")
    for o in others:
        if o["key"] != t["key"] and words(o["shots"][0]["vo"])[:3] == words(S[0]["vo"])[:3]:
            bad("C01", f"ba từ đầu giống phim {o['key']}")

    # --- sự thật
    for c in t["claims"]:
        if c["source"] not in srcs:
            bad(c["id"], f"không có nguồn {c['source']}")
    for s in S:
        for c in s.get("claims") or ():
            if c not in claims:
                bad(s["id"], f"không có {c} trong claims")
            elif claims[c]["status"] not in SURE and not HEDGE.search(s["vo"]):
                bad(s["id"], f"{c} chưa chắc chắn mà câu nói như thật")
        num = re.search(r"\b(hundred|thousand|percent|half a|times|degrees|miles|feet|\d+)\b", s["vo"], re.I)
        if num and not s.get("claims"):
            bad(s["id"], f"có số liệu (“{num.group()}”) mà không gắn nguồn")
    used = {c for s in S for c in s.get("claims") or ()}
    for c in sorted(set(claims) - used):
        warn(c, "nguồn có mà không câu nào dùng")

    # --- cách đọc (D-070): phim đã có một câu ghi `say` thì câu nào cũng phải có, và hai câu liền nhau không cùng một kiểu
    says = [(s["id"], (s.get("say") or "").strip().lower()) for s in S]
    if any(y for _i, y in says) or t.get("batch", "") >= "2027-01-09":
        for i, (sid, y) in enumerate(says):
            if not y:
                bad(sid, "thiếu `say`: câu này đọc với cảm xúc gì? (giọng đều đều, chủ kênh đã chê)")
            elif i and y == says[i - 1][1]:
                bad(sid, "đọc y hệt kiểu câu trước: đổi cảm xúc hoặc nhịp")

    # --- lớp giữ người xem (D-071): một thang đo xuyên suốt, chữ lớn đúng lời, cảnh nối cảnh, cuối nối đầu
    hold = t.get("hold")
    if not hold and t.get("batch", "") >= "2027-01-09":
        bad("cả phim", "thiếu `hold`: thang đo (thread), nhân vật chính (hero), câu mồi lại giữa phim (mid), cách nối vòng (loop)")
    if hold:
        cuts = 0
        for s in S:
            said = {w.lower().strip("\u2019'") for w in re.findall(r"[A-Za-z0-9\u2019'-]+", s["vo"])}
            for line in s.get("big") or ("",):
                lost = [w for w in re.findall(r"[A-Za-z0-9\u2019'-]+", line) if w.lower().strip("\u2019'") not in said]
                if not line:
                    bad(s["id"], "thiếu chữ lớn `big`")
                elif len(line.split()) > 6:
                    bad(s["id"], f"chữ lớn “{line}” quá 6 từ")
                elif len(lost) > 2:
                    bad(s["id"], f"chữ lớn “{line}” khác lời đọc: {', '.join(lost)}")
            how = (s.get("join") or "").split(":")[0]
            cuts += how == "cut"
            if how not in ("through", "object", "match", "cut", "loop"):
                bad(s["id"], "thiếu `join`: cảnh này sang cảnh sau bằng gì (through, object, match, cut)")
            if s["place"] == "inside" and not any(q.get("enter") for q in S[:S.index(s) + 1]):
                bad(s["id"], "vào cơ thể mà chưa ghi `enter`: vào chỗ nào, sâu bao nhiêu, dừng ở đâu")
        if cuts > len(S) * 0.25:
            bad("cả phim", f"{cuts} chỗ cắt khô, tối đa một phần tư số cảnh")
        if S[-1].get("join") != "loop" or not hold.get("loop"):
            bad(S[-1]["id"], "khung cuối chưa nối lại khung đầu")
        k = next((i for i, s in enumerate(S) if s["id"] == hold.get("mid")), -1) / len(S)
        if not 0.45 <= k <= 0.72:
            bad("cả phim", "câu mồi lại (`mid`) phải nằm khoảng giữa phim, 45–72 %")

    # --- hình
    for s in S:
        if s.get("anchor_word") and not has(s["anchor_word"], s["vo"]):
            bad(s["id"], f"từ neo “{s['anchor_word']}” không có trong câu")
        c = s.get("chip")
        if c and not has(c["word"], s["vo"]):
            bad(s["id"], f"nhãn hiện ở từ “{c['word']}” nhưng câu không có từ đó")
        if c and len(c["text"]) > 18:
            bad(s["id"], "nhãn dài hơn 18 ký tự")
        if FAKE.search(s["picture"]):
            bad(s["id"], f"hình có “{FAKE.search(s['picture']).group()}”: chủ kênh đã chê, dùng mô thật")
        if len(s["picture"].split()) < 8:
            bad(s["id"], "tả hình quá sơ sài (dưới 8 từ)")
    if len([v for v in t["thumbnails"] if len(v["text"].split()) <= 4]) < 3:
        bad("bìa", "cần 3 bìa, mỗi bìa tối đa 4 từ")
    if any("#short" in x.lower() for x in t["titles"]):
        bad("tiêu đề", "có #Shorts (D-059)")
    return out


def batch():
    ts = [load_json(os.path.join(TEXT, f)) for f in sorted(os.listdir(TEXT)) if f.endswith(".json")]
    return [t for t in ts if t.get("batch")]


def report(keys=()):
    """In lỗi, trả về số lỗi ⛔."""
    ts, stop = batch(), 0
    for t in ts:
        if keys and t["key"] not in keys:
            continue
        rows = check(t, ts)
        red = sum(r[0] == "⛔" for r in rows)
        stop += red
        n = sum(len(words(s["vo"])) for s in t["shots"])
        print(f"{'⛔' if red else '✔'} {t['key']:10} {t['length']:5} {len(t['shots'])} cảnh · {n} từ · khoảng {n / float(pace_cfg()['program_wps']) + 0.1 * len(t['shots']):.0f} giây")
        for lv, at, why in rows:
            print(f"   {lv} {at}: {why}")
    return stop


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if report(sys.argv[1:]) else 0)
