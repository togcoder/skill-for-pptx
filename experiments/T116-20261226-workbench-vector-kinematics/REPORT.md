# T116 Technical Report — Parametric Vector, Editorial Craft & Device Kinematics Compiler (100% Native Editable OOXML)

## 1. Tóm tắt điều hành & Phá vỡ 3 nút thắt gốc

Chiến dịch `T116` (`work/T116-workbench-vector-kinematics`) đã giải quyết triệt để 3 nút thắt khiến cả `T113` (PR #102) và `T115` (PR #104) chưa đạt đẳng cấp nghiệm thu:

1. **Thay thế "đôi mắt mù" `PIL.ImageDraw` bằng bộ thẩm định khóa (`scripts/immutable_evaluator.py`, SHA-256 `a18ffe11a138e2b1565854f659539aefd20b9883721eee802fd970022d055f77`):** kết xuất vector True-RGBA bằng Skia `144.1` 2x HiDPI (hỗ trợ `<a:custGeom>`, `<a:cubicBezTo>`, `<a:gradFill>`, `<a:outerShdw>`, font Tiếng Việt thực), xuất filmstrip 5 bước thời gian cho cả `Morph` và `<p:animRot>`, đo độ giãn chữ Windows `+18%`, đệm quang học `>= 0.16 in`, tương phản WCAG `>= 4.5:1`, kiểm định hình học rắn `shapely` 120 bước đọc trực tiếp từ XML `.pptx`, và kiểm định `QCC-2026`.
2. **Phá bỏ lưỡng nan giả tạo giữa "ảnh/video đóng cứng" (`T113`) và "wireframe hộp chữ nhật `MSO_SHAPE`" (`T115`):** toàn bộ Flagship 1 (`65,373 B`) và Flagship 2 (`171,995 B`) đạt **`100.0%` vector OOXML chỉnh sửa được**, `0.0%` ảnh đóng cứng (`D009`), bấm `Edit Points` trực tiếp trong PowerPoint trên từng đường cong Sankey, đồng hồ 61 phút, cung lõm Geneva và sườn răng thân khai.
3. **Mô phỏng cơ khí đúng bản chất vật lý:** chấm dứt hoàn toàn mô hình Geneva giả của `T115 Exp 5A`; cả **Geneva 4/6 khe** (đủ cung lõm khóa & đĩa cam khuyết), **Cặp bánh răng thân khai 12×20 / 10×24 (`α=20°`)** lẫn **Scotch Yoke chưa thấy (Holdout #3)** đều đạt **`0.000000%` xuyên thấu rắn qua 120 bước `shapely`**, sai số quay `< 0.0002°`, độ trôi pha nghỉ `0.000°`, sai số XML Hausdorff `<= 0.0011 pt`, và **tái tạo tham số toàn bộ deck chỉ trong `3.826 s` (< 5 s)**.

---

## 2. Bảng đối chiếu đa chiều tách biệt (Không gộp điểm giả)

| Sản phẩm | Semantic Truth & 12-Mutation | Mechanical / Shapely 120-Step | Editable Vector % & `<a:custGeom>` | Layout (VN+18% / OptPad / WCAG / Pills) | Swapped-Order Blind (A/B & B/A) | Build / Rebuild Time |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Flagship_1_Editorial_61st_Minute.pptx`** | **14/14 CORRECT (0 WRONG, 0 cheats); `12/12` mutations PASSED; `3/3` 3-way merge** | N/A (Data Storytelling) | **100.0%** (`122` custGeom, `304` Beziers, `29` grad, `23` shdw) | **0 / 0 / 0 / 0** (WS `84.6%`, scale `2.91x`, drift `0.0 in`) | **2/2 Thắng** `T115_Candidate_X` & **2/2 Thắng** `T113_CinemaV3` | `3.296 s` |
| **`Flagship_2_Editable_Device_Sim.pptx`** (`N=4, 12×20`) | N/A (Mechanical Blueprint) | **PASSED:** Geneva `0.0%` ov, `0.00017°` err, `0.0°` drift, `0.0007 pt` Haus; Gears `0.0%` ov, `[0.401, 0.522]` pt gap, `0.0006 pt` Haus | **100.0%** (`204` custGeom, `732` Beziers, `36` grad, `26` shdw) | **0 / 0 / 0 / 0** (WS `82.14%`, scale `2.48x`, `0` callout crossings) | **2/2 Thắng** `T115_Exp5A_Geneva` | **`3.91 s`** (< 5 s) |
| **`Flagship_2_Parametric_Rebuild_N6_Z10_24.pptx`** (`N=6, 10×24`) | N/A (Parametric Rebuild) | **PASSED:** Geneva `N=6` `0.0%` ov, `0.00015°` err, `0.0011 pt` Haus; Gears `10×24` `0.0%` ov, `[0.279, 0.472]` pt gap, `0.0007 pt` Haus | **100.0%** (`204` custGeom, `732` Beziers) | **0 / 0 / 0 / 0** (WS `80.65%`, `0` callout crossings) | Verified visually on Skia contact sheet | **`3.826 s`** (< 5 s) |

---

## 3. Kiểm định chuyển giao 3 miền chưa thấy (`Holdout Transfer`, khóa `CRAFT_AND_MECHANISM_GUIDE.md` D011)

`CRAFT_AND_MECHANISM_GUIDE.md` (SHA-256 `c6fc289635b1c2465a7e40a458ac89f59ff0702319cbefb049b13c0c37d23ad8`) được khóa trước khi sinh 6 bộ slide (3 Control `main` wireframe vs 3 Treatment theo guide) trên 3 miền hoàn toàn mới:

| Miền Holdout chưa thấy | Nhóm | Build (s) | `<a:custGeom>` / Beziers | Wireframe Rects | VN+18% / OptPad / WCAG / Pills | 120-Step Shapely Physics | Kết luận chấm mù A/B & B/A |
| :--- | :--- | ---: | :---: | ---: | :---: | :--- | :--- |
| **H1: Static Executive PDF** (Grid Storage LCOS 2026) | Control | 1.735s | 0 / 0 | 27 | 0 / 7 / 0 / 4 | N/A | — |
| | **Treatment** | **0.245s** | **54 / 150** | **4** | **0 / 0 / 1 / 0** | N/A | **Treatment thắng 2/2** |
| **H2: Mix-Effect Policy Debate** (Hospital Triage AI) | Control | 0.237s | 0 / 0 | 22 | 0 / 6 / 0 / 4 | N/A | — |
| | **Treatment** | **0.217s** | **19 / 34** | **9** | **0 / 0 / 4 / 0** | N/A | **Treatment thắng 2/2** |
| **H3: Unseen Mechanism** (Scotch Yoke Harmonic Slider) | Control | 0.242s | 0 / 0 | 20 | 0 / 0 / 0 / 4 | **FAILED (`physics_veto=True`)** | — |
| | **Treatment** | **0.362s** | **72 / 320** | **0** | **0 / 0 / 0 / 0** | **PASSED (`0.0%` ov, `4e-05 pt` err)** | **Treatment thắng 2/2** |

> *Ghi chú trung thực về Holdout:* Không sửa hậu nghiệm bộ Holdout sau khi chạy để tránh rò rỉ dữ liệu kiểm định. Ở H1 (`contrast=1`) và H2 (`contrast=4`), bộ đánh giá khóa báo lỗi tương phản do nhãn trắng đặt trên thanh `<a:custGeom>` tô màu bằng textbox trong suốt (bộ đo đọc màu nền slide `#F8F6F1` phía dưới thay vì màu thanh) — đây là phát hiện thực tế hữu ích để bổ sung vào phiên bản hướng dẫn kế tiếp.

---

## 4. Điểm kiểm chứng trên Windows PowerPoint 16+ (Tầng bằng chứng `D001`)

- **Giới hạn tầng bằng chứng Linux VM (`D001`):** Container không cài `soffice`/LibreOffice; mọi bằng chứng hình ảnh, hình học và timing trong báo cáo này thuộc **Rung 1–2** (OOXML XML + Shapely 120 bước + Skia 2x HiDPI filmstrip). Nghiệm thu tương tác **Rung 4–6** trên Windows PowerPoint 16+ thuộc quyền chủ dự án.
- **Flagship 1 (`artifacts/Flagship_1_Editorial_61st_Minute.pptx`):**
  - **Slide 1 -> Slide 4:** Chạy Slide Show để kiểm tra `Morph` khóa cấu trúc đỉnh trên đồng hồ 61 phút, dải Sankey Bézier bậc 3 (Slide 3) và cung dịch chuyển điểm tựa 50/50 (Slide 4); bấm chuột phải -> `Edit Points` trên dải Sankey.
  - **Slide 6:** Bấm trực tiếp vào 6 thẻ danh mục Q&A để nhảy ngoại tuyến sang các slide chi tiết (0 nút pill dưới chân trang).
- **Flagship 2 (`artifacts/Flagship_2_Editable_Device_Sim.pptx` & `artifacts/Flagship_2_Parametric_Rebuild_N6_Z10_24.pptx`):**
  - **Slide 2 & Slide 7 (Zoom 400% + `Edit Points`):** Phóng đại **400%** tại khe giữa cung lõm khóa và đĩa cam khuyết (Slide 2) và tại điểm cực $P$ giữa hai sườn răng thân khai (Slide 7); bấm `Edit Points` trên bánh chữ thập, đĩa cam và hai bánh răng.
  - **Slide 3 -> Slide 6:** Chạy Slide Show xem `Morph` 4 pha Geneva; tại **Slide 6**, **bấm chuột 1 lần** để kích hoạt `<p:animRot>` quay tay quay + đĩa cam + chốt quanh trục $O$, đối chiếu kính phóng đại 400% khe khóa `1.8 pt`.
  - **Slide 8 -> Slide 9:** Tại **Slide 8**, **bấm chuột 1 lần** để kích hoạt hai bánh răng tự quay ngược chiều đồng bộ chính xác (`+360°` / `-216°` ở `12×20`, và `+360°` / `-150°` ở `10×24`), đối chiếu kính phóng đại 400% các véc-tơ lực $(F_n, F_t, F_r)$; chuyển sang **Slide 9** kiểm tra bước `Morph` tiến đúng 1 bước răng (`+30.0° / -18.0°`).

---

## 5. Điều gì có thể làm thay đổi kết luận hiện tại?

1. **Hành vi nội suy `Morph` của PowerPoint 16+ trên đa giác giàu đỉnh:** Dù các cặp `!!geneva_wheel`, `!!gear_pinion`, `!!gear_wheel` đã khóa cấu trúc đỉnh và tâm hộp `<a:xfrm>` trùng tâm trục quay, nếu PowerPoint 16+ nội suy tuyến tính đỉnh thay vì nội suy góc quay cho đa giác $> 250$ đỉnh khi góc quay lớn (`90°`), hiệu ứng `Morph` có thể hơi co nhẹ tại $t=0.5$ — khi đó cần chia nhịp `Morph` nhỏ hơn (`<= 30°/slide`) hoặc ưu tiên `<p:animRot>`.
2. **Đo chữ Tiếng Việt trên Windows DirectWrite thật:** Hệ số giãn `+18%` ngăn chặn `0/12` tràn chữ ngay cả dưới `M08` (+35%), nhưng chỉ nghiệm thu thực tế trên Windows PowerPoint 16+ với font `Georgia`/`Segoe UI`/`Consolas` bản địa mới xác nhận tuyệt đối không rớt dòng ngoài ý muốn ở cỡ chữ chú thích nhỏ (`8.6–9.2 pt`).
