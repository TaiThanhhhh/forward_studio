---
name: blender-film
description: Luật dựng và soi phim Blender (D-055 → D-070). Dùng khi viết hoặc sửa engines/closeup/**, scripts/films/**, soi ảnh thử, chọn khung bìa, hoặc dựng bản thật.
---

# Luật dựng phim Blender

Mỗi luật dưới đây đến từ một lỗi thật đã gặp hoặc một góp ý của chủ kênh. **Gặp lỗi mới thì thêm một dòng vào đúng mục, đừng viết thành bài.**

## Kịch bản (D-063, `python scripts/films/textcheck.py <key>` tự chặn)
- Câu mở là chuyện đang xảy ra, tối đa 10 từ, có một điều trái ngược; câu hỏi để ở C03. 18 trên 21 phim cũ đều mở bằng "Why/How…?".
- `silent`: tắt tiếng thì khung đầu kể được gì. `second`: cú bất ngờ thứ hai ở giây 3–7, đổi hẳn nơi hoặc cỡ cảnh, chưa giải thích.
- Kết bằng một hình ảnh mới, không kết kiểu "không phải X, chỉ là Y". Con số nào cũng gắn nguồn; điều chưa chắc thì câu nói phải để lộ là chưa chắc.
- Đáp án chính nằm ở khoảng 60–80 % phim; phim dài có một tầng nữa lật lại điều vừa hiểu.
- Kiểm thêm bằng `python studio.py sb check <slug>-3d` sau khi `make.py board`.

## Quy trình một phim
1. `make.py board <key>` (chạy lại mỗi khi sửa góc máy) → `make.py stills` cho **mọi** cảnh → sửa → ảnh thử lại cảnh đã sửa.
2. `python scripts/films/aim.py <slug>-3d`: không còn dòng ⛔ nào.
3. `python scripts/films/precheck.py <key>` cho **cả phim**, hết ⛔ (rung, chớp, khung trống, bản nhỏ nên nhanh); phim có `batch` mà chưa sạch thì `make.py final` từ chối chạy. Lượt cả phim tự chạy thêm `scripts/films/touch.py <key>`: dựng thật từng sân khấu, đo da và quần áo lún vào vật đặc quá 1,8 cm thì ⛔ (chủ kênh chê 31/12/2026: người hay chìm vào đồ). Sửa dáng hoặc dời đồ, không nới ngưỡng. Đo riêng vài sân khấu: `touch.py <key> <sân khấu …>`.
4. `make.py final <key>` → xem tấm tổng cả phim và ảnh bìa. Cổng đỏ thì sửa đúng cảnh lỗi rồi `make.py redo <key> C19`; không dùng `--accept-qa` để lách.
5. Ảnh chụp trước lần sửa code cuối thì bỏ, không soi trên ảnh cũ.
6. Không sửa file dùng chung (`shoot.py`, `rig.py`, `moves*.py`, `*_kit.py` của phim đang chạy) khi đang dựng: mỗi cảnh nạp lại code, nửa phim sẽ khác nửa kia.

## Hình phải đúng lời
- Câu nói gì thì khung hình phải thấy đúng thứ đó. Cảnh mở đầu: thấy rõ người **và** chỗ xảy ra chuyện trong cùng một khung.
- Vật nhìn là nhận ra ngay. Giọt mưa dẹt đáy và trong suốt; trắng đục thì thành tuyết, có vành thì thành đĩa bay.
- Không vật lơ lửng, không phòng thiếu sàn, không khối trơn thay đồ thật (bệ đá → thùng gỗ đóng nan).
- Trong cơ thể: mô và giải phẫu thật (`body_kit`, `neuro_kit`, `cell_kit`…). Cấm quả bóng sáng, vòng sáng, ống trơn, dải ruy băng. Tín hiệu thần kinh = xung chạy dọc dây (`BK.cable` + `BK.nerve_mat`). Không khí = `smoke_kit`. Lực = đồng hồ có số.
- Nước: dòng liền rồi mới vỡ giọt, rơi đúng chỗ nó chạm; không phải chuỗi hạt.

## Người và hành động
- Đang chạy mà nghiêng người: cộng góc nghiêng lên `moves.run`. Đứng yên mà nghiêng thì thành dáng ngồi xổm.
- Miệng hé (`jaw`) ở cận mặt dễ lộ một cái răng: đặt `"jaw": 0.0` khi không nói, không la.
- Vật cầm tay đặt đúng tại điểm đã đưa cho `hand_on` (giữa lòng bàn tay). `S.bone(ai, "handR") @ J["haR"]` là gần đầu ngón, quá lòng bàn tay 4–5 cm; phía lòng bàn tay là −y của toạ độ gốc, không phải ±x.
- Điểm nhìn (`look`) tính trong hệ của người, không phải hệ thế giới. Có điểm thế giới thì ghi `m.own((x, y, z))`; `scripts/films/aim.py` tự báo ⛔ khi ai trong khung nhìn lệch quá 88° so với ngực. Đặt nó cùng hướng mặt; thở phào thì nhắm hẳn (`shut` 1.0), đừng để lưng chừng.
- `moves.gesture`, `moves.carry`, `m.but`, `m.plus` trả về động tác MỚI: phải gán lại (`m = moves.gesture(m, …)`), không thì động tác không bao giờ hiện hình (có test bắt).
- Con số hoặc vạch đo phải hiện đủ TRƯỚC khi cắt sang góc khác, không phải đúng lúc cắt.
- Hai người chung khung: kiểm khung cuối của mỗi góc, máy lại gần thì hai người trôi ra mép.
- Mốc từ của góc máy lấy lần xuất hiện ĐẦU trong câu; từ lặp lại ("it", "you") phải ghi `"nth": 2`, không thì góc dài 0 khung (`aim.py` báo ⛔).
- Lỗi mắt khó thấy ở ảnh nhỏ (giọt mồ hôi, ngón tay chạm da, nốt đốt): chụp riêng một khung `--scale 70` rồi cắt cận mà soi; lệch chỗ thì in toạ độ xương, đừng đoán.
- Người chạy: đặt `S.shutter = 0.18` trong sân khấu, không thì mặt nhoè mất mắt. Cận chân chạy phải chừa hơn nửa khung là nền đứng yên (lùi máy ~2 m), cận mặt thì quay chậm người chạy bằng `m.slow(0.4, f0)`. Đừng chữa rung bằng `stick` cao: máy nhún thì cả hậu cảnh nhún theo, QA vẫn đỏ (máy chạy bộ 31/12).
- Bị chặn vì rung: `python scratch/jit.py <slug>-3d` in đúng góc nào rung rồi mới sửa. Vật quấn vòng (`% 16`) không được quấn khi đang bị kéo về chỗ khác.
- Không khoét áo cho thấy xương (`xray` ở ngực): nhìn như hình in lỗi. Muốn cho thấy bên trong thì lao máy một mạch qua da bằng `dive.py` (D-070).
- Sau bản thật, phóng to mặt người và mép khung cuối ở cỡ gốc: ảnh nhỏ giấu mặt nhoè, mép cắt của tay chân, da răng cưa, vỏ mạch hở, giọt nước trông như hạt nhựa. Giọt nhỏ trên da: chép vật liệu của `treadmill_kit.sweat_beads` (trong suốt + đốm sáng + lưỡi liềm sáng); bi trắng mờ trông như hạt nhựa, thuỷ tinh thật thì đen như vảy. Đèn `places.soft` không hiện trong phản chiếu: da ướt, mắt cần đốm sáng thì bật `.visible_glossy = True` cho một đèn nhỏ. Gờ nổi trên da (gân, sẹo): chia lưới ≤ 0,9 mm quanh gờ và lấy điểm đường cách nhau 0,3 mm, không thì thành khoá kéo (`veins_real._refine`).
- Ảnh thử không chạy cùng bản thật: hết RAM thì bộ canh máy ngắt bản thật.
- Chuyển động toàn thân lấy từ người thật: `moves.real("talk", f0, cut=…, at=…)`; tên có sẵn ở `moves_real.NAMES`. Chỉ tự ghép dáng khi tay chân phải chạm đúng một vật. Nguồn 100STYLE (CC BY 4.0) tự vào mô tả qua `take.blender.credits`.
- Đi thẳng thì chọn `cut` ở đoạn người đi thẳng; nhiều clip có khúc quay lại, để nguyên là người quay lưng vào máy. Clip trong `BROKEN` hỏng gốc hông (người lơ lửng), cảnh đứng dậy lấy `lie_and_rise` từ khung 285.
- Soi chuyển động bằng BÓNG trên sàn: bóng tách khỏi người là đang lơ lửng. Đo mọi clip: `blender -b -P scratch/do_san.py -- 0 1`.
- Đứng yên chỉ dùng `idle`, `idle2`, `arms_folded`, `hands_on_hips` (gối thẳng). Clip "idle" của CMU là thế thủ game, gối gập 25–70°: đứng như sắp đánh nhau.
- Quay từ dưới nước lên: máy phải nằm trong góc 48° tính từ phương thẳng đứng dưới người; ngang hơn thì khúc xạ xé người thành mảnh.
- Nét mặt lấy từ `moves.mood` (25 kiểu); trong một phim đừng để hai cảnh liền nhau cùng một nét.
- Quần áo được thả rủ một lần bằng `drape.py` rồi lưu sẵn; món nào chưa có trong `CLOTH` thì vẫn là vỏ căng.
- Giọt nước, bọt khí: `create_icosphere(subdivisions=1)` là khối 20 mặt, lên hình thành lục giác. Bọt nhỏ ≥ 2, bọt thấy rõ ≥ 3.
- Đồ vật thấy rõ thì dùng đồ quét thật, đừng tự nặn: `P.imported(tên, cỡ, at, yaw, part=, lay=)` đọc cả `polyhaven_more` (61 món). `part` = biểu thức tên mảnh của bộ nhiều mảnh, `lay` = độ nằm, dựa. Cành và thân cây lấy `dead_tree_trunk_02` rồi co giãn, không vẽ ống. Kính của bộ quét chung cư đặc, phải thay bằng kính trong. Giày đứng một mình lấy đúng đôi người mang (`shoe()` + `G.emit`).
- Chăn đắp trên người: `blanket.cover` (mô phỏng thật, tự lưu theo mã). Trọng lực và gió phải ghi keyframe; đặt giá trị từng khung làm vải đứng im. Thấy da lộ qua vải thì nới khối va chạm (`TORSO`), không đẩy vải lên. Chăn bay che mặt người thì đổi góc máy xuống ngang hoặc thấp hơn người.
- Lông thú trên người có xương (`twitch_tree.pelt`): sợi phải ngửa mặt ra ngoài, nếu không thành đen bóng như cao su; vải bên dưới bỏ hết độ bóng.
- Hai tay chạm đồ vật dùng `m.but("R", **moves.hand_on(..., body=m.pose))`; `m.plus` sẽ cộng dồn và tay bay lên trời. Hướng tay của người nằm phải đổi từ hướng ngoài đời sang hệ của người.
- Vân da nhỏ phải tắt dần theo khoảng cách máy, không thì người ở xa lốm đốm đen.
- Thú đang rơi quay từ ngang hoặc hơi trên xuống; quay từ dưới lên trông như tấm da căng.
- Nước cần vật sáng để phản chiếu và phải là một khối liền; màng nước mỏng dưới đèn lớn thành mảng trắng, thay bằng giọt.
- Đồ dán trên người (điện cực, băng) gắn vào bề mặt da bằng `S.bone`, đừng gõ toạ độ: sẽ lơ lửng cách da vài phân.
- Đồ đang chờ được cầm lên thì giấu tới đúng lúc cầm, không để lơ lửng cạnh người.
- Tay nắm cành, cán: thử góc sát từ hai phía; phép đo chìm không bắt được bàn tay nắm vào khoảng không.
- Đèn, xung thần kinh chớp nhanh hơn khoảng 2 lần mỗi giây là khó chịu và bị cổng rung chặn: loé một cú rồi thở chậm.
- Người bước vào nước hay chạm vật: tính chỗ chạm từ `m["root"](khung)`, đừng gõ tay toạ độ.

## Máy quay
- Ngắm theo người đang bước hoặc chạy thì thêm `soft=20` vào `cam(...)`, hoặc dùng mốc `calm(...)`; ngắm thẳng vào khớp thì cả khung nhún theo bước chân.
- Người dừng đột ngột: giảm khoảng trung bình (khoảng 12 khung), không thì người ra khỏi khung.
- Máy đi theo người trên phố: xem cây (x ≈ 1.85), cột đèn, người qua đường có cắt trước ống kính không. Che đen hai khung là cổng QA chặn.
- Mưa, tuyết, bụi: chừa khoảng trống quanh ống kính, không thì một giọt thành vệt to đè lên mặt.
- Máy bay ngang qua cảnh có thể chui qua cột, tháp, tường làm vài khung đen thui: luôn xem một ảnh ở giữa mỗi cú máy, không chỉ đầu và cuối.
- Máy bám theo bàn tay thì nhún theo tay: cho máy đi đường cố định, ngắm vào chỗ tay sẽ tới.
- Muốn so hai lượng (một người và một nghìn người) thì cắt giữa hai cảnh cùng góc máy.
- Vật rơi rồi chạm đất: cắt sang cảnh chạm chỉ vài khung trước lúc chạm, không thì khung trống.

## Ánh sáng và bìa
- Không đặt đèn giữa thân và bàn tay: ống tay cháy thành vòng sáng. Đèn mặt để phía trước, lệch một bên.
- Kính cửa sổ trong nhà phản chiếu đèn thành mảng trắng: bỏ tấm kính hoặc đổi góc đèn.
- Bìa lấy khung nhân vật gần như đứng yên, rõ mặt, chữ không che vật chính. Khung đang vung tay hay đang chạy thì nhoè. Làm riêng bìa: sửa `COVERS` → `board` → `studio.py video <slug> --only thumbnails`.
- Phim mượn khung phim cũ (`template`): bìa không được mang số hay kiểu bìa cũ sang (từng ra "180 MPH" ở phim bơi). `make.py` đã tự bỏ; vẫn phải mở `thumbnails/contact-sheet.png` xem đủ ba bìa.
- Bìa phim có hai vật kể chuyện (người và bể nước) thì chọn khung thấy cả hai.

## Máy tính
- Thử nhiều cảnh mới cùng lúc bằng `bash scratch/thu_nhieu.sh <key> <ra.jpg> "<sân khấu>|<khung>|<góc>" …` (tối đa 3 Blender), khoảng một phút một lượt; ổn rồi mới chạy ảnh thử cả phim.
- Người nằm, đầu ngửa trên gối: da vai trồi qua cổ áo thun. Thêm `"tuck": 0.036` vào `look` của người đó (mặc định 0.016).
- Cây ở gần ống kính: gọi `places_kit.leafy("oak_summer")` sau khi trồng, nếu không lá chỉ là hình thoi phẳng; thân cây gần dùng gỗ quét thật.
- Máy chậm mà card chỉ chạy 10–50 % là nghẽn CPU (mỗi Blender tính lại cả cảnh mỗi khung): bớt số Blender chạy cùng lúc, đừng thêm.
- Chạy nhiều Blender song song thì phải đọc đầu ra của tất cả cùng lúc (`ThreadPoolExecutor`), không thì ống ghi đầy và các Blender sau đứng im.
- Đang dựng bản thật mà muốn đo, chấm phim khác: số Blender đo dáng tự bớt theo RAM trống (`gpuslot.jobs`); đừng ép nhiều hơn, hết RAM và bản thật tự dừng (khung đã vẽ vẫn còn, chạy lại là nối tiếp).
- Lượt thử bị cắt vì quá giờ có thể để lại Blender chạy ngầm: tìm đúng tiến trình mình mở rồi tắt, trước khi thử lại.
- Mất card RTX 4070 sau khi tháo máy, vệ sinh: xem `Get-PnpDevice -Class Display` trước khi dựng; Blender lặng lẽ chạy bằng CPU, chậm nhiều lần.
- Một phim một lúc (đã dùng hai Blender, D-060). Card từ khoảng 86 °C trở lên thì hạ còn một Blender.
- Phim đã đăng và kiểm tra trên kênh xong mới xoá khung hình trong `projects/<slug>-3d/work/`.
- Máy chấm sạch chưa đủ: xếp bản nháp cả phim thành bảng ảnh (`python scratch/sheet.py <slug-3d> <ra.jpg> 4`) và tự nhìn từng cảnh, nhất là mặt người có bị che không.
- `question_arc` trong lời phim: ghi câu hỏi nhỏ cho gần như mọi cảnh, `answer_shot` nằm ở 65–85 % phim, từ khoá đáp án không xuất hiện trước đó hay trong tiêu đề, bìa. Thiếu là QA đỏ sau khi đã dựng xong.
- Câu mở đầu phải nói xong trong 2,5 giây: `hook_fit` tự đọc nhanh riêng câu đó; quá dài thì phải viết ngắn lại từ lúc duyệt kịch bản.
- Phim đã dựng thật mà chỉ đổi mốc tiếng hay một cảnh: dùng `make.py redo <key> C01`, đừng gọi `final`. Dấu của mỗi cảnh chứa mốc chữ của mọi cảnh đứng trước, nên `final` xoá khung cũ và vẽ lại cả phim (31/12/2026 mất 50 phút với phim bơi).
- Áp `hook_fit` (chạy `--only voice`) trước lượt nháp đầu tiên, không phải sau bản thật.
- Mỗi cảnh có người phải xem một lần ở cỡ 60–70 % trước khi nhận là xong: bảng ảnh nhỏ che mất móng tay rách, da lòi qua tay áo, viền cổ tay răng cưa.
- Tay vắt ngang thân mình (`hand_on`): đặt `out` khoảng 1.3; 0.55 làm cùi chỏ chìm vào ngực và `touch.py` chưa bắt được lỗi này.
- Da nằm trong tay áo thì thu nhỏ lại, đừng cắt bỏ (cắt để lại rãnh đen). Đầu cơ cắm vào xương khoảng 3 mm, không để hở như giấy rách.
- Người phải nhìn chăm chú một thứ thì bỏ `+look`, `+eyes` ngẫu nhiên. Cận cảnh bàn tay run: máy bám đường trung bình, không bám từng khung.
- Khối hộp tự dựng phải có mặt quay ra ngoài, không thì phép đo chìm báo nhầm khoảng trống là khối đặc.

## Động tác theo tư thế mốc (D-067, từ lô sau 20/01/2027)
- Tay chạm, gõ, ấn, cầm: `go = beats.stroke(S.f("C05", "tap"), …)` rồi `hand_on(beats.reach(nghỉ, đích, go), …)`. Khung chạm trùng đúng từ được đọc. Đừng viết lại `ramp` tay cho từng phim.
- Vật cứng: `over=0`, muốn mạnh thì tăng `hard`. Chỉ trỏ, vẫy, dừng giữa không trung mới được `over=0.04–0.08`.
- Gọi `m = beats.alive(m, at=<khung đầu cảnh>)` sau cùng, khi `look` đã đặt xong: mắt tới trước, rồi đầu, ngực, hông.
- Chủ kênh duyệt 01/01/2027 và yêu cầu dùng cho MỌI chuyển động, không riêng bàn tay:

  | Chỗ nào | Làm thế nào |
  |---|---|
  | Tay chạm, ấn, gõ, cầm | `stroke` + `reach`, `over=0` với vật cứng |
  | Quay đầu, chú ý một thứ | `alive`; mắt tới trước, chớp mắt lúc đổi hướng |
  | Ngồi xuống, đứng lên, bước đi, dừng lại | ưu tiên người thật (`moves.real`); dáng tự viết thì hông dồn trọng tâm trước, tay chân theo sau |
  | Bị đập, giật mình, hụt chân | thân nén theo hướng lực rồi mới bật; dư âm bằng `beats.ring` cộng vào `+ch`, `+headr` |
  | Đồ vật: nắp, cửa, cần gạt, vật rơi | `stroke`; vật nặng `up` dài và không lố, vật nhẹ `over=0.04–0.08` |
  | Kim đồng hồ, cân | tới số rồi rung tắt dần bằng `ring`, dừng đúng số trong lời đọc |
  | Trong cơ thể: cơ co, van đóng, tim bóp | `stroke` lên nhanh, `down` dài gấp đôi `up`, `wind=0`, không lố |
  | Máy quay | KHÔNG lấy đà, không lố: chỉ trượt êm (cổng rung sẽ bắt) |
- Nét mặt đổi TRƯỚC động tác vài khung (tò mò → tập trung → chạm → vui), không đổi sau.
- Thứ tự làm một cảnh có người: viết mốc → `scripts/films/poses.py <key> C05` xem dáng → sửa dáng → mới vẽ bản thử.
- Vật soi gương (dép, găng bên phải): soi lưới rồi `flip_normals`, không dùng ma trận có tỉ lệ −1; mặt lộn vào trong làm `touch.py` báo lún giả.
- Câu có "never/always" kể cả câu đùa cuối phim vẫn phải gắn `claims`, không thì QA đỏ sau khi đã vẽ xong.
- Chữ gắn trong cảnh 3D (thang nhiệt, nhãn) phải nằm trên 62 % chiều cao, dưới đó là vùng phụ đề.
- Khi bản thật đang vẽ và `touch.py` đang chạy thì đừng mở thêm Blender thử: RAM xuống dưới ngưỡng là việc đang chấm bị ngắt.

## Bớt nhựa (D-068, từ lô sau 20/01/2027)
- Mỗi phim mới ghi `REAL = {}` trong `scripts/films/<key>.py`. Da, áo, chân mày đổi chất liệu; bản thật vẽ đủ cỡ, 16 mẫu.
- Trong hàm dựng sân khấu có mặt người gần máy: gọi `real.mood(bpy.context.scene, <điểm giữa mặt>)` sau khi đặt đèn. Một bên mặt phải tối hơn bên kia.
- Đèn rọi xiên (lửa, đèn sàn) làm nếp áo sâu gấp đôi: giảm `cloth.deep`.
- Nghi "nhựa" thì vẽ một khung với từng yếu tố bật riêng rồi so cạnh nhau. Đừng tăng mẫu mà không nhìn kết quả.
- Thêm chi tiết nhỏ (tóc con, lỗ chân lông) mà không thấy đổi: tô màu chói lên phần mới, vẽ riêng ô đó, xem nó nằm ở đâu. Thường là bị che chứ không phải quá mảnh.
- Không sửa `hair_shoes.py`, `garments.py`, `wardrobe.py`, `drape.py`, `suits.py` khi đang có phim dựng thật: kho đồ băm theo các file này, sửa một chữ là may lại từ đầu. Phần mới đặt ở `real.py`.
- Máy bay qua vật tương phản mạnh (xương trắng nền đen): đỉnh đổi hình của bản nháp phải dưới 38, bản thật nét hơn nên cao thêm khoảng 12 % (ngưỡng 45).
- Góc máy: chỉ quay thẳng mặt khi mặt đang diễn cảm xúc. Còn lại ưu tiên bàn tay, qua vai, bóng lưng, vật đang được nói tới; đặt mặt cạnh cảnh gây ra cảm xúc đó.
- Người luôn đang làm dở một việc của mình khi cảnh mở ra, không đứng chờ lời đọc. Một việc rõ cho mỗi cảnh, đừng thêm cử chỉ sau từng câu.
- Khung dọc: có vật ở gần, người ở giữa, bối cảnh ở xa; chừa phần dưới cho phụ đề.
- Đồ vật: dùng `Kit.box(..., bevel=…)`, đừng để `bevel=0` cho món đứng gần máy; phim có `REAL` tự bo tròn cạnh.
- Mặt số, nhãn, màn hình gắn trên hộp: tính khoảng cách từ cạnh hộp (kể cả phần bo) tới mặt đó. Hộp nhô qua 0,7 mm là thành một vệt xám vắt ngang mặt số, và phim tàu lượn đã lọt lỗi này lên tận bìa. Soi bìa ở cỡ thật trước khi gửi.
- Bản thật xong: chạy `python scripts/films/closelook.py <key>` rồi đọc từng tờ, hỏi "vệt, vòng, đốm này là vật gì?" cho mọi thứ không gọi tên được. Lưới ảnh nhỏ chỉ đủ xem nhịp và bố cục.
- Cảnh có người đang đi: đặt máy ngoài lối đi của họ, tính cả các góc sau trong cùng cảnh. `touch.py` báo "đi sát ống kính" thì dời máy, đừng bỏ qua.
- Giấu vật bằng cách dời đi xa thì cho hiện lại đúng mốc cắt của góc máy (`g < mốc`), đừng trừ hao vài khung. `touch.py` báo "nhảy … m giữa cảnh" là vật đang hiện sai lúc.
- Mẫu quét có quai, dây, nắp: kiểm tư thế của mảnh rời trước khi đặt người cạnh nó (quai xô dựng đứng thành vòng đen quanh chân).
- Giật mình, sợ, đau: mắt và trán phải động trước, rồi tới miệng. Mắt trán đứng yên là rợn nhất.

## Năm lỗi chủ kênh chê ở lô 08–20/01/2027, không được lặp lại (D-070)
1. **Tay giơ lên, hạ xuống như robot.** Tay luôn đi qua `moves.gesture`, `moves.carry` hoặc `arms.swing`/`arms.hand`: xương đòn và bả vai đi theo cánh tay, đường bay theo người thật (`arm_curves.json`). Cấm nội suy thẳng bàn tay từ điểm này tới điểm kia. Giơ cao mà vai không nhấc là sai. Nhún vai dùng kênh `clvR/L`. Da và áo quanh vai do `shoulders.follow` lo (gọi sẵn trong `S.person`); thấy vai lõm chữ V cạnh cổ là lưới đó chưa đi qua nó. Vải dưới nách phồng như hai bắp thịt là do khớp còn bật "preserve volume". Khuỷu phải gập như bản lề (`shoulders.hinge`), cánh tay cong đều là hỏng. Sau khi sửa arms.py, act.py hay moves_*.py phải chạy `scripts/films/smooth_arms.py` trong Blender: tay giật một khung là mắt thấy ngay mà ảnh tĩnh không thấy. Reo hò thì hai tay mở chữ V gần thẳng, không khép thành hình ngoặc.
2. **Mất cảnh đi từ ngoài vào trong cơ thể.** Lần đầu vào một chỗ trong cơ thể thì phải lao liền mạch, không được zoom rồi cắt: nửa ngoài `dive.into` + `dive.torch`, nửa trong `dive.through` (da → mỡ → màng → cơ → đích), hai nửa cùng khung nối, cùng màu da. Chọn điểm vào ở phía da đang được chiếu sáng và không bị áo che. Các lần vào sau trong cùng phim được cắt thẳng.
   - **Người xem phải biết mình đang chui vào ĐÂU và SÂU tới đâu (chủ kênh, 01/01/2027).** Đủ bốn nhịp: bên ngoài → chỗ đó trong suốt, thấy cơ và xương đúng vị trí, điểm sắp vào sáng lên (`look["xray"]` với `fire`). Lớp trong suốt phải LAN DẦN dọc chi từ một chỗ (`"from": "elR"`, `amount` kéo trong khoảng 1,1 giây), không bật cái đùng → qua da → tới nơi. Mẫu: `scratch/thu_lao.py`.
   - Cỡ cảnh chỉ được nhỏ dần. Đã qua da tay thì không được hiện lại nguyên cái tay: điểm dừng cách vật chính 4–6 cm, mô lấp kín khung, không thấy nền trống quanh một khối giải phẫu lơ lửng.
3. **Giọng một màu.** Mỗi câu trong kịch bản có `say` (cảm xúc + nhịp, tiếng Anh, 4–9 từ), hai câu liền nhau khác nhau; `textcheck.py` chặn nếu thiếu. Mẫu giọng là `live_reference` trong `config/voice.json`. Nhật ký in "lên xuống … nửa cung": cả phim trung bình dưới 10 thì đọc lại.
4. **Vật lý không đồng bộ: chuột rũ nước mà không có nước văng.** Việc gì xảy ra cũng là một SỰ KIỆN: `ev = events.happen(S, "shake", khung, chỗ)`, rồi mọi thứ quanh nó tự đáp lại: `fling` (nước, bụi, tuyết, mảnh), `puff`, `ripples`, `soak` (ướt sẫm lại), `struck` (thân phản ứng), `notice` (người quanh giật mình, nhìn), `trail` (tóc, áo, đuôi trễ theo). Bảng `events.LAW` ghi sự kiện nào cần phần nào.
   - Kịch bản ghi `"events": ["shake"]` ở câu có sự kiện. `touch.py` báo ⛔ khi cảnh không phát sự kiện đó hoặc có phần không ai đáp lại. Cố ý bỏ thì `ev.skip(phần, lý do)`.
   - Lời đọc có động từ vật lý (shake, splash, crack, fall, slip, kick, blow) thì phải nhìn thấy hậu quả của nó trong khung, đúng từ đó.
   - Quay chậm thì mọi thứ trong cảnh chậm đều: truyền cùng một `rate` cho giọt nước và thân.
5. **Chuyển động là khoảng trống lớn nhất.** Trước bản thật, xem clip chuyển động từng người ở cỡ gần, không chỉ lưới ảnh: vai, khuỷu, trọng tâm, bàn chân, mắt.

## Học từ phim thú mỏ vịt của @aithichgidangdo (82 giây, chủ kênh gửi 01/01/2027; D-071)
Họ dựng 3D thô hơn mình nhưng giữ người xem giỏi hơn. Áp dụng từ phim chim cánh cụt:
1. **Một nhân vật chính xuyên suốt.** Cảnh nào cũng là nó hoặc một phần của nó. Phim chuột của mình nhảy qua bảy chủ thể, người xem phải làm quen lại từng lần.
2. **Một sợi dây căng trên màn hình.** Họ có thanh "độ khó tin" tăng dần và chỉ đầy ở giây cuối. Mình chọn một thang hợp nội dung từng phim; không gắn con số nếu không có nguồn.
3. **Chữ lớn hai tầng ở trên**, hiện đúng từ đang đọc: dòng trắng dẫn, dòng vàng là cú chốt, tối đa 4 từ. Phụ đề ở dưới tô màu từ đang đọc.
4. **Đổi thế giới màu mỗi 5–6 giây** (bàn gỗ vàng ấm, sông xanh, thân trong suốt xanh đậm, trong ruột đỏ, rừng tím). Xem lưới ảnh nhỏ phải phân biệt được từng đoạn.
5. **Vào cơ thể có bản đồ:** thân trong suốt với điểm sáng đang đi → lao vào trong → lùi ra lại thân trong suốt ở chỗ tiếp theo.
6. **Chuyển cảnh do vật trong cảnh làm:** lao vào lông, bong bóng dâng kín khung, một vệt sáng quét qua. Cắt khô chỉ dành cho cú bất ngờ.
7. **Mồi lại giữa phim:** câu hỏi mới ở khoảng 55–60 % thời lượng và "chưa hết" ở khoảng 75 %.
8. **Khung cuối nối vào khung đầu** (cùng nơi, cùng góc) để phim lặp không thấy đường nối.
9. **Gần như không có người.** Cần cơ thể người thì họ dùng bàn tay X-quang. Mình cũng chỉ đưa người vào khi chính người đó là câu chuyện.

Trong kịch bản, chín điều này là các ô bắt buộc và `textcheck.py` chặn nếu thiếu: cả phim có `hold` (`thread` thang đo, `hero`, `mid` câu mồi lại ở 45–72 %, `loop`), mỗi cảnh có `big` (dòng trắng, dòng vàng, lấy từ lời đọc), `gauge` 0..1, `join` (through, object, match, cut; cắt khô tối đa một phần tư), cảnh vào cơ thể có `enter` (vào đâu, sâu bao nhiêu, dừng ở đâu).

## Học khi dựng phim chim cánh cụt (01/01/2027)
1. **Lint sớm.** Chạy `make.py board <key>` rồi `python studio.py sb check <slug>-3d` cho cả lô trước khi đọc giọng; phim dài quá 45 giây phải có `long_reason` trong file lời, thiếu thì bước giọng bị chặn.
2. **Chưa có giọng vẫn thử được sân khấu:** ước khung từng từ vào `scratch/review/marks_<key>.json`, chụp vài khung nhỏ. Có giọng thật thì phải soi lại, vì mốc từ đổi.
3. **Người ngã trên băng:** `penguin_people.slip(m, khung, chân, rate=, catch=, tame=)`. Gót vọt ra trước, thân ngả sau, tay quờ lệch nhịp. Người đứng sát bên thì `tame` tay phía đó, không thì bàn tay đập vào mặt họ.
4. **Dấu chân phải do chân để lại:** lấy đúng chỗ chân đã đứng từ hàm bước đi, khoét vào lưới tuyết; đừng cho hố hiện ra trước khi chân chạm.
5. **Hai mặt trùng cao độ thì ra mảng đen** (nệm trên bệ, thanh khung cửa giao nhau). Cho lệch ít nhất 3 mm.
6. **Cảnh nhìn qua cửa sổ:** xoá tuyết, mưa của phố rồi rải lại chỉ ở phía ngoài kính. Trẻ con cần bệ để đứng.
7. **VoiceStudio mở cửa trước khi sẵn sàng:** đợi `GET http://127.0.0.1:3900/health` trả `"ok"` rồi mới đọc, trang chủ trả lời chưa đủ.
8. **Có giọng thật thì soi lại từng mốc:** giọng thật dồn mốc sớm hơn bản ước (từ "shrink" rơi vào khung 9, góc máy chỉ còn 7 khung). Chạy `aim.py`, rồi chụp 5 khung mỗi góc ở cảnh có bước chân: gót phải chạm đúng từ, không để khung trống quá nửa giây. Dời pha bước bằng `penguin_people.timed(make, khung, rate)`.
9. **Vật bay nhanh ở cỡ gần:** máy ngắm chỗ nó rời đi (`@land`), đừng đuổi theo chính nó; máy đuổi theo thì lia giật gần 100 px mỗi khung.
10. **Người đỡ người:** thân vặn VỀ PHÍA người kia, và đứng cách đủ chỗ cho hai tay (ngực cách điểm nắm trên 30 cm), không thì tay chui vào áo mình.
11. **Nhấc gót thì ngón chân gập theo** (`mtp` bằng góc nhấc); để `mtp = 0` là mũi giày lún xuống sàn.

## Học khi dựng phim cát lún (02/01/2027)
1. **Thứ đang chôn mà cần thấy:** đặt vách đất ngay sau vật, mở mặt trước; hạt chỉ viền hai bên và lác đác vài phần trăm phía trước. Phủ hạt kín thì mất luôn nhân vật. Quần áo chọn màu ngược với đất (jean xanh trên cát nâu).
2. **Đống đồ đổ thì mô phỏng, không vẽ tay:** `quicksand_grains.tumble` (cầu mềm, chỉ tính cặp ở gần) chạy 1–3 giây cho 90–380 vật; nền rơi phải đúng cao độ từng chỗ, không thì quả nằm lơ lửng.
3. **Tay quỳ không với tới mặt đất:** vai còn cao khoảng 0,65 m, cúi hết cỡ vẫn hụt 15 cm. Cho cầm dụng cụ dài (xẻng nhỏ) và gắn vật vào `S.joint(..., "handL", g)`, đừng gắn vào điểm đích.
4. **Chìm là cố ý** (cát, bùn, nước): đặt tên lưới có chữ `water` chỉ ở sân khấu đó để `touch.py` bỏ qua; các sân khấu khác giữ tên thường để vẫn bị kiểm.
5. **Máy bám vật nhấp nhô hay rung** (nút bấc, bàn rung) thì `S.track` trả về điểm đứng yên; để vật động trong khung.
6. **Chừa 22 % trên cùng cho chữ:** đầu người dưới mức đó ở mọi góc có `big`. Soi trên tờ ảnh của bản thử (có chữ), ảnh `stills` không có chữ nên không thấy lỗi này.
7. **Đèn máy chiếu, đèn nháy:** biên độ trên 10 % hoặc nhảy bậc là bị chấm chớp. Cho thở chậm vài phần trăm.
8. **Việc chạy qua đêm:** Windows ngủ sau 5 giờ không ai chạm máy, giọng đứng giữa chừng. Giữ máy thức bằng `SetThreadExecutionState` trong lúc chạy.
