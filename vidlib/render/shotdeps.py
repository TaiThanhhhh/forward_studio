"""PHẦN U1 (cờ `shot_cache`) — phụ thuộc thật của từng shot.

Mã JS: đi theo đồ thị import từ trang engine + file cảnh của shot (engines/js_source.closure), không gộp cả thư mục.
Tài nguyên: mọi đường dẫn trong job.json trỏ tới file có thật (model, texture, font, Lottie/Rive…) → hash theo nội dung.
`work/deps.json` lưu lại để `studio.py dirty` nói được shot nào phải làm lại vì file nào.
"""
import hashlib
import os

from engines import js_source

from ..common import ROOT, load_json, save_json

_SHA = {}
HTML_DIR = os.path.join(ROOT, "engines", "html")
THREE_DIR = os.path.join(ROOT, "engines", "three")


def file_sha(path):
    """Hash nội dung, nhớ theo (đường dẫn, cỡ, mtime) để không đọc lại model nặng."""
    st = os.stat(path)
    key = (path, st.st_size, st.st_mtime_ns)
    if key not in _SHA:
        h = hashlib.sha1()
        with open(path, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        _SHA[key] = h.hexdigest()[:12]
    return _SHA[key]


def job_mark(frames_dir):
    """Hash job mà các khung trong thư mục này được vẽ từ đó (`_job.hash`), chưa vẽ → None."""
    p = os.path.join(frames_dir, "_job.hash")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return fh.read().strip()


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def _scenes_of(job):
    """Cảnh mà một shot vẽ: cảnh của nó + ô hàng xóm khi nằm trong một cú máy liền (spine)."""
    out = {str(job.get("scene") or "")}
    for side in ("prev", "next"):
        nb = (job.get("spine") or {}).get(side)
        if isinstance(nb, dict) and nb.get("scene"):
            out.add(str(nb["scene"]))
    return out


def engine_files(job):
    """File mã engine mà shot này nạp (đường dẫn tuyệt đối, đã sắp)."""
    scenes = _scenes_of(job)
    if (job.get("engine") or "three") == "html":
        from engines import html  # noqa: PLC0415
        barrel, beats = os.path.join(HTML_DIR, "beats.js"), set(html.BEATS)

        def skip(src, _dst, names):          # beats.js chỉ là cửa vào: bỏ module của những beat shot này không vẽ
            return src == barrel and bool(names) and names <= beats and not names & scenes
        return js_source.closure([os.path.join(HTML_DIR, "index.html"), os.path.join(HTML_DIR, "core.js")], skip)
    if job.get("engine") not in (None, "three"):               # manim / remotion: cả thư mục engine (ít dùng)
        base = os.path.join(ROOT, "engines", str(job["engine"]))
        return [os.path.join(r, f) for r, dn, fs in os.walk(base) if "node_modules" not in r and "__pycache__" not in r
                for f in fs if f.endswith((".py", ".js", ".ts", ".tsx", ".json"))]
    main = [os.path.join(THREE_DIR, "index.html"), os.path.join(THREE_DIR, "main.js")]
    out = js_source.closure(main + [os.path.join(THREE_DIR, "scenes", f"{s}.js") for s in scenes])
    pt = job.get("pathtrace_module")
    if pt and os.path.isfile(os.path.join(ROOT, pt)):
        out.append(os.path.join(ROOT, pt))
    return out


def asset_files(node, out=None):
    """File tài nguyên mà job trỏ tới (URL bắt đầu bằng "/")."""
    out = set() if out is None else out
    if isinstance(node, dict):
        for v in node.values():
            asset_files(v, out)
    elif isinstance(node, (list, tuple)):
        for v in node:
            asset_files(v, out)
    elif isinstance(node, str) and node.startswith("/") and len(node) < 300 and "\n" not in node:
        p = os.path.normpath(os.path.join(ROOT, node.split("?")[0].lstrip("/")))
        if p.startswith(ROOT) and os.path.isfile(p):
            out.add(p)
            d = os.path.dirname(p)
            if p.endswith(".gltf"):                               # .gltf trỏ tiếp tới .bin và ảnh nằm cạnh nó
                out |= {os.path.join(r, f) for r, _, fs in os.walk(d) for f in fs}
    return out


def collect(job):
    """{đường dẫn tương đối: hash} của mọi file shot này dùng."""
    files = set(engine_files(job)) | asset_files(job)
    return {rel(f): file_sha(f) for f in sorted(files)}


def digest(deps):
    return hashlib.sha1("\n".join(f"{k}:{v}" for k, v in sorted(deps.items())).encode()).hexdigest()[:12]


def enabled():
    """Đồ thị phụ thuộc là chuyện của mã engine (không theo từng storyboard) → chỉ đọc brand/motion_system.json."""
    return bool((load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}).get("shot_cache", False))


def stamp(job):
    """Ghi `engine_rev` theo đồ thị phụ thuộc (thay hash cả thư mục engine)."""
    job["engine_rev"] = digest(collect({k: v for k, v in job.items() if k != "engine_rev"}))
    return job


# ---------------------------------------------------------------------------------------------------- work/deps.json
def path_of(work):
    return os.path.join(work, "deps.json")


def current(work):
    """Hash hiện tại của đúng những file mà lần dựng trước đã dùng (None khi chưa có deps.json)."""
    old = (load_json(path_of(work), {}) or {}).get("shots") or {}
    files = sorted({f for d in old.values() for f in d})
    return digest({f: file_sha(p) if os.path.isfile(p := os.path.join(ROOT, f)) else "-" for f in files}) if files else None


def changed_files(old, new):
    return sorted(k for k in set(old or {}) | set(new or {}) if (old or {}).get(k) != (new or {}).get(k))


def update(work, jobs, log=None, keep=()):
    """So phụ thuộc mới với lần trước, báo file dùng chung đổi kéo theo bao nhiêu shot, rồi ghi work/deps.json.
    `keep`: shot đang ghim mã cũ → giữ phụ thuộc cũ."""
    old = (load_json(path_of(work), {}) or {}).get("shots") or {}
    new = {sid: old[sid] if sid in keep and sid in old else collect(job) for sid, job in jobs.items()}
    hit = {}
    for sid, deps in new.items():
        if sid in old:
            for f in changed_files(old[sid], deps):
                hit.setdefault(f, []).append(sid)
    if log:
        for f, sids in sorted(hit.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            log(f"  ⚠ {f} đổi → {len(sids)} shot làm lại ({', '.join(sids[:6])}{'…' if len(sids) > 6 else ''})")
    save_json(path_of(work), {"_doc": "U1: file mà từng shot thật sự dùng → hash nội dung", "shots": new})
    return hit
