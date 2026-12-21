"""Đăng video lên TikTok qua Content Posting API (Direct Post) — app chưa audit thì bài luôn ở chế độ riêng tư (SELF_ONLY).

Lệnh:
    python studio.py tiktok-login                      # đăng nhập 1 lần (mở trình duyệt, PKCE, redirect localhost)
    python studio.py tiktok-post <slug> [--dry-run]    # đăng video đã có out/tiktok/ (tiktok-kit) ở chế độ riêng tư
    python studio.py tiktok-post --status <publish_id>

Biến môi trường (file .env ở gốc repo, KHÔNG commit): TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET,
TIKTOK_REDIRECT_URI (mặc định http://localhost:8765/callback/). Token lưu ở ~/.forward_studio/tiktok_token.json (ngoài repo).
Bài ở SELF_ONLY: chủ kênh tự đổi sang "Mọi người" trong app TikTok. API không có trường hẹn giờ.
"""
import base64
import hashlib
import http.server
import json
import os
import secrets
import threading
import time
import urllib.parse
import webbrowser

import requests

from ..core.common import PROJECTS, StudioError, env, load_json

AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com"
SCOPES = "user.info.basic,video.publish,video.upload"
DEFAULT_REDIRECT = "http://localhost:8765/callback/"
TOKEN_PATH = os.path.join(os.path.expanduser("~"), ".forward_studio", "tiktok_token.json")
MIN_CHUNK = 5 * 1024 * 1024      # TikTok: video < 5 MB gửi nguyên một mảnh; mảnh nhỏ nhất 5 MB (guide media-transfer)
CHUNK = 10 * 1024 * 1024
TITLE_MAX_UTF16 = 2200


def _client():
    key, secret = env("TIKTOK_CLIENT_KEY"), env("TIKTOK_CLIENT_SECRET")
    if not key or not secret:
        raise StudioError("Thiếu TIKTOK_CLIENT_KEY / TIKTOK_CLIENT_SECRET trong .env ở gốc repo.")
    return key, secret


def utf16_len(s):
    return len(s.encode("utf-16-le")) // 2


def pkce_pair(style="hex"):
    """TikTok desktop: code_challenge = SHA256(verifier) dạng hex (khác RFC 7636). TIKTOK_PKCE=b64 đổi sang base64url."""
    verifier = secrets.token_urlsafe(64)[:96]
    digest = hashlib.sha256(verifier.encode()).digest()
    chal = base64.urlsafe_b64encode(digest).decode().rstrip("=") if style == "b64" else digest.hex()
    return verifier, chal


def _save_token(d):
    now = int(time.time())
    d["access_expires_at"] = now + int(d.get("expires_in", 0))
    d["refresh_expires_at"] = now + int(d.get("refresh_expires_in", 0))
    os.makedirs(os.path.dirname(TOKEN_PATH), exist_ok=True)
    with open(TOKEN_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)
    try:
        os.chmod(TOKEN_PATH, 0o600)
    except OSError:
        pass


def _token_request(data):
    r = requests.post(f"{API}/v2/oauth/token/", data=data, timeout=30,
                      headers={"Content-Type": "application/x-www-form-urlencoded"})
    d = r.json()
    if "access_token" not in d:
        raise StudioError(f"TikTok từ chối token: {d.get('error')} — {d.get('error_description') or d}")
    return d


def login(log=print):
    key, secret = _client()
    redirect = env("TIKTOK_REDIRECT_URI") or DEFAULT_REDIRECT
    verifier, chal = pkce_pair(env("TIKTOK_PKCE") or "hex")
    state = secrets.token_urlsafe(16)
    q = {"client_key": key, "scope": env("TIKTOK_SCOPES") or SCOPES, "response_type": "code",
         "redirect_uri": redirect, "state": state,
         "code_challenge": chal, "code_challenge_method": "S256"}
    url = AUTH_URL + "?" + urllib.parse.urlencode(q)
    u = urllib.parse.urlparse(redirect)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in p.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h3>Đã nhận quyền TikTok. Đóng tab này và quay lại terminal.</h3>".encode())

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer((u.hostname, u.port or 80), H)
    t = threading.Thread(target=srv.handle_request, daemon=True)
    t.start()
    log("Mở trình duyệt để cấp quyền… (nếu không tự mở, dán link này):\n  " + url)
    webbrowser.open(url)
    t.join(timeout=300)
    srv.server_close()
    if got.get("state") != state or "code" not in got:
        raise StudioError(f"Không nhận được mã cấp quyền hợp lệ: {got or 'hết 5 phút'}")
    d = _token_request({"client_key": key, "client_secret": secret, "code": urllib.parse.unquote(got["code"]),
                        "grant_type": "authorization_code", "redirect_uri": redirect, "code_verifier": verifier})
    _save_token(d)
    log(f"✔ Đăng nhập xong (open_id={d.get('open_id')}, scope={d.get('scope')}). Token lưu ở {TOKEN_PATH}")
    return d


def access_token():
    if not os.path.isfile(TOKEN_PATH):
        raise StudioError("Chưa đăng nhập TikTok — chạy: python studio.py tiktok-login")
    d = load_json(TOKEN_PATH)
    if time.time() < d.get("access_expires_at", 0) - 120:
        return d["access_token"]
    if time.time() >= d.get("refresh_expires_at", 0):
        raise StudioError("Refresh token hết hạn (180 ngày) — chạy lại: python studio.py tiktok-login")
    key, secret = _client()
    nd = _token_request({"client_key": key, "client_secret": secret, "grant_type": "refresh_token",
                         "refresh_token": d["refresh_token"]})
    _save_token(nd)          # refresh token xoay vòng: luôn ghi bản mới
    return nd["access_token"]


def _post(path, body, token):
    r = requests.post(f"{API}{path}", json=body, timeout=60, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"})
    try:
        d = r.json()
    except ValueError:
        raise StudioError(f"TikTok trả HTTP {r.status_code} không phải JSON") from None
    err = d.get("error") or {}
    if err.get("code") not in (None, "ok"):
        raise StudioError(f"TikTok {path}: {err.get('code')} — {err.get('message')} (log_id {err.get('log_id')})")
    return d.get("data") or {}


def creator_info(token):
    return _post("/v2/post/publish/creator_info/query/", {}, token)


def chunk_plan(size):
    """Video < 5 MB: một mảnh. Còn lại mảnh 10 MB; phần dư gộp vào mảnh cuối (mảnh cuối ≥ 5 MB)."""
    total = size // CHUNK
    if size < MIN_CHUNK or total < 2:        # nhỏ hơn 2 mảnh đầy đủ: gửi nguyên một mảnh (chunk_size = video_size)
        return size, 1
    return CHUNK, total


def build_post_info(caption, privacy, is_aigc=False):
    if utf16_len(caption) > TITLE_MAX_UTF16:
        raise StudioError(f"Caption {utf16_len(caption)} > {TITLE_MAX_UTF16} (UTF-16).")
    return {"title": caption, "privacy_level": privacy, "disable_comment": False, "disable_duet": False,
            "disable_stitch": False, "brand_content_toggle": False, "brand_organic_toggle": False,
            "is_aigc": bool(is_aigc)}


def upload_file(upload_url, path, chunk, total, log=print):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        for i in range(total):
            n = chunk if i < total - 1 else size - chunk * (total - 1)
            data = f.read(n)
            first, last = chunk * i, chunk * i + n - 1
            r = requests.put(upload_url, data=data, timeout=600, headers={
                "Content-Type": "video/mp4", "Content-Length": str(n), "Content-Range": f"bytes {first}-{last}/{size}"})
            if r.status_code not in (201, 206):
                raise StudioError(f"Tải mảnh {i + 1}/{total} lỗi HTTP {r.status_code}: {r.text[:200]}")
            log(f"  mảnh {i + 1}/{total} ({r.status_code})")


def fetch_status(publish_id, token):
    return _post("/v2/post/publish/status/fetch/", {"publish_id": publish_id}, token)


def post_one(slug, dry_run=False, log=print):
    kit = os.path.join(PROJECTS, slug, "out", "tiktok")
    kj = os.path.join(kit, "kit.json")
    if not os.path.isfile(kj):
        raise StudioError(f"Chưa có kit — chạy: python studio.py tiktok-kit {slug}")
    k = load_json(kj)
    if k.get("api_publish_id"):
        raise StudioError(f"'{slug}' đã gửi lên TikTok (publish_id {k['api_publish_id']}) — không gửi lại.")
    mp4 = os.path.join(kit, os.path.basename(k["mp4"]))
    with open(os.path.join(kit, "caption.txt"), encoding="utf-8") as f:
        caption = f.read().strip()
    sb = load_json(os.path.join(PROJECTS, slug, "storyboard.json"), {})
    from . import seo  # noqa: PLC0415
    label = (k.get("ai_label") or "").lower()
    aigc = (("bắt buộc" in label or "nên bật" in label) and "không" not in label) or seo.altered_content(sb) is True
    size = os.path.getsize(mp4)
    chunk, total = chunk_plan(size)
    log(f"{slug}: {size / 1e6:.1f} MB · {total} mảnh · caption {utf16_len(caption)} ký tự · AI={aigc} · riêng tư")
    if dry_run:
        log("[DRY-RUN] không gọi TikTok.")
        return {"dry_run": True}
    token = access_token()
    ci = creator_info(token)
    if "SELF_ONLY" not in (ci.get("privacy_level_options") or []):
        raise StudioError(f"Tài khoản {ci.get('creator_username')} không có SELF_ONLY: "
                          f"{ci.get('privacy_level_options')}")
    dur = probe_duration(mp4)
    if dur and dur > ci.get("max_video_post_duration_sec", 600):
        raise StudioError(f"Video {dur:.0f}s vượt giới hạn {ci['max_video_post_duration_sec']}s của tài khoản.")
    log(f"Tài khoản: @{ci.get('creator_username')} ({ci.get('creator_nickname')})")
    data = _post("/v2/post/publish/video/init/", {
        "post_info": build_post_info(caption, "SELF_ONLY", aigc),
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk,
                        "total_chunk_count": total}}, token)
    pid = data["publish_id"]
    upload_file(data["upload_url"], mp4, chunk, total, log)
    k["api_publish_id"], k["api_privacy"] = pid, "SELF_ONLY"
    with open(kj, "w", encoding="utf-8") as f:
        json.dump(k, f, ensure_ascii=False, indent=2)
    for _ in range(30):
        st = fetch_status(pid, token)
        log(f"  trạng thái: {st.get('status')} {st.get('fail_reason') or ''}")
        if st.get("status") in ("PUBLISH_COMPLETE", "FAILED"):
            return {"publish_id": pid, **st}
        time.sleep(5)
    return {"publish_id": pid, "status": "PROCESSING"}


def probe_duration(path):
    try:
        from ..core.common import probe  # noqa: PLC0415
        return float((probe(path) or {}).get("duration") or 0)
    except Exception:  # noqa: BLE001
        return 0.0
