# Look POV: "1 minute as a …" (đang thử, chưa phải mặc định)

Mục tiêu: người xem LÀ nhân vật (muỗi, hồng cầu, giọt mồ hôi), không phải người đứng xem.
Code: `engines/closeup/clips_pov.py`. Chạy thử:
`blender -b -P engines/closeup/render.py -- --clip pov_skin pov_wood --out <thư mục> --n 90 --frames 25,75 --scale 40 --samples 48`

## Hai reel mẫu làm gì (tháo ra từ khung hình, 29/12/2026)

**A. `tblabs.studio`: "1 minute in the life of a squirrel"** (reel DhbIqKRRz_N, 61,5 s, Blender Cycles)
- Một cú máy liền, không lời đọc. Chữ duy nhất là tiêu đề hai dòng ở phần tư trên của khung.
- Khung đầu có mối nguy (diều hâu trên trời). Sau đó: chạy → leo → hang tối → nhảy → tìm hạt → diều hâu quay lại → về hang. Cuối khớp đầu nên lặp được.
- Mép dưới khung luôn có "mình": hai chân trước, hoặc hạt dẻ ngậm trong miệng.
- Ống kính rất rộng sát đất; nhoè chuyển động toả ra từ tâm khi chạy; chớp mắt để giấu chỗ nối.
- Tương phản nơi chốn: rừng sáng nhiều sương ↔ hang nâu tối với một cột nắng.
- Tác giả ghi: 1.845 khung, khoảng 11 giờ 30 phút dựng.

**B. `almind_ai`: capybara mặc đồ cây thông** (reel DhWE4biySmN, 15 s, Blender)
- Cùng model, cùng Blender; khác nhau ở mô tả. Bản kém: khối trơn, một màu, đèn đều. Bản đẹp: lông thật, ria, tuyết đọng trên cành, đèn nhỏ ấm trên nền lạnh, nét nông, vật nhỏ quanh chân.
- Có một nhịp lộ lưới xám trước khi hiện màu: hợp làm đoạn hậu trường.

**Mã nguồn mở cùng kiểu với A:** `Zambrini/squirrel-view-opus-5-6` (README ghi giấy phép MIT). Con số tham khảo: mắt cá 100°, 98.000 sợi lông mỗi chân, 26–56 mẫu, màn trập 0,42, sương/bụi/chói/hạt làm ở hậu kỳ, tiếng tổng hợp theo đúng mốc chuyển động.

## Công thức trong engine

| Thành phần | Hàm | Ghi chú |
|---|---|---|
| Mắt, nhấp nhô, nghiêng đầu | `eyes()` | ống 19–21 mm trên khung dọc, màn trập 0,6 |
| Chớp mắt | `lids()` | nằm trong cảnh, đặt khoá theo khung |
| Sương và vệt nắng | `air()` + `sun()` | tán xạ thật; nắng phải ở phía trước mặt (ngược sáng) |
| Lông, rêu | `fur()` | sợi thật, ngả theo hướng, gom lọn |
| Tay, chân, vòi | `limb()` | mặt lưới phải quay ra ngoài, nếu không lông mọc vào trong |
| Lá, vỏ cây, da | `_leaf`, `_trunk`, `_skin` | gân lá, vỏ nứt nổi khối, ô da và lỗ chân lông |

Cảnh cỡ milimét thì dùng 1 đơn vị = 1 mm; khẩu độ khi đó phải rất nhỏ (`fstop` khoảng 0,13).

## Luật khi làm phim thật
1. Ba lớp trong mọi khung: phần thân của mình (gần, hơi nhoè) → đích đến (nét) → nơi chốn (sương hoặc đốm sáng).
2. Trong 1 giây đầu phải biết mình là ai và đang gặp nguy gì.
3. Mỗi 6–10 giây đổi nơi chốn hoặc ánh sáng; chỗ nối giấu bằng chớp mắt, khoảng tối hoặc nhoè nhanh.
4. Mỗi phim có ít nhất một dữ kiện cơ thể có nguồn, thể hiện bằng hành động.
5. Mỗi tập một cấu trúc truyện khác nhau. YouTube coi video cùng khuôn, cùng kết cục là nội dung không nguyên bản.
6. Tự viết cảnh và nhân vật, không chép lại truyện con sóc.
