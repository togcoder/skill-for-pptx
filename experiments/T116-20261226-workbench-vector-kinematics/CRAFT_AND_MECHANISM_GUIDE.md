# CRAFT_AND_MECHANISM_GUIDE.md — Quy chuẩn Thiết kế Biên tập, Vector OOXML & Mô phỏng Cơ khí (`D011`)

> **Trạng thái:** LOCKED trước vòng kiểm định chuyển giao 3 miền chưa thấy (`Holdout Transfer`).  
> **Nguyên tắc `D011`:** Tài liệu nguyên lý này dẫn dắt việc thiết kế và sinh mã PowerPoint; thư viện mã nguồn (`ooxml_vector_compiler.py`) chỉ là hộp công cụ thực thi các quy chuẩn dưới đây.

---

## 1. Quy chuẩn Kiến trúc Vector OOXML Gốc (`D009` — 100% Chỉnh sửa được)

1. **Cấm đóng cứng đồ họa chính thành ảnh/video (`Baked Media Veto >= 15%`):**
   - Mọi biểu đồ cốt lõi, sơ đồ cơ khí, đồng hồ tiến độ, luồng phân tầng (Sankey/alluvial), mặt cắt vỏ máy và đồ thị động học phải biên dịch thành `<a:custGeom>` với lệnh đường cong thật (`<a:moveTo>`, `<a:lnTo>`, `<a:cubicBezTo>`).
   - Tránh lạm dụng `MSO_SHAPE.RECTANGLE` viền 1px tạo cảm giác wireframe; dùng mặt phẳng không viền, đường kẻ mảnh `0.6–0.9 pt`, màu nền phân cấp vật liệu (`#F8F6F1` giấy kỹ thuật ấm, `#0D1524` xanh đậm bản vẽ CAD, `#FFFFFF` thẻ nổi có `<a:outerShdw>` mềm).
2. **Tạo chiều sâu vật liệu hoàn toàn bằng XML DrawingML:**
   - Chi tiết cơ khí kim loại dùng `<a:gradFill>` 3 điểm dừng ở góc `120°–135°` (thép coban `#3B82F6 -> #1D4ED8 -> #1E3A8A`, đồng photpho `#F59E0B -> #D97706 -> #92400E`, titan khóa cam `#14B8A6 -> #0F766E -> #115E59`) kết hợp bóng mềm `<a:outerShdw>` (`blur 6–10 pt`, `alpha 10–22%`).
   - Vỏ thiết bị cắt lớp dùng phép hiệu đa giác CSG kèm hệ đường gạch mặt cắt **ISO 45°** sinh bằng thuật toán cắt hình học (`add_iso_section_hatching`), đảm bảo người dùng bấm chọn và đổi màu trực tiếp trên PowerPoint.
3. **Thay thế vòng lặp đếm ID XML $O(N^2)$ bằng truy vấn thẻ trực tiếp:**
   - Khi sinh hàng trăm đối tượng `<a:custGeom>` giàu đỉnh (bánh răng thân khai, đường cong Bézier), chỉ quét `<p:cNvPr>` ở tầng C của `lxml` và tái sử dụng CSG chuẩn qua phép quay/tịnh tiến cứng (`rigid-body pose`) để thời gian biên dịch tham số luôn đạt `< 5 giây`.

---

## 2. Quy chuẩn Nghệ thuật Biên tập, Chữ Tiếng Việt & Đệm Quang học

1. **Dự phòng độ giãn chữ Tiếng Việt trên Windows (`+18%` Width Inflation):**
   - Luôn tính toán chiều cao khung chữ (`estimate_vn_windows_height_pt`) với hệ số giãn bề ngang `1.18×` (phòng sai lệch bộ đo font Linux vs Windows DirectWrite/ClearType trên dấu thanh Tiếng Việt).
   - Khi nhãn thực tế biến động dài thêm `+35%` (như kiểm thử biến động `M08`), tự động thu nhỏ cỡ chữ cục bộ (`_fit_font_size`) trong biên an toàn (`>= 8.5 pt`) trước khi kết xuất, tuyệt đối không để tràn khung hay đè tiêu đề phụ.
2. **Đệm quang học bắt buộc (`>= 0.16 in` trên mọi hộp có nền/viền):**
   - Mọi khung thẻ nội dung có tô nền hoặc đường viền bắt buộc đặt `pad_x_in >= 0.17` (`>= 12.2 pt`) và `pad_y_in >= 0.08–0.12 in`, tránh tuyệt đối chữ dính sát mép khung.
3. **Tương phản WCAG AA+ (`>= 4.5:1`) và Phân cấp Typography (`>= 2.0×`):**
   - Không dùng màu đỏ tươi `#DC2626` (`4.47:1`) hay cam sáng `#D97706` (`2.95:1`) cho chữ trên nền giấy sáng `#F8F6F1` — tách riêng màu đồ họa (`#DC2626`, `#D97706`) và màu chữ đạt chuẩn (`#B91C1C > 5.8:1`, `#B45309 > 4.9:1`).
   - Giữ tỷ lệ cỡ chữ Tiêu đề / Nội dung chính `>= 2.2×`, khoảng trắng chủ động `>= 35%`, và **0 thanh nút điều hướng (nav pills) dưới chân trang**; điều hướng Q&A dùng danh mục tối giản ở slide riêng với siêu liên kết nội bộ ngoại tuyến (`#slide_N`).
4. **Ràng buộc dữ kiện 3 trạng thái & Chống xung đột định lượng (`Truth Integrity`):**
   - Không đặt số thứ tự trang/bước tách rời dễ gây hiểu nhầm đơn vị đo; khi gán nhãn nhóm dữ liệu (đặc biệt trường hợp hòa điểm hoặc mẫu số bằng 0), luôn gắn rõ ràng tên thực thể + trạng thái trong cùng một mệnh đề thống nhất và không trộn tỷ trọng tải (`%`) vào câu chứa tỷ lệ đúng hạn (`%`).

---

## 3. Quy chuẩn Hình học Rắn, Động học 120 Bước & Hoạt ảnh PowerPoint Gốc

1. **Hình học cơ khí sinh từ phương trình giải tích + CSG thật (cấm hình giả lập):**
   - **Geneva ngoài $N$ khe:** khoảng cách trục $C = R_{\text{crank}} / \sin(\pi/N)$, góc nửa ăn khớp $\alpha_{\text{idx}} = \pi/2 - \pi/N$, $N$ cung lõm khóa ($R_{\text{lock}} = R_{\text{cam}} + \delta$) ôm khít đĩa cam khóa khuyết được cắt bằng phép trừ hình học theo quỹ đạo quét thực tế của cánh bánh.
   - **Bánh răng thân khai chuẩn ($Z_1, Z_2, \alpha=20^\circ$):** đường thân khai $r(t) = r_b[\cos t + t\sin t,\; \sin t - t\cos t]$, khoảng cách trục $C = m(Z_1+Z_2)/2$, khe hở cạnh răng dương, hệ số trùng khớp $\varepsilon_\alpha > 1.2$, kèm hình phóng đại 400% tại điểm cực $P$ phân tích lực $(F_n, F_t, F_r)$.
   - **Cơ cấu Scotch Yoke (miền Holdout chưa thấy):** chốt tay quay trượt trong rãnh đứng khung chữ T tạo dao động điều hòa thuần túy $x(\theta) = R\cos\theta$, $v(\theta) = -R\omega\sin\theta$ với khe hở chốt–rãnh dương và kiểm định 120 bước Shapely (`0.000%` xuyên thấu, sai số điều hòa `< 0.2 pt`).
2. **Định tâm hộp `<a:xfrm>` khóa trùng tâm trục quay (`Pivot-Centered Bounding Box`):**
   - Mọi chi tiết quay (`!!geneva_wheel`, `!!locking_cam_disc`, `!!drive_crank`, `!!drive_pin`, `!!gear_pinion`, `!!gear_wheel`, `!!crank_pin`) phải có hộp bao `<a:xfrm>` đối xứng chính xác quanh tọa độ trục quay `(cx, cy)`. Nhờ đó `<p:animRot>` và `Morph` quay trơn tru không rung lắc (anchor drift `= 0.000 in`).
3. **Đường dẫn chú thích 0 giao cắt (`0-Crossing Callout Solver`):**
   - Phân tách chú thích ra 2 hành lang trái/phải, sắp xếp đơn điệu theo tung độ `y` của điểm neo và neo vào mép ngoài gần nhất của chi tiết để tổng số giao cắt đường dẫn luôn bằng `0`.
4. **Tuân thủ chặt bộ luật thời gian `QCC-2026`:**
   - Khóa cấu trúc đỉnh và tiền tố `!!` cho mọi cặp `Morph`, không đặt `Morph` rỗng (`0` slide rỗng), không trùng `grpId`, không lệch `<p:bldLst>`, và gắn `<p:animRot>` quay đồng bộ tỷ số `-Z1/Z2` kích hoạt bằng cú bấm chuột trong Presenter View.
