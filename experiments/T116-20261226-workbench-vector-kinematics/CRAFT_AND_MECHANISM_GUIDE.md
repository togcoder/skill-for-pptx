# CRAFT_AND_MECHANISM_GUIDE.md — Quy chuẩn Thiết kế Biên tập, Vector OOXML & Mô phỏng Cơ khí (`D011` · Bậc 5b)

> **Trạng thái:** LOCKED (phiên bản Rung-5b — hiệu chỉnh trực tiếp từ kiểm định Microsoft PowerPoint 16.0 Build 17932 trên Windows) trước vòng kiểm định chuyển giao 3 miền chưa thấy (`Holdout Transfer`).  
> **Nguyên tắc `D011`:** Tài liệu nguyên lý này dẫn dắt việc thiết kế và sinh mã PowerPoint; thư viện mã nguồn (`ooxml_vector_compiler.py`) chỉ là hộp công cụ thực thi các quy chuẩn dưới đây, và toàn bộ lớp hoạt ảnh `<p:timing>` ủy quyền trực tiếp cho `scripts/pptx_animator.py` chuẩn của kho (`D002`).

---

## 1. Quy chuẩn Kiến trúc Vector OOXML Gốc (`D009` — 100% Chỉnh sửa được)

1. **Cấm đóng cứng đồ họa chính thành ảnh/video (`Baked Media Veto >= 15%`):**
   - Mọi biểu đồ cốt lõi, sơ đồ cơ khí, đồng hồ tiến độ, luồng phân tầng (Sankey/alluvial), mặt cắt vỏ máy và đồ thị động học phải biên dịch thành `<a:custGeom>` với lệnh đường cong thật (`<a:moveTo>`, `<a:lnTo>`, `<a:cubicBezTo>`).
   - Tránh lạm dụng `MSO_SHAPE.RECTANGLE` viền 1px tạo cảm giác wireframe; dùng mặt phẳng không viền, đường kẻ mảnh `0.6–0.9 pt`, màu nền phân cấp vật liệu (`#FAF7F2`/`#F8F6F1` giấy kỹ thuật ấm, `#0E1624`/`#0D1524` xanh đậm bản vẽ CAD, `#FFFFFF` thẻ nổi có `<a:outerShdw>` mềm).
2. **Tạo chiều sâu vật liệu hoàn toàn bằng XML DrawingML:**
   - Chi tiết cơ khí kim loại dùng `<a:gradFill>` 3 điểm dừng ở góc `120°–135°` (thép coban `#3B82F6 -> #1D4ED8 -> #1E3A8A`, đồng photpho `#F59E0B -> #D97706 -> #92400E`, titan khóa cam `#14B8A6 -> #0F766E -> #115E59`) kết hợp bóng mềm `<a:outerShdw>` (`blur 6–10 pt`, `alpha 10–22%`).
   - Vỏ thiết bị cắt lớp dùng phép hiệu đa giác CSG kèm hệ đường gạch mặt cắt **ISO 45°** sinh bằng thuật toán cắt hình học (`add_iso_section_hatching`), đảm bảo người dùng bấm chọn và đổi màu trực tiếp trên PowerPoint.
3. **Thay thế vòng lặp đếm ID XML $O(N^2)$ bằng truy vấn thẻ trực tiếp:**
   - Khi sinh hàng trăm đối tượng `<a:custGeom>` giàu đỉnh (bánh răng thân khai, đường cong Bézier), chỉ quét `<p:cNvPr>` ở tầng C của `lxml` và tái sử dụng CSG chuẩn qua phép quay/tịnh tiến cứng (`rigid-body pose`) để thời gian biên dịch tham số luôn đạt `< 5 giây`.

---

## 2. Quy chuẩn Nghệ thuật Biên tập, Chữ Tiếng Việt & Đệm Quang học

1. **Dự phòng độ giãn chữ Tiếng Việt trên Windows (`+18%` Width Inflation):**
   - Luôn tính toán chiều cao khung chữ (`estimate_vn_windows_height_pt`) với hệ số giãn bề ngang `1.18×` (phòng sai lệch bộ đo font Linux vs Windows DirectWrite/ClearType trên dấu thanh Tiếng Việt).
   - Khi nhãn thực tế biến động dài thêm `+35%` (như kiểm thử biến động `M08`), **cấm co chữ liên tục kiểu số lẻ** gây vỡ thang cỡ chữ; thay vào đó chỉ nhảy bậc rời rạc sang nấc kế dưới ngay trong thang chữ cố định (ví dụ `26 pt -> 18 pt`, hoặc `15 pt -> 13 pt`), giữ tuyệt đối số cỡ chữ toàn bài `<= 6` và `0` tràn khung.
2. **Đệm quang học bắt buộc (`>= 0.16 in` trên mọi hộp có nền/viền):**
   - Mọi khung thẻ nội dung có tô nền hoặc đường viền bắt buộc đặt `pad_x_in >= 0.17` (`>= 12.2 pt`) và `pad_y_in >= 0.08–0.12 in`, tránh tuyệt đối chữ dính sát mép khung.
3. **Tương phản WCAG AA+ (`>= 4.5:1`) và Phân cấp Typography (`>= 2.0×`):**
   - Không dùng màu đỏ tươi `#DC2626` (`4.47:1`) hay cam sáng `#D97706` (`2.95:1`) cho chữ trên nền giấy sáng `#F8F6F1` — tách riêng màu đồ họa (`#DC2626`, `#D97706`) và màu chữ đạt chuẩn (`#B91C1C > 5.8:1`, `#9A3412 > 6.8:1`, `#92400E > 7.1:1`).
   - Giữ tỷ lệ cỡ chữ Tiêu đề / Nội dung chính `>= 2.0×`, khoảng trắng chủ động `>= 35%`, và **0 thanh nút điều hướng (nav pills) dưới chân trang**; điều hướng Q&A dùng danh mục tối giản ở slide riêng với siêu liên kết nội bộ ngoại tuyến (`ppaction://hlinksldjump`) kèm 1 nút quay lại duy nhất (`↑ Mục lục`) đặt trùng khớp ngay trong ô số trang cố định ở góc trên phải.
4. **Ràng buộc dữ kiện 3 trạng thái & Chống xung đột định lượng (`Truth Integrity`):**
   - Không đặt số thứ tự trang/bước tách rời dễ gây hiểu nhầm đơn vị đo; khi gán nhãn nhóm dữ liệu (đặc biệt trường hợp hòa điểm hoặc mẫu số bằng 0 `0/0`), luôn gắn rõ ràng tên thực thể + trạng thái (`chưa xác định`, tuyệt đối không ghi `"0 / 0"` hay `"0%"`) trong cùng một mệnh đề thống nhất và không trộn tỷ trọng tải (`%`) vào câu chứa tỷ lệ đúng hạn (`%`).

---

## 3. Quy chuẩn Hình học Rắn, Động học 120 Bước & Hoạt ảnh PowerPoint Gốc

1. **Hình học cơ khí sinh từ phương trình giải tích + CSG thật (cấm hình giả lập):**
   - **Geneva ngoài $N$ khe:** khoảng cách trục $C = R_{\text{crank}} / \sin(\pi/N)$, góc nửa ăn khớp $\alpha_{\text{idx}} = \pi/2 - \pi/N$, $N$ cung lõm khóa ($R_{\text{lock}} = R_{\text{cam}} + \delta$) ôm khít đĩa cam khóa khuyết được cắt bằng phép trừ hình học theo quỹ đạo quét thực tế của cánh bánh.
   - **Bánh răng thân khai chuẩn ($Z_1, Z_2, \alpha=20^\circ$):** đường thân khai $r(t) = r_b[\cos t + t\sin t,\; \sin t - t\cos t]$, khoảng cách trục $C = m(Z_1+Z_2)/2$, khe hở cạnh răng dương, hệ số trùng khớp $\varepsilon_\alpha > 1.2$, kèm hình phóng đại 400% tại điểm cực $P$ phân tích lực $(F_n, F_t, F_r)$.
   - **Cơ cấu Scotch Yoke (miền Holdout chưa thấy):** chốt tay quay trượt trong rãnh đứng khung chữ T tạo dao động điều hòa thuần túy $x(\theta) = R\cos\theta$, $v(\theta) = -R\omega\sin\theta$ với khe hở chốt–rãnh dương và kiểm định 120 bước Shapely (`0.000%` xuyên thấu, sai số điều hòa `< 0.2 pt`).
2. **Định tâm hộp `<a:xfrm>` khóa trùng tâm trục quay (`Pivot-Centered Bounding Box`):**
   - Mọi chi tiết quay (`!!geneva_wheel`, `!!locking_cam_disc`, `!!drive_crank`, `!!drive_pin`, `!!gear_pinion`, `!!gear_wheel`, `!!crank_disc`, `!!crank_pin`) phải có hộp bao `<a:xfrm>` đối xứng chính xác quanh tọa độ trục quay `(cx, cy)`. Nhờ đó `<p:animRot>` và `Morph` quay trơn tru không rung lắc (anchor drift `= 0.000 in`).
3. **Đường dẫn chú thích 0 giao cắt (`0-Crossing Callout Solver`):**
   - Phân tách chú thích ra 2 hành lang trái/phải, sắp xếp đơn điệu theo tung độ `y` của điểm neo và neo vào mép ngoài gần nhất của chi tiết để tổng số giao cắt đường dẫn luôn bằng `0`.

---

## 4. Bộ Luật Kiểm định Thực nghiệm Bậc 5b cho Microsoft PowerPoint 16.0 Thật

Bốn quy tắc dưới đây được đúc kết trực tiếp từ kết quả kiểm định COM `Slide.TimeLine.MainSequence` và quay trình chiếu trên Microsoft PowerPoint 16.0 (Build 17932) và được khóa vĩnh viễn thành cổng veto trong `scripts/immutable_evaluator.py` (v2):

1. **Luật 5b-1 — Ủy quyền `<p:timing>` cho `scripts/pptx_animator.py` (`D002`) & Đồng bộ Động học Trình chiếu:**
   - **Cấm tự viết tay `<p:timing>` XML:** Mọi hoạt ảnh trình chiếu bắt buộc đi qua `vc.apply_native_timeline()` -> `scripts/pptx_animator.apply_timeline()`.
   - **Hai điều kiện sống còn của PowerPoint 16.0 COM:** Mọi `<p:seq>` chính (`mainSeq`) bắt buộc có `<p:tgtEl><p:sldTgt/></p:tgtEl>` trong cả `<p:prevCondLst>` và `<p:nextCondLst>`; mọi `<p:animRot>` bắt buộc có `<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst>`. Thiếu bất kỳ thẻ nào sẽ khiến PowerPoint 16.0 bỏ qua hoàn toàn hoạt ảnh (`MainSequence.Count == 0`).
   - **Động học sống phải khớp vật lý thực (không xuyên thấu khi đang chạy):**
     - Mọi chi tiết ghép cứng (chốt dẫn + cần quay + đĩa cam khóa; hoặc 2 bánh răng ăn khớp tỷ số `-Z1/Z2`; hoặc đĩa tay quay + chốt + thanh trượt Scotch Yoke) phải kích hoạt đồng bộ trong **1 cú bấm chuột duy nhất** (`click` cho chi tiết dẫn, `with` cho chi tiết đi kèm, `accel=0, decel=0`).
     - Với cơ cấu chuyển động **phi tuyến** (Geneva toàn chu kỳ `360°`), chia pha ăn khớp thành chuỗi `K >= 12` phân đoạn `after` + `with` ghép `<p:animRot>` với góc quay giải tích $\Delta\beta_k = \beta(\theta_{k+1}) - \beta(\theta_k)$ sao cho quỹ đạo nội suy theo thời gian thực của PowerPoint đạt `0.000000%` xuyên thấu trên cả 120 bước Shapely.
2. **Luật 5b-2 — Quy tắc `T074 M-01` cho Morph (`0` `<a:custGeom>` mồ côi & `fade` trên đường cắt ẩn dụ):**
   - **Chỉ dùng `Morph` trên các chuyển tiếp cùng đối tượng/hệ trục** (ví dụ: dòng chảy Simpson `S2->S3`, đòn bẩy Archimedes `S4->S5`, các pha cơ cấu Geneva `S3->S4->S5`, phóng đại tiếp xúc bánh răng `S9->S10`, các pha Scotch Yoke `S1->S2->S3->S4`).
   - **Cấm Morph qua đường cắt ẩn dụ khác loại:** Mọi chuyển cảnh sang biểu đồ/bối cảnh mới bắt buộc dùng `fade` (`add_fade_transition`) thay vì `Morph`.
   - **Bắt buộc `0` `<a:custGeom>` mồ côi trên mọi cặp Morph:** Mọi đối tượng `<a:custGeom>` trên hai slide kề nhau của một chuyển tiếp `Morph` phải thuộc một trong hai lớp: (a) cặp trùng tên `!!token` có cấu trúc đỉnh `<a:pathLst>` đồng nhất 1-1, hoặc (b) bản sao đứng yên trùng khớp tọa độ & hình học (stationary twin, sai số `< 1.5 pt`). Không được để lại đối tượng `<a:custGeom>` chỉ tồn tại ở 1 bên gây lóe/nhấp nháy (`flash`) trong PowerPoint 16.0.
3. **Luật 5b-3 — Kỷ luật Thang Chữ `<= 6` cỡ (`inventory`), Ngưỡng `glance` & Khung Tiêu đề Cố định (`_slots`):**
   - **Thang chữ khóa rời rạc `3–6` cỡ** (kiểm chứng bằng `scripts/pptx_tools.py inventory`, ví dụ `{11, 13, 15, 24, 28}` pt cho CAD kỹ thuật hoặc `{11, 13, 15, 18, 26, 44}` pt cho báo cáo biên tập).
   - **Ngưỡng kích thước `glance`:** Mọi chữ nội dung, chú thích, bảng số liệu và nhãn đồ thị chính phải `>= 12 pt` (dùng `13 pt` làm chuẩn thân bài -> `0` slide vượt ngưỡng `20%` chữ nhỏ); mọi chữ phụ cực nhỏ (`kicker`, `page_tag`, `footer`, vạch chia trục) phải `>= 10 pt` (dùng `11 pt` -> `0` vi phạm `micro=10 pt`).
   - **Khung tiêu đề cố định đồng nhất (`0` slide `missing _slots`):** Khóa cứng hộp `(x, y, w, h)` của 4 ô (`kicker`, `page`, `title`, `subtitle`) và chân trang giống hệt nhau trên 100% các slide (biên độ lệch `< 4%`), cấm co giãn vị trí `y` của phụ đề theo chiều cao tiêu đề.
4. **Luật 5b-4 — Tương phản Raster Thực địa (`>= 4.5:1`) & Chống Chữ Đè Nền Rối (`BUSY <= 28`):**
   - Đo tương phản trực tiếp trên điểm ảnh raster thực tế xung quanh hộp chữ, không chỉ dựa vào màu nền trang.
   - **Nhúng trực tiếp `<p:txBody>` vào trong chính `<a:custGeom>` màu** (`vc.add_custgeom_labeled_box`) khi cần đặt chữ trắng trên khối hình màu, hoặc đặt nền giấy mờ đục đồng nhất (`fill_hex`) phía sau nhãn nằm gần đường đồ thị/đòn bẩy để độ biến thiên nền (`spread`) luôn `<= 28` (`0` cảnh báo `busy bg`, `0` chữ bị đường vẽ xuyên qua).
