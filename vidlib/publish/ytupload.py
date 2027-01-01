"""Auto-upload YouTube Shorts ở chế độ Draft/Private qua YouTube Data API v3.

Tự động lấy file video đã tối ưu (`out/deliver/youtube_shorts/<slug>.mp4`), metadata SEO YouTube Shorts
từ `storyboard.json` (Title ≤ 60 ký tự, Description + 3 hashtags, Studio Tags, Category 28 Science & Technology,
Language `en`), đính kèm phụ đề `captions.srt` (`captions.insert`) và tuỳ chọn đăng Pinned/Seed Comment
(`commentThreads.insert`).

Không hẹn giờ: mặc định `private` (chủ kênh xem lại trên YouTube Studio rồi bấm Public). Vòng 24: hẹn giờ
(`--schedule` / `--week`: private + status.publishAt, YouTube tự đăng đúng giờ), chống đăng trùng, playlist theo series,
thử đặt bìa 9:16, `--auth` kiểm đúng kênh. Theo tài liệu Google hiện hành (11/2026): dự án API chưa kiểm định KHÔNG bị
khoá private; hạn mức mặc định 100 lượt videos.insert/ngày + 10.000 điểm cho lệnh khác (captions.insert 400,
playlistItems.insert 50) — đủ cho vài chục video/ngày. App OAuth ở chế độ "Testing": token hết hạn sau 7 ngày → tool tự
mở lại trình duyệt để đăng nhập.
"""
from datetime import datetime, timedelta, timezone
import glob
import json
import os
import re
import time

from .. import qareport, storyboard
from ..common import CONFIG_DIR, PROJECTS, StudioError, env, load_json, save_json

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
DEFAULT_CLIENT_SECRET = os.path.join(CONFIG_DIR, "yt_client_secret.json")
DEFAULT_TOKEN = os.path.join(CONFIG_DIR, "yt_token.json")
DEFAULT_CATEGORY_ID = "28"  # Science & Technology
PRIVACY_CHOICES = ("private", "unlisted", "public")
MAX_TITLE_CHARS = 100
MAX_DESC_CHARS = 5000
MAX_TAGS_TOTAL_CHARS = 480


def find_video(proj, sb=None):
    """Tìm file video ưu tiên để đăng YouTube Shorts: `<slug>.mp4` → `video.mp4` → `out/final.mp4`."""
    slug = (sb or {}).get("slug") or os.path.basename(os.path.abspath(proj))
    yt_dir = os.path.join(proj, "out", "deliver", "youtube_shorts")
    candidates = [
        os.path.join(yt_dir, f"{slug}.mp4"),
        os.path.join(yt_dir, "video.mp4"),
    ]
    if os.path.isdir(yt_dir):
        for name in sorted(os.listdir(yt_dir)):
            if name.lower().endswith(".mp4"):
                full = os.path.join(yt_dir, name)
                if full not in candidates:
                    candidates.append(full)
    candidates.append(os.path.join(proj, "out", "final.mp4"))
    for path in candidates:
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return path
    raise StudioError(
        f"Không tìm thấy video để tải lên YouTube trong {proj} "
        "(chạy `python studio.py video <slug>` trước)."
    )


def find_srt(proj):
    """Tìm file phụ đề `captions.srt` (ưu tiên bản trong gói youtube_shorts)."""
    for path in (
        os.path.join(proj, "out", "deliver", "youtube_shorts", "captions.srt"),
        os.path.join(proj, "out", "captions.srt"),
    ):
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return path
    return None


def _trim_tags(raw_tags, max_total=MAX_TAGS_TOTAL_CHARS):
    """Cắt danh sách YouTube Studio Tags để tổng độ dài an toàn dưới giới hạn 500 ký tự của API."""
    kept = []
    used = 0
    seen = set()
    for t in raw_tags or []:
        s = str(t).strip().lstrip("#")
        if not s:
            continue
        key = s.lower()
        if key in seen:
            continue
        cost = len(s) + (2 if " " in s else 0) + (1 if kept else 0)
        if used + cost > max_total:
            break
        seen.add(key)
        kept.append(s)
        used += cost
    return kept


def build_payload(sb, title_idx=0, privacy="private", category_id=None, made_for_kids=False):
    """Xây payload `videos.insert` (snippet + status [+ localizations]) từ `qareport.platform_seo(sb)['youtube_shorts']`.
    Vòng 21: category theo chủ đề (vidlib/seo.py), `status.containsSyntheticMedia` theo nhãn nội dung tổng hợp,
    dòng "Sources: …" từ sổ dữ kiện, tiêu đề/mô tả đa ngôn ngữ (`publish.localizations`)."""
    from .. import facts, seo as seomod  # noqa: PLC0415
    if privacy not in PRIVACY_CHOICES:
        raise StudioError(f"Chế độ privacy không hợp lệ '{privacy}' (chọn: {', '.join(PRIVACY_CHOICES)}).")
    seo = qareport.platform_seo(sb)["youtube_shorts"]
    titles = [str(t).strip() for t in (seo.get("titles") or []) if str(t).strip()]
    if not titles:
        fallback = str(sb.get("title") or sb.get("topic") or "Untitled Short").strip()
        titles = [fallback]
    if title_idx < 0 or title_idx >= len(titles):
        raise StudioError(f"--title-idx phải từ 1 đến {len(titles)} (hiện chọn {title_idx + 1}).")
    title = titles[title_idx][:MAX_TITLE_CHARS].strip()

    desc_base = (seo.get("description") or "").strip()
    hashtags = [str(h).strip().lstrip("#") for h in (seo.get("hashtags") or []) if str(h).strip()]
    tag_line = " ".join(f"#{h}" for h in hashtags)
    if tag_line and tag_line.lower() not in desc_base.lower():
        description = f"{desc_base}\n\n{tag_line}".strip() if desc_base else tag_line
    else:
        description = desc_base
    src_line = facts.description_block(sb)
    if src_line and "source" not in description.lower():
        description = f"{description}\n\n{src_line}".strip()
    from .. import assets3d as _a3d  # noqa: PLC0415
    cred_line = _a3d.cc_by_credits_block(sb)
    if cred_line and cred_line.lower() not in description.lower():
        description = f"{description}\n\n{cred_line}".strip()
    from .. import policy  # noqa: PLC0415 — vòng 22: video sức khoẻ ghi rõ là nội dung giáo dục (AI persona / y tế)
    disc = policy.disclaimer_for(sb)
    if disc and disc.lower() not in description.lower():
        description = f"{description}\n{disc}".strip()
    description = description[:MAX_DESC_CHARS]

    tags = _trim_tags(seo.get("tags") or [])
    lang_raw = str(sb.get("language") or "en").strip().lower()
    lang = lang_raw.split("-")[0] if lang_raw else "en"

    snippet = {
        "title": title,
        "description": description,
        "categoryId": str(category_id or seomod.category_id(sb) or DEFAULT_CATEGORY_ID),
        "defaultLanguage": lang,
        "defaultAudioLanguage": lang,
    }
    if tags:
        snippet["tags"] = tags

    status = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": bool(made_for_kids),
    }
    synthetic = seomod.altered_content(sb)
    if synthetic is not None:
        status["containsSyntheticMedia"] = bool(synthetic)
    body = {"snippet": snippet, "status": status}
    loc = seomod.localizations(sb)
    if loc:
        body["localizations"] = loc
    return {
        "body": body,
        "synthetic_undecided": synthetic is None,
        "pinned_comment": (seo.get("pinned_comment") or "").strip(),
        "language": lang,
        "titles": titles,
    }


def _load_youtube_libs():
    """Import lười các thư viện Google API để không ảnh hưởng pipeline chính khi chưa cài."""
    try:
        from google.auth.transport.requests import Request  # noqa: PLC0415
        from google.oauth2.credentials import Credentials  # noqa: PLC0415
        from google_auth_oauthlib.flow import InstalledAppFlow  # noqa: PLC0415
        from googleapiclient.discovery import build  # noqa: PLC0415
        from googleapiclient.http import MediaFileUpload  # noqa: PLC0415
    except ImportError as ex:
        raise StudioError(
            "Chưa cài thư viện YouTube Data API. Chạy:\n"
            "  pip install google-api-python-client google-auth-oauthlib\n"
            "Xem hướng dẫn chi tiết: docs/YOUTUBE_UPLOAD_SETUP.md"
        ) from ex
    return build, MediaFileUpload, Credentials, Request, InstalledAppFlow


def _media_upload(path, mimetype, resumable=False, chunksize=-1):
    """Tạo đối tượng MediaFileUpload (tách riêng để dễ mock trong unit test)."""
    _, media_cls, _, _, _ = _load_youtube_libs()
    if resumable:
        return media_cls(path, chunksize=chunksize, resumable=True, mimetype=mimetype)
    return media_cls(path, mimetype=mimetype)


def credentials(scopes=None, client_secret=None, token_path=None, log=print):
    """OAuth2 Desktop → credentials có đủ `scopes` (mặc định SCOPES đăng video). Token thiếu quyền (vd lần đầu chạy
    analytics) hoặc không làm mới được → mở trình duyệt xin lại, một lần, gộp cả quyền cũ."""
    _build, _, creds_cls, req_cls, flow_cls = _load_youtube_libs()
    need = list(dict.fromkeys(list(SCOPES) + list(scopes or [])))
    secret_path = client_secret or env("YOUTUBE_CLIENT_SECRET") or DEFAULT_CLIENT_SECRET
    tok_path = token_path or env("YOUTUBE_TOKEN_PATH") or DEFAULT_TOKEN

    creds = None
    if os.path.isfile(tok_path):
        creds = creds_cls.from_authorized_user_file(tok_path)
        if not creds.has_scopes(need):
            log("  · Cần thêm quyền (" + ", ".join(x.rsplit("/", 1)[-1] for x in need if x not in (creds.scopes or []))
                + ") — đăng nhập lại một lần.")
            creds = None

    if not creds or not creds.valid:
        refreshed = False
        if creds and creds.expired and creds.refresh_token:
            log("  · Đang làm mới OAuth token YouTube…")
            try:
                creds.refresh(req_cls())
                refreshed = True
            except Exception as ex:  # noqa: BLE001 — app OAuth ở chế độ "Testing": token hết hạn sau 7 ngày
                log(f"  · Token cũ không dùng được nữa ({type(ex).__name__}) — đăng nhập lại.")
        if not refreshed:
            if env("YOUTUBE_NO_LOGIN"):                    # chạy tự động (Task Scheduler): không mở trình duyệt rồi treo
                raise StudioError("Phiên YouTube hết hạn — chạy: python studio.py upload-yt --auth")
            if not os.path.isfile(secret_path):
                raise StudioError(
                    f"Thiếu file OAuth client secret: {secret_path}\n"
                    "Tải file OAuth Desktop Client từ Google Cloud Console, lưu thành "
                    "config/yt_client_secret.json (xem docs/YOUTUBE_UPLOAD_SETUP.md)."
                )
            log("  · Mở trình duyệt để đăng nhập Google / cấp quyền YouTube…")
            flow = flow_cls.from_client_secrets_file(secret_path, need)
            creds = flow.run_local_server(port=0)
        os.makedirs(os.path.dirname(os.path.abspath(tok_path)), exist_ok=True)
        with open(tok_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(creds.to_json())
    return creds


def _authorize(client_secret=None, token_path=None, log=print):
    """Xác thực OAuth2 Desktop và trả về client YouTube Data API v3."""
    build = _load_youtube_libs()[0]
    return build("youtube", "v3", credentials=credentials(None, client_secret, token_path, log))


def upload(
    proj,
    title_idx=0,
    privacy="private",
    upload_srt=True,
    post_comment=False,
    dry_run=False,
    client_secret=None,
    token_path=None,
    category_id=None,
    service=None,
    log=print,
    publish_at=None,
    playlist=True,
    set_cover=True,
    force=False,
):
    """Tải video dự án lên YouTube Shorts kèm metadata SEO + captions.srt.
    Vòng 24: `publish_at` (datetime có múi giờ) = hẹn giờ (private + status.publishAt, YouTube tự đăng đúng giờ);
    đã có out/youtube_upload.json → từ chối đăng lại (trừ `force`); video có `series` → thêm vào playlist của series
    (tự tạo nếu chưa có); `set_cover` (mặc định BẬT) → chờ YouTube xử lý xong rồi đặt out/cover-9x16.jpg làm bìa
    (xem `put_covers`)."""
    sb = storyboard.load(proj)
    vid = find_video(proj, sb)
    srt = find_srt(proj) if upload_srt else None
    done = uploaded(proj)
    if done and not force and not dry_run:
        raise StudioError(f"{os.path.basename(proj)} đã đăng rồi (ID {done['video_id']}, {done.get('uploaded_at', '')[:10]})"
                          " — thêm --force nếu thật sự muốn đăng lại.")
    if publish_at is not None:
        privacy = "private"                               # publishAt chỉ đặt được khi video đang private
    payload = build_payload(sb, title_idx=title_idx, privacy=privacy, category_id=category_id)
    body = payload["body"]
    sn = body["snippet"]
    if publish_at is not None:
        body["status"]["publishAt"] = rfc3339(publish_at)
    size_mb = os.path.getsize(vid) / (1024 * 1024)
    series = _series_playlist(sb) if playlist else None

    if dry_run:
        log("▶ YouTube Upload [DRY-RUN — chưa gọi API]")
        log(f"  · Video   : {vid} ({size_mb:.2f} MB)")
        log(f"  · Captions: {srt or '(không có)'}")
        log(
            f"  · Privacy : {body['status']['privacyStatus']} · "
            f"Category: {sn['categoryId']} · Lang: {sn['defaultLanguage']}"
        )
        if publish_at is not None:
            log(f"  · Hẹn giờ : {publish_at.strftime('%d/%m/%Y %H:%M %z')} (publishAt {body['status']['publishAt']})")
        if series:
            log(f"  · Playlist: {series}")
        if done:
            log(f"  · ĐÃ ĐĂNG trước đó: {done['video_id']} — lần thật sẽ bị từ chối nếu không có --force")
        st = body["status"]
        log("  · Nội dung tổng hợp (containsSyntheticMedia): "
            + ("CHƯA QUYẾT — có clip Flow: ghi publish.youtube_shorts.altered_content" if payload.get("synthetic_undecided")
               else str(st.get("containsSyntheticMedia"))))
        if body.get("localizations"):
            log(f"  · Localizations: {', '.join(body['localizations'])}")
        log(f"  · Title   : {sn['title']} ({len(sn['title'])} chars)")
        log(f"  · Tags    : {', '.join(sn.get('tags') or []) or '(trống)'}")
        log("  · Description:")
        for line in sn["description"].splitlines():
            log(f"      {line}")
        if payload["pinned_comment"]:
            flag = "SẼ ĐĂNG" if post_comment and publish_at is None else "đăng sau khi video công khai: --seed-comment"
            log(f"  · Comment ({flag}): {payload['pinned_comment']}")
        for err in validate_seed_comment(payload["pinned_comment"], exclude_proj=proj):
            log(f"  ⚠ Comment: {err}")
        if set_cover:
            log(f"  · Bìa     : {cover_file(proj) or 'THIẾU out/cover-9x16.jpg'}")
        log("  · Quota   : 1 lượt videos.insert + "
            f"{quota_units(srt=bool(srt), series=bool(series), cover=set_cover and bool(cover_file(proj)))} đơn vị")
        return {
            "dry_run": True,
            "video": vid,
            "srt": srt,
            **payload,
        }

    yt = service or _authorize(client_secret=client_secret, token_path=token_path, log=log)
    log(f"▶ Đang tải lên YouTube ({privacy}): {os.path.basename(vid)} ({size_mb:.2f} MB)…")
    media = _media_upload(vid, "video/mp4", resumable=True, chunksize=8 * 1024 * 1024)
    req = yt.videos().insert(
        part="snippet,status" + (",localizations" if body.get("localizations") else ""),
        body=body,
        media_body=media,
        notifySubscribers=True,
    )
    resp = None
    while resp is None:
        status_obj, resp = req.next_chunk()
        if status_obj:
            log(f"  · Tiến độ: {int(status_obj.progress() * 100)}%")

    video_id = resp["id"]
    warnings = []
    captions_uploaded = False
    if srt:
        try:
            cap_name = "English" if payload["language"] == "en" else payload["language"]
            cap_body = {
                "snippet": {
                    "videoId": video_id,
                    "language": payload["language"],
                    "name": cap_name,
                    "isDraft": False,
                }
            }
            yt.captions().insert(
                part="snippet",
                body=cap_body,
                media_body=_media_upload(srt, "application/octet-stream"),
            ).execute()
            captions_uploaded = True
            log(f"  ✔ Đã đính kèm phụ đề CC: {os.path.basename(srt)}")
        except Exception as ex:  # noqa: BLE001
            msg = f"Không tải được captions.srt (video đã tải lên thành công): {ex}"
            warnings.append(msg)
            log(f"  ⚠ {msg}")

    in_playlist = None
    if series:
        try:
            in_playlist = add_to_playlist(yt, video_id, series, log=log)
        except Exception as ex:  # noqa: BLE001
            msg = f"Không thêm được vào playlist “{series}”: {ex}"
            warnings.append(msg)
            log(f"  ⚠ {msg}")

    comment_posted, comment_id = False, None
    if post_comment and payload["pinned_comment"] and publish_at is None:
        try:
            r = yt.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": video_id,
                        "topLevelComment": {"snippet": {"textOriginal": payload["pinned_comment"]}},
                    }
                },
            ).execute()
            comment_posted = True
            comment_id = (r or {}).get("id") or "posted"
            log("  ✔ Đã đăng Seed Comment (vào YouTube Studio để bấm Pin).")
        except Exception as ex:  # noqa: BLE001
            msg = f"Không đăng được comment (video private có thể chưa mở bình luận): {ex}"
            warnings.append(msg)
            log(f"  ⚠ {msg}")

    result = {
        "video_id": video_id,
        "watch_url": f"https://youtube.com/shorts/{video_id}",
        "studio_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "privacy": privacy,
        "publish_at": body["status"].get("publishAt"),
        "playlist": in_playlist,
        "cover_set": False,
        "title": sn["title"],
        "video_file": os.path.relpath(vid, proj).replace("\\", "/"),
        "captions_uploaded": captions_uploaded,
        "comment_posted": comment_posted,
        "comment_id": comment_id,
        "warnings": warnings,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
    }
    save_json(os.path.join(proj, "out", "youtube_upload.json"), result)
    log(f"✔ Tải lên thành công! ID: {video_id}")
    if set_cover:
        put_covers([proj], service=yt, log=log)
        result = uploaded(proj) or result
    if publish_at is not None:
        log(f"  · Hẹn đăng {publish_at.strftime('%d/%m %H:%M')} — YouTube tự chuyển Public đúng giờ. "
            "Khi video đã lên: `studio.py upload-yt --seed-comment` đăng bình luận mồi.")
    else:
        log(f"  · Mở YouTube Studio để duyệt & bật Public/Lên lịch: {result['studio_url']}")
    return result


# ------------------------------------------------------------------ vòng 24: hẹn giờ, lịch tuần, playlist, kiểm kênh
def uploaded(proj):
    """Kết quả lần đăng trước (out/youtube_upload.json) hoặc None."""
    p = os.path.join(proj, "out", "youtube_upload.json")
    if not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        return None
    return d if d.get("video_id") else None


QUOTA = {"captions": 400, "playlist": 50, "thumbnail": 50}      # đơn vị/lệnh; videos.insert tính lượt riêng


def quota_units(srt=True, series=True, cover=True):
    """Đơn vị quota ước tính cho một video, ngoài lượt videos.insert."""
    return QUOTA["captions"] * bool(srt) + QUOTA["playlist"] * bool(series) + (QUOTA["thumbnail"] + 2) * bool(cover)


def cover_file(proj):
    """Bìa 9:16 của dự án (out/cover-9x16.jpg) hoặc None."""
    p = os.path.join(proj, "out", "cover-9x16.jpg")
    return p if os.path.isfile(p) else None


def _wait_processed(yt, ids, timeout=1200, poll=20, log=print):
    """Chờ YouTube xử lý xong từng video → tập id đã sẵn sàng nhận bìa. Đặt bìa sớm hơn: Shorts không nhận bìa dọc."""
    ready, t0 = set(), time.monotonic()
    while True:
        left = [i for i in ids if i not in ready]
        items = yt.videos().list(part="processingDetails", id=",".join(left)).execute().get("items") or []
        ready |= {v["id"] for v in items if (v.get("processingDetails") or {}).get("processingStatus") == "succeeded"}
        if len(ready) == len(ids) or time.monotonic() - t0 > timeout:
            return ready
        log(f"  · Chờ YouTube xử lý video: {len(ready)}/{len(ids)} xong…")
        time.sleep(poll)


def _has_vertical_cover(yt, video_id, tries=6, wait=5):
    """Bìa đã thành ảnh dọc của Shorts chưa (`snippet.thumbnails.shortsAspectRatio`)."""
    for k in range(tries):
        items = yt.videos().list(part="snippet", id=video_id).execute().get("items") or []
        if items and ((items[0].get("snippet") or {}).get("thumbnails") or {}).get("shortsAspectRatio"):
            return True
        if k + 1 < tries:
            time.sleep(wait)
    return False


def put_covers(projs, service=None, dry_run=False, force=False, client_secret=None, log=print):
    """Đặt bìa 9:16 cho các video tool đã tải lên. API nhận bìa Shorts từ 03/11/2026 nhưng chỉ sau khi video xử lý xong.
    Kiểm lại ảnh dọc sau MỖI video; video nào không ra ảnh dọc thì dừng, không đụng các video còn lại.
    Trả [(slug, trạng thái)]."""
    todo, out = [], []
    for proj in projs:
        slug, rec = os.path.basename(os.path.abspath(proj)), uploaded(proj)
        why = ("chưa tải lên YouTube" if not rec else "thiếu out/cover-9x16.jpg" if not cover_file(proj)
               else "đã có bìa" if rec.get("cover_set") and not force else None)
        if why:
            log(f"· {slug}: {why}")
            out.append((slug, why))
        else:
            todo.append((slug, proj, rec))
    if not todo:
        return out
    log(f"▶ Đặt bìa 9:16 cho {len(todo)} video · quota dự kiến ~{len(todo) * (QUOTA['thumbnail'] + 2)} đơn vị")
    if dry_run:
        for slug, proj, _rec in todo:
            log(f"  · {slug}: SẼ đặt {cover_file(proj)}")
        return out + [(slug, "thử") for slug, _, _ in todo]
    yt = service or _authorize(client_secret=client_secret, log=log)
    stop = None
    try:
        ready = _wait_processed(yt, [r["video_id"] for _, _, r in todo], log=log)
    except Exception as ex:  # noqa: BLE001 — video đã lên rồi, lỗi bìa không được làm hỏng cả lượt đăng
        ready, stop = set(), f"không hỏi được trạng thái xử lý: {str(ex)[:120]}"
    for slug, proj, rec in todo:
        state = stop
        if not state and rec["video_id"] not in ready:
            state = "YouTube chưa xử lý xong — chạy lại: upload-yt <slug> --cover-only"
        if not state:
            try:
                yt.thumbnails().set(videoId=rec["video_id"],
                                    media_body=_media_upload(cover_file(proj), "image/jpeg")).execute()
                if _has_vertical_cover(yt, rec["video_id"]):
                    rec["cover_set"], state = True, "đã đặt bìa"
                else:
                    state = "đã gửi bìa nhưng chưa thấy ảnh dọc — kiểm trong YouTube Studio"
                    stop = "bỏ qua vì video trước không ra ảnh dọc"
            except Exception as ex:  # noqa: BLE001
                state = f"chưa đặt được bìa: {str(ex)[:160]}"
        ok = state == "đã đặt bìa"
        if not ok:
            rec.setdefault("warnings", []).append(state)
        save_json(os.path.join(proj, "out", "youtube_upload.json"), rec)
        log(f"  {'✔' if ok else '⚠'} {slug}: {state}")
        out.append((slug, state))
    return out


def rfc3339(dt):
    """datetime có múi giờ → '2026-12-01T00:00:00Z' (UTC) cho status.publishAt."""
    if dt.tzinfo is None:
        raise StudioError("Giờ hẹn đăng phải có múi giờ.")
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_tz(s):
    """'+07:00' | '7' | '-05:00' → tzinfo (máy Windows không có CSDL múi giờ IANA → dùng độ lệch cố định)."""
    m = re.fullmatch(r"([+-]?)(\d{1,2})(?::?(\d{2}))?", str(s or "+07:00").strip())
    if not m:
        raise StudioError(f"Múi giờ '{s}' không hợp lệ (vd +07:00).")
    sign = -1 if m.group(1) == "-" else 1
    return timezone(sign * timedelta(hours=int(m.group(2)), minutes=int(m.group(3) or 0)))


def parse_when(s, tz):
    """'2026-12-01 07:00' | '01/12/2026 07:00' | '01/12 07:00' → datetime có múi giờ."""
    s = " ".join(str(s).split())
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=tz)
        except ValueError:
            pass
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2}) (\d{1,2}):(\d{2})", s)
    if m:
        now = datetime.now(tz)
        d = datetime(now.year, int(m.group(2)), int(m.group(1)), int(m.group(3)), int(m.group(4)), tzinfo=tz)
        return d if d > now - timedelta(days=60) else d.replace(year=now.year + 1)
    raise StudioError(f"Không hiểu giờ '{s}' — dùng 'YYYY-MM-DD HH:MM' hoặc 'DD/MM HH:MM'.")


WEEK_ROW = re.compile(r"^\|\s*[^|]*?(\d{1,2})/(\d{1,2})(?:\s+(\d{1,2}):(\d{2}))?\s*\|[^|]*?`([a-z0-9][a-z0-9-]*)`")


def parse_week(path, at="07:00", tz=None):
    """Lịch tuần ('| Thứ Hai 01/12 [07:00] | **…**<br>`slug` | …') → [(slug, datetime đăng)]."""
    tz = tz or parse_tz("+07:00")
    fb_hh, fb_mm = (int(x) for x in str(at).split(":"))
    now = datetime.now(tz)
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = WEEK_ROW.match(line.strip())
            if not m:
                continue
            hh = int(m.group(3)) if m.group(3) is not None else fb_hh
            mm = int(m.group(4)) if m.group(4) is not None else fb_mm
            d = datetime(now.year, int(m.group(2)), int(m.group(1)), hh, mm, tzinfo=tz)
            if d < now - timedelta(days=60):
                d = d.replace(year=now.year + 1)
            out.append((m.group(5), d))
    return out


def _series_playlist(sb):
    from .. import identity  # noqa: PLC0415
    sr = identity.series(sb.get("series") or "")
    return (sr.get("playlist") or sr.get("name")) if sr else None


def add_to_playlist(yt, video_id, title, log=print):
    """Thêm video vào playlist tên `title` của kênh (chưa có → tạo, công khai). Trả id playlist."""
    pid, tok = None, None
    while pid is None:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
        pid = next((p["id"] for p in r.get("items") or [] if p["snippet"]["title"].strip() == title), None)
        tok = r.get("nextPageToken")
        if not tok:
            break
    if pid is None:
        r = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": title, "defaultLanguage": "en"}, "status": {"privacyStatus": "public"}}).execute()
        pid = r["id"]
        log(f"  ✔ Đã tạo playlist “{title}”")
    body = {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
    for k in range(4):                                     # playlist vừa tạo đôi khi trả 409/5xx tạm thời
        try:
            yt.playlistItems().insert(part="snippet", body=body).execute()
            break
        except Exception as ex:  # noqa: BLE001
            code = getattr(getattr(ex, "resp", None), "status", None)
            if k == 3 or str(code) not in ("409", "500", "502", "503"):
                raise
            time.sleep(2 * (k + 1))
    log(f"  ✔ Đã thêm vào playlist “{title}”")
    return pid


def post_due_comments(client_secret=None, dry_run=False, yes=False, max_age_days=3, log=print):
    """Đăng bình luận mồi cho video tool đã đăng, công khai trong `max_age_days` ngày gần nhất và chưa có bình luận.
    Video cũ hơn được bỏ qua để không dội bình luận hàng loạt lên cả kênh. Mỗi video đi qua đúng `comment_video`
    (kiểm câu chữ, chống trùng). API YouTube không có lệnh ghim → ghim tay. Trả [(slug, trạng thái)]."""
    from ..common import PROJECTS  # noqa: PLC0415
    now = datetime.now(timezone.utc)
    due, out = [], []
    for p in sorted(glob.glob(os.path.join(PROJECTS, "*", "out", "youtube_upload.json"))):
        proj = os.path.dirname(os.path.dirname(p))
        d = uploaded(proj)
        if not d or d.get("comment_posted") or d.get("comment_id"):
            continue
        raw = d.get("publish_at") or d.get("uploaded_at")
        when = datetime.fromisoformat(raw.replace("Z", "+00:00")) if raw else None
        slug = os.path.basename(proj)
        if when is None or now - when > timedelta(days=max_age_days):
            continue
        if when > now:
            out.append((slug, "chờ"))
            log(f"· {slug}: đăng lúc {raw[:16]} UTC — để lần sau")
            continue
        due.append((slug, proj))
    if not due:
        log("· Không có video nào vừa công khai đang chờ bình luận.")
        return out
    yt = _authorize(client_secret=client_secret, log=log)
    for slug, proj in due:
        try:
            r = comment_video(proj, dry_run=dry_run, yes=yes, service=yt, log=log)
            out.append((slug, "thử" if r.get("dry_run") else "đã đăng"))
        except StudioError as ex:
            log(f"⚠ {slug}: {ex}")
            out.append((slug, "bỏ qua"))
    return out


def whoami(client_secret=None, log=print):
    """Đăng nhập (mở trình duyệt nếu chưa có token) → tên + id kênh sẽ nhận video (kiểm ĐÚNG KÊNH trước khi đăng)."""
    yt = _authorize(client_secret=client_secret, log=log)
    r = yt.channels().list(part="snippet,statistics", mine=True).execute()
    items = r.get("items") or []
    if not items:
        raise StudioError("Tài khoản Google này chưa có kênh YouTube.")
    c = items[0]
    return {"id": c["id"], "title": c["snippet"]["title"],
            "subscribers": (c.get("statistics") or {}).get("subscriberCount"),
            "videos": (c.get("statistics") or {}).get("videoCount")}


def schedule_week(path, at="07:00", tz=None, skip=(), dry_run=False, title_idx=0, client_secret=None, set_cover=True,
                  log=print):
    """Đăng + hẹn giờ cả lịch tuần, tải hết rồi mới đặt bìa một lượt (video đầu có thời gian xử lý).
    Bỏ dòng đã qua giờ (+ 20 phút đệm), dự án đã đăng, `skip`. Trả [(slug, kết quả)]."""
    from ..common import PROJECTS  # noqa: PLC0415
    tz = tz or parse_tz("+07:00")
    rows = parse_week(path, at, tz)
    if not rows:
        raise StudioError(f"Không đọc được dòng lịch nào trong {path} (cần '| … dd/mm | … `slug` | …').")
    now = datetime.now(tz)
    yt = None
    out = []
    for slug, when in rows:
        proj = os.path.join(PROJECTS, slug)
        why = ("bỏ qua theo --skip" if slug in skip else "không có dự án" if not os.path.isdir(proj)
               else f"đã đăng ({uploaded(proj)['video_id']})" if uploaded(proj)
               else "giờ đăng đã qua — đăng tay hoặc chọn ngày khác" if when < now + timedelta(minutes=20) else None)
        if why:
            log(f"· {when.strftime('%d/%m %H:%M')} {slug}: {why}")
            out.append((slug, {"skipped": why}))
            continue
        log(f"▶ {when.strftime('%d/%m %H:%M')} {slug}")
        if not dry_run and yt is None:
            yt = _authorize(client_secret=client_secret, log=log)
        res = upload(proj, title_idx=title_idx, publish_at=when, dry_run=dry_run, service=yt,
                     client_secret=client_secret, set_cover=dry_run and set_cover, log=lambda m: log("  " + m))
        out.append((slug, res))
    if set_cover and yt is not None:
        put_covers([os.path.join(PROJECTS, s) for s, r in out if not r.get("skipped")], service=yt, log=log)
    return out


# ------------------------------------------------------------------ Spec 3.3 & 3.4: retitle-yt & comment-yt (an toàn kênh)
_LINK_RE = re.compile(r"https?://|www\.|\b[a-z0-9-]+\.(com|net|org|io|vn|co)\b", re.I)
_BEG_RE = re.compile(r"\b(like and subscribe|smash like|hit the bell|subscribe for more|please subscribe)\b", re.I)


def recent_seed_comments(exclude_proj=None, limit=20):
    """Đọc tối đa `limit` bình luận mồi gần nhất trong các dự án khác để chống lặp."""
    exc = os.path.abspath(exclude_proj) if exclude_proj else None
    found = []
    if not os.path.isdir(PROJECTS):
        return found
    for name in os.listdir(PROJECTS):
        p = os.path.join(PROJECTS, name)
        if not os.path.isdir(p) or (exc and os.path.abspath(p) == exc):
            continue
        sb_p = os.path.join(p, "storyboard.json")
        if not os.path.exists(sb_p):
            continue
        sb = load_json(sb_p, {})
        c = (((sb.get("publish") or {}).get("youtube_shorts") or {}).get("pinned_comment") or "").strip()
        if c:
            found.append((os.path.getmtime(sb_p), c))
    found.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in found[:limit]]


def validate_seed_comment(text, exclude_proj=None):
    """Kiểm luật an toàn kênh cho bình luận mồi (không link, không xin like/sub, không trùng 20 video gần nhất)."""
    s = str(text or "").strip()
    errs = []
    if not s:
        return ["thiếu nội dung pinned_comment trong storyboard."]
    if _LINK_RE.search(s):
        errs.append("bình luận mồi không được chứa link.")
    if _BEG_RE.search(s):
        errs.append("bình luận mồi không được xin like/subscribe.")
    norm = re.sub(r"\s+", " ", s.lower()).strip()
    for prev in recent_seed_comments(exclude_proj=exclude_proj, limit=20):
        if re.sub(r"\s+", " ", prev.lower()).strip() == norm:
            errs.append("bình luận mồi trùng với một trong 20 video gần nhất.")
            break
    return errs


def retitle(
    proj,
    title=None,
    title_idx=None,
    dry_run=False,
    force_title=False,
    yes=False,
    client_secret=None,
    service=None,
    log=print,
):
    """Spec 3.3 — Đổi tiêu đề video đã đăng (tối đa 1 lần, chỉ sau >= 3 ngày công khai).
    Giữ nguyên description, tags, categoryId, ngôn ngữ. In quota dự kiến (51 đơn vị)."""
    from datetime import datetime, timezone

    from .. import seo

    rec_path = os.path.join(proj, "out", "youtube_upload.json")
    rec = load_json(rec_path, {})
    vid = rec.get("video_id")
    if not vid:
        raise StudioError("Dự án chưa có out/youtube_upload.json (video_id).")

    hist_path = os.path.join(proj, "out", "title_history.json")
    hist = load_json(hist_path, [])
    if isinstance(hist, dict):
        hist = hist.get("history") or []
    if len(hist) >= 1:
        raise StudioError(f"Từ chối đổi tiêu đề: video {vid} đã đổi tiêu đề 1 lần (an toàn kênh: tối đa 1 lần/video).")

    sb = load_json(os.path.join(proj, "storyboard.json"), {})
    if not title:
        titles = ((sb.get("publish") or {}).get("youtube_shorts") or {}).get("titles") or []
        idx = (title_idx - 1) if title_idx else 0
        if idx < 0 or idx >= len(titles):
            raise StudioError(f"Không có phương án tiêu đề #{title_idx} trong storyboard.")
        title = titles[idx]
    title = str(title).strip()

    t_errs = seo.check_title(title, sb)
    if t_errs and not force_title:
        raise StudioError("Tiêu đề chưa đạt kiểm tra (--force-title để bỏ qua): " + "; ".join(t_errs))

    log("Quota dự kiến: 51 đơn vị (1 videos.list + 50 videos.update).")
    yt = service or _authorize(client_secret=client_secret, log=log)
    resp = yt.videos().list(part="snippet,status,statistics", id=vid).execute()
    items = resp.get("items") or []
    if not items:
        raise StudioError(f"Không tìm thấy video {vid} trên YouTube.")
    item = items[0]
    status = item.get("status") or {}
    if status.get("privacyStatus") != "public":
        raise StudioError(
            f"Từ chối đổi tiêu đề: video {vid} đang ở trạng thái '{status.get('privacyStatus')}' (chưa public)."
        )

    snippet = dict(item.get("snippet") or {})
    pub_raw = snippet.get("publishedAt") or status.get("publishAt")
    if pub_raw:
        pub_dt = datetime.fromisoformat(pub_raw.replace("Z", "+00:00"))
        age_days = (datetime.now(timezone.utc) - pub_dt).total_seconds() / 86400.0
        if age_days < 3.0:
            raise StudioError(
                f"Từ chối đổi tiêu đề: video mới công khai {age_days:.1f} ngày (< 3 ngày theo luật an toàn kênh)."
            )

    old_title = snippet.get("title", "")
    new_snippet = {
        "title": title,
        "description": snippet.get("description", ""),
        "tags": list(snippet.get("tags") or []),
        "categoryId": snippet.get("categoryId", "27"),
    }
    if snippet.get("defaultLanguage"):
        new_snippet["defaultLanguage"] = snippet["defaultLanguage"]
    if snippet.get("defaultAudioLanguage"):
        new_snippet["defaultAudioLanguage"] = snippet["defaultAudioLanguage"]

    body = {"id": vid, "snippet": new_snippet}
    if dry_run:
        log(f"[dry-run] videos.update({vid}): '{old_title}' → '{title}'")
        return {"dry_run": True, "video_id": vid, "old_title": old_title, "new_title": title, "body": body}

    if not yes:
        ans = input(f"Xác nhận đổi tiêu đề {vid}: '{old_title}' → '{title}'? (y/N): ").strip().lower()
        if ans != "y":
            raise StudioError("Đã huỷ đổi tiêu đề.")

    yt.videos().update(part="snippet", body=body).execute()
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "video_id": vid,
        "old_title": old_title,
        "new_title": title,
        "views": int((item.get("statistics") or {}).get("viewCount") or 0),
    }
    hist.append(entry)
    save_json(hist_path, hist)
    log(f"✔ Đã đổi tiêu đề {vid} → '{title}' (lưu out/title_history.json).")
    return entry


def comment_video(
    proj,
    dry_run=False,
    yes=False,
    client_secret=None,
    service=None,
    log=print,
):
    """Spec 3.4 — Đăng 1 bình luận mồi cho video ĐÃ CÔNG KHAI (quota dự kiến: 52 đơn vị)."""
    from datetime import datetime, timezone

    rec_path = os.path.join(proj, "out", "youtube_upload.json")
    rec = load_json(rec_path, {})
    vid = rec.get("video_id")
    if not vid:
        raise StudioError("Dự án chưa có out/youtube_upload.json (video_id).")
    if rec.get("comment_id") or rec.get("comment_posted"):
        raise StudioError(f"Video {vid} đã đăng bình luận mồi ({rec.get('comment_id')}) — mỗi video chỉ 1 bình luận.")

    sb = load_json(os.path.join(proj, "storyboard.json"), {})
    text = (((sb.get("publish") or {}).get("youtube_shorts") or {}).get("pinned_comment") or "").strip()
    errs = validate_seed_comment(text, exclude_proj=proj)
    if errs:
        raise StudioError("Bình luận mồi không đạt kiểm tra: " + "; ".join(errs))

    log("Quota dự kiến: 52 đơn vị (1 videos.list + 1 commentThreads.list + 50 commentThreads.insert).")
    yt = service or _authorize(client_secret=client_secret, log=log)
    vresp = yt.videos().list(part="status", id=vid).execute()
    items = vresp.get("items") or []
    if not items or (items[0].get("status") or {}).get("privacyStatus") != "public":
        raise StudioError(f"Từ chối đăng bình luận: video {vid} chưa ở trạng thái public.")

    existing = yt.commentThreads().list(part="snippet", videoId=vid, maxResults=20).execute().get("items") or []
    norm = re.sub(r"\s+", " ", text.lower()).strip()
    for it in existing:
        top = (((it.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or {}).get("textOriginal") or ""
        if re.sub(r"\s+", " ", top.lower()).strip() == norm:
            raise StudioError(f"Video {vid} đã có bình luận mồi tương tự trên YouTube.")

    studio_url = f"https://studio.youtube.com/video/{vid}/comments"
    body = {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}
    if dry_run:
        log(f"[dry-run] commentThreads.insert({vid}): {text!r}\n  Ghim thủ công tại: {studio_url}")
        return {"dry_run": True, "video_id": vid, "text": text, "studio_url": studio_url}

    if not yes:
        ans = input(f"Xác nhận đăng bình luận mồi lên {vid}: {text!r}? (y/N): ").strip().lower()
        if ans != "y":
            raise StudioError("Đã huỷ đăng bình luận.")

    res = yt.commentThreads().insert(part="snippet", body=body).execute()
    cid = res.get("id") or "posted"
    rec["comment_posted"], rec["comment_id"] = True, cid
    rec["comment_posted_at"] = datetime.now(timezone.utc).isoformat()
    save_json(rec_path, rec)
    log(f"✔ Đã đăng bình luận {cid}. Ghim thủ công trong Studio: {studio_url}")
    return {"video_id": vid, "comment_id": cid, "studio_url": studio_url}
