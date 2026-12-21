"""PHẦN Z2 — Âm thanh thật và có không gian (`sound_space`):
- Quản lý thư viện foley/nhạc thật ở `assets/sfx/` và `assets/music/` đối chiếu giấy phép & giới hạn nền tảng
  trong `rights/ledger.json` (ưu tiên CC0; chặn dùng nhầm track chỉ cho YouTube lên TikTok/Reels).
- Panning trái/phải theo vị trí ngang trên màn hình của vật (giữ lời đọc ở giữa).
- Độ vang ngắn & room tone theo `shell` của location (interior/street/outdoor/inside_body/space).
- J-cut / L-cut 2–6 frame trên chuyển nơi chốn và match cut (không dùng trên cú lật cần cắt gọn).
"""

import os

import numpy as np

from ..common import ASSETS_DIR, ROOT, db2amp, load_json

CFG_PATH = os.path.join(ROOT, "config", "studio_polish.json")
LEDGER_PATH = os.path.join(ROOT, "rights", "ledger.json")


def cfg():
    return (load_json(CFG_PATH, {}) or {}).get("sound_space") or {}


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "sound_space" in sb:
        return bool(sb.get("sound_space"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("sound_space", False))


def list_licensed_audio(platform="youtube"):
    """Liệt kê file tiếng thật trong assets/sfx/ & assets/music/ cùng trạng thái giấy phép theo nền tảng."""
    ledger = load_json(LEDGER_PATH, {}) or {}
    by_path = {}
    for entry in ledger.get("assets") or []:
        if isinstance(entry, dict) and entry.get("path"):
            by_path[str(entry["path"]).replace("\\", "/")] = entry

    out = []
    for folder in ("sfx", "music"):
        base = os.path.join(ASSETS_DIR, folder)
        if not os.path.isdir(base):
            continue
        for fn in sorted(os.listdir(base)):
            if not fn.lower().endswith((".wav", ".mp3", ".flac", ".ogg")):
                continue
            rel = f"assets/{folder}/{fn}"
            meta = by_path.get(rel) or {}
            platforms = meta.get("platforms_allowed")
            allowed = True if not platforms else (str(platform).lower() in [str(p).lower() for p in platforms])
            out.append({
                "kind": folder,
                "name": os.path.splitext(fn)[0],
                "path": rel,
                "license": meta.get("license", "unregistered"),
                "source": meta.get("source", "local"),
                "commercial": meta.get("commercial", "unknown"),
                "platforms_allowed": platforms or ["youtube", "tiktok", "reels"],
                "allowed_for_platform": allowed,
            })
    return out


def check_platform_allowed(rel_path, platform="tiktok"):
    """Kiểm một file âm thanh có được phép dùng trên nền tảng đích không (tránh dùng track chỉ-YouTube cho TikTok)."""
    norm = str(rel_path or "").replace("\\", "/")
    ledger = load_json(LEDGER_PATH, {}) or {}
    for entry in ledger.get("assets") or []:
        if isinstance(entry, dict) and str(entry.get("path", "")).replace("\\", "/") == norm:
            if entry.get("commercial") == "no":
                return False, "giấy phép không thương mại"
            plats = entry.get("platforms_allowed")
            if plats and str(platform).lower() not in [str(p).lower() for p in plats]:
                return False, f"chỉ cấp phép cho {', '.join(plats)} (không dùng cho {platform})"
            return True, entry.get("license", "ok")
    return True, "builtin_or_unlisted"


def pan_stereo(sig, x_norm=0.0, max_pan=None):
    """Constant-power stereo panning cho SFX theo vị trí ngang x_norm ∈ [-1, 1] (VO luôn giữ 0.0 ở giữa)."""
    c = cfg()
    lim = float(max_pan if max_pan is not None else c.get("max_pan_abs", 0.55))
    p = max(-lim, min(lim, float(x_norm or 0.0)))
    arr = np.asarray(sig, dtype=np.float32)
    mono = arr.mean(axis=1) if arr.ndim == 2 else arr
    angle = (p + 1.0) * 0.25 * np.pi  # 0 → trái, π/4 → giữa, π/2 → phải
    gain_l = float(np.cos(angle)) * np.sqrt(2.0)
    gain_r = float(np.sin(angle)) * np.sqrt(2.0)
    out = np.empty((len(mono), 2), dtype=np.float32)
    out[:, 0] = mono * gain_l
    out[:, 1] = mono * gain_r
    return out


def apply_shell_reverb(stereo, sr, shell="interior"):
    """Độ vang ngắn theo shell của location (interior có vang ngắn, outdoor/street khô, inside_body trầm dịu)."""
    shells = cfg().get("shells") or {}
    sc = shells.get(str(shell or "interior").lower()) or shells.get("interior") or {}
    wet = float(sc.get("reverb_wet", 0.0))
    taps = sc.get("reverb_ms") or []
    arr = np.asarray(stereo, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    if str(shell or "").lower() == "inside_body":
        # Tiếng trầm dịu lọc thông thấp nhẹ thay cho vang phòng
        n = len(arr)
        if n < 16:
            return arr
        freqs = np.fft.rfftfreq(n, 1.0 / sr)
        lp = 1.0 / (1.0 + (freqs / 650.0) ** 2)
        out = np.empty_like(arr)
        for ch in range(2):
            out[:, ch] = np.fft.irfft(np.fft.rfft(arr[:, ch]) * lp, n).astype(np.float32)
        return out * 0.85 + arr * 0.15
    if wet <= 1e-4 or not taps:
        return arr.copy()
    out = arr.copy()
    for idx, ms in enumerate(taps):
        d = int(round(float(ms) * sr / 1000.0))
        if d <= 0 or d >= len(arr):
            continue
        decay = wet * (0.62 ** idx)
        # Lệch pha L/R nhẹ tạo cảm giác không gian tự nhiên
        out[d:, 0] += arr[:-d, 1] * decay
        out[d:, 1] += arr[:-d, 0] * decay * 0.92
    return np.clip(out, -1.0, 1.0)


def generate_room_tone(dur_sec, sr, shell="interior", seed=42):
    """Sinh lớp room tone cực nhỏ chạy nền dưới từng nơi chốn (tất định theo seed)."""
    n = max(1, int(round(float(dur_sec) * sr)))
    shells = cfg().get("shells") or {}
    sc = shells.get(str(shell or "interior").lower()) or shells.get("interior") or {}
    db = float(sc.get("room_tone_db", -44.0))
    kind = str(sc.get("room_kind") or "warm_room")
    rng = np.random.default_rng(int(seed))
    noise = rng.standard_normal(n).astype(np.float32)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    spec = np.fft.rfft(noise)
    if kind == "body_sub":
        filt = 1.0 / (1.0 + (freqs / 110.0) ** 4)
    elif kind == "cabin_hum":
        filt = 1.0 / (1.0 + (freqs / 180.0) ** 2)
    elif kind in ("city_air", "open_air"):
        filt = (freqs / (freqs + 120.0)) / (1.0 + (freqs / 1800.0) ** 2)
    else:
        filt = 1.0 / (1.0 + (freqs / 600.0) ** 2)
    shaped = np.fft.irfft(spec * filt, n).astype(np.float32)
    rms = float(np.sqrt(np.mean(shaped ** 2))) + 1e-9
    amp = db2amp(db)
    shaped = shaped / rms * amp
    return np.stack([shaped, shaped * 0.98], axis=1)


def plan_jl_cuts(shots, fps=30):
    """Tính J-cut/L-cut (tiếng shot sau vào sớm 2–6 frame) cho chuyển nơi chốn & match cut; bỏ qua cú lật cần cắt gọn."""
    c = cfg()
    lead = int(c.get("jl_cut_lead_frames", 4))
    lo = int(c.get("jl_cut_min_frames", 2))
    hi = int(c.get("jl_cut_max_frames", 6))
    lead = max(lo, min(hi, lead))
    out = []
    slist = [s for s in (shots or []) if isinstance(s, dict)]
    for i in range(1, len(slist)):
        a, b = slist[i - 1], slist[i]
        role_b = str(b.get("role") or b.get("beat") or "").lower()
        tr = str(b.get("transition_in") or "cut").lower()
        # Không dùng J-cut cho cú lật cần cắt sắc gọn
        if role_b in ("twist", "pivot") or tr in ("tape_stop", "flash", "glitch"):
            continue
        loc_a = a.get("location") or ((a.get("code") or {}).get("params") or {}).get("set")
        loc_b = b.get("location") or ((b.get("code") or {}).get("params") or {}).get("set")
        is_loc_change = bool(loc_a and loc_b and loc_a != loc_b)
        is_match = tr in ("match", "morph_cut", "iris_match", "whip_match") or bool(b.get("match_cut_of"))
        if is_loc_change or is_match:
            out.append({
                "from_shot": a.get("id", f"C{i:02d}"),
                "to_shot": b.get("id", f"C{i + 1:02d}"),
                "type": "J-cut",
                "lead_frames": lead,
                "lead_sec": round(lead / max(1, float(fps)), 4),
                "reason": "location_change" if is_loc_change else "match_cut",
            })
    return out
