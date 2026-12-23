"""Tiện ích quanh engine code-shot: character test sheet, benchmark tốc độ render hai engine (docs/PERF.md)."""
import datetime
import json
import os
import platform
import shutil
import subprocess

from .. import codeshot, coderender
from ..common import ROOT

TEST = os.path.join(ROOT, "projects", "_engine_test")


def charsheet(style="forward"):
    """Render character test sheet của nhà khoa học (mọi biểu cảm + dáng tay) → docs/charsheet_<style>.jpg."""
    sid = f"CHARSHEET_{style.upper().replace('-', '_')}"
    job = codeshot.job_for(TEST, {}, {"id": sid, "code": {"scene": "charsheet", "params": {}}}, 2, style)
    coderender.render(job, codeshot.frames_dir(TEST, sid), [0], workers=1, log=lambda m: None)
    out = os.path.join(ROOT, "docs", f"charsheet_{style}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copy(os.path.join(codeshot.frames_dir(TEST, sid), "f0000.jpg"), out)
    return out


def _cpu():
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"],
                           capture_output=True, text=True, timeout=20)
        return r.stdout.strip() or platform.processor()
    except Exception:  # noqa: BLE001
        return platform.processor()


def perf(frames=48, scene="scale", style="forward"):
    """Đo s/frame theo số worker (GPU) + một mốc CPU swiftshader. Ghi docs/PERF.md, trả về đường dẫn."""
    cores = os.cpu_count() or 2
    sid = "PERF"
    job = codeshot.job_for(TEST, {}, {"id": sid, "code": {"scene": scene, "params": {}}}, frames, style)
    rows = []
    for gpu, ws, n in [("auto", 1, frames), ("auto", 2, frames), ("auto", 4, frames), ("auto", 8, frames),
                       ("high", 1, frames), ("high", 2, frames), ("high", 8, frames),
                       ("off", 1, 6), ("off", 8, 16)]:
        out = os.path.join(codeshot.code_dir(TEST, sid), f"bench_{gpu}_{ws}")
        shutil.rmtree(out, ignore_errors=True)
        st = coderender.render(job, out, list(range(n)), workers=ws, gpu=gpu, log=lambda m: None)
        rows.append({"gpu": gpu, "workers": ws, "frames": n, **st})
        shutil.rmtree(out, ignore_errors=True)
    meta = {"date": f"{datetime.date.today():%d/%m/%Y}", "frames": frames, "scene": scene, "style": style,
            "cpu": _cpu(), "cores": cores, "platform": platform.platform()}
    with open(os.path.join(ROOT, "docs", "perf.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"meta": meta, "rows": rows}, f, ensure_ascii=False, indent=2)
    return write_perf_md()


def _load(name):
    p = os.path.join(ROOT, "docs", name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, list):  # perf.json cũ (vòng 5) chỉ có danh sách dòng
        d = {"meta": {"date": "14/11/2026", "frames": 150, "scene": "scale", "style": "forward", "cpu": _cpu(),
                      "cores": os.cpu_count() or 2, "platform": platform.platform()}, "rows": d}
    return d


def write_perf_md():
    """docs/PERF.md = engine three.js (perf.json) + engine html (perf_engines.json)."""
    L = ["# PERF — tốc độ render các engine của `mode: code`", ""]
    t3 = _load("perf.json")
    if t3:
        m, rows = t3["meta"], t3["rows"]
        best3 = min((r for r in rows if r["gpu"] != "off"), key=lambda r: r["sec_per_frame"])
        sw = [r for r in rows if r["gpu"] == "off"]
        L += ["## 1. Engine three.js toon (engines/three/, Edge headless + WebGL)", "",
              f"Đo ngày {m['date']} bằng `python studio.py perf {m['frames']}` · cảnh `{m['scene']}` · "
              f"style `{m['style']}` · "
              "1080×1920 · JPEG q0.95.", "",
              f"- Máy: {m['cpu']} · {m['cores']} luồng CPU · {m['platform']}",
              f"- WebGL GPU: {best3['gl']}", f"- WebGL CPU (swiftshader): {sw[0]['gl'] if sw else '—'}", "",
              "| Chế độ | Worker | Frame | Tổng (s) | s/frame (wall) | s/frame/worker |", "|---|---|---|---|---|---|"]
        for r in rows:
            mode = {"auto": "GPU mặc định", "high": "GPU ép card rời", "off": "CPU swiftshader"}[r["gpu"]]
            L.append(f"| {mode} · {r['gl'][:38]} | {r['workers']} | {r['frames']} | {r['sec']} | "
                     f"{r['sec_per_frame']} | {r['sec_per_frame_per_worker']} |")
        L += ["", f"- Nhanh nhất: GPU, {best3['workers']} worker → **{best3['sec_per_frame']} s/frame** (wall). "
              "Nhiều worker hơn chỉ tranh GPU. Mặc định `code_render`: `gpu = high`, `workers = 0` (= 2), `resume = true`.",
              "- Kit gốc (một tiến trình, swiftshader): 3–10 s/frame."
              + (f" Swiftshader trên máy này: {sw[0]['sec_per_frame']} s/frame." if sw else ""), ""]
    from .. import enginebench  # noqa: PLC0415 — mục 3: engine html + quyết định HyperFrames (vòng 7)
    L += enginebench.perf_section()
    p = os.path.join(ROOT, "docs", "PERF.md")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    return p
