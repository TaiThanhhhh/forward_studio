"""Pipeline stage group: flow."""
import os
import sys

from ... import audio as audiolib
from ... import (codeshot, fakes, ingest, linter, mix, motion, page, qa)
from ... import storyboard as sbm
from ...common import (FPS, ROOT, channel, load_json, save_json)
from ..helpers import Stop, _fp, open_file


class FlowStages:
    def scan(self):
        extra = [self.p("clips", "_dryrun")] if self.dry else []
        self.rows = ingest.scan(self.proj, self.csb, extra)
        self.clip_map = ingest.as_dict(self.rows)

    def s_page(self, quiet=False):
        self.scan()
        self.seed_from_code()
        has_flow = any(s.get("mode_resolved") != "code" for s in self.csb["shots"])
        if has_flow or self.only == "page":
            real = {k: v for k, v in self.clip_map.items() if "_dryrun" not in v}  # clip giả không tính là "đã xong"
            out = page.build(self.csb, self.proj, self.issues, real)
            if not quiet:
                self.head("page", os.path.relpath(out, ROOT))
        elif not quiet:
            self.head("page", "bỏ qua scripts.html (100% shot code, không cần Flow)")
        if linter.errors(self.issues):
            raise Stop("lint_failed", "Linter còn lỗi — sửa storyboard.json (trường do người viết) rồi chạy lại.")

    def seed_from_code(self):
        """Shot Flow nối liền với shot code: ảnh Start = frame CUỐI của shot code trước, ảnh End = frame ĐẦU của shot
        code sau (end_frame.seed_from). Hai đường dựng tham chiếu lẫn nhau, không chạy song song mỗi bên một kiểu."""
        shots = {s["id"]: s for s in self.csb["shots"]}
        for s in self.csb["shots"]:
            if s.get("mode_resolved") == "code":
                continue
            for which, pos in (("start_frame", "last"), ("end_frame", "first")):
                src = (s.get(which) or {}).get("seed_from")
                if not src or src not in shots or not codeshot.is_3d(shots[src]):
                    continue
                n = int(round(shots[src]["target_sec"] * FPS))
                dst = self.p(s[which]["file"])
                job = codeshot.job_for(self.proj, self.csb, shots[src], n, self.sb["style_resolved"])
                key = f"{codeshot.coderender.job_hash(load_json(job))}:{pos}"
                seeds = load_json(os.path.join(self.work, "seeds.json"), {})
                if os.path.exists(dst) and seeds.get(f"{s['id']}:{which}") == key:
                    continue
                codeshot.export_frame(self.proj, src, n - 1 if pos == "last" else 0, dst)
                seeds[f"{s['id']}:{which}"] = key
                save_json(os.path.join(self.work, "seeds.json"), seeds)
                self.log(f"  ✔ {which.replace('_frame', '')} {s['id']} = frame {pos} của shot code {src} → "
                         f"{s[which]['file']}")

    def make_dry_data(self):
        d = self.p("clips", "_dryrun")
        missing = [s for s in self.csb["shots"] if s.get("mode_resolved") != "code" and s["id"] not in self.clip_map]
        for k, s in enumerate(missing):
            path = os.path.join(d, f"{s['id']}.mp4")
            if os.path.exists(path):
                continue
            g = float(s["gen_sec"])
            kw = dict(duration=g, head_sec=0.3 + 0.1 * (k % 4), decel_sec=0.6 + 0.1 * (k % 3),
                      hold_sec=0.15 + 0.05 * (k % 3),
                      label=f"{s['id']} · CLIP GIẢ", seed=k)
            if s["id"] == "C04" or (k == 3 and g >= 5):
                kw["cut_at"] = g * 0.82  # một scene cut giữa clip để kiểm tra
            fakes.make_clip(path, **kw)
        if missing:
            self.log(f"  · dry-run: sinh {len(missing)} clip giả (có đầu tĩnh, đuôi giảm tốc, audio rác) → clips/_dryrun/")
        if not audiolib.music_file(self.proj) and not mix.cfg()["music"].get("synth_if_missing"):
            fakes.make_music(self.p("audio", "music.wav"), seconds=70, bpm=120)
            self.log("  · dry-run: sinh nhạc giả 120 BPM → audio/music.wav")
        with open(self.p("work", "DRYRUN"), "w", encoding="utf-8") as f:
            f.write("Dữ liệu trong clips/_dryrun (và audio/vo.wav nếu có) là GIẢ.\n")
        self.scan()

    def s_clips(self):
        if self.dry:
            self.make_dry_data()
        flow = [s["id"] for s in self.csb["shots"] if s.get("mode_resolved") != "code"]
        have = [sid for sid in flow if sid in self.clip_map]
        if ingest.needs_confirm(self.rows):
            self.log("  Map clip theo thời gian tải về:\n" + ingest.table(self.rows))
            ok = self.yes or self.dry
            if not ok and sys.stdin and sys.stdin.isatty():
                try:
                    ok = input("  Đúng chưa? (Y/n): ").strip().lower() in ("", "y", "yes", "c", "co", "có")
                except (EOFError, OSError):
                    ok = False
            if not ok:
                raise Stop("confirm_map", "Xác nhận bảng map ở trên: chạy lại với --yes nếu đúng, hoặc đổi tên file thành "
                                          "C01.mp4… / sửa clips/_map.json.")
            ingest.save_map(self.proj, self.rows)
        missing = [sid for sid in flow if sid not in self.clip_map]
        if missing:
            self.s_ingest()
            self.s_trim()
            self.s_page(quiet=True)
            ing = [i for i in self.csb.get("ingredients", []) if not os.path.exists(self.p(i["file"]))]
            msg = [f"⏸ CHỜ CLIP TỪ FLOW — đã có {len(have)}/{len(flow)} clip (shot code không cần Flow)",
                   f"  1. Mở scripts.html: {self.p('scripts.html')}",
                   "     Làm từng cảnh theo thứ tự ① ảnh Start → ② ảnh End → ③ video → ④ lưu clip (phím J/K, C)."]
            if ing:
                msg.append("  2. Tạo trước ảnh ref (Ingredients): " + ", ".join(i["file"] for i in ing))
            msg += [f"  3. Thả clip vào {self.p('clips')} (tên C01.mp4… hoặc để nguyên tên Flow).",
                    f"  4. Chạy lại: /video {self.slug}   (hoặc: python studio.py video {self.slug})",
                    f"  Còn thiếu: {', '.join(missing)}"]
            if not self.no_open:
                open_file(self.p("scripts.html"))
            raise Stop("waiting_clips", "\n".join(msg))
        self.head("clips", f"đủ {len(flow)}/{len(flow)} clip Flow" + (f" · {len(self.csb['shots']) - len(flow)} shot code"
                                                                      if len(flow) < len(self.csb["shots"]) else ""))

    def s_ingest(self):
        rep = ingest.ingest(self.proj, self.rows, lambda m: self.log(m))
        self.ingest_report = {sid: rep[sid] for sid in rep if sid in self.clip_map}

    def s_trim(self):
        cache_dir = os.path.join(self.work, "analysis")
        analyses = {}
        for sid in self.clip_map:
            vid = self.ingested(sid)
            if not vid:
                continue
            cp = os.path.join(cache_dir, f"{sid}.json")
            key = f"{os.path.getmtime(vid):.0f}:{_fp(channel()['trim'])}"
            cached = load_json(cp, {})
            if cached.get("_key") == key and not self.forced("trim"):
                analyses[sid] = cached
                continue
            a = motion.analyze(vid)
            a["_key"] = key
            save_json(cp, a)
            analyses[sid] = a
        self.analyses = analyses
        self.trims = motion.plan_trims(self.proj, self.csb, analyses, os.path.join(self.work, "trim.json"))
        os.makedirs(self.p("qa", "trim"), exist_ok=True)
        for sid, tr in self.trims.items():
            qa.trim_plot(sid, analyses[sid], tr, self.p("qa", "trim", f"{sid}.png"))
            if tr["short"]:
                self.notes.append(f"{sid}: vùng chuyển động sạch ngắn hơn cần ({tr['out'] - tr['in']:.2f}s nguồn cho "
                                  f"{sbm.shot(self.csb, sid)['target_sec']}s) → sẽ hơi chậm lại.")
        made = motion.seed_frames(self.proj, self.csb, self.trims, lambda sid: ingest.ingested(self.proj, sid))
        for sid, src, t in made:
            self.log(f"  ✔ ảnh Start {sid} = frame {t:.2f}s của {src} (trước vùng giảm tốc)")
        if self.trims:
            self.head("trim", f"{len(self.trims)} clip · đồ thị qa/trim/")
