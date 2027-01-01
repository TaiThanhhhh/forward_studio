"""D-070: đọc từng câu theo cảm xúc riêng. Mỗi câu của kịch bản có `say` = lời chỉ đạo tiếng Anh ("hushed, leaning in");
VoxCPM2 nhận chỉ đạo này kèm đúng giọng kênh. Đọc cả bài một lượt thì mọi câu ra cùng một kiểu, nên đọc từng câu rồi ghép.

Mỗi câu lưu riêng ở audio/lines/<mã>.wav: đổi lời hay cảm xúc một câu thì chỉ câu đó phải đọc lại. Mốc từng từ nghe lại bằng
faster-whisper trên từng câu (biên câu đã biết chính xác nên sai số không dồn)."""
import difflib
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
import urllib.error
import urllib.request
import uuid
import wave

import numpy as np

from .. import lang
from ..common import StudioError
from ..core.wav import write_wav

SR = 48000
PACE = (1.7, 4.3)          # từ/giây của một câu: ngoài khoảng này là mô hình nuốt chữ hoặc kéo lê
CUT = re.compile(r"[^a-z0-9]+")


def _wav(raw):
    with wave.open(io.BytesIO(raw)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        x, sr = x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
    return x if sr == SR else np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)


def trim(x, db=-42.0):
    """Bỏ lặng hai đầu, chừa 30 ms trước và 90 ms đuôi cho phụ âm cuối."""
    n = SR // 100
    rms = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)
    on = np.nonzero(20 * np.log10(rms / rms.max()) > db)[0]
    return x[max(0, (on[0] - 3) * n):(on[-1] + 10) * n] if len(on) else x


def ask(spec, text, say, seed):
    """Một câu từ ứng dụng VoiceStudio chạy trên máy này → mảng mono 48 kHz.

    Có `live` thì bám mẫu giọng đọc có hồn thay cho hồ sơ giọng."""
    root = re.match(r"http://[^/]+", spec["base"])[0]
    form = {"text": text, "engine": spec["engine"], "language": "English", "seed": seed,
            "speed": spec["speed"], "instruct": say}
    if not spec.get("live"):
        form["profile_id"] = spec["voice"]
    b = uuid.uuid4().hex
    rows = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in form.items() if v]
    if spec.get("live"):
        with open(spec["live"], "rb") as f:
            rows.append(f'--{b}\r\nContent-Disposition: form-data; name="ref_audio"; filename="ref.wav"\r\n'
                        "Content-Type: audio/wav\r\n\r\n".encode() + f.read() + b"\r\n")
    req = urllib.request.Request(root + "/generate", data=b"".join(rows) + f"--{b}--\r\n".encode(),
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            return trim(_wav(r.read()))
    except urllib.error.HTTPError as e:
        raise StudioError(f"VoiceStudio trả lỗi HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from e
    except urllib.error.URLError as e:
        raise StudioError(f"Không gọi được VoiceStudio ({e.reason}). Mở ứng dụng VoiceStudio rồi chạy lại.") from e


def span(x):
    """Quãng lên xuống giọng của một câu (nửa cung, từ phân vị 10 tới 90). Giọng đều đều khoảng 8, có hồn từ 11."""
    x, sr, n, out = x[::2], SR // 2, 960, []
    for i in range(0, len(x) - n, 360):
        s = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt((s ** 2).mean()) < 0.012:
            continue
        r = np.correlate(s, s, "full")[n - 1:]
        k = sr // 300 + int(np.argmax(r[sr // 300:sr // 60]))
        if r[k] > 0.5 * r[0]:
            out.append(sr / k)
    if len(out) < 8:
        return 0.0
    st = 12 * np.log2(np.array(out) / np.median(out))
    return float(np.percentile(st, 90) - np.percentile(st, 10))


def ear():
    """Hàm nghe lại một câu → [{w, start, end}]. Nạp mô hình một lần cho cả bài."""
    try:
        from faster_whisper import WhisperModel  # noqa: PLC0415
    except ImportError as e:
        raise StudioError("Thiếu faster-whisper nên không lấy được mốc từng từ.") from e
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small.en"), device="cpu", compute_type="int8")

    def hear(x):
        low = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32)        # 48 → 16 kHz, đưa thẳng mảng số
        segs, _ = model.transcribe(low, language="en", word_timestamps=True)
        return [{"w": w.word.strip(), "start": float(w.start), "end": float(w.end)} for s in segs for w in s.words]
    return hear


def _key(w):
    return CUT.sub("", lang.spoken(w).lower())


def match(text, heard, dur):
    """Từ hiển thị ↔ từ nghe được → ([(bắt đầu, kết thúc)], tỉ lệ khớp). Từ nghe khác chữ thì chia theo số chữ cái."""
    want = text.split()
    a, b = [_key(w) for w in want], [_key(h["w"]) for h in heard]
    out = [None] * len(want)
    hit = 0
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            out[i + k] = (heard[j + k]["start"], heard[j + k]["end"])
            hit += 1
    i = 0
    while i < len(out):
        if out[i]:
            i += 1
            continue
        j = i
        while j < len(out) and not out[j]:
            j += 1
        t0, t1 = out[i - 1][1] if i else 0.03, out[j][0] if j < len(out) else max(dur - 0.09, 0.05)
        t1 = max(t1, t0 + 0.02 * (j - i))
        size = np.cumsum([0] + [max(1, len(w)) for w in a[i:j]]) / sum(max(1, len(w)) for w in a[i:j])
        for k in range(i, j):
            out[k] = (t0 + (t1 - t0) * size[k - i], t0 + (t1 - t0) * size[k - i + 1])
        i = j
    at = 0.0
    for k, (s, e) in enumerate(out):                                               # không lùi, không chồng
        s = max(s, at)
        out[k] = (s, max(e, s + 0.02))
        at = out[k][1]
    return out, hit / max(1, len(want))


def line(spec, text, spoken, say, home, hear, log=print, tries=3):
    """Đọc một câu: nghe lại, sai chữ hoặc nhịp lạ thì đọc lại với hạt khác, giữ bản tốt nhất."""
    what = [spec["engine"], os.path.basename(spec.get("live") or spec["voice"]), spec["seed"], spec["speed"], spoken, say]
    tag = hashlib.sha1(json.dumps(what).encode()).hexdigest()[:14]
    wav, meta = os.path.join(home, f"{tag}.wav"), os.path.join(home, f"{tag}.json")
    if os.path.exists(wav) and os.path.exists(meta):
        with open(wav, "rb") as f, open(meta, encoding="utf-8") as g:
            return _wav(f.read()), json.load(g)["times"]
    best = None
    for k in range(tries):
        x = ask(spec, spoken, say, spec["seed"] + 101 * k)
        times, ok = match(text, hear(x), len(x) / SR)
        pace = len(text.split()) / (len(x) / SR)
        good = ok >= 0.85 and PACE[0] <= pace <= PACE[1]
        score = ok - 0.5 * max(0.0, PACE[0] - pace, pace - PACE[1]) + good + 0.05 * min(span(x), 15.0)
        if best is None or score > best[0]:
            best = (score, x, times, ok, pace)
        if k and best[0] > 1.5:                                          # luôn đọc hai lần, giữ lần lên xuống giọng rõ hơn
            break
    _s, x, times, ok, pace = best
    log(f"    · {pace:.1f} từ/giây, nghe đúng {ok:.0%}, lên xuống {span(x):.0f} nửa cung, {k + 1} lần đọc · {say[:50]}")
    os.makedirs(home, exist_ok=True)
    write_wav(wav, np.stack([x, x], 1), SR)
    with open(meta, "w", encoding="utf-8") as f:
        json.dump({"text": text, "say": say, "times": times, "heard": ok}, f, ensure_ascii=False)
    return x, times


def level(parts, keep=0.6):
    """Câu thì thầm vẫn nhỏ hơn câu reo, nhưng chênh lệch chỉ còn `keep` để nghe điện thoại không mất chữ."""
    db = [20 * np.log10(np.sqrt((x[np.abs(x) > 0.01] ** 2).mean() + 1e-9)) for x in parts]
    mid = float(np.median(db))
    out = [x * 10 ** ((mid + (d - mid) * keep - d) / 20) for x, d in zip(parts, db, strict=True)]
    top = max(float(np.abs(x).max()) for x in out)
    return [x * min(1.0, 0.94 / top) for x in out]


def read(home, rows, spec, gaps, log=print):
    """rows = [{text, spoken, say}]; gaps[i] = giây nghỉ trước câu i. Trả về (mp3, mốc từng từ, độ dài)."""
    hear = ear()
    log(f"  · VoiceStudio ({spec['engine']}): {spec['voice']} · {len(rows)} câu, mỗi câu một cảm xúc")
    got = [line(spec, r["text"], r["spoken"], r["say"], home, hear, log=log) for r in rows]
    parts, words, t, sound = level([x for x, _t in got]), [], 0.0, []
    for i, (x, (_x, times)) in enumerate(zip(parts, got, strict=True)):
        gap = gaps[i] if i else 0.10
        sound.append(np.zeros(int(gap * SR), np.float32))
        t += int(gap * SR) / SR
        for w, (a, b) in zip(rows[i]["text"].split(), times, strict=True):
            words.append({"w": w, "line": i, "start": round(t + a, 3), "end": round(t + b, 3)})
        sound.append(x)
        t += len(x) / SR
    with tempfile.TemporaryDirectory() as d:
        x = np.concatenate([*sound, np.zeros(SR // 5, np.float32)])
        src, mp3 = write_wav(os.path.join(d, "a.wav"), np.stack([x, x], 1), SR), os.path.join(d, "a.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-b:a", "192k", mp3], check=True)
        with open(mp3, "rb") as f:
            return f.read(), words, round(words[-1]["end"], 3)
