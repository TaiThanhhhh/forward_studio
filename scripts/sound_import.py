"""Nhập thư viện SFX từ config/sfx_pack.json -> assets/sfx/<cue>.wav (48 kHz, đỉnh -1 dBTP) và ghi rights/ledger.json.

Cách dùng:
    python scripts/sound_import.py [--config config/sfx_pack.json] [--dry-run]
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402

from vidlib.common import ffbin  # noqa: E402
from vidlib.core.wav import write_wav  # noqa: E402


def decode_audio_48k(src_path, sr=48000):
    """Giải mã mọi định dạng âm thanh (wav/mp3/ogg/flac) sang numpy float32 stereo (N, 2) ở `sr` Hz."""
    cmd = [
        ffbin("ffmpeg"), "-v", "error", "-i", src_path,
        "-ac", "2", "-ar", str(sr), "-f", "f32le", "-",
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"Không giải mã được {src_path}: {r.stderr.decode('utf-8', 'replace')[:200]}")
    arr = np.frombuffer(r.stdout, dtype=np.float32)
    n = (len(arr) // 2) * 2
    return arr[:n].reshape(-1, 2).copy()


def trim_and_normalize(stereo, silence_db=-45.0, peak_dbtp=-1.0, gain_db=0.0, max_sec=None, sr=48000):
    """Cắt khoảng lặng đầu/cuối dưới `silence_db`, cắt mượt nếu vượt `max_sec`, chuẩn hoá đỉnh về `peak_dbtp` + `gain_db`."""
    if stereo.size == 0:
        return stereo
    amp = np.max(np.abs(stereo), axis=1)
    thr = 10.0 ** (silence_db / 20.0)
    nz = np.where(amp > thr)[0]
    if len(nz) > 0:
        stereo = stereo[int(nz[0]) : int(nz[-1]) + 1]
    if max_sec and len(stereo) > int(max_sec * sr):
        cap = int(max_sec * sr)
        stereo = stereo[:cap].copy()
        fade = min(int(0.18 * sr), cap // 4)
        if fade > 1:
            stereo[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)[:, None]
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > 1e-8:
        target = 10.0 ** ((peak_dbtp + gain_db) / 20.0)
        stereo = np.clip(stereo * (target / peak), -1.0, 1.0)
    return stereo.astype(np.float32)


def upsert_ledger(ledger_path, cue, rel_out, spec):
    if os.path.exists(ledger_path):
        with open(ledger_path, encoding="utf-8") as fh:
            ledger = json.load(fh)
    else:
        ledger = {"assets": []}
    assets = ledger.setdefault("assets", [])
    aid = f"sfx:{cue}"
    entry = {
        "id": aid,
        "path": rel_out.replace("\\", "/"),
        "source": spec.get("source") or "local-library",
        "license": spec.get("license") or "unknown",
        "commercial": "yes" if spec.get("license") not in (None, "", "unknown") else "unknown",
        "attribution": bool(spec.get("attribution", False)),
    }
    for i, a in enumerate(assets):
        if a.get("id") == aid:
            assets[i] = entry
            break
    else:
        assets.append(entry)
    with open(ledger_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(ledger, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return entry


def run_import(config_path=None, ledger_path=None, dry_run=False):
    config_path = config_path or os.path.join(ROOT, "config", "sfx_pack.json")
    ledger_path = ledger_path or os.path.join(ROOT, "rights", "ledger.json")
    cfg = json.load(open(config_path, encoding="utf-8"))
    sr = int(cfg.get("target_sr", 48000))
    peak_dbtp = float(cfg.get("peak_dbtp", -1.0))
    silence_db = float(cfg.get("silence_db", -45.0))
    imported, missing = [], []
    for cue, spec in (cfg.get("cues") or {}).items():
        src = spec.get("src") or ""
        src_abs = src if os.path.isabs(src) else os.path.join(ROOT, src)
        if not os.path.exists(src_abs):
            missing.append((cue, src))
            continue
        out_abs = os.path.join(ROOT, "assets", "sfx", f"{cue}.wav")
        rel_out = os.path.relpath(out_abs, ROOT).replace("\\", "/")
        if dry_run:
            imported.append((cue, rel_out))
            continue
        audio = decode_audio_48k(src_abs, sr=sr)
        audio = trim_and_normalize(
            audio, silence_db=silence_db, peak_dbtp=peak_dbtp,
            gain_db=float(spec.get("gain_db", 0.0)), max_sec=spec.get("max_sec"), sr=sr,
        )
        write_wav(out_abs, audio, sr=sr)
        upsert_ledger(ledger_path, cue, rel_out, spec)
        imported.append((cue, rel_out))
    return {"imported": imported, "missing": missing}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Nhập SFX thật từ assets/sfx/_src/ sang assets/sfx/<cue>.wav")
    ap.add_argument("--config", default=os.path.join(ROOT, "config", "sfx_pack.json"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    res = run_import(config_path=a.config, dry_run=a.dry_run)
    print(f"✔ Đã nhập {len(res['imported'])} cue · thiếu file nguồn: {len(res['missing'])}")
    for cue, src in res["missing"][:10]:
        print(f"  · thiếu {cue}: {src}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
