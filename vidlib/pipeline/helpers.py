"""Shared pipeline constants, Stop exception, fingerprinting, and status utilities."""
import glob
import hashlib
import json
import os
import subprocess
import sys

from .. import compiler, ingest
from .. import storyboard as sbm
from ..common import PROJECTS, ROOT, StudioError, channel, flow_models, slugify

STAGES = ["idea", "script", "storyboard", "prompts", "page", "clips", "ingest", "trim", "voice", "assemble", "text",
          "outro", "audio", "animatic", "sample", "look", "code", "render", "thumbnails", "qa", "publish", "deliver"]
ALIASES = {"thumbnail": "thumbnails", "thumbs": "thumbnails", "cover": "thumbnails", "html": "page",
           "scripts": "page", "prompt": "prompts", "mix": "audio", "build": "render", "caption": "text",
           "captions": "text", "srt": "text", "vo": "voice", "tts": "voice", "stills": "look", "contact": "look",
           "preview": "look", "code3d": "code"}
EXIT = {"done": 0, "waiting_clips": 10, "need_storyboard": 2, "storyboard_invalid": 3, "lint_failed": 3,
        "confirm_map": 4, "look_check": 11, "preview": 0, "qa_failed": 12, "animatic_check": 13, "sample_check": 14}


class Stop(Exception):
    def __init__(self, stage, msg=""):
        super().__init__(msg)
        self.stage = stage


def resolve_stage(name):
    if not name:
        return None
    n = ALIASES.get(name.lower(), name.lower())
    if n not in STAGES:
        raise StudioError(f"Stage '{name}' không có. Các stage: {', '.join(STAGES)}.")
    return n


def project_for(arg):
    """Ý tưởng hoặc slug/đường dẫn → (thư mục dự án, ý tưởng, mới tạo?)."""
    if os.path.isdir(arg) and os.path.exists(os.path.join(arg, "idea.txt")):
        p = os.path.abspath(arg)
        with open(os.path.join(p, "idea.txt"), encoding="utf-8") as fh:
            return p, fh.read().strip(), False
    for cand in (arg, slugify(arg)):
        p = os.path.join(PROJECTS, cand)
        if os.path.isdir(p):
            ip = os.path.join(p, "idea.txt")
            idea = open(ip, encoding="utf-8").read().strip() if os.path.exists(ip) else arg
            return p, idea, False
    return os.path.join(PROJECTS, slugify(arg)), arg, True


def _fp(*parts):
    h = hashlib.sha1()
    for p in parts:
        if isinstance(p, str) and os.path.exists(p):
            if os.path.isdir(p):
                for root, _, files in sorted(os.walk(p)):
                    for f in sorted(files):
                        fp = os.path.join(root, f)
                        st = os.stat(fp)
                        h.update(f"{fp}:{st.st_size}:{st.st_mtime_ns}".encode())
            else:
                st = os.stat(p)
                h.update(f"{p}:{st.st_size}:{st.st_mtime_ns}".encode())
        else:
            h.update(json.dumps(p, sort_keys=True, ensure_ascii=False, default=str).encode())
    return h.hexdigest()[:16]


# PHẦN U7: mỗi bước chỉ hash phần mã nó thật sự dùng → sửa file QA không làm mất hiệu lực bước dựng hình.
_COMPOSE = ("autocaptions", "compose", "composer", "fx", "grade_lut", "hud", "motion", "outro", "partzoom", "shotcomp",
            "subject_map", "textfx", "textstyle", "track", "vcam")
CODE_GROUPS = {
    "plan": ("vidlib/plan/*.py", "vidlib/core/*.py", "prompts/blocks/*.txt"),
    "voice": ("vidlib/audio/*.py", "vidlib/core/*.py"),
    "render": ("vidlib/render/*.py", "vidlib/pipeline/*.py", "vidlib/pipeline/*/*.py", "engines/*.py", "lib/motion/*",
               "engines/board/*.py"),
    "compose": (*(f"vidlib/render/{n}.py" for n in _COMPOSE), "vidlib/core/common.py", "vidlib/core/encode.py",
                "vidlib/core/lang.py", "vidlib/plan/facts.py", "lib/motion/*.py"),
    "qa": ("vidlib/qa/*.py", "vidlib/qa/*/*.py"),
    "publish": ("vidlib/publish/*.py",),
}
ALL_CODE = ("vidlib/*.py", "vidlib/*/*.py", "vidlib/*/*/*.py", "lib/motion/*.py", "lib/motion/*.js", "engines/adapter.py",
            "engines/board/*.py", "prompts/blocks/*.txt")


def code_rev(*stages):
    """Hash NỘI DUNG mã (AUD-201/803/101). Không tham số: mọi mã ảnh hưởng tới hình/tiếng của video; có tham số: chỉ mã
    của các bước đó (`CODE_GROUPS`). Kèm tên + cỡ font và phiên bản ffmpeg."""
    pats = [p for s in stages for p in CODE_GROUPS[s]] if stages else ALL_CODE
    h = hashlib.sha1()
    for f in sorted({f for pat in pats for f in glob.glob(os.path.join(ROOT, pat)) if os.path.isfile(f)}):
        h.update(os.path.relpath(f, ROOT).encode())
        with open(f, "rb") as fh:
            h.update(fh.read())
    for f in sorted(glob.glob(os.path.join(ROOT, "assets", "fonts", "*"))):
        h.update(f"{os.path.basename(f)}:{os.path.getsize(f)}".encode())
    h.update(_ffmpeg_version().encode())
    return h.hexdigest()[:12]


_FFV = []


def _ffmpeg_version():
    if not _FFV:
        from ..common import ffbin  # noqa: PLC0415
        try:
            r = subprocess.run([ffbin("ffmpeg"), "-version"], capture_output=True, text=True, timeout=20)
            _FFV.append((r.stdout.splitlines() or [""])[0])
        except (OSError, subprocess.SubprocessError):
            _FFV.append("?")
    return _FFV[0]


def _board_src_fp():
    """Hash mã engine board (chỉ *.py, bỏ __pycache__) — đổi engine thì render lại."""
    d = os.path.join(ROOT, "engines", "board")
    h = hashlib.sha1()
    for f in sorted(os.listdir(d)):
        if f.endswith(".py"):
            with open(os.path.join(d, f), "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()[:12]


def textstyle_cache_clear():
    from .. import textstyle  # noqa: PLC0415 — style phụ thuộc ngôn ngữ dự án (font_vi)
    textstyle.load_style.cache_clear()


def open_file(path):
    try:
        if sys.platform == "win32":
            os.startfile(path)  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:  # noqa: BLE001 — mở trình duyệt chỉ là tiện ích
        pass


def status(arg, log=print):
    proj, idea, new = project_for(arg)
    if new:
        raise StudioError(f"Chưa có dự án '{arg}'.")
    log(f"Dự án: {proj}\nÝ tưởng: {idea}")
    sb = sbm.load(proj)
    if not sb:
        log("  ✖ chưa có storyboard.json")
        return
    sb = compiler.compile_all(sbm.normalize(sb))
    rows = ingest.scan(proj, sb)
    have = ingest.as_dict(rows)
    flow = [s["id"] for s in sb["shots"] if s.get("mode_resolved") != "code"]
    log(f"  Model: {sb['flow']['video_model']} · {len(flow)} clip Flow · có {len([f for f in flow if f in have])}"
        f" · style {sb.get('style_resolved') or sb.get('style')}")
    for s in sb["shots"]:
        if s.get("mode_resolved") == "code":
            st = "◆ code"
        else:
            has_start = os.path.exists(os.path.join(proj, s["start_frame"]["file"]))
            st = "✔ clip" if s["id"] in have else ("◐ ảnh Start" if has_start
                                                   else "✖ chưa có")
        log(f"   {s['id']}  {st:<12} {s.get('mode_resolved'):<17} {s.get('gen_sec') or '':>3}s  {s.get('vo', '')[:50]}")
    for f in ("out/final.mp4", "thumbnails/contact-sheet.png", "qa/report.html", "publish.md"):
        log(f"  {'✔' if os.path.exists(os.path.join(proj, f)) else '·'} {f}")


def list_models(log=print):
    fm = flow_models()
    log(f"Capability Flow (kiểm chứng {fm['verified_at']}) — sửa ở config/flow-models.json")
    for name, c in fm["video_models"].items():
        tag = " (mặc định)" if name == channel()["flow"]["video_model"] else ""
        dep = f" · GỠ {c['removal_date']}" if c.get("removal_date") else ""
        log(f"  {name}{tag}: {c['durations_sec'][0]}–{c['durations_sec'][-1]}s · frames {c['frames']} · "
            f"ingredients ≤{c['ingredients_max']}{dep}")
