"""PHẦN F2 — ngân sách thời gian render (brand/motion_system.json → render_budget).

Theo dõi giây render cho mỗi giây video thực tế; vượt trần `max_sec_per_video_sec` thì tự hạ đúng thứ tự cố định:
  1. tắt pathtrace  2. motion blur 6 → 3 khung con  3. dùng lại mô phỏng đã bake  4. bóng 1024 → 512 (shadow_res)
Mỗi lần vượt trần chỉ hạ thêm 1 bậc. Log tiếng Việt liệt kê đúng những gì đã hạ và ghi vào production.json.
Chỉ hoạt động khi cờ `preview_first` bật (hoặc render_budget.auto_degrade = true) — mặc định không đổi job nào.
"""
import json
import os

from ..core.common import ROOT

STEPS = ("pathtrace_off", "blur_3", "sim_reuse_bake", "shadow_512")
STEP_VI = {
    "pathtrace_off": "tắt path tracer (shot hero render WebGL thường)",
    "blur_3": "giảm khung con motion blur 6 → 3",
    "sim_reuse_bake": "dùng lại mô phỏng đã bake (sim_reuse_bake)",
    "shadow_512": "hạ độ phân giải bóng 1024 → 512",
}


def load_budget():
    p = os.path.join(ROOT, "brand", "motion_system.json")
    try:
        with open(p, encoding="utf-8") as fh:
            return dict(json.load(fh).get("render_budget") or {})
    except (OSError, ValueError):
        return {}


class Budget:
    """Ngân sách một lượt render. `observe()` sau mỗi shot; `apply(job)` trước mỗi shot."""

    def __init__(self, max_sec_per_video_sec=None, cfg=None):
        cfg = cfg if cfg is not None else load_budget()
        self.cap = float(max_sec_per_video_sec or cfg.get("max_sec_per_video_sec") or 12.0)
        self.render_sec = 0.0
        self.video_sec = 0.0
        self.applied = []          # bậc đã hạ, đúng thứ tự STEPS
        self.events = []           # [{after_shot, sec_per_video_sec, step}]

    @property
    def sec_per_video_sec(self):
        return self.render_sec / self.video_sec if self.video_sec > 0 else 0.0

    def observe(self, sid, render_sec, video_sec):
        """Cộng dồn một shot; nếu trung bình vượt trần → hạ thêm 1 bậc. Trả bậc vừa hạ (hoặc None)."""
        self.render_sec += max(0.0, float(render_sec or 0))
        self.video_sec += max(0.0, float(video_sec or 0))
        spvs = self.sec_per_video_sec
        if spvs <= self.cap or len(self.applied) >= len(STEPS):
            return None
        step = STEPS[len(self.applied)]
        self.applied.append(step)
        self.events.append({"after_shot": sid, "sec_per_video_sec": round(spvs, 2), "step": step})
        return step

    def apply(self, job):
        """Sửa job dict theo các bậc đã hạ (không bậc nào → không đổi gì). Trả danh sách khoá đã đổi."""
        changed = []
        if self.applied and job.get("supersample") and job.get("shot") != "C01":   # Z4: vượt trần → chỉ giữ cho hook
            job.pop("supersample")
            changed.append("supersample")
        if "pathtrace_off" in self.applied and job.get("pathtrace"):
            for k in ("pathtrace", "pathtrace_module", "pathtrace_denoise", "pathtrace_tiles"):
                job.pop(k, None)
            prm = job.get("params") or {}
            prm.pop("pathtrace", None)
            prm.pop("pathtrace_shot", None)
            changed.append("pathtrace")
        if "blur_3" in self.applied and job.get("shutter_blur") and int(job.get("motion_blur_subframes") or 6) > 3:
            job["motion_blur_subframes"] = 3
            changed.append("motion_blur_subframes")
        if "sim_reuse_bake" in self.applied and job.get("sim_fx"):
            job["sim_reuse_bake"] = True
            changed.append("sim_reuse_bake")
        if "shadow_512" in self.applied:
            job["shadow_res"] = 512
            changed.append("shadow_res")
        return changed

    def log_lines(self):
        """Log tiếng Việt cho chủ kênh."""
        head = (f"Ngân sách render: {self.sec_per_video_sec:.2f} s/giây video (trần {self.cap:g})")
        if not self.applied:
            return [head + " — không phải hạ gì."]
        out = [head + f" — đã tự hạ {len(self.applied)} bậc:"]
        for ev in self.events:
            out.append(f"  • sau {ev['after_shot']} ({ev['sec_per_video_sec']} s/giây video): {STEP_VI[ev['step']]}")
        return out

    def to_dict(self):
        return {"cap_sec_per_video_sec": self.cap, "sec_per_video_sec": round(self.sec_per_video_sec, 3),
                "render_sec": round(self.render_sec, 2), "video_sec": round(self.video_sec, 2),
                "degradations": list(self.applied), "events": list(self.events)}


def enabled(csb=None, ms_cfg=None):
    ms_cfg = ms_cfg if ms_cfg is not None else _ms()
    rb = (ms_cfg or {}).get("render_budget") or {}
    return bool((csb or {}).get("preview_first") or (ms_cfg or {}).get("preview_first") or rb.get("auto_degrade"))


def _ms():
    try:
        with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def write_production(proj, key, value):
    """Gộp `key: value` vào projects/<slug>/production.json (dùng chung với F3)."""
    p = os.path.join(proj, "production.json")
    data = {}
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as fh:
                data = json.load(fh) or {}
        except (OSError, ValueError):
            data = {}
    data[key] = value
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    return p
