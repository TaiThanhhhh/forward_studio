"""STUDIO — pipeline short thí nghiệm "what happens if…" (kênh tiếng Anh, 2D nền đen) với Google Flow + engine code.

MỘT LỆNH:
  python studio.py video "<ý tưởng>"          tạo dự án → storyboard → scripts.html → (chờ clip) → final.mp4
  python studio.py video <slug>               chạy tiếp dự án (tự nhận biết stage)
  Flags: --dry-run  --from <stage>  --only <stage>  --model "<model Flow>"  --ai claude|gemini  --yes  --no-open
         --look-ok (đã xem contact sheet, render đầy đủ)  --tts-force (tạo lại giọng ElevenLabs)

Ý tưởng:
  python studio.py ideas "<chủ đề>"           10 ý tưởng (title/hook/twist/visual/True-Disputed-Hypothetical)
  python studio.py ideas <slug> --pick 3      tạo dự án cho ý tưởng 3 rồi chạy video   (--auto-pick: điểm cao nhất)

Giao diện web (không cần gõ lệnh):
  python studio.py ui [--port 8765] [--no-open]   mở http://127.0.0.1:8765 — tạo video, tải clip, duyệt look, xem QA

Khác:
  python studio.py review <slug>     chấm QA video out/final.mp4 bằng Gemini đa phương thức (cần GEMINI_API_KEY)
  python studio.py facts <slug>      sổ dữ kiện (claim · nguồn · hạng nguồn) + điểm SEO Shorts → qa/facts.md
  python studio.py keywords "<chủ đề>" [--check "<cụm>"]
                                     từ khoá THẬT từ gợi ý tìm kiếm YouTube (đuôi dài + câu hỏi) — không đoán lượng tìm
  python studio.py analytics [--days 28] | --auth
                                     báo cáo kênh từ YouTube Analytics (giữ chân, chỗ rời theo shot, nguồn view, từ khoá
                                     người ta tìm, so sánh series/vai trò/style) → reports/analytics-<ngày>.md
  python studio.py learn "<bài học>" [--category visual|pacing|script|2d|audio|qa] | --list
                                     ghi bài học vào cẩm nang nghề brand/DIRECTOR_SKILL.md (AI tự nhớ cho video sau)
  python studio.py upload-yt <slug> [--dry-run] [--privacy private|unlisted|public] [--title-idx 1|2|3] [--comment]
                                     [--schedule "DD/MM HH:MM"]   đăng YouTube Shorts kèm SEO + captions.srt + playlist
  python studio.py upload-yt --auth  đăng nhập + in tên kênh · --week projects/WEEK_….md --time 07:00 (hẹn giờ cả tuần)
  python studio.py status <slug>     trạng thái từng cảnh
  python studio.py dirty <slug>      shot nào phải làm lại và vì sao (chỉ xem, không dựng, không tạo giọng)
  python studio.py redo <slug> C05 [C07 …] [--frames 30-60] [--draft] [--keep-others]
                                     chỉ làm lại shot nêu tên rồi nối lại bản cuối; --draft: nháp nửa độ phân giải
  python studio.py shot <slug> [C05 …] [--approve | --fix "lỗi" | --unpin]   trạng thái, duyệt, ghi lỗi từng shot
  python studio.py models            bảng capability Flow (config/flow-models.json)
  python studio.py stages            danh sách stage
  python studio.py styles            thư viện style + 3 video gần nhất (chống lặp)
  python studio.py narratives ["<chủ đề>"]   10 dạng kịch bản (đếm ngược, theo đồng hồ, myth vs fact…) + điểm hợp chủ đề
  python studio.py svg <file.svg> [--name n] [--role auto|ink|hot|cold|accent] [--license "…"]
                                     nhập icon SVG (SVGO) → assets/user/svg/<n>.json; dùng "icon": "svg:<n>"
  python studio.py assets [search <từ> [--svg] | fetch [svg] | sheet [gói…] | check]
                                     kho thư viện: mô hình 3D CC0 ("type": "model:<tên>") + icon SVG ("svg:<tên>")
  python studio.py sb check|import|patch|history|restore|preview <slug> …   sửa storyboard.json CÓ KIỂM (không mở
                                     file tay): dán JSON của AI, --set code.params.to=157, hoàn tác, xem trước 1 frame
  python studio.py ideas import <lô> <file|->   dán 10 ý tưởng (kiểm trước khi ghi ideas/<lô>/ideas.json)
  python studio.py charsheet [style] character test sheet → docs/charsheet_<style>.jpg
  python studio.py perf [frames]     benchmark engine three.js (s/frame theo số worker) → docs/PERF.md
  python studio.py perf board [board.json]   benchmark engine board (1/4/8/12 tiến trình) → docs/PERF.md
  python -m engines.board.render <board.json> insert <id> <out.mp4> [--sec 4]   đoạn phim câm đứng riêng

Lệnh cũ (wrapper mỏng gọi pipeline mới): new, prompts, preview, build, cover.
Trong Claude Code: /video "<ý tưởng>".
"""
import argparse
import os
import sys

if sys.platform == "win32":  # in tiếng Việt trên Windows
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:  # noqa: BLE001
            pass

from vidlib import pipeline  # noqa: E402
from vidlib.common import StudioError, ffbin  # noqa: E402

LEGACY = {  # lệnh cũ → tham số của `video`
    "new": [],
    "prompts": ["--only", "page"],
    "preview": ["--only", "preview"],
    "build": [],
    "cover": ["--only", "thumbnails"],
}


def video_parser(prog="video"):
    ap = argparse.ArgumentParser(prog=f"studio.py {prog}", description="Pipeline một lệnh")
    ap.add_argument("target", help="ý tưởng (dự án mới) hoặc slug dự án có sẵn")
    ap.add_argument("--from", dest="frm", metavar="STAGE", help="làm lại từ stage này")
    ap.add_argument("--only", metavar="STAGE", help="chỉ chạy stage này (vd thumbnail, page, preview, render)")
    ap.add_argument("--dry-run", action="store_true", help="dùng clip/lời đọc/nhạc GIẢ cho phần còn thiếu")
    ap.add_argument("--model", help='model video Flow, vd "Veo 3.1 Lite" (xem: studio.py models)')
    ap.add_argument("--ai", choices=["claude", "gemini"], help="nhờ API viết storyboard (cần API key)")
    ap.add_argument("--yes", action="store_true", help="tự xác nhận bảng map clip")
    ap.add_argument("--no-open", action="store_true", help="không tự mở scripts.html")
    ap.add_argument("--look-ok", action="store_true", help="đã xem contact sheet (look-check) → render đầy đủ")
    ap.add_argument("--tts-force", action="store_true", help="gọi lại ElevenLabs dù lời không đổi")
    ap.add_argument("--style", help="ép style cho video này (xem: studio.py styles); mặc định auto = theo chủ đề")
    ap.add_argument("--voice", help="ép giọng (tên như Brian, hoặc id ElevenLabs; xem: studio.py voices); mặc định auto")
    ap.add_argument("--accept-qa", action="store_true", help="duyệt tay video bị cổng QA chặn (ghi vào manifest)")
    ap.add_argument("--platforms", help="preset xuất (config/delivery.json): youtube_shorts,instagram_reels,tiktok,"
                                        "youtube_16x9 | all | default")
    ap.add_argument("--narrative", help="ép dạng kịch bản (countdown, timeline, myth_fact, versus…; xem: studio.py "
                                        "narratives); mặc định auto = xoay vòng theo chủ đề")
    ap.add_argument("--length", choices=["short", "long", "deep"],
                    help="độ dài video 9:16: short (24–36s mặc định), long (50–62s có lý do), hoặc deep (65–90s)")
    ap.add_argument("--animatic", action="store_true",
                    help="dựng bản nháp animatic toàn video 1/3 độ phân giải + VO + phụ đề rồi dừng duyệt nhịp (exit 13)")
    ap.add_argument("--sample", action="store_true",
                    help="dựng mẫu shot hook có tiếng (≤ 6 s) + tờ tiếp xúc 3×4 cả storyboard rồi dừng duyệt (exit 14)")
    ap.add_argument("--captions",
                    choices=["studio_clean", "capcut_pop", "capcut_pill", "capcut_box", "vox_highlight",
                             "punch_center", "off"],
                    help="phụ đề burn-in kiểu Studio/CapCut (studio_clean|capcut_pop|capcut_pill|capcut_box|"
                         "vox_highlight|punch_center|off)")
    fl = ap.add_mutually_exclusive_group()
    fl.add_argument("--flow", dest="flow", action="store_const", const=True,
                    help="hôm nay dùng clip Flow (chỉ chọn style có Flow)")
    fl.add_argument("--no-flow", dest="flow", action="store_const", const=False,
                    help="hôm nay KHÔNG dùng Flow (chỉ chọn style dựng toàn bộ bằng code)")
    ap.add_argument("--hook-variant", type=int, choices=[1, 2], default=None,
                    help="chọn biến thể hook 1 hoặc 2 trong storyboard.hook_variants (Spec 5.3)")
    ap.add_argument("--brief-output", action="store_true",
                    help="chỉ in tóm tắt gọn (ĐỎ/VÀNG/XANH, shot lỗi, đường dẫn ảnh)")
    return ap


def run_video(argv, prog="video"):
    a = video_parser(prog).parse_args(argv)
    r = pipeline.Run(a.target, frm=a.frm, only=a.only, dry=a.dry_run, model=a.model, ai=a.ai, yes=a.yes,
                     no_open=a.no_open or a.dry_run, look_ok=a.look_ok, tts_force=a.tts_force, style=a.style,
                     voice=a.voice, flow=a.flow, narrative=a.narrative, accept_qa=a.accept_qa, platforms=a.platforms,
                     captions=a.captions, length=a.length, animatic=a.animatic, sample=a.sample,
                     hook_variant=a.hook_variant, brief_output=a.brief_output)
    return r.run()


def run_review(argv):
    """python studio.py review <slug> [--model gemini-4-hydrogen] — chấm video out/final.mp4 bằng Gemini đa phương thức."""
    from vidlib import aireview  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py review")
    ap.add_argument("target", help="slug dự án đã có out/final.mp4")
    ap.add_argument("--model", help="model Gemini (mặc định gemini-4-hydrogen)")
    a = ap.parse_args(argv)
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    res = aireview.review_video(proj, model=a.model)
    return 0 if res.get("verdict") != "REDO" else 12


def run_facts(argv):
    """python studio.py facts <slug> — sổ dữ kiện (claim · nguồn · hạng nguồn) + điểm SEO Shorts → qa/facts.md."""
    from vidlib import facts, seo  # noqa: PLC0415
    from vidlib import storyboard as sbm  # noqa: PLC0415
    from vidlib.common import ROOT, save_text  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py facts")
    ap.add_argument("target", help="slug dự án có storyboard.json")
    ap.add_argument("--brief-output", action="store_true", help="chỉ in 1 dòng tóm tắt")
    a = ap.parse_args(argv)
    proj, _, new = pipeline.project_for(a.target)
    if new or not os.path.exists(os.path.join(proj, "storyboard.json")):
        print(f"✖ Không có storyboard cho '{a.target}'.")
        return 1
    sb = sbm.load(proj)
    iss = facts.lint(sb, proj) + seo.lint(sb)
    out = os.path.join(proj, "qa", "facts.md")
    save_text(out, facts.report_md(sb, iss))
    sc, rows = seo.score(sb)
    errs = sum(1 for i in iss if i["level"] == "error")
    warns = sum(1 for i in iss if i["level"] == "warn")
    if a.brief_output:
        print(f"{a.target}: {errs} đỏ · {warns} vàng · SEO {sc}/100 · {os.path.relpath(out, ROOT)}")
        return 1 if errs else 0
    print(f"Sổ dữ kiện: {len(facts.claims(sb))} claim · {len(facts.sources(sb))} nguồn · "
          f"hạng nguồn {''.join(sorted(facts.tier(s) for s in facts.sources(sb))) or '—'} · SEO {sc}/100")
    for i in iss:
        print(f"  {'✖' if i['level'] == 'error' else '⚠' if i['level'] == 'warn' else '·'} [{i['where']}] {i['msg']}")
    print(f"→ {os.path.relpath(out, ROOT)}")
    return 1 if errs else 0


def run_policy(argv):
    """python studio.py policy [slug…|--all] — rủi ro chính sách YouTube (khung lặp, persona, metadata) → qa/policy.md."""
    from vidlib import motionplan, policy  # noqa: PLC0415
    from vidlib.common import PROJECTS, load_json, save_text  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py policy")
    ap.add_argument("targets", nargs="*", help="slug dự án (bỏ trống / --all = mọi dự án)")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--brief-output", action="store_true", help="chỉ in dòng tóm tắt, bỏ chi tiết cảnh báo")
    a = ap.parse_args(argv)
    slugs = a.targets if a.targets and not a.all else sorted(motionplan.projects(), key=lambda s: motionplan.birth(s) or 0)
    bad = 0
    for s in slugs:
        sb = load_json(os.path.join(PROJECTS, s, "storyboard.json"), None)
        if not sb:
            print(f"✖ {s}: không có storyboard")
            continue
        iss = policy.lint(sb, s)
        save_text(os.path.join(PROJECTS, s, "qa", "policy.md"), policy.report_md(sb, iss, s))
        rep = policy.repetition(sb, s)
        err = sum(i["level"] == "error" for i in iss)
        warn = sum(i["level"] == "warn" for i in iss)
        bad += bool(err)
        mark = '✖' if err else '⚠' if warn else '✓'
        print(f"{mark} {s[:52]:52s} lặp khung {int(rep['ratio'] * 100):3d}% · {err} lỗi · {warn} cảnh báo")
        if a.targets and not a.brief_output:
            for i in iss:
                lv = '✖' if i['level'] == 'error' else '⚠' if i['level'] == 'warn' else '·'
                print(f"    {lv} [{i['code']}] {i['msg']}")
    return 1 if bad else 0


def run_learn(argv):
    """python studio.py learn "<bài học>" [--category visual|pacing|script|2d|audio|qa] | --list"""
    from vidlib import director_skill  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py learn", description="Cập nhật cẩm nang nghề brand/DIRECTOR_SKILL.md")
    ap.add_argument("lesson", nargs="?", help="quy tắc / lỗi cần tránh cho các video sau")
    ap.add_argument("--category", choices=list(director_skill.VALID_CATEGORIES), default="visual")
    ap.add_argument("--list", action="store_true", help="xem các bài học đã lưu")
    a = ap.parse_args(argv)
    if a.list or not a.lesson:
        items = director_skill.list_lessons()
        print(f"Cẩm nang nghề ({director_skill.SKILL_PATH}) — {len(items)} bài học:")
        for it in items:
            print(f"  · {it}")
        return 0
    path, entry, added = director_skill.add_lesson(a.lesson, category=a.category)
    print(f"✔ Đã ghi vào {path}: {entry}" if added else f"· Bài học đã có sẵn trong {path}.")
    return 0


def run_tiktok_kit(argv):
    from vidlib import tiktok_kit  # noqa: PLC0415
    ap = argparse.ArgumentParser(
        prog="studio.py tiktok-kit",
        description="Chuẩn bị bộ tệp đăng TikTok không gọi API (copy/remux, caption, nhãn AI, lịch tuần)",
    )
    ap.add_argument("target", nargs="?", help="slug dự án cần đóng gói")
    ap.add_argument("--backlog", action="store_true", help="chọn hàng loạt video đã đăng YouTube chưa có kit TikTok")
    ap.add_argument("--limit", type=int, default=7, help="số video tối đa trong --backlog (mặc định 7)")
    ap.add_argument("--start", help="ngày bắt đầu lịch (DD/MM hoặc YYYY-MM-DD, mặc định ngày mai)")
    ap.add_argument("--time", default="19:00", help="giờ đăng gợi ý (mặc định 19:00)")
    ap.add_argument("--tz", default="+07:00", help="múi giờ (mặc định +07:00)")
    ap.add_argument("--per-day", type=int, default=1, help="số video/ngày (1–2, trần cứng 2)")
    ap.add_argument("--mark-posted", metavar="SLUG", help="đánh dấu đã đăng TikTok (ghi posted_at vào kit.json)")
    ap.add_argument("--dry-run", action="store_true", help="xem trước danh sách & lịch tuần, không ghi file")
    a = ap.parse_args(argv)
    if a.mark_posted:
        proj, _, new = pipeline.project_for(a.mark_posted)
        if new:
            print(f"✖ Không có dự án '{a.mark_posted}'.")
            return 1
        d = tiktok_kit.mark_posted(proj)
        print(f"✔ Đã ghi posted_at={d['posted_at']} vào out/tiktok/kit.json của '{a.mark_posted}'.")
        return 0
    if a.backlog:
        res = tiktok_kit.run_backlog(
            limit=a.limit, start=a.start, time_str=a.time, tz_str=a.tz,
            per_day=a.per_day, dry_run=a.dry_run,
        )
        print(f"✔ {'[DRY-RUN] ' if a.dry_run else ''}Chọn {len(res['accepted'])} video · chặn {len(res['blocked'])}.")
        if a.dry_run:
            print("\n" + res["markdown"])
        elif res["accepted"]:
            print(f"  Lịch tuần: {res['week_path']}")
        return 0
    if not a.target:
        ap.print_help()
        return 2
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    res = tiktok_kit.build_one(proj, dry_run=a.dry_run)
    if not res["ok"]:
        return 1
    print(f"✔ {'[DRY-RUN] ' if a.dry_run else ''}Đã chuẩn bị TikTok kit: {res['mp4']} · AI: {res['ai_label']}")
    return 0


def run_tiktok_api(cmd, argv):
    from vidlib import tiktok_api  # noqa: PLC0415
    from vidlib.core.common import StudioError  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog=f"studio.py {cmd}", description="Đăng TikTok qua Content Posting API (riêng tư)")
    if cmd == "tiktok-post":
        ap.add_argument("targets", nargs="*", help="slug dự án (đã chạy tiktok-kit)")
        ap.add_argument("--dry-run", action="store_true")
        ap.add_argument("--status", metavar="PUBLISH_ID")
    a = ap.parse_args(argv)
    try:
        if cmd == "tiktok-login":
            tiktok_api.login()
            return 0
        if a.status:
            print(tiktok_api.fetch_status(a.status, tiktok_api.access_token()))
            return 0
        for slug in a.targets:
            res = tiktok_api.post_one(slug, dry_run=a.dry_run)
            print(f"✔ {slug}: {res}")
        return 0 if a.targets else 2
    except StudioError as e:
        print(f"✖ {e}")
        return 1


def run_retitle_yt(argv):
    from vidlib import ytupload  # noqa: PLC0415
    ap = argparse.ArgumentParser(
        prog="studio.py retitle-yt",
        description="Đổi tiêu đề video đã đăng (tối đa 1 lần, sau >= 3 ngày công khai)",
    )
    ap.add_argument("target", help="slug dự án")
    ap.add_argument("--title", help="tiêu đề mới trực tiếp")
    ap.add_argument("--title-idx", type=int, help="chọn phương án tiêu đề 1|2|3 từ storyboard")
    ap.add_argument("--force-title", action="store_true", help="bỏ qua cảnh báo kiểm tiêu đề")
    ap.add_argument("--yes", action="store_true", help="bỏ qua bước hỏi xác nhận")
    ap.add_argument("--dry-run", action="store_true", help="xem trước payload, không gọi API ghi")
    ap.add_argument("--client-secret", help="file OAuth client_secret.json")
    a = ap.parse_args(argv)
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    ytupload.retitle(proj, title=a.title, title_idx=a.title_idx, dry_run=a.dry_run,
                     force_title=a.force_title, yes=a.yes, client_secret=a.client_secret)
    return 0


def run_comment_yt(argv):
    from vidlib import ytupload  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py comment-yt", description="Đăng 1 bình luận mồi cho video đã công khai")
    ap.add_argument("target", help="slug dự án")
    ap.add_argument("--yes", action="store_true", help="bỏ qua bước hỏi xác nhận")
    ap.add_argument("--dry-run", action="store_true", help="xem trước payload, không gọi API ghi")
    ap.add_argument("--client-secret", help="file OAuth client_secret.json")
    a = ap.parse_args(argv)
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    ytupload.comment_video(proj, dry_run=a.dry_run, yes=a.yes, client_secret=a.client_secret)
    return 0


def run_score_calibrate(argv):
    import glob as _glob  # noqa: PLC0415

    from vidlib import viralscore  # noqa: PLC0415
    from vidlib.common import ROOT, load_json  # noqa: PLC0415
    ap = argparse.ArgumentParser(
        prog="studio.py score-calibrate",
        description="Hiệu chỉnh gợi ý trọng số viralscore theo số liệu thật",
    )
    ap.add_argument("--file", help="file analytics-*.json hoặc data/perf.json")
    a = ap.parse_args(argv)
    files = [a.file] if a.file else sorted(_glob.glob(os.path.join(ROOT, "reports", "analytics-*.json")), reverse=True)
    if not files or not os.path.exists(files[0]):
        print("✖ Chưa có reports/analytics-*.json. Chạy `python studio.py analytics` trước.")
        return 1
    data = load_json(files[0], {})
    vids = data.get("videos") if isinstance(data, dict) else data
    viralscore.calibrate(vids or [])
    return 0


def run_sequel(argv):
    from vidlib import ideas  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py sequel", description="Tạo dự án phần 2 kế thừa style/voice/narrative")
    ap.add_argument("parent", help="slug dự án gốc")
    ap.add_argument("--topic", help="chủ đề phần 2")
    a = ap.parse_args(argv)
    proj, plan = ideas.make_sequel(a.parent, topic=a.topic)
    print(f"✔ Tạo sequel: {proj} (kế thừa style={plan['style']}, voice={plan['voice']}, parent={plan['parent_slug']})")
    return 0


def run_remake(argv):
    from vidlib import ideas  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py remake", description="Sao chép storyboard để làm lại hook 0–2s (~30s)")
    ap.add_argument("parent", help="slug dự án gốc")
    a = ap.parse_args(argv)
    proj, sb = ideas.make_remake(a.parent)
    print(f"✔ Tạo remake: {proj} (parent={sb['parent_slug']}, profile={sb['duration_profile']})")
    return 0


def run_upload_yt(argv):
    """python studio.py upload-yt --auth                         đăng nhập 1 lần + in tên kênh (kiểm đúng kênh)
    python studio.py upload-yt <slug> [--schedule "DD/MM HH:MM"] [--privacy private|unlisted|public] [--title-idx 1-3]
                                      [--no-srt] [--comment] [--force] [--no-playlist] [--cover] [--dry-run]
    python studio.py upload-yt --week projects/WEEK_….md --time 07:00 [--tz +07:00] [--skip a,b] [--dry-run]
    python studio.py upload-yt --comments [--dry-run]              đăng bình luận ghim cho video vừa công khai
    — đăng YouTube Shorts kèm SEO + phụ đề + playlist series; hẹn giờ để YouTube tự đăng."""
    from vidlib import ytupload  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py upload-yt", description="Đăng / hẹn giờ video YouTube Shorts")
    ap.add_argument("target", nargs="?", help="slug dự án đã render xong")
    ap.add_argument("--auth", action="store_true", help="chỉ đăng nhập + in tên kênh sẽ nhận video")
    ap.add_argument("--seed-comment", action="store_true",
                    help="đăng bình luận mồi (có <slug>: đăng kèm upload; không có <slug>: đăng cho video đã công khai)")
    ap.add_argument("--comments", action="store_true",
                    help="(cũ, dùng --seed-comment) đăng bình luận mồi cho video đã công khai")
    ap.add_argument("--schedule", metavar="KHI", help="hẹn giờ đăng: 'DD/MM HH:MM' hoặc 'YYYY-MM-DD HH:MM' (giờ --tz)")
    ap.add_argument("--week", metavar="FILE", help="đăng + hẹn giờ theo bảng lịch tuần (projects/WEEK_*.md)")
    ap.add_argument("--time", default=None, help="giờ đăng mỗi ngày cho --week, vd 07:00")
    ap.add_argument("--tz", default="+07:00", help="múi giờ của giờ hẹn (mặc định +07:00 Việt Nam)")
    ap.add_argument("--skip", default="", help="slug bỏ qua trong --week (đã đăng tay), cách nhau bằng dấu phẩy")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private",
                    help="trạng thái khi KHÔNG hẹn giờ (mặc định: private — duyệt rồi bật Public)")
    ap.add_argument("--title-idx", type=int, default=1, help="chọn phương án tiêu đề 1, 2 hoặc 3 trong publish SEO")
    ap.add_argument("--no-srt", action="store_true", help="không tự tải kèm phụ đề captions.srt")
    ap.add_argument("--comment", action="store_true", help="(cũ, dùng --seed-comment) đăng bình luận mồi")
    ap.add_argument("--force", action="store_true", help="đăng lại dù out/youtube_upload.json đã có")
    ap.add_argument("--no-playlist", action="store_true", help="không thêm vào playlist của series")
    ap.add_argument("--cover", action="store_true",
                    help="đặt bìa 9:16 riêng — CHỈ khi kênh đã vào YPP (chưa vào: YouTube làm mất bìa dọc của Shorts)")
    ap.add_argument("--dry-run", action="store_true", help="xem trước payload SEO & lịch, không gọi API")
    ap.add_argument("--client-secret", help="file OAuth client_secret.json (mặc định config/yt_client_secret.json)")
    a = ap.parse_args(argv)
    tz = ytupload.parse_tz(a.tz)
    if a.auth:
        c = ytupload.whoami(client_secret=a.client_secret)
        print(f"✔ Đã đăng nhập. Video sẽ lên kênh: “{c['title']}” ({c['id']}) · {c['subscribers'] or '?'} sub · "
              f"{c['videos'] or '?'} video")
        return 0
    if a.comment or a.comments:
        print("⚠ Cờ --comment / --comments đã gộp thành --seed-comment (sẽ bỏ sau một vòng).")
    seed_comment = bool(a.seed_comment or a.comment or a.comments)
    if a.comments or (a.seed_comment and not a.target and not a.week):
        res = ytupload.post_due_comments(client_secret=a.client_secret, dry_run=a.dry_run)
        n = sum(1 for _, s in res if s == "đã đăng")
        print(f"✔ Đã đăng {n} bình luận · {sum(1 for _, s in res if s == 'chờ')} video còn chờ công khai.")
        return 0
    if a.week:
        if not a.time:
            print("✖ --week cần --time (giờ đăng mỗi ngày, vd 07:00).")
            return 2
        res = ytupload.schedule_week(a.week, a.time, tz, skip={s.strip() for s in a.skip.split(",") if s.strip()},
                                     dry_run=a.dry_run, title_idx=a.title_idx - 1, client_secret=a.client_secret)
        n = sum(1 for _, r in res if not r.get("skipped"))
        print(f"✔ {'(thử) ' if a.dry_run else ''}hẹn giờ {n}/{len(res)} video.")
        return 0
    if not a.target:
        ap.print_help()
        return 2
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    ytupload.upload(
        proj,
        title_idx=a.title_idx - 1,
        privacy=a.privacy,
        upload_srt=not a.no_srt,
        post_comment=seed_comment,
        dry_run=a.dry_run,
        client_secret=a.client_secret,
        publish_at=ytupload.parse_when(a.schedule, tz) if a.schedule else None,
        playlist=not a.no_playlist,
        set_cover=a.cover,
        force=a.force,
    )
    return 0


def run_deliver(argv):
    """python studio.py deliver <slug> [--platforms a,b|all] — xuất lại gói nền tảng từ out/final.mp4 có sẵn."""
    from vidlib import deliver, qagate  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py deliver")
    ap.add_argument("target")
    ap.add_argument("--platforms")
    a = ap.parse_args(argv)
    proj = pipeline.project_for(a.target)[0]
    res = deliver.build(proj, a.platforms)
    for r in res.values():
        bad = [f"{x['label']}: {x['value']}" for x in r["rows"] if x["level"] != "green"]
        print(f"  {r['label']:<16} {r['verdict']:<6} {r['video']}")
        for b in bad:
            print(f"      · {b}")
    return 1 if any(qagate.verdict(r["rows"]) == "red" for r in res.values()) else 0


def run_project_tool(cmd, argv):
    """versions <slug> · cost <slug> · clean <slug|--all> [--yes] (xoá file trung gian sinh lại được, giữ out/ + nguồn)
    · clean <slug|--all> --lean (vòng 23: chỉ giữ final.mp4 + cover-9x16.jpg + captions.srt + post.md + nguồn)."""
    import json  # noqa: PLC0415

    from vidlib import cost, manifest  # noqa: PLC0415
    if not argv:
        print(f"Cách dùng: python studio.py {cmd} <slug>")
        return 1
    if cmd == "clean" and "--lean" in argv:       # vòng 23: đóng gói gọn dự án đã qua QA (bìa 9:16 + post.md) rồi dọn
        from vidlib import lean  # noqa: PLC0415
        from vidlib.common import PROJECTS  # noqa: PLC0415
        targets = ([os.path.join(PROJECTS, s) for s in sorted(os.listdir(PROJECTS))
                    if os.path.isfile(os.path.join(PROJECTS, s, "storyboard.json"))] if "--all" in argv
                   else [pipeline.project_for(argv[0])[0]])
        for t in targets:
            print(f"▶ {os.path.basename(t)}")
            lean.pack_existing(t)
        return 0
    proj = pipeline.project_for(argv[0])[0]
    if cmd == "versions":
        for v in sorted(os.listdir(manifest.versions_dir(proj))) if os.path.isdir(manifest.versions_dir(proj)) else []:
            m = json.load(open(os.path.join(manifest.versions_dir(proj), v, "manifest.json"), encoding="utf-8"))
            print(f"  {v}  {m['created']}  {m.get('style')}  QA {m.get('qa', {}).get('verdict')}  "
                  f"git {str(m['git'].get('commit'))[:8]}{'*' if m['git'].get('dirty') else ''}")
        return 0
    if cmd == "cost":
        print(json.dumps(cost.summary(proj), ensure_ascii=False, indent=2))
        return 0
    from vidlib import cleanup  # noqa: PLC0415
    if "--all" in argv:
        return cleanup.run_all(apply="--yes" in argv)
    return cleanup.run(proj, apply="--yes" in argv)


def run_rerender(argv):
    """rerender <slug> <SID> [--dry-run] — chỉ dựng lại MỘT shot: xoá frame/clip ingest của shot đó rồi chạy từ stage
    code (RESUME giữ frame các shot khác) → ghép lại video, QA, gói, version mới."""
    import json  # noqa: PLC0415
    import shutil  # noqa: PLC0415

    from vidlib import codeshot, ingest  # noqa: PLC0415
    if len(argv) < 2:
        print("Cách dùng: python studio.py rerender <slug> <C03> [--dry-run]")
        return 1
    proj, _, new = pipeline.project_for(argv[0])
    sid = argv[1].upper()
    if new:
        print(f"✖ Không có dự án '{argv[0]}'.")
        return 1
    gone = []
    for d in (codeshot.frames_dir(proj, sid),):
        if os.path.isdir(d):
            shutil.rmtree(d, ignore_errors=True)
            gone.append(os.path.relpath(d, proj))
    pats = (os.path.join(codeshot.code_dir(proj, sid), "*.mp4"), os.path.join(ingest.ingest_dir(proj), f"{sid}.*"))
    for f in glob_many(*pats):
        os.remove(f)
        gone.append(os.path.relpath(f, proj))
    tp = os.path.join(proj, "work", "trim.json")
    if os.path.exists(tp):
        t = json.load(open(tp, encoding="utf-8"))
        if t.pop(sid, None) is not None:
            from vidlib.common import save_json  # noqa: PLC0415
            save_json(tp, t)
            gone.append(f"work/trim.json → {sid}")
    print(f"▶ rerender · {sid} · xoá {len(gone)} mục: " + ", ".join(gone) if gone
          else f"▶ rerender · {sid} · chưa có gì để xoá")
    r = pipeline.Run(argv[0], frm="code", dry="--dry-run" in argv, yes=True, no_open=True)
    return r.run()


def glob_many(*pats):
    import glob  # noqa: PLC0415
    return [f for p in pats for f in glob.glob(p)]


def run_trim(argv):
    """trim <slug> <SID> --in 0.4 --out 2.1 [--dry-run] | --auto — ghi điểm vào/ra tay (giây trong clip Flow) vào
    storyboard.json → shot.trim rồi dựng lại từ stage trim. --auto bỏ trim tay (về auto-trim)."""
    import argparse  # noqa: PLC0415

    from vidlib import storyboard as sbm  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py trim")
    ap.add_argument("target")
    ap.add_argument("sid")
    ap.add_argument("--in", dest="t_in", type=float)
    ap.add_argument("--out", dest="t_out", type=float)
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    proj, _, new = pipeline.project_for(a.target)
    if new:
        print(f"✖ Không có dự án '{a.target}'.")
        return 1
    sb = sbm.load(proj)
    shot = next((x for x in sb.get("shots") or [] if x["id"] == a.sid.upper()), None)
    if not shot:
        print(f"✖ Không có shot {a.sid}.")
        return 1
    tr = dict(shot.get("trim") or {})
    if a.auto:
        tr.pop("in", None)
        tr.pop("out", None)
    else:
        if a.t_in is None or a.t_out is None or not 0 <= a.t_in < a.t_out <= 60:
            print("✖ Cần --in < --out (giây trong clip, 0–60).")
            return 1
        tr.update({"in": round(a.t_in, 3), "out": round(a.t_out, 3)})
    shot["trim"] = tr
    sbm.save(proj, sb)
    print(f"▶ trim · {shot['id']} · " + (f"{tr['in']}–{tr['out']}s" if "in" in tr else "auto-trim"))
    return pipeline.Run(a.target, frm="trim", dry=a.dry_run, yes=True, no_open=True).run()


def run_shots(argv):
    """shots <slug> --order C02,C01,… — đổi thứ tự shot trong storyboard.json (nguồn sự thật), giữ nguyên id."""
    from vidlib import storyboard as sbm  # noqa: PLC0415
    if len(argv) < 3 or argv[1] != "--order":
        print("Cách dùng: python studio.py shots <slug> --order C02,C01,C03")
        return 1
    proj, _, new = pipeline.project_for(argv[0])
    if new:
        print(f"✖ Không có dự án '{argv[0]}'.")
        return 1
    sb = sbm.load(proj)
    order = [x.strip().upper() for x in argv[2].split(",") if x.strip()]
    ids = [s["id"] for s in sb.get("shots") or []]
    if sorted(order) != sorted(ids):
        print(f"✖ Thứ tự phải gồm đúng các shot: {', '.join(ids)}")
        return 1
    by = {s["id"]: s for s in sb["shots"]}
    sb["shots"] = [by[i] for i in order]
    sbm.save(proj, sb)
    print(f"✔ storyboard.json · thứ tự mới: {', '.join(order)} — chạy lại video để dựng theo thứ tự này")
    return 0


def run_ideas(argv):
    from vidlib import ideas  # noqa: PLC0415
    if argv and argv[0] == "import":              # ideas import <lô> <file|-> — kiểm rồi ghi ideas.json (vidlib/sbedit)
        from vidlib import sbedit  # noqa: PLC0415
        return sbedit.ideas_cli(argv[1:])
    ap = argparse.ArgumentParser(prog="studio.py ideas", description="10 ý tưởng → chọn → chạy video")
    ap.add_argument("theme", help="chủ đề (lần đầu) hoặc slug lô ý tưởng trong ideas/")
    ap.add_argument("--pick", help="số thứ tự ý tưởng, vd 3 hoặc 3,7")
    ap.add_argument("--auto-pick", action="store_true", help="tự chọn ý tưởng điểm cao nhất")
    ap.add_argument("--niche", action="store_true", help="PHẦN N3: tìm & chấm điểm 10 ứng viên niche ít người biết")
    ap.add_argument("--season", default=None, help="PHẦN S: chèn gợi ý chủ đề của một đợt mùa (vd halloween)")
    a = ap.parse_args(argv)
    if a.niche:
        from vidlib.plan import niche  # noqa: PLC0415
        res = niche.discover_niche_candidates(a.theme, limit=10)
        print(niche.format_niche_table(res))
        return 0
    if a.season:
        from vidlib.plan import season as season_mod  # noqa: PLC0415
        s = season_mod.get_season(a.season)
        if s:
            print(f"Gợi ý mùa {s['name']} ({s['id']}):")
            for i, seed in enumerate(s.get("topic_seeds") or [], 1):
                print(f"  {i}. {seed}")
    return ideas.run(a.theme, a.pick, a.auto_pick, run_video=run_video)


def run_svg(argv):
    """python studio.py svg <file.svg> [--name tên] [--role auto|ink|hot|cold|accent|dim] [--license "nguồn, giấy phép"]"""
    import argparse  # noqa: PLC0415

    from vidlib import userassets  # noqa: PLC0415

    ap = argparse.ArgumentParser(prog="python studio.py svg")
    ap.add_argument("file")
    ap.add_argument("--name")
    ap.add_argument("--role", default="auto")
    ap.add_argument("--license", default="")
    a = ap.parse_args(argv)
    userassets.import_svg(a.file, a.name, a.role, a.license)
    return 0


def run_assets(argv):
    """python studio.py assets [search <từ> [--svg] [--tag t] | fetch [svg] [--discover] | sheet [gói…] | check]"""
    import subprocess  # noqa: PLC0415

    from vidlib import assets3d  # noqa: PLC0415

    sub, rest = (argv[0], argv[1:]) if argv else ("", [])
    if sub == "search":
        ap = argparse.ArgumentParser(prog="studio.py assets search")
        ap.add_argument("query", nargs="*", help="từ khoá cần tìm")
        ap.add_argument("--svg", action="store_true")
        ap.add_argument("--tag", default=None)
        ap.add_argument("--limit", type=int, default=10, help="số kết quả tối đa (mặc định 10)")
        a = ap.parse_args(rest)
        q = " ".join(a.query)
        hits = assets3d.search(q, limit=max(1, a.limit), tag=a.tag, kind="svg" if a.svg else "3d")
        if not a.svg:
            n, _ = assets3d.lookup(q)
            print(f'"model:{q}" → {n or "(không có)"}')
        for sc, n, e in hits:
            anim = f"anim {len(e['anims'])}" if e.get("anims") else ""
            extra = "" if a.svg else f"{e['group']:<9} h {e['h']:<6} {anim}"
            print(f"  {sc:>5}  {('svg:' if a.svg else 'model:') + n:<34} {extra}  [{e['pack']}]")
        return 0
    if sub == "fetch":
        args = ["svg"] + [a for a in rest if a != "svg"] if "svg" in rest else rest
        return subprocess.call([sys.executable, os.path.join("scripts", "assets_fetch.py"), *args])
    if sub == "ingest":
        from vidlib.core import asset_ingest  # noqa: PLC0415

        ap = argparse.ArgumentParser(prog="studio.py assets ingest")
        ap.add_argument("source", help="all | polyhaven | smithsonian | gso | sketchfab | bodyparts3d | mixamo | local")
        ap.add_argument("--query", default=None)
        ap.add_argument("--limit", type=int, default=20)
        ap.add_argument("--local", dest="local_zip", default=None)
        ap.add_argument("--look", default="lowpoly")
        a = ap.parse_args(rest)
        if a.source == "all":
            res = asset_ingest.ingest_all(limit=a.limit, query=a.query)
            print(f"✔ ingest all: nạp thêm {res['total_ingested']} model · kho hiện có {res['library_models']} "
                  f"({res['library_mb']} MB)")
            for src_name, st in res["per_source"].items():
                print(f"  · {src_name:<12}: +{st['ingested']} model · từ chối {st['rejected']}")
            if res["by_license"]:
                print("  · giấy phép: " + ", ".join(f"{k}={v}" for k, v in sorted(res["by_license"].items())))
            for rej in res["rejected"][:10]:
                print(f"  ✖ [{rej.get('source', '?')}] {rej.get('name', '?')}: {rej.get('reason', '?')}")
            return 0
        if a.local_zip:
            res = asset_ingest.ingest_local_zip(a.local_zip, source_name=a.source, look=a.look, limit=a.limit)
        else:
            res = asset_ingest.ingest_remote(a.source, query=a.query, limit=a.limit)
        print(f"✔ ingest {res['source']}: nạp {res['ingested']} model · từ chối {len(res['rejected'])}")
        for rej in res["rejected"][:10]:
            print(f"  ✖ {rej['name']}: {rej['reason']}")
        return 0
    if sub == "missing":
        from vidlib.plan import asset_resolve  # noqa: PLC0415

        ap = argparse.ArgumentParser(prog="studio.py assets missing")
        ap.add_argument("--last", type=int, default=10, help="số video gần nhất cần gom (mặc định 10)")
        a = ap.parse_args(rest)
        rep = asset_resolve.missing_assets_report(last_n=a.last)
        print(f"Vật phải dùng giấy cắt dự phòng trong {rep['videos_checked']} video gần nhất:")
        if not rep["items"]:
            print("  (không có)")
            return 0
        for it in rep["items"]:
            print(f"  {it['count']:>2}×  {it['ref']:<28} {it['shape'][:36]:<36}  ({', '.join(it['videos'][:4])})")
        return 0
    if sub == "sheet":
        return subprocess.call([sys.executable, os.path.join("scripts", "assets_sheet.py"), *rest])
    if sub == "check":
        probs = assets3d.check()
        for lv, msg in probs:
            print(("✖ " if lv == "err" else "⚠ ") + msg)
        s = assets3d.summary()
        bad = sum(1 for lv, _ in probs if lv == "err")
        print(
            f"{'✖' if bad else '✔'} kho: {s['models']} mô hình 3D ({s['animated']} có animation, "
            f"{s['bytes'] / 1e6:.1f} MB) · {s['svg']} icon SVG · nhóm: "
            + ", ".join(f"{k} {v}" for k, v in s["groups"].items())
        )
        return 1 if bad else 0
    print(run_assets.__doc__)
    s = assets3d.summary()
    print(f"kho: {s['models']} mô hình 3D ({s['animated']} có animation) · {s['svg']} icon SVG")
    return 0


def run_config_cmd(argv):
    """python studio.py config get <khoá> — tra nhanh 1 khoá trong channel.json, motion_system.json hoặc <file>:<path>."""
    import json  # noqa: PLC0415
    from vidlib.common import ROOT, load_json  # noqa: PLC0415

    ap = argparse.ArgumentParser(prog="studio.py config")
    ap.add_argument("action", choices=["get"])
    ap.add_argument("key", help="đường dẫn chấm (vd pace.hook_sec, story_film, motion_system:story_film, voice:pools)")
    a = ap.parse_args(argv)

    def _walk(obj, path):
        cur = obj
        for part in [p for p in path.split(".") if p]:
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return False, None
        return True, cur

    sources = [
        ("channel", os.path.join(ROOT, "config", "channel.json")),
        ("motion_system", os.path.join(ROOT, "brand", "motion_system.json")),
    ]
    key = a.key.strip()
    if ":" in key:
        fname, path = key.split(":", 1)
        cand = [
            os.path.join(ROOT, "config", f"{fname}.json"),
            os.path.join(ROOT, "brand", f"{fname}.json"),
        ]
        p = next((c for c in cand if os.path.exists(c)), None)
        if not p:
            raise StudioError(f"Không tìm thấy file cấu hình '{fname}.json' trong config/ hoặc brand/.")
        ok, val = _walk(load_json(p, {}), path)
        if not ok:
            raise StudioError(f"Không thấy khoá '{path}' trong {os.path.relpath(p, ROOT)}.")
        print(json.dumps(val, ensure_ascii=False, indent=2))
        return 0
    for _name, p in sources:
        ok, val = _walk(load_json(p, {}), key)
        if ok:
            print(json.dumps(val, ensure_ascii=False, indent=2))
            return 0
    raise StudioError(f"Không thấy khoá '{key}' trong config/channel.json hoặc brand/motion_system.json.")


def run_dressing_cmd(argv):
    """python studio.py dressing list [--location <id>] — tra ngắn đạo cụ bày biện trong config/set_dressing.json."""
    from vidlib.common import ROOT, load_json  # noqa: PLC0415

    ap = argparse.ArgumentParser(prog="studio.py dressing")
    ap.add_argument("action", choices=["list"])
    ap.add_argument("--location", default=None, help="id nơi chốn trong config/set_dressing.json → variants")
    a = ap.parse_args(argv)
    data = load_json(os.path.join(ROOT, "config", "set_dressing.json"), {}) or {}
    variants = data.get("variants") or {}
    if not a.location:
        print(f"Các nơi chốn bày biện ({len(variants)}):")
        for vid, spec in sorted(variants.items()):
            items = spec.get("items") or []
            print(f"  {vid:<20} set={spec.get('set', '—'):<10} · {len(items)} món")
        return 0
    spec = variants.get(a.location)
    if not spec:
        raise StudioError(f"Không có nơi chốn '{a.location}'. Có sẵn: {', '.join(sorted(variants))}")
    items = spec.get("items") or []
    print(f"{a.location} (set={spec.get('set', '—')}, {len(items)} món):")
    for idx, it in enumerate(items, 1):
        rep = " [repeat]" if it.get("repeat") else ""
        print(f"  {idx:>2}. {it.get('type', '?'):<34} at={it.get('at')}{rep}")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    try:
        if cmd == "doctor":
            from vidlib import doctor  # noqa: PLC0415
            return doctor.run(browser="--no-browser" not in rest)
        if cmd == "ui":
            from ui.server.__main__ import main as ui_main  # noqa: PLC0415
            return ui_main(rest)
        ffbin("ffmpeg")
        if cmd == "deliver":
            return run_deliver(rest)
        if cmd == "review":
            return run_review(rest)
        if cmd == "learn":
            return run_learn(rest)
        if cmd == "policy":
            return run_policy(rest)
        if cmd == "facts":
            return run_facts(rest)
        if cmd == "analytics":                     # báo cáo kênh từ YouTube Analytics → reports/
            from vidlib import analytics  # noqa: PLC0415
            return analytics.main(rest)
        if cmd == "keywords":                      # từ khoá thật (gợi ý tìm kiếm YouTube) cho ý tưởng/tiêu đề
            from vidlib import keywords  # noqa: PLC0415
            return keywords.main(rest)
        if cmd == "upload-yt":
            return run_upload_yt(rest)
        if cmd == "tiktok-kit":
            return run_tiktok_kit(rest)
        if cmd in ("tiktok-login", "tiktok-post"):
            return run_tiktok_api(cmd, rest)
        if cmd == "retitle-yt":
            return run_retitle_yt(rest)
        if cmd == "comment-yt":
            return run_comment_yt(rest)
        if cmd == "score-calibrate":
            return run_score_calibrate(rest)
        if cmd == "sequel":
            return run_sequel(rest)
        if cmd == "remake":
            return run_remake(rest)
        if cmd in ("versions", "cost", "clean"):
            return run_project_tool(cmd, rest)
        if cmd in ("dirty", "redo", "shot"):       # PHẦN U: làm việc theo từng shot
            from vidlib.pipeline import shot_cli  # noqa: PLC0415
            return shot_cli.COMMANDS[cmd](rest)
        if cmd == "rerender":
            return run_rerender(rest)
        if cmd == "shots":
            return run_shots(rest)
        if cmd == "trim":
            return run_trim(rest)
        if cmd == "video":
            return run_video(rest)
        if cmd == "status":
            pipeline.status(rest[0] if rest else "")
            return 0
        if cmd == "models":
            pipeline.list_models()
            return 0
        if cmd == "svg":
            return run_svg(rest)
        if cmd == "assets":
            return run_assets(rest)
        if cmd == "config":
            return run_config_cmd(rest)
        if cmd == "dressing":
            return run_dressing_cmd(rest)
        if cmd == "season":
            from vidlib.plan import season as season_mod  # noqa: PLC0415
            sub = rest[0] if rest else ""
            if sub == "preview" and len(rest) >= 2:
                res = season_mod.render_season_preview(rest[1])
                print(f"✔ Đã dựng preview mùa '{res['season']}':")
                print(f"  · Sheet duyệt: {os.path.relpath(res['preview'])}")
                print(f"  · Banner gợi ý: {os.path.relpath(res['banner'])}")
                print(f"  · Avatar gợi ý: {os.path.relpath(res['avatar'])}")
                return 0
            avail = ", ".join(x["id"] for x in season_mod.load_seasons().get("seasons") or [])
            print(f"Cách dùng: python studio.py season preview <id>\nCác mùa có sẵn: {avail}")
            return 0
        if cmd == "stages":
            print(" → ".join(pipeline.STAGES))
            return 0
        if cmd == "ideas":
            return run_ideas(rest)
        if cmd == "sb":                            # sửa storyboard có kiểm (UI gọi qua danh sách trắng job)
            from vidlib import sbedit  # noqa: PLC0415
            return sbedit.cli(rest)
        if cmd == "voices":
            from vidlib import voices  # noqa: PLC0415
            style = rest[1] if len(rest) > 1 and rest[0] == "--for" else None
            used = {vid: slug for _, slug, vid in reversed(voices.history())}
            print("  Kho giọng (config/voice.json → pools.en)" + (f" · xếp theo style {style}" if style else "") + ":")
            rows = voices.ranked(style) if style else [(v, 0, "") for v in voices.pool(include_manual=True)]
            for v, sc, _why in rows:
                tag = "" if v.get("auto", True) else " [chỉ chọn tay]"
                tags = ", ".join(v.get("tags", []))[:52]
                print(f"  {voices.short(v):<8} {v.get('gender', ''):<7} {v.get('accent', ''):<10} {tags:<52}{tag}"
                      + (f"  · dùng gần nhất: {used[v['id']]}" if v["id"] in used else "")
                      + (f"  · {sc:g} điểm" if style else ""))
            print("  Video gần nhất:", ", ".join(f"{slug} ({voices.short(voices.find(vid) or {'id': vid})})"
                                                for _, slug, vid in voices.history()[:5]) or "—")
            return 0
        if cmd == "styles":
            from vidlib import styles  # noqa: PLC0415
            if rest and rest[0] == "--plan":
                import json  # noqa: PLC0415

                from vidlib import voices  # noqa: PLC0415
                flow = True if "--flow" in rest else False if "--no-flow" in rest else None
                topic = " ".join(x for x in rest[1:] if not x.startswith("--"))
                pl = styles.plan(topic, flow=flow)
                v, why = voices.resolve({"voice": "auto", "style_resolved": pl["style"], "language": "en"}, None)
                pl["voice"] = voices.short(v) if v else None
                pl["voice_reason"] = why
                from vidlib import narratives  # noqa: PLC0415
                pl.update(narratives.plan(topic))
                print(json.dumps(pl, ensure_ascii=False, indent=2))
                return 0
            if rest and rest[0] == "--cards":
                for p in styles.write_cards():
                    print("  " + os.path.relpath(p))
                return 0
            if rest and rest[0] == "--gallery":
                from vidlib import enginebench  # noqa: PLC0415
                print(enginebench.styles_gallery())
                return 0
            if rest and rest[0] == "--rank":
                for s, sc in styles.ranked({"topic": " ".join(rest[1:])}):
                    print(f"  {sc:>2}  {s}")
                return 0
            for s in styles.available():
                i = styles.info(s)
                tag = f"[{i['engine']}] "
                print(f"  {s:<19} {tag}{i['description'][:90]}")
            print("  3 video gần nhất:", ", ".join(f"{slug} ({st})" for _, slug, st in styles.history()[:3]) or "—")
            return 0
        if cmd == "narratives":
            from vidlib import narratives  # noqa: PLC0415
            topic = " ".join(rest)
            used = {}
            for _, slug, nid in reversed(narratives.history()):
                used[nid] = slug
            rows = {r[0]: r for r in narratives.ranked(topic)} if topic else {}
            print("  Dạng kịch bản (config/narratives.json)" + (f" · xếp theo: {topic}" if topic else "") + ":")
            for nid in ([r[0] for r in narratives.ranked(topic)] if topic else narratives.ids()):
                d = narratives.get(nid)
                print(f"  {nid:<15} {d['name']:<45}"
                      + (f" {rows[nid][1]:4.1f} điểm" if nid in rows else "")
                      + (f"  · dùng gần nhất: {used[nid]}" if nid in used else ""))
            rec = narratives.recent()
            print("  Tránh lặp (gần nhất):", ", ".join(rec) or "—")
            return 0
        if cmd == "make":
            from vidlib.pipeline import make as make_mod  # noqa: PLC0415
            ap = argparse.ArgumentParser(prog="studio.py make", description="Một lệnh từ prompt tới video (B1)")
            ap.add_argument("prompt", nargs="?", default=None, help="Prompt ý tưởng video")
            ap.add_argument("--slug", default=None, help="Đặt slug dự án")
            ap.add_argument("--review", action="store_true", help="Dừng sau sheet để duyệt/sửa manifest.json")
            ap.add_argument("--resume", default=None, metavar="SLUG", help="Chạy tiếp dự án sau khi sửa manifest.json")
            ap.add_argument("--style", default="cinema3d-night")
            ap.add_argument("--ai", choices=["claude", "gemini"], default=None)
            ap.add_argument("--dry-run", action="store_true")
            ap.add_argument("--render", action="store_true", help="Chạy tiếp pipeline render video sau khi biên dịch")
            ap.add_argument("--fast-sheet", action="store_true", help="Dựng sheet duyệt nhanh không cần render 3D")
            ap.add_argument("--preview-first", action="store_true",
                            help="F2: render bản nháp nhỏ + QA hình trước; có ĐỎ thì dừng (mã 15), không render đủ")
            ap.add_argument("--force", action="store_true", help="F2: vẫn render đủ dù bản nháp có ĐỎ")
            ap.add_argument("--profile", default=None, help="V6: hồ sơ cờ trong motion_system.json (vd explainer_v2)")
            ap.add_argument("--brief-output", action="store_true", help="chỉ in tóm tắt gọn (số lỗi, đường dẫn ảnh)")
            a = ap.parse_args(rest)
            res = make_mod.run_make(
                prompt=a.prompt, slug=a.slug, review=a.review, resume=a.resume,
                style=a.style, dry_run=a.dry_run, render_video=a.render or a.preview_first,
                fast_sheet=a.fast_sheet, ai_provider=a.ai, preview_first=True if a.preview_first else None,
                force=a.force, brief_output=a.brief_output, profile=a.profile,
            )
            return int(res.get("exit_code") or 0)
        if cmd == "manifest":
            from vidlib.plan import manifest_compile  # noqa: PLC0415
            sub = rest[0] if rest else ""
            if sub == "sheet" and len(rest) >= 2:
                ap = argparse.ArgumentParser(prog="studio.py manifest sheet")
                ap.add_argument("slug")
                ap.add_argument("--out", default=None)
                ap.add_argument("--fast", action="store_true")
                a = ap.parse_args(rest[1:])
                out = manifest_compile.render_manifest_sheet(a.slug, out_path=a.out, fast_only=a.fast)
                print(f"Đã tạo trang duyệt manifest: {os.path.relpath(out)}")
                return 0
            if sub == "approve" and len(rest) >= 2:
                ap = argparse.ArgumentParser(prog="studio.py manifest approve")
                ap.add_argument("slug")
                ap.add_argument("ids", nargs="*")
                ap.add_argument("--recurring", action="store_true")
                a = ap.parse_args(rest[1:])
                saved = manifest_compile.approve_manifest_items(a.slug, ids=a.ids or None, recurring=a.recurring)
                print(f"Đã duyệt {len(saved)} mục vào kho kênh assets/registry/:")
                for p in saved:
                    print("  " + os.path.relpath(p))
                return 0
            print("Cách dùng: python studio.py manifest sheet <slug> | approve <slug> [id...] [--recurring]")
            return 1
        if cmd == "charsheet":
            from vidlib import tools  # noqa: PLC0415
            print(tools.charsheet(rest[0] if rest else "forward"))
            return 0
        if cmd == "perf":
            from vidlib import tools  # noqa: PLC0415
            if rest and rest[0] == "engines":
                from vidlib import enginebench  # noqa: PLC0415
                print(enginebench.perf_engines(int(rest[1]) if len(rest) > 1 else 90))
            elif rest and rest[0] == "board":
                print(tools.perf_board(rest[1] if len(rest) > 1 else None))
            else:
                print(tools.perf(int(rest[0]) if rest else 48))
            return 0
        if cmd in LEGACY:
            if not rest:
                print(f"Cách dùng: python studio.py {cmd} <ý tưởng|slug>  (= video … {' '.join(LEGACY[cmd])})")
                return 1
            print(f"(lệnh cũ '{cmd}' → video {' '.join(LEGACY[cmd])})")
            return run_video([rest[0], *LEGACY[cmd], *rest[1:]], cmd)
        # cho phép gõ thẳng ý tưởng: python studio.py "What happens if…" — nhưng MỘT từ không dấu cách mà không phải
        # dự án có sẵn thì là lệnh gõ sai (vd "stauts") → báo lỗi, không tạo dự án rác (AUD-112)
        if len(argv) == 1 and " " not in cmd and pipeline.project_for(cmd)[2]:
            import difflib  # noqa: PLC0415
            cmds = ["video", "ui", "doctor", "deliver", "review", "learn", "facts", "keywords", "analytics", "policy",
                    "upload-yt", "tiktok-kit", "tiktok-login", "tiktok-post", "retitle-yt", "comment-yt", "score-calibrate",
                    "sequel", "remake",
                    "versions",
                    "cost", "clean", "dirty", "redo", "shot",
                    "status", "models", "stages", "ideas", "voices", "styles", "narratives",
                    "make", "manifest", "charsheet", "perf", "sb", "config", "dressing", *LEGACY]
            near = difflib.get_close_matches(cmd, cmds, n=3)
            print(f"✖ Không có lệnh '{cmd}'" + (f" — ý anh là: {', '.join(near)}?" if near else "")
                  + " · Ý tưởng video cần có dấu cách (vd \"What happens if…\"). Xem: python studio.py help")
            return 2
        return run_video(argv)
    except StudioError as ex:
        print(f"✖ {ex}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
