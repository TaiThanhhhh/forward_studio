# Hướng dẫn thiết lập Gemini CLI & Antigravity cho `forward_studio` (PHẦN K)

Tài liệu này gom cấu hình context gọn, skill nạp theo nhu cầu, hook an toàn và thói quen phiên tiết kiệm token.
Repo chạy song song được trên cả **Gemini CLI**, **Antigravity** và **Claude Code** (`.claude/` được giữ nguyên).

## 1. Cấu trúc dùng chung & riêng từng công cụ
- `AGENTS.md`: nguồn hướng dẫn duy nhất (< 200 dòng).
- `GEMINI.md` và `CLAUDE.md`: import trực tiếp `@AGENTS.md` + tối đa 10 dòng thiết yếu.
- `.agents/skills/`: 10 skill nạp theo nhu cầu (`black-lab-toon`, `story-film`, `season-theme`, `niche-research`, `three-engine`, `html-engine`, `qa-rules`, `plan-rules`, `config-rules`, `publish-safety`).
- `.geminiignore`: ẩn các thư mục/file khổng lồ (`vendor/`, `config/assets3d.json`, `config/set_dressing.json`, `qa/visreg/`, `assets/fonts/`, `projects/*/out/`) khỏi công cụ đọc file của Gemini (mã Python/Node vẫn đọc bình thường).
- `.gemini/settings.json` (Gemini CLI) và `.agents/hooks.json` (Antigravity): cùng gọi `scripts/agent_hook.py`.

## 2. Kích hoạt lần đầu với Gemini CLI
Khi chạy `gemini` lần đầu trong thư mục `forward_studio`, hãy chọn **Trust folder** để Gemini CLI kích hoạt project skills (`.agents/skills/`), project hooks (`.gemini/settings.json`) và custom commands/agents (`.gemini/`).
Sau khi trust, kiểm tra danh sách skill bằng:
```powershell
gemini skills list --all
```

## 3. Hook tự động (`scripts/agent_hook.py`)
- **BeforeTool / PreToolUse (`python scripts/agent_hook.py before`):**
  - Trả `{"decision": "deny"}` nếu cố ghi/sửa `.env*`, `*client_secret*.json`, `config/yt_token.json`.
  - Trả `{"decision": "deny"}` nếu chạy `git push` lên nhánh `main`.
  - Trả `{"decision": "deny"}` nếu chạy `upload-yt`, `retitle-yt`, `comment-yt`, `tiktok-post` mà thiếu `--dry-run` (trừ `--auth`, `--status`).
- **AfterTool / PostToolUse (`python scripts/agent_hook.py after`):**
  - Tự chạy `python -m ruff check --fix <file.py>` đúng file Python vừa sửa và chỉ báo tối đa 20 dòng lỗi còn lại.

## 4. Lệnh tra cứu ngắn & 5 cổng gọn
- Tra model/icon: `python studio.py assets search "<từ>" --limit 10` (thêm `--svg` cho 2D)
- Tra cấu hình: `python studio.py config get pace.hook_sec` · `python studio.py config get story_film`
- Tra đạo cụ nền: `python studio.py dressing list` · `python studio.py dressing list --location home_kitchen`
- Chạy 5 cổng bắt buộc (1 dòng/cổng, tối đa 20 dòng lỗi): `python scripts/gates.py` (hoặc `--fast` bỏ `smoke` khi đang sửa, trước commit chạy đủ 5 cổng)
- Chế độ in gọn cho QA/render: thêm `--brief-output` vào `studio.py video`, `studio.py make`, `studio.py facts`, `studio.py policy`.

## 5. Thói quen phiên tiết kiệm token (K6)
- **Dọn ngữ cảnh giữa hai việc khác nhau:** dùng `/clear` (Gemini CLI) hoặc mở phiên mới (Antigravity) khi chuyển sang chủ đề/video không liên quan.
- **Nén khi phiên dài:** dùng `/compress` (Gemini CLI) hoặc `/compact` (Antigravity) trước khi context đầy.
- **Theo dõi token:** dùng `/stats` trong Gemini CLI; với `brief.md`, `vidlib/plan/brief.py` tự in số ký tự & ước lượng token so với `config/channel.json → brief_budget`.
- **Checkpointing:** bật checkpointing (`gemini --checkpointing` hoặc cấu hình trong settings người dùng) để quay lại ngay khi một lần sửa hỏng.
- **Phân vai subagent & model:**
  - Việc đọc rộng codebase / dàn shot / rà soát khung hình / kiểm chứng nguồn giao cho subagent (`director`, `harsh-viewer`, `fact-checker`, `research`) để chỉ bản tóm tắt gọn quay về phiên chính.
  - Việc máy móc (kiểm nguồn `fact-checker`, tra cứu, chạy test lặp) dùng model nhẹ/rẻ hơn; việc thiết kế kiến trúc và chỉ đạo hình ảnh dùng model mạnh nhất.
