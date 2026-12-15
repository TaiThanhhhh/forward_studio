"""Pipeline stage group: preview."""
import os
import subprocess

from ... import (boardplan, boardqa, codeshot, qa, render, textfx, vcam)
from ...common import (FPS, ROOT, load_json, save_json)
from ..helpers import Stop, _board_src_fp, _fp


class PreviewStages:
    def s_animatic(self):
        """Vòng 28 (WP-5a): dựng nháp animatic toàn video ở 1/3 độ phân giải (360×640, vật liệu phẳng, không hậu kỳ,
        có VO + phụ đề) + tờ tiếp xúc 3×4 để duyệt nhịp trước khi dựng bản thật (≤ 2 phút cho 60 s)."""
        from PIL import Image, ImageDraw  # noqa: PLC0415

        from engines import adapter  # noqa: PLC0415
        from ... import autocaptions, encode as enc  # noqa: PLC0415
        from ...common import ffbin, replace_retry  # noqa: PLC0415

        aw, ah = 360, 640
        out_mp4 = self.p("out", "animatic.mp4")
        sheet_jpg = self.p("qa", "animatic_sheet.jpg")
        os.makedirs(self.p("out"), exist_ok=True)
        os.makedirs(self.p("qa"), exist_ok=True)
        anim_dir = os.path.join(self.work, "animatic")
        os.makedirs(anim_dir, exist_ok=True)

        # Dựng 1 khung giữa mỗi shot ở 360×640 (three bật animatic=True: vật liệu phẳng, không post/DOF)
        clips = []
        sheet_frames = []
        for idx, seg in enumerate(self.tl["segments"]):
            sid = seg["sid"]
            dur = max(0.2, seg["n"] / float(FPS))
            img_p = os.path.join(anim_dir, f"{idx:02d}_{sid}.jpg")
            if sid in self.code_jobs:
                j = dict(load_json(self.code_jobs[sid], {}))
                eng = j.get("engine") or "three"
                j["width"], j["height"] = aw, ah
                if eng == "three":
                    j["animatic"] = True
                ajp = os.path.join(anim_dir, f"{sid}_job.json")
                save_json(ajp, j)
                fdir = os.path.join(anim_dir, f"f_{sid}")
                mid_f = max(0, seg["n"] // 2)
                adapter.get(eng).render(ajp, fdir, frames=[mid_f], log=lambda _m: None, workers=1)
                src_f = os.path.join(fdir, f"f{mid_f:04d}.jpg")
                im = Image.open(src_f).convert("RGB").resize((aw, ah), Image.LANCZOS) if os.path.exists(src_f) else \
                    Image.new("RGB", (aw, ah), (14, 16, 22))
            else:
                im = Image.new("RGB", (aw, ah), (16, 18, 26))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, aw, 28], fill=(8, 10, 14))
            d.text((8, 7), f"{sid} · {dur:.1f}s", fill=(242, 163, 58))
            im.save(img_p, quality=88)
            sheet_frames.append((im, f"{sid} {dur:.1f}s"))
            clips.append((img_p, dur))

        # Ghép tờ tiếp xúc 3×4 (tối đa 12 ô)
        grid_n = min(12, len(sheet_frames))
        cols, rows = 4, max(1, (grid_n + 3) // 4)
        sheet = Image.new("RGB", (aw * cols, ah * rows), (6, 8, 12))
        for k in range(grid_n):
            sheet.paste(sheet_frames[k][0], ((k % cols) * aw, (k // cols) * ah))
        sheet.save(sheet_jpg, quality=90)

        # Nối animatic MP4 bằng ffmpeg concat + audio mix.wav + phụ đề burn-in nếu có
        lst = os.path.join(anim_dir, "list.txt")
        with open(lst, "w", encoding="utf-8", newline="\n") as fh:
            for p_img, dur in clips:
                fh.write(f"file '{os.path.abspath(p_img).replace(chr(92), '/')}'\n")
                fh.write(f"duration {dur:.3f}\n")
            if clips:
                fh.write(f"file '{os.path.abspath(clips[-1][0]).replace(chr(92), '/')}'\n")
        mix_wav = os.path.join(self.work, "mix.wav")
        tmp_mp4 = out_mp4 + ".part.mp4"
        cmd = [ffbin("ffmpeg"), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst]
        if os.path.exists(mix_wav):
            cmd += ["-i", mix_wav, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd += ["-vf", f"fps={FPS},format=yuv420p", *enc.video_args("intermediate", FPS, 24), *enc.mux_args(), tmp_mp4]
        subprocess.run(cmd, check=True, timeout=120)
        replace_retry(tmp_mp4, out_mp4)
        _ = autocaptions  # giữ import sẵn khi mở rộng burn-in
        self.head("animatic", f"{os.path.relpath(out_mp4, ROOT)} · {os.path.relpath(sheet_jpg, ROOT)} ({len(clips)} shot)")
        raise Stop("animatic_check", f"⏸ ANIMATIC XONG ({len(clips)} shot, 1/3 res) — xem {out_mp4} và {sheet_jpg}.\n"
                                     "  Đạt nhịp → chạy lại không có --animatic để dựng thật.")

    def s_sample(self):
        """Vòng 28 (WP-5b): dựng mẫu shot hook có tiếng (≤ 6 s) + tờ tiếp xúc 3×4 của cả storyboard rồi dừng duyệt
        (exit 14 `sample_check`). Không phá luồng `--look-ok` hiện có."""
        from PIL import Image, ImageDraw  # noqa: PLC0415

        from ... import autocaptions, encode as enc  # noqa: PLC0415
        from ...common import ffbin, replace_retry  # noqa: PLC0415

        os.makedirs(self.p("out"), exist_ok=True)
        os.makedirs(self.p("qa"), exist_ok=True)
        hook_seg = next((s for s in self.tl["segments"] if s["sid"] != "OUTRO"), None)
        if not hook_seg:
            raise Stop("sample_check", "Không có shot hook để dựng mẫu.")
        sid = hook_seg["sid"]
        n_hook = min(int(hook_seg["n"]), int(round(6.0 * FPS)))
        if sid in self.code_jobs:
            codeshot.render_shot(self.proj, sid, frames=list(range(n_hook)), log=self.log)
        # Render 1 frame giữa mỗi shot để ghép tờ tiếp xúc 3×4
        sheet_frames = []
        for seg in [s for s in self.tl["segments"] if s["sid"] != "OUTRO"][:12]:
            s_id = seg["sid"]
            mid = seg["n"] // 2
            if s_id in self.code_jobs:
                codeshot.render_stills(self.proj, s_id, [mid])
                fp = os.path.join(codeshot.frames_dir(self.proj, s_id), f"f{mid:04d}.jpg")
                im = Image.open(fp).convert("RGB").resize((270, 480), Image.LANCZOS) if os.path.exists(fp) else \
                    Image.new("RGB", (270, 480), (14, 16, 22))
            else:
                im = Image.new("RGB", (270, 480), (14, 16, 22))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 270, 26], fill=(8, 10, 14))
            d.text((8, 6), f"{s_id} ({seg['n'] / FPS:.1f}s)", fill=(242, 163, 58))
            sheet_frames.append(im)
        sheet_jpg = self.p("qa", "sample_sheet_3x4.jpg")
        grid = Image.new("RGB", (270 * 4, 480 * 3), (6, 8, 12))
        for k, im in enumerate(sheet_frames[:12]):
            grid.paste(im, ((k % 4) * 270, (k // 4) * 480))
        grid.save(sheet_jpg, quality=92)

        sample_mp4 = self.p("out", "sample_hook.mp4")
        tmp_mp4 = sample_mp4 + ".part.mp4"
        mix_wav = os.path.join(self.work, "mix.wav")
        fdir = codeshot.frames_dir(self.proj, sid) if sid in self.code_jobs else None
        if fdir and os.path.exists(os.path.join(fdir, "f0000.jpg")):
            cmd = [ffbin("ffmpeg"), "-y", "-v", "error", "-framerate", str(FPS), "-start_number", "0",
                   "-i", os.path.join(fdir, "f%04d.jpg")]
        else:
            cmd = [ffbin("ffmpeg"), "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:r={FPS}"]
        if os.path.exists(mix_wav):
            cmd += ["-i", mix_wav, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-frames:v", str(n_hook), "-t", f"{n_hook / FPS:.3f}", "-vf", enc.JPEG_TO_YUV,
                *enc.video_args("final", FPS), *enc.mux_args(), tmp_mp4]
        subprocess.run(cmd, check=True, timeout=180)
        replace_retry(tmp_mp4, sample_mp4)
        _ = autocaptions
        rel_s, rel_g = os.path.relpath(sample_mp4, ROOT), os.path.relpath(sheet_jpg, ROOT)
        self.head("sample", f"{rel_s} ({n_hook / FPS:.1f}s) · {rel_g}")
        raise Stop("sample_check", f"⏸ SAMPLE HOOK XONG — xem {sample_mp4} và tờ 3×4 {sheet_jpg}.\n"
                                   "  Đạt → chạy lại bỏ --sample để dựng cả video.")

    def s_look(self):
        """Contact sheet stills (giữa mỗi shot + 2 phía mỗi điểm cắt) TRƯỚC khi render đầy đủ — để tự xem lại."""
        sheet = self.p("qa", "look", "sheet.jpg")
        fp = self.render_inputs_fp()
        for sid in self.code_jobs:   # shot code: chỉ render frame cần cho sheet
            seg = next(s for s in self.tl["segments"] if s["sid"] == sid)
            codeshot.render_stills(self.proj, sid, [0, seg["n"] // 2, seg["n"] - 1])
        if self.spine():
            return self.look_board(sheet, fp)
        if self.board:
            self.board_shot_frames(stills=True)
        stills_at = {}
        for k, seg in enumerate(self.tl["segments"]):
            stills_at[seg["start_f"]] = f"{seg['sid']} ▸đầu"
            stills_at[seg["start_f"] + seg["n"] // 2] = f"{seg['sid']} giữa"
            if k + 1 < len(self.tl["segments"]):
                stills_at[seg["start_f"] + seg["n"] - 1] = f"{seg['sid']} cuối◂"
        self.cams = vcam.plan(self.tl, self.csb, [(x["t"], x["name"]) for x in self.mix["sfx"]], self.directions())
        layer = textfx.Layer(self.csb, textfx.build_events(self.csb, self.tl, self.vo, getattr(self, "analyses", {}),
                                                           self.trims, self.sb["style_resolved"]))
        from ... import autocaptions  # noqa: PLC0415

        cap_preset = getattr(self, "cap_preset", None) or autocaptions.resolve_preset(
            self.csb, self.want_captions, self.sb["style_resolved"]
        )
        cap_layer = (autocaptions.Layer(self.vo, cap_preset, self.sb["style_resolved"], sb=self.csb)
                     if cap_preset != "off" else None)
        from ...render import hud as _hud  # noqa: PLC0415
        cap_layer = _hud.with_chapter_pill(cap_layer, self.csb, self.tl)   # C4: pill chương cho shot không phải html
        items = render.look_stills(self.proj, self.csb, self.tl, layer, self.trims, self.ingested, self.cams,
                                   stills_at, captions=cap_layer)
        render.sheet(items, sheet, cols=6)
        self.look_metrics = qa.look_metrics(self.proj, self.csb, self.tl, items)
        save_json(os.path.join(self.work, "look.json"), self.look_metrics)
        self.head("look", f"{os.path.relpath(sheet, ROOT)} · {len(items)} still · " + qa.look_summary(self.look_metrics))
        if self.state.get("look") != fp and not (self.look_ok or self.dry or self.yes):
            self.state["look_pending"] = fp
            save_json(self.state_path, self.state)
            raise Stop("look_check", f"Xem contact sheet trước khi render đầy đủ: {sheet}\n"
                                     f"  Đạt → chạy lại với --look-ok · Sai → sửa storyboard/cảnh code rồi chạy lại.")
        self.mark("look", fp)

    def look_board(self, sheet, fp):
        """board_spine: still ở đầu/giữa/cuối mỗi beat + đúng lúc mỗi dấu đỏ/nhãn vừa hiện (kiểm lệch từ khoá)."""
        from PIL import Image  # noqa: PLC0415

        from engines.board import color as bcol  # noqa: PLC0415
        from engines.board.scene import Scene  # noqa: PLC0415
        boardplan.media_sources(self.proj, self.csb, self.tl, self.trims, self.ingested, extract=True, log=self.log)
        at = {}
        for seg in self.tl["segments"]:
            at.setdefault(seg["start_f"] + 3, f"{seg['sid']} ▸đầu")
            at.setdefault(seg["start_f"] + seg["n"] // 2, f"{seg['sid']} giữa")
            at.setdefault(seg["start_f"] + seg["n"] - 2, f"{seg['sid']} cuối◂")
        for m in self.board["qa"]["marks"]:
            at[m["onset_f"] + 7] = f"{m['sid']} {m['what'][:18]}"
        sc = Scene(self.board)
        items = []
        os.makedirs(self.p("qa", "look", "board"), exist_ok=True)
        for fa in sorted(at):
            fa = min(fa, self.tl["frames"] - 1)
            im = Image.fromarray(bcol.to_rgb(sc.frame(fa)))
            im.save(self.p("qa", "look", "board", f"f{fa:05d}.jpg"), quality=90)
            sid = next((s["sid"] for s in self.tl["segments"] if s["start_f"] <= fa < s["start_f"] + s["n"]), "")
            items.append((f"{at[fa]} {fa / FPS:.1f}s", im, sid, "board"))
        render.sheet(items, sheet, cols=6)
        q = boardqa.run(self.board, sc.frame, self.p("qa", "board"))  # QA trên frame engine, TRƯỚC render đầy đủ
        save_json(os.path.join(self.work, "board_qa_look.json"), q)
        self.look_metrics = {"rows": [], "board": True, "marks": self.board["qa"]["marks"]}
        save_json(os.path.join(self.work, "look.json"), self.look_metrics)
        self.head("look", f"{os.path.relpath(sheet, ROOT)} · {len(items)} still board")
        for k, (v, ok) in boardqa.summary_checks(q).items():
            self.log(f"  {'✔' if ok else '✖'} {k}: {v}")
        if self.state.get("look") != fp and not (self.look_ok or self.dry or self.yes):
            self.state["look_pending"] = fp
            save_json(self.state_path, self.state)
            raise Stop("look_check", f"Xem contact sheet trước khi render đầy đủ: {sheet}\n"
                                     "  Đạt → chạy lại với --look-ok · Sai → sửa storyboard (beat_recipe/board) "
                                     "rồi chạy lại.")
        self.mark("look", fp)

    def board_shot_frames(self, stills=False):
        """assembly `cuts`: shot board thuần render thành frame riêng (work/board/frames/<sid>/) như shot code."""
        import cv2  # noqa: PLC0415

        from engines.board import render as brender  # noqa: PLC0415
        from engines.board.scene import Scene  # noqa: PLC0415
        sc = None
        for sid in self.board_ids():
            seg = next((s for s in self.tl["segments"] if s["sid"] == sid), None)
            if not seg:
                continue
            d = codeshot.board_frames_dir(self.proj, sid)
            key = self.board_key()
            if codeshot.have_all_dir(d, seg["n"]) and load_json(os.path.join(d, "_key.json"), {}).get("k") == key:
                continue
            if stills:
                os.makedirs(d, exist_ok=True)
                sc = sc or Scene(self.board)
                for j in (0, seg["n"] // 2, seg["n"] - 1):
                    cv2.imwrite(os.path.join(d, f"f{j:04d}.jpg"), sc.frame(seg["start_f"] + j))
                continue
            brender.frames(self.board_path, seg["start_f"], seg["start_f"] + seg["n"], d)
            save_json(os.path.join(d, "_key.json"), {"k": key})

    def board_key(self):
        return _fp(self.board, _board_src_fp())
