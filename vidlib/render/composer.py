"""Dựng từng khung hình của bản ghép: nguồn → camera ảo → transition → text_fx → chip nguồn → phụ đề → cầu nối vòng → LUT.

Tách khỏi `compose.render` ở PHẦN U2 để cùng một phép dựng khung dùng cho cả hai đường: ghép cả video một lượt
(`compose.render`) và ghép theo đoạn có cache (`shotcomp.py`). `frames(k, lo, hi)` cho ra khung bất kỳ của đoạn k mà không
phải đi qua các đoạn trước; phần nào có trạng thái theo thời gian (bám vật của text_fx, vị trí phụ đề) được chạy mồi.
"""
import os



from .. import codeshot, outro, partzoom, vcam
from ..common import FPS, channel
from . import compose as C
from . import grade_lut

NO_BLEND = ("cut", "match", None)


def head_window(kind):
    """Số khung đầu shot mà transition vào còn tác dụng."""
    if kind in NO_BLEND:
        return 0
    tc = channel()["transitions"]
    fixed = {"iris_match": C.IRIS_IN_FRAMES, "whip_match": C.WHIP_MATCH_FRAMES, "tape_stop": C.TAPE_STOP_FRAMES,
             "zoom_through": partzoom.IN_FRAMES, "flash": tc["flash_frames"] + tc["flash_decay_frames"],
             "whip": int(tc["whip_frames"]), "glitch": int(tc["glitch_frames"]),
             "fade": min(4, tc["max_crossfade_frames"]), "dip": min(4, tc["max_crossfade_frames"]),
             "morph_cut": max(4, int(tc.get("morph_frames", 8)))}
    return fixed.get(kind, 12)                                 # whip_long / light_leak và kind lạ: trần chung


def tail_window(next_kind, n):
    """Số khung cuối shot mà transition kế tiếp đã bắt đầu."""
    return {"zoom_through": min(partzoom.OUT_FRAMES, max(2, n // 2)), "iris_match": min(C.IRIS_OUT_FRAMES, max(1, n // 2)),
            "whip_match": min(C.WHIP_OUT_FRAMES, max(1, n // 3))}.get(next_kind, 0)


class Seg:
    """Mọi thứ cần để dựng một đoạn của timeline, tính một lần ở tiến trình chính (gửi được sang tiến trình con)."""

    __slots__ = ("k", "seg", "sid", "n", "shot", "kind", "src", "cam", "trans", "next_trans", "zt_in", "zt_out", "skip_in",
                 "skip_out", "bridge", "loop", "is_outro", "head", "tail", "end")


def _source_spec(proj, shot, seg, trims, ingested):
    if codeshot.is_3d(shot):
        return "code3d", ("frames", codeshot.frames_dir(proj, shot["id"]))
    if codeshot.is_board(shot):
        return "board", ("frames", codeshot.board_frames_dir(proj, shot["id"]))
    vid = ingested(shot["id"])
    if vid and os.path.exists(vid) and shot["id"] in trims:
        tr = trims[shot["id"]]
        return "clip", ("clip", vid, tr["in"], tr["out"])
    img = os.path.join(proj, shot["start_frame"]["file"])
    if os.path.exists(img):
        return "image", ("image", img)
    return "placeholder", ("placeholder",)


class Composer:
    def __init__(self, proj, sb, tl, layer, trims, ingested, cams, captions=None, code_dir_of=None):
        from .. import facts  # noqa: PLC0415
        self.proj, self.sb, self.layer, self.captions = proj, sb, layer, captions
        self.media = code_dir_of or proj                       # nơi chứa khung đã vẽ (`dirty` lập kế hoạch ở bản sao)
        self.grade = grade_lut.enabled(sb)                     # Z3: storyboard > profile của look > motion_system
        self.cite = facts.CiteChip(sb)
        self.cite.subject_map = getattr(captions, "subject_map", None)     # story_film (S5): chip né vật cùng phụ đề
        self.outro_cfg = sb.get("outro") or {}
        self.first_clean = self.first_final = self.loop_aligned = None
        self.segs = self._plan(tl, trims, ingested, cams)

    # ------------------------------------------------------------------------------------------------ kế hoạch
    def _plan(self, tl, trims, ingested, cams):
        sb, proj, segs = self.sb, self.proj, tl["segments"]
        shots = {s["id"]: s for s in sb["shots"]}
        spine_ids = C.spine_shot_ids(proj, sb)
        style = sb.get("style_resolved") or sb.get("style")
        oc = self.outro_cfg
        seamless = bool(tl.get("seamless_loop")) or oc.get("mode") == "loop" or (
            oc.get("enabled") is False and bool(oc.get("loop")))
        bridge = int(tl.get("loop_bridge_frames") or oc.get("bridge_frames") or 8) if seamless else 0
        media = self.media
        outro_dir = codeshot.frames_dir(media, "OUTRO")
        out, prev, prev_eng = [], None, None
        for k, seg in enumerate(segs):
            s = Seg()
            s.k, s.seg, s.sid, s.n = k, seg, seg["sid"], seg["n"]
            s.shot, s.is_outro = shots.get(s.sid), s.sid == "OUTRO"
            s.cam = cams.get(s.sid) if cams else None
            if s.is_outro:
                has = os.path.exists(os.path.join(outro_dir, f"f{s.n - 1:04d}.jpg"))
                s.kind, s.src = ("outro_code", ("frames", outro_dir)) if has else ("outro", ("outro",))
            else:
                s.kind, s.src = _source_spec(media, s.shot, seg, trims, ingested)
            eng = codeshot.engine_of(s.shot, style) if (s.shot and codeshot.is_3d(s.shot)) else None
            # đổi engine 2D html ↔ 3D three.js: 'dip' cho cut/whip, giữ nguyên các Agency Transitions
            cross = bool(prev_eng and eng and {prev_eng, eng} == {"html", "three"})
            s.trans = "dip" if (cross and seg["transition"] in ("cut", "whip")) else seg["transition"]
            nxt = segs[k + 1] if k + 1 < len(segs) else None
            s.next_trans = nxt["transition"] if nxt else None
            s.zt_in = partzoom.target(media, shots.get(prev), s.shot) if s.trans == "zoom_through" else None
            s.zt_out = (partzoom.target(media, s.shot, shots.get(nxt["sid"]))
                        if s.next_trans == "zoom_through" else None)
            # cú máy liền: không chồng transition thường, nhưng vẫn giữ các Agency Transitions chủ đích
            s.skip_in = bool(s.sid in spine_ids and prev in spine_ids and s.trans not in C.AGENCY_TRANSITIONS)
            s.skip_out = bool(nxt and s.sid in spine_ids and nxt["sid"] in spine_ids
                              and s.next_trans not in C.AGENCY_TRANSITIONS)
            s.loop = 5 if (s.kind == "outro_code" and oc.get("loop", True)) else 0
            s.bridge = max(1, min(bridge, max(1, s.n // 2))) if (
                bridge > 0 and nxt is None and not s.is_outro) else 0
            s.head = 0 if s.skip_in else min(s.n, head_window(s.trans))
            s.tail = 0 if (s.skip_out or nxt is None) else min(s.n - s.head, tail_window(s.next_trans, s.n))
            s.end = min(s.n - s.head, s.bridge or s.loop)
            out.append(s)
            prev, prev_eng = s.sid, eng
        return out

    # -------------------------------------------------------------------------------------------------- nguồn
    def open(self, s):
        """→ (đọc khung i, đóng)."""
        what = s.src[0]
        if what == "outro":
            return outro.shorts_drawer(self.sb, s.n, self.first_clean), lambda: None
        src = (C.EngineSource(s.src[1], s.n) if what == "frames" else
               C.ClipSource(s.src[1], s.src[2], s.src[3], s.n) if what == "clip" else
               C.ImageSource(s.src[1], s.n) if what == "image" else C.Placeholder(s.shot, s.n))
        if s.kind in ("clip", "image", "placeholder") and s.cam is not None:
            return lambda i: vcam.apply(src.frame(i), *s.cam.frame(i)), src.close
        return src.frame, src.close

    def last_clean(self, k):
        """Khung sạch cuối của đoạn k (nền cho transition của đoạn sau)."""
        get, close = self.open(self.segs[k])
        try:
            return get(self.segs[k].n - 1)
        finally:
            close()

    def prime(self):
        """Khung 0 của video: nền cho cầu nối vòng lặp và thẻ kết."""
        if self.first_clean is None:
            for _ in self.frames(0, 0, 1):
                pass

    # -------------------------------------------------------------------------------------------------- khung
    def caption_warm(self, s, lo):
        """Phụ đề né nền theo ẢNH nhớ vị trí từ khung đầu cụm chữ → muốn vào giữa cụm phải chạy từ khung đó."""
        c = getattr(self.captions, "inner_captions", self.captions)
        if c is None or lo == 0 or not getattr(c, "chunks", None):
            return lo
        if c.preset == "punch_center" or not c.smart_nudge or c.subject_map:
            return lo
        t0 = s.seg["start_f"] / FPS
        _, ch = c._active_chunk_with_idx(t0 + lo / FPS)
        return lo if ch is None else min(lo, max(0, int((ch["start"] - t0) * FPS)))

    def _has_events(self, s):
        return bool(self.layer.by_shot.get(s.sid)) if s.shot else False

    def frames(self, k, lo, hi, prev=None):
        """Sinh (i, khung sạch, khung hoàn chỉnh) cho i ∈ [lo, hi) của đoạn k."""
        s = self.segs[k]
        warm = self.caption_warm(s, lo)
        events = self._has_events(s)
        start = 0 if (events and lo) else warm
        if prev is None and k and warm < s.head:
            prev = self.last_clean(k - 1)
        if s.bridge or s.loop or s.kind == "outro":
            if k:
                self.prime()
        self.layer.cur = None                                  # bám vật bắt đầu lại từ khung `start`
        get, close = self.open(s)
        try:
            for i in range(start, hi):
                clean = get(i)
                if i == lo and lo and events:                  # bỏ mẫu QA thu trong lúc chạy mồi
                    for e in self.layer.by_shot[s.sid]:
                        e.qa = {q: [] for q in e.qa}
                if i < warm:
                    self.layer.draw(clean.copy(), clean, s.seg, s.shot, s.seg["start_f"] + i, (s.seg["start_f"] + i) / FPS)
                    continue
                img = self._frame(s, i, clean, prev)
                if i >= lo:
                    yield i, clean, img
        finally:
            close()

    def _frame(self, s, i, clean, prev):
        fa = s.seg["start_f"] + i
        t = fa / FPS
        img = clean
        if not s.skip_in:
            img = C.apply_transition_in(img, prev, s.trans, i, s.zt_in)
        if s.next_trans and not s.skip_out:
            img = C.apply_transition_out(img, s.next_trans, i, s.n, s.zt_out)
        if not s.is_outro:
            img = self.layer.draw(img.copy() if img is clean else img, clean, s.seg, s.shot, fa, t)
            # vòng 21: chip nguồn "Source: …" (sổ dữ kiện); story_film: né vật theo dải phụ đề
            img = self.cite.draw(img, s.shot, i, s.n, t0=s.seg["start_f"] / FPS)
            if self.captions is not None:
                img = self.captions.draw(img, t, shot=s.shot)
        if s.k == 0 and i == 0:
            self.first_clean, self.first_final = clean.copy(), img.copy()
        if s.bridge and i >= s.n - s.bridge:
            if self.loop_aligned is None:                      # quyết một lần ở frame đầu cầu nối, không đổi giữa chừng
                self.loop_aligned = C.loop_alignment(clean, self.first_clean) >= C.LOOP_BLEND_MIN
            img = C.apply_loop_bridge(img, self.first_final, (i - (s.n - s.bridge) + 1) / (s.bridge + 1), self.loop_aligned)
        elif s.loop and i >= s.n - s.loop:
            img = C._whip_to(img, self.first_clean, (i - (s.n - s.loop) + 1) / (s.loop + 1))
        return img

    def graded(self, s, img):
        """PHẦN Z3: LUT 3D chung của kênh + dither chống banding (dither đứng yên theo không gian)."""
        if not self.grade:
            return img
        day = bool(self.sb.get("film_day_look") or s.seg.get("segment_look") == "film_day")
        return grade_lut.apply_lut_image(img, mode="film_day" if day else "night_stage", dither=True)


def thumb(img):
    return img.resize((270, 480))


