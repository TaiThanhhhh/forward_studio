"""Engine thứ năm: Remotion (D-028-0, vòng 28 WP-R) — chỉ nằm trong `engines/remotion/`.

Vai trò:
- Chữ động khớp từng từ (`kinetic_words`), thẻ số (`stat_card`), khoảnh khắc 2.5D/CSS-3D (`lift3d`),
  và thẻ công thức chuyển động (`recipe:sheen_sweep`, `recipe:spotlight_hero`, `recipe:depth_layers`,
  port ý tưởng từ Vincentwei1021/video-shotcraft, Apache-2.0, SHA 24243efc76d8).
- Nhận `ShotSpec` từ `engines/adapter.py` → ghi `job.json` + `props.json` (mọi mốc từ đã đổi sang frame bởi
  `vidlib/wordsync.py` trước khi tới đây) → gọi `@remotion/cli` bằng `subprocess.run(list_args)` (không `shell=True`).
- Font: chỉ dùng font đã bundle trong `assets/fonts/` (đồng bộ sang `engines/remotion/public/fonts/`), chờ `delayRender`.
- Bản quyền: ghi trong `rights/ledger.json` (`decisions.remotion_license = pending`) chờ chủ kênh xác nhận quy mô.
"""
import hashlib
import os
import re
import shutil
import subprocess
import time

from PIL import Image

from vidlib.common import FONT_DIR, StudioError, channel, save_json

DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(DIR, "src")
PUB_FONTS = os.path.join(DIR, "public", "fonts")
CLI_JS = os.path.join(DIR, "node_modules", "@remotion", "cli", "remotion-cli.js")

COMP_MAP = {
    "kinetic_words": "kinetic-words",
    "lift3d": "lift3d",
    "stat_card": "stat-card",
    "recipe_sheen_sweep": "recipe-sheen-sweep",
    "recipe:sheen_sweep": "recipe-sheen-sweep",
    "recipe_spotlight_hero": "recipe-spotlight-hero",
    "recipe:spotlight_hero": "recipe-spotlight-hero",
    "recipe_depth_layers": "recipe-depth-layers",
    "recipe:depth_layers": "recipe-depth-layers",
}
BEATS = tuple(COMP_MAP.keys())


def node_version():
    """Trả về `(major, minor, patch)` của `node` hoặc `None` nếu không có Node."""
    exe = shutil.which("node")
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-v"], capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            return None
        m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", (r.stdout or "").strip())
        return tuple(int(g) for g in m.groups()) if m else None
    except (OSError, subprocess.SubprocessError):
        return None


def browser_executable():
    """Tìm Microsoft Edge / Chromium đã cài sẵn để Remotion dựng offline không tải trình duyệt mới."""
    candidates = [
        os.environ.get("REMOTION_BROWSER_EXECUTABLE"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("chromium"),
        shutil.which("google-chrome"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def available():
    """True nếu có Node ≥ 22 và `engines/remotion/node_modules/@remotion/cli` đã cài cục bộ."""
    nv = node_version()
    return bool(nv and nv[0] >= 22 and os.path.exists(CLI_JS))


def _sync_fonts(font_files):
    """Chép font đã bundle từ `assets/fonts/` vào `engines/remotion/public/fonts/` (không tải mạng)."""
    os.makedirs(PUB_FONTS, exist_ok=True)
    for fn in font_files:
        src = os.path.join(FONT_DIR, fn)
        dst = os.path.join(PUB_FONTS, fn)
        if os.path.exists(src) and (not os.path.exists(dst) or os.path.getsize(src) != os.path.getsize(dst)):
            shutil.copy2(src, dst)


def theme_for_style(style_name, transparent=False):
    """Sinh đối tượng `theme` cho Remotion từ `styles/<id>.json` (không màu viết tay trong component)."""
    from vidlib import codeshot, textstyle  # noqa: PLC0415

    st = textstyle.load_style(style_name)
    html_cfg = st.get("html") or {}
    pal = html_cfg.get("palette") or st.get("palette") or {}
    ds = codeshot.design_system_of(style_name, st)
    bg = pal.get("bg") or st.get("bg") or "#05070B"
    ink = pal.get("ink") or st.get("fill") or "#F4F6FA"
    accent = ds.get("actor_b") or pal.get("a") or "#F2A33A"
    hot = ds.get("hot") or "#E8523A"
    cold = ds.get("actor_a") or "#72B8FF"
    mont = os.path.join(FONT_DIR, "Montserrat-Variable.ttf")
    main_font = "Montserrat-Variable.ttf" if os.path.exists(mont) else st["font"]
    mono_font = (html_cfg.get("mono") or "RobotoMono-Variable.ttf")
    if not os.path.exists(os.path.join(FONT_DIR, mono_font)):
        mono_font = main_font
    ease_family = ((st.get("motion") or {}).get("ease_family")) or "easeOut"
    return {
        "styleId": st.get("id", style_name),
        "bg": bg,
        "ink": ink,
        "inkMuted": "#AEB6C4",
        "accent": accent,
        "hot": hot,
        "cold": cold,
        "cardBg": "rgba(16, 20, 30, 0.92)",
        "cardBorder": accent + "66" if isinstance(accent, str) and accent.startswith("#") and len(accent) == 7 else accent,
        "fontMain": "ForwardMain",
        "fontMono": "ForwardMono",
        "fontMainFile": main_font,
        "fontMonoFile": mono_font,
        "easeFamily": ease_family,
        "transparent": bool(transparent),
    }


def _extract_texts(params):
    """Rút toàn bộ chuỗi chữ khán giả thấy trong params để QA OCR + kiểm chính tả."""
    out = []
    if not isinstance(params, dict):
        return out
    for k in ("kicker", "title", "highlight", "sub", "badge", "label", "metric"):
        v = params.get(k)
        if isinstance(v, str) and v.strip():
            out.append(v.strip())
    if isinstance(params.get("words"), list):
        wtxt = " ".join(str(w.get("text", "")).strip() for w in params["words"] if isinstance(w, dict) and w.get("text"))
        if wtxt.strip():
            out.append(wtxt.strip())
    if isinstance(params.get("weight_split"), list):
        wtxt = " ".join(str(p[0]).strip() for p in params["weight_split"] if p and str(p[0]).strip())
        if wtxt.strip():
            out.append(wtxt.strip())
    if isinstance(params.get("layers"), list):
        for ly in params["layers"]:
            if isinstance(ly, str) and ly.strip():
                out.append(ly.strip())
            elif isinstance(ly, dict) and str(ly.get("title", "")).strip():
                out.append(str(ly["title"]).strip())
    return out


class RemotionEngine:
    """Engine thứ năm (D-028-0) — tuân thủ hợp đồng ShotSpec → Clip của `engines/adapter.py`."""

    name = "remotion"

    def scenes(self):
        return sorted(COMP_MAP.keys())

    def rev(self, scene=None):
        from engines import adapter  # noqa: PLC0415

        files = adapter.src_files(SRC_DIR, (".ts", ".tsx")) + [os.path.join(DIR, "package.json")]
        h = hashlib.sha1()
        for p in sorted(f for f in files if os.path.exists(f)):
            with open(p, "rb") as fh:
                h.update(fh.read())
        return h.hexdigest()[:12]

    def job(self, spec):
        if spec.scene not in COMP_MAP:
            raise StudioError(f"remotion: beat '{spec.scene}' không có (có: {', '.join(self.scenes())}).")
        params = dict(spec.params or {})
        transparent = bool(params.get("transparent"))
        theme = theme_for_style(spec.style, transparent=transparent)
        _sync_fonts([theme["fontMainFile"], theme["fontMonoFile"]])
        props = {
            "frames": int(spec.frames),
            "fps": int(spec.fps),
            "width": int(spec.width),
            "height": int(spec.height),
            "theme": theme,
            "params": params,
        }
        os.makedirs(spec.work, exist_ok=True)
        props_path = os.path.join(spec.work, "props.json")
        save_json(props_path, props)
        job = {
            "engine": "remotion",
            "sid": spec.sid,
            "scene": spec.scene,
            "composition": COMP_MAP[spec.scene],
            "frames": int(spec.frames),
            "fps": int(spec.fps),
            "width": int(spec.width),
            "height": int(spec.height),
            "style": spec.style,
            "transparent": transparent,
            "props_path": os.path.abspath(props_path),
            "props": props,
            "fonts": [{"family": theme["fontMain"], "url": "/assets/fonts/" + theme["fontMainFile"],
                       "file": theme["fontMainFile"]}],
            "rev": self.rev(spec.scene),
        }
        from engines import adapter  # noqa: PLC0415

        return adapter.save_job(spec, job)

    def render(self, job_path, frames_dir, frames=None, log=print, workers=None):
        from engines import adapter  # noqa: PLC0415

        if not available():
            raise StudioError("Engine remotion chưa sẵn sàng: cần Node ≥ 22 và chạy `npm ci` trong engines/remotion/.")
        job = adapter.load_job(job_path)
        n_total = int(job["frames"])
        want = sorted(set(int(f) for f in (frames if frames is not None else range(n_total)) if 0 <= int(f) < n_total))
        if not want:
            return {"rendered": 0, "skipped": 0, "sec": 0.0, "sec_per_frame": 0.0, "workers": 1, "gl": "remotion"}

        os.makedirs(frames_dir, exist_ok=True)
        h = adapter.job_hash(job)
        stamp = os.path.join(frames_dir, "_job.hash")
        same = os.path.exists(stamp) and open(stamp, encoding="utf-8").read().strip() == h
        if not same:
            for fn in os.listdir(frames_dir):
                if re.fullmatch(r"f\d{4}\.(jpg|png)", fn):
                    os.remove(os.path.join(frames_dir, fn))
        todo = [f for f in want if not os.path.exists(os.path.join(frames_dir, f"f{f:04d}.jpg"))]
        if not todo:
            return {"rendered": 0, "skipped": len(want), "sec": 0.0, "sec_per_frame": 0.0, "workers": 1, "gl": "remotion"}

        theme = (job.get("props") or {}).get("theme") or {}
        _sync_fonts([f for f in (theme.get("fontMainFile"), theme.get("fontMonoFile")) if f])

        props_path = job.get("props_path") or os.path.join(os.path.dirname(job_path), "props.json")
        if not os.path.exists(props_path):
            save_json(props_path, job.get("props") or {})

        cr_cfg = channel().get("code_render") or {}
        conc = int(workers or cr_cfg.get("remotion_workers") or 2)
        node_exe = shutil.which("node")
        bexe = browser_executable()
        transparent = bool(job.get("transparent"))
        img_fmt = "png" if transparent else "jpeg"
        raw_out = os.path.join(os.path.dirname(os.path.abspath(frames_dir)), "_remotion_seq")
        shutil.rmtree(raw_out, ignore_errors=True)
        os.makedirs(raw_out, exist_ok=True)

        # Gom các đoạn frame liên tiếp thành khoảng `--frames=a-b` để giảm số lần khởi động Chromium
        ranges = []
        a = b = todo[0]
        for f in todo[1:]:
            if f == b + 1:
                b = f
            else:
                ranges.append((a, b))
                a = b = f
        ranges.append((a, b))

        t0 = time.perf_counter()
        try:
            for ra, rb in ranges:
                sub_dir = os.path.join(raw_out, f"r_{ra}_{rb}")
                os.makedirs(sub_dir, exist_ok=True)
                cmd = [
                    node_exe, CLI_JS, "render",
                    "src/index.ts",
                    job["composition"],
                    sub_dir,
                    "--sequence",
                    f"--image-format={img_fmt}",
                    f"--props={os.path.abspath(props_path)}",
                    f"--frames={ra}-{rb}",
                    f"--concurrency={max(1, conc)}",
                    "--log=error",
                ]
                if bexe:
                    cmd.append(f"--browser-executable={bexe}")
                r = subprocess.run(cmd, cwd=DIR, capture_output=True, text=True, timeout=max(180, (rb - ra + 1) * 4))
                if r.returncode != 0:
                    err = (r.stderr or r.stdout or "").strip()[-400:]
                    raise StudioError(f"Remotion render lỗi (exit {r.returncode}): {err}")
                # Remotion xuất element-0000.jpeg / element-0000.png → đổi tên sang fNNNN.jpg (+ fNNNN.png nếu alpha)
                ext = "png" if img_fmt == "png" else "jpeg"
                for fn in sorted(os.listdir(sub_dir)):
                    m = re.search(r"(\d+)\.(?:jpe?g|png)$", fn, re.I)
                    if not m:
                        continue
                    fidx = int(m.group(1))
                    src = os.path.join(sub_dir, fn)
                    dst_jpg = os.path.join(frames_dir, f"f{fidx:04d}.jpg")
                    if ext == "png":
                        shutil.copy2(src, os.path.join(frames_dir, f"f{fidx:04d}.png"))
                        with Image.open(src) as im:
                            im.convert("RGB").save(dst_jpg, quality=95)
                    else:
                        shutil.copy2(src, dst_jpg)
        finally:
            shutil.rmtree(raw_out, ignore_errors=True)

        with open(stamp, "w", encoding="utf-8") as fh:
            fh.write(h)
        dt = time.perf_counter() - t0
        log(f"  · remotion {job['sid']} ({job['scene']}): {len(todo)}f / {dt:.2f}s ({dt / max(1, len(todo)):.3f}s/f)")
        return {
            "rendered": len(todo),
            "skipped": len(want) - len(todo),
            "sec": round(dt, 2),
            "sec_per_frame": round(dt / max(1, len(todo)), 3),
            "workers": conc,
            "gl": "remotion",
        }

    def meta(self, job_path):
        from engines import adapter  # noqa: PLC0415

        job = adapter.load_job(job_path)
        params = (job.get("props") or {}).get("params") or {}
        cues = []
        if job.get("scene") == "lift3d":
            at = params.get("at_frame")
            if at is None and isinstance(params.get("at"), (int, float)):
                at = int(round(float(params["at"]) * max(1, int(job["frames"]) - 1)))
            cues.append({"f": int(at if at is not None else round(int(job["frames"]) * 0.28)), "name": "whoosh"})
        return {"cues": cues, "texts": _extract_texts(params), "engine": "remotion"}

    def text_crops(self, job_path, frames):
        from engines import adapter  # noqa: PLC0415

        job = adapter.load_job(job_path)
        texts = _extract_texts((job.get("props") or {}).get("params") or {})
        if not texts:
            return []
        frames_dir = os.path.join(os.path.dirname(os.path.abspath(job_path)), "frames")
        out = []
        want_txt = " ".join(texts)
        for f in frames or []:
            p = os.path.join(frames_dir, f"f{int(f):04d}.jpg")
            if not os.path.exists(p):
                continue
            with Image.open(p) as im:
                w, h = im.size
                # Vùng chữ chính nằm trên 70% trên (ngoài vùng phụ đề 30% đáy)
                crop = im.crop((int(w * 0.05), int(h * 0.12), int(w * 0.95), int(h * 0.72))).convert("RGB")
            out.append((int(f), want_txt, crop, None))
        return out
