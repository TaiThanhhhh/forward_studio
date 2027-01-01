# Làm một phim Blender (D-057)

Một phim = ba file, mỗi luồng chỉ sửa phim của mình:

| File | Chạy ở | Chứa |
|---|---|---|
| `scripts/films/text/<key>.json` | – | lời, nguồn, nhãn, bìa, ghi chú hình `picture` |
| `scripts/films/<key>.py` | Python thường | `CAMS`, `COVERS`, `FOLEY`, `SOUNDS` (dùng `kit.py`) |
| `engines/closeup/films/<key>.py` | trong Blender | `STAGES = {"tên": hàm(S)}`: người, đồ, ánh sáng, chuyển động |

Đồ nghề chung (chỉ đọc): `world.py` (S), `moves.py` (dáng, bước đi, hành động), `wardrobe.py` (quần áo, tóc, người nền), `places.py` (nơi chốn),
`props.py` (đồ vật), `rig.py` (vật liệu, đèn), `tunnel.py` + `clips_*.py` + `inner.py` (bên trong cơ thể). Thiếu gì thì viết trong file của phim.

## Quy trình
```
python scripts/films/make.py words  <key>              khung bắt đầu của từng từ (giọng đã đọc xong)
python scripts/films/make.py stills <key> C01 C02      ảnh thử: 3 khung mỗi góc máy → qa/_fit/<slug>/tam.jpg (xem bằng mắt)
python scripts/films/make.py draft  <key> C04 C05      bản nháp có tiếng, xem chuyển động
python scripts/films/make.py sounds                    tên tiếng động, nền tiếng của nơi chốn
```
Bản thật do hàng chờ dựng (`render_queue.py`), không tự chạy `final`.

## Mẫu
```python
# scripts/films/demo.py
from scripts.films.kit import cam, rhythm, sound
CAMS = [
    cam("moon", ("C01", 0, (0.6, -2.2, 0.4), ("@feather", 0, 0, 0), 50, {"fstop": 2.8}), ("C01", 1, (0.2, -1.4, 0.2), ("@feather", 0, 0, 0), 50)),
    cam("moon", ("C02", 0, (3, -5, 1.2), ("hero.chest", 0, 0, 0), 35), ("C02", "Moon", (1.2, -4, 1.6), ("hero.eyes", 0, 0, 0), 40), chip=[0.5, 0.18]),
]
COVERS = [("C03", 0.5, 1.0), ("C01", 0.6, 1.0), ("C13", 0.7, 1.0)]      # khung bìa T1, T2, T3: (câu, u, độ phóng)
FOLEY = [sound("C03", "hit", "thud", -6), rhythm(("C04", 0), ("C04", 1), "step_road", 0.55, -12)]
SOUNDS = {"moon": "moon"}                                                 # sân khấu → nền tiếng
# engines/closeup/films/demo.py
import moves, places, props, wardrobe
from mathutils import Vector
def moon(S):
    drop = S.f("C03", "hit")
    S.person("hero", base=moves.STAND, keys=[(S.f("C02", "dropped"), {"curlR": 0.1, "curlL": 0.1}, 4)], look={"suit": "astronaut"})
    S.track("feather", lambda g: Vector((0.3, -0.4, ...)))
    if S.ghost:
        return
    places.moon(S)
    ...
STAGES = {"moon": moon}
```

## Luật hình (chủ kênh đã góp ý, bắt buộc)
1. **Nhiều góc máy, góc nào cũng lướt êm.** Phim ngắn (45–55 s) 20–28 góc, phim dài (70–85 s) 32–44 góc; mỗi góc 1,2–4 giây, cắt đúng từ khoá. Đổi cỡ cảnh rõ rệt giữa hai góc liền nhau (toàn, trung, cận, siêu cận, trong cơ thể); không một máy lượn qua lượn lại. Máy không đi quá nhanh: vật chính không trôi quá 1/3 bề ngang khung trong 0,5 giây, trừ khi bám theo vật rơi hay người chạy.
2. **Chui vào trong thật:** nói tới cơ, tim, mạch, dây thần kinh, không khí, lực thì máy vào tận nơi, thấy cơ chế chạy.
3. **Đúng vật lý và tiếp xúc:** chân không lún, không trượt; tay thật sự cầm vật (gắn theo xương `hand`); rơi theo g của nơi đó; vật nặng thì người ghì, gập gối, lấy đà. Thứ tự: mắt, đầu, thân, tay.
4. **Có hồn:** một nhân vật xuyên suốt, muốn gì đó, bất ngờ, hiểu ra. Mặt đổi theo từ (ít nhất 5 nét mặt khác nhau trong phim), có cận mặt ở câu cảm xúc. Phía sau luôn có người và vật sống động.
5. **Vật và phông đúng câu đang đọc.** Nhìn nửa giây là biết đang ở đâu, vật gì. Không nền đen trống, không chữ trong cảnh, không logo.
   **Đồ vật hiện đại, đời thường, chi tiết** (chủ kênh, 26/12/2026): kiểu dáng thập niên 2020 mà người xem đang dùng (xe điện đèn LED mảnh, điện thoại viền mỏng, giày chạy đế xốp dày, căn hộ hiện đại), có mép vát, đường may, ốc vít, vết dùng, đúng kích thước thật; không vật nào trông như khối hộp. Cảnh lịch sử (1854, 1945, 1971) thì đúng thời của nó.
   **Người thật** (Einstein, phi hành gia, Otis, vận động viên, người giữ kỷ lục) không bao giờ có gương mặt: chỉ quay từ sau lưng, bàn tay, bóng người, mũ kín kính hoặc rất xa. Tai nạn có thật: không dựng xác xe, thương tích.
   Chi tiết ở cả **chuyển động** (chỉnh lại tay cầm, lau mồ hôi, nhìn quanh, vải lay theo), **bối cảnh** (ba lớp xa gần, người và xe thật sự làm việc của mình) và **góc máy** (ống kính, độ cao và lý do rõ ràng: theo mắt nhân vật, theo vật, soi chi tiết).
6. **Chiều sâu:** tiền cảnh, giữa, hậu cảnh; ánh chính ấm, viền lạnh; nét nông vừa phải (`fstop` 2–5.6); máy ở 0,3–1,6 m là chính.
   **Mặt phải đọc được trên điện thoại:** cảnh ngược sáng vẫn cần một nguồn ấm, mềm hắt lên mặt. Không lấy hông hay thân làm tâm khung, không cắt mất đầu trừ khi quay chân, tay hoặc vật.
7. **Khung dọc 9:16:** chủ thể ở giữa, mặt nằm trong 15–62 % chiều cao; phụ đề nằm quanh 70–80 % nên đừng để điều quan trọng ở đó. Nhãn (`chip=[x, y]`, mặc định [0.5, 0.18]) không được đè mặt.
8. **Khung đầu** đã có người hoặc vật đang chuyển động; **khung cuối** khớp khung đầu để phim lặp.
   **Giây 0–3 và 4–7 (D-059, phim đăng từ 08/01/2027):** khung đầu phải thấy ngay điều lạ, tắt tiếng vẫn hiểu. Giây 4–7 là chỗ mất khách nhiều nhất: đổi hẳn nơi chốn và cỡ cảnh, cho một hình trái với điều vừa đoán rồi mới giải thích.
   **Bớt cảnh người đứng giữa khung quay ngang bụng:** ưu tiên cận cảnh vật, trong cơ thể, so sánh kích thước; toàn thân chỉ khi có hành động.
9. **Cấm:** thân trên hay hông trần, tư thế gợi cảm, máu me, thương hiệu, người thật có thể nhận ra.
10. **Nhẹ:** một sân khấu dưới ~2,5 triệu tam giác, dưới 3 giây mỗi khung ở bản thật. Người nền dùng `S.person(..., extra=True)`.

## Kỹ thuật dễ sai
- `S.frames` là khung theo câu đang dựng, `S.film` là khung cả phim. Đặt keyframe bằng `S.move` / `S.value` với hàm của khung phim. Không dùng biến ngẫu nhiên không có seed, không mô phỏng cần chạy từ đầu.
- Một sân khấu được dựng lại cho từng câu; câu nào cũng phải tự dựng ra đúng trạng thái ở khung đó.
- Mốc máy trong một góc phải đi tới theo thời gian; góc sau bắt đầu ở mốc đầu tiên của nó. Mỗi câu phải có một góc bắt đầu ở `u = 0` của câu đó hoặc nối tiếp từ câu trước.
- Người dựng trước, rồi `if S.ghost: return`, rồi mới dựng đồ.

## Việc của đạo diễn một phim (đọc hết trước khi bắt đầu)
1. Đọc file này, `text/<key>.json` (nhất là `picture`), docstring đầu của `world.py`, `moves.py`, `wardrobe.py`, `places.py`, `props.py`. Không đọc cả file đồ nghề; tra hàm bằng grep.
2. `make.py words <key>` để lấy mốc từ thật. Viết danh sách góc máy trước, rồi mới dựng từng sân khấu.
3. Làm từng sân khấu: viết, `stills` đúng các câu của sân khấu đó với `--n 1` rồi `--n 2`, **mở ảnh ra xem**, sửa. Khoảng 3 vòng một sân khấu; không chụp lại câu đã đạt.
4. Tự hỏi với từng góc: nhìn nửa giây có hiểu câu đang đọc không? Người có thật sự cầm, đứng, đẩy không? Vật có đúng cỡ, hiện đại, chi tiết không? Góc này khác góc trước về cỡ cảnh không? Có gì đang sống ở phía sau không?
5. Kiểm chuyển động ở 2–3 câu có hành động khó nhất: `stills <key> C05 --n 10 --scale 30` rồi xem các khung liền nhau (không trượt chân, không xuyên vật, không giật). Không `draft` cả phim: rất lâu.
6. Đủ `CAMS` (câu nào cũng có góc), `COVERS`, `FOLEY`, `SOUNDS`. `ruff check` sạch hai file của mình. Xong thì `python scripts/films/render_queue.py add <key>`.
- Mỗi file mã dưới 1200 dòng (có bài kiểm). Phim lớn thì tách sân khấu ra `engines/closeup/films/<key>_<tên>.py` rồi `import` từ `<key>.py`.
- Chỉ sửa file của phim mình và lỗi nhỏ ở `text/<key>.json` (không đổi `vo`: giọng đã thu). Lỗi ở đồ nghề chung thì nhắn "main" một câu, tạm vá trong file của mình.
- Không commit, không tải, không cài, không gọi mạng, không chạy `final`, không đụng phim khác, `HANDOFF_*.md`, `ideas/`, `out/`. Dừng tiến trình thì chỉ dừng tiến trình mình mở, theo số.
- Vật liệu của `props`/`places` theo sân khấu: gọi `Q.tag(S.name)` (nơi chốn đã tự gọi); dáng của `moves` đã tính đế giày, đừng cộng `wardrobe.lift` lần nữa.
- Kinh nghiệm từ phim trước: kính xe nghiêng dùng `Q.glass` thành gương, dùng kính trong riêng; numpy của Blender không có `trapezoid`; xoá keyframe cũ của một vật trước khi `S.move` lần nữa; Trái Đất lấy ở `places.orbit`, đừng dùng quả cầu trơn; không khí vẽ bằng dải mờ mảnh, đừng dùng hạt trắng (trông như tuyết).
- Đổi đồ nghề giữa chừng là bình thường (người khác đang viết tiếp): lỗi lạ thì chạy lại một lần rồi mới sửa.
