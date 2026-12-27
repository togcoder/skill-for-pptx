# T116 EVOLUTION LOG — Computational Discovery & Ablation Ledger

- **Locked Evaluator SHA-256 (`scripts/immutable_evaluator.py`):** `a18ffe11a138e2b1565854f659539aefd20b9883721eee802fd970022d055f77` (bất biến từ Bước 1 đến cuối chiến dịch)
- **Locked Guide SHA-256 (`CRAFT_AND_MECHANISM_GUIDE.md`, D011):** `c6fc289635b1c2465a7e40a458ac89f59ff0702319cbefb049b13c0c37d23ad8`
- **Nguyên tắc báo cáo:** Tách bạch hoàn toàn các trục đo (`Semantic Truth | Mechanical/Shapely | Editable Vector % | Vietnamese/Optical Layout | Swapped-Order Blind | Rebuild Time`), không gộp thành một điểm tổng hợp giả.

---

## 1. Gen 0 — Baseline Forensic Audit (4 mốc trước T116)

| Baseline | Size (B) | Editable Vector % | `<a:custGeom>` | Wireframe Rects | Baked Media % (Veto >=15%) | VN +18% Overflows | Optical Pad Fails | WCAG <4.5:1 | Bottom Nav Pills | Anchor Drift (in) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `T115_Candidate_X` | 67,938 | 100.0% | 0 | 86 | 0.0% (False) | 3 | 1 | 1 | 8 | 4.81204 |
| `T115_Candidate_Y` | 66,933 | 100.0% | 0 | 93 | 0.0% (False) | 2 | 1 | 1 | 8 | 4.80387 |
| `T115_Exp5A_Geneva` | 37,254 | 100.0% | 0 | 5 | 0.0% (False) | 0 | 5 | 0 | 0 | 0.0 |
| `T113_CinemaV3` | 1,527,743 | 94.89% | 0 | 4 | 36.75% (>15% D009) | 6 | 0 | 9 | 0 | 0.0 |

> `T115_Exp5A_Geneva` bị **Physics Veto (`100%` overlap / thiếu cung lõm khóa và đĩa cam khuyết)** khi kiểm tra bằng `audit_geneva_120_from_pptx`. `T113_CinemaV3` có diện tích ảnh đóng cứng tối đa `36.75%` (vượt ngưỡng `>= 15%` theo `D009`; `native_editable_vector_pct = 94.89%`), 6 lỗi tràn tiếng Việt, 9 lỗi tương phản WCAG, và 1 slide Morph rỗng (`[4]`).

---

## 2. Flagship 1 Evolution — *"Ai đã lấy mất phút thứ 61?"* (Gen 1 -> Gen 2 -> Gen 3 -> Gen 4 Master)

| Generation / Variant | Size (B) | `<a:custGeom>` | Cubic Beziers | Gradients / Shadows | VN +18% Overflows | Optical Pad Fails | WCAG <4.5:1 | Bottom Nav Pills | Title/Body Scale | Mutation Suite (`M01..M12`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Gen 1A (`gen1_alluvial`) | 59,804 | 100 | 240 | 25 / 20 | 0 | 0 | 9 | 0 | 2.74x | Chưa chạy (phát hiện 9 lỗi tương phản & 4 slide Morph rỗng) |
| Gen 1B (`gen1_fulcrum`) | 63,351 | 101 | 190 | 25 / 23 | 0 | 0 | 7 | 0 | 2.96x | Chưa chạy (phát hiện 7 lỗi tương phản & 3 slide Morph rỗng) |
| Gen 2 (`gen2_hybrid`) | 64,702 | 108 | 248 | 29 / 23 | 0 | 0 | 9 | 0 | 2.94x | Phát hiện lỗi thị giác Slide 5 (tiêu đề rớt dòng đè phụ đề) |
| Gen 3 Master | 65,591 | 122 | 304 | 29 / 23 | 0 | 0 | 0 | 0 | 2.84x | `0/12` — bắt được 4 lỗi ẩn dưới `M04/M05/M07/M08` |
| **Gen 4 Master (Final)** | **65,373** | **122** | **304** | **29 / 23** | **0** | **0** | **0** | **0** | **2.91x** | **`12/12` PASSED (`0` overflow cả `M08`, `3/3` 3-way merge)** |

### Flagship 1 Ablation Study (Gen 4 Master)
| Ablation | `<a:custGeom>` | Cubic Beziers | Gradients | WCAG <4.5:1 | Title/Body Scale | Nhận xét định lượng |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `Full_Gen4_Master` | 122 | 304 | 29 | 0 | 2.91x | 0 lỗi tương phản, phân cấp mạnh nhất (`84.14%` khoảng thở). |
| `Ablate_CustGeom_NoCurves` | 118 | 288 | 24 | 0 | 2.91x | Mất đường cong Bézier (`304 -> 288`), giảm `<a:custGeom>` (`122 -> 118`) & chuyển sắc vật liệu (`29 -> 24`). |
| `Ablate_Editorial_Craft` | 113 | 304 | 29 | 3 | 2.68x | Xuất hiện **3 lỗi tương phản WCAG**, mất 9 `<a:custGeom>` trang trí & giảm phân cấp cỡ chữ (`2.91x -> 2.68x`). |

---

## 3. Flagship 2 Evolution — Mechanical Device Simulation (`Geneva Drive` & `Involute Spur Gears`)

| Generation / Variant | Build Time (s) | Size (B) | `<a:custGeom>` | Cubic Beziers | VN +18% / OptPad / WCAG | Morph Pairs / `<p:animRot>` | Geneva 120-Step Overlap / Hausdorff | Gears 120-Step Overlap / Backlash |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: | :--- | :--- |
| `gen1_blueprint` | 7.016s | 168,100 | 198 | 852 | 0 / 0 / 0 | 0 / 0 | 0.000000% / 0.0007 pt | 0.000000% / [0.401, 0.522] pt |
| `gen2_motion` | 7.071s | 169,451 | 198 | 852 | 0 / 0 / 0 | 20 / 2 | 0.000000% / 0.0007 pt | 0.000000% / [0.401, 0.522] pt |
| `ablate_callouts` | 6.38s | 169,012 | 180 | 684 | 0 / 0 / 0 | 18 / 5 | 0.000000% / 0.0007 pt | 0.000000% / [0.401, 0.522] pt |
| `ablate_hatching` | 7.071s | 170,340 | 202 | 732 | 0 / 0 / 0 | 18 / 5 | 0.000000% / 0.0007 pt | 0.000000% / [0.401, 0.522] pt |
| **Gen 4 Master (`N=4, 12x20`)** | **3.91s (<5s)** | **171,995** | **204** | **732** | **0 / 0 / 0** | **18 / 5** | **0.000000% / 0.0007 pt (`err=0.00017°`)** | **0.000000% / [0.401, 0.522] pt** |
| **Parametric Rebuild (`N=6, 10x24`)** | **3.826s (<5s)** | **189,384** | **204** | **732** | **0 / 0 / 0** | **18 / 5** | **0.000000% / 0.0011 pt (`err=0.00015°`)** | **0.000000% / [0.279, 0.472] pt** |

### Hai lỗi thực tế hữu ích bị bắt & sửa dứt điểm trong tiến hóa
1. **Lỗi ẩn ngữ nghĩa & tràn nhãn biến động trên Flagship 1 (Gen 3 -> Gen 4):** Bộ slide Gen 3 đạt `0` lỗi thị giác trên bộ dữ liệu gốc nhưng thất bại trên 4/12 biến động dữ liệu (`M04/M05/M07/M08`): (a) nhãn số bước tách rời `"01/02/03"` bị bộ kiểm chứng `truth_verifier` coi là con số ngoại lai; (b) chèn tỷ trọng tải `%` vào phụ đề Slide 7–8 gây xung đột đơn vị với tỷ lệ đúng hạn `%`; (c) thiếu mệnh đề ràng buộc rõ `"đạt"` cho từng đội ở ca hòa điểm (`M07`) và mẫu số bằng 0 (`M04`); (d) nhãn Tiếng Việt dài thêm `+35%` (`M08`) làm tràn 16 hộp chữ cố định. Sửa bằng mệnh đề thống nhất, phụ đề định tính khi mẫu số 0 và bộ co cỡ chữ cục bộ `_fit_font_size` -> **`12/12 PASSED`, `0` tràn chữ**.
2. **Nút thắt tốc độ $O(N^2)$ & 4 lỗi tương phản cận biên trên Flagship 2 (Gen 3 -> Gen 4):** Tái tạo tham số `N=6, 10×24` ban đầu tốn `7.341 s` (vượt ngưỡng `< 5 s`) và có 4 nhãn chữ đỏ `#DC2626` (`4.47:1`) / cam `#D97706` (`2.95:1`) không đạt chuẩn WCAG `4.5:1`. Profiling cho thấy `76%` thời gian (`4.51 s / 5.91 s`) nằm ở hàm `_next_shape_id` duyệt toàn bộ hàng chục nghìn đỉnh `<a:pt>` trong cây XML mỗi lần thêm hình. Tối ưu hóa quét trực tiếp thẻ `<p:cNvPr>` ở tầng C (`lxml`) + tái sử dụng CSG chuẩn bằng phép quay cứng (`rigid-body pose`) + tách màu chữ `#B91C1C`/`#B45309` đưa tốc độ tái tạo xuống **`3.826 s` (< 5 s)** và **`0` lỗi tương phản**.
