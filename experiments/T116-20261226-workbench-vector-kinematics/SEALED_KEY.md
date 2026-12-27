# T116 SEALED KEY — Swapped-Order Blind Comparison (`blind_pair/`)

> **Hướng dẫn cho chủ dự án:** Hãy mở các tệp trong `blind_pair/` (`*_Deck_Alpha.pptx`, `*_Deck_Beta.pptx` và bảng đối chiếu `*_Order_AB.png` / `*_Order_BA.png`) để tự chấm điểm mù trên PowerPoint 16+ **trước khi** đối chiếu bảng giải mã bên dưới.

## 1. Bảng giải mã định danh (Sealed Identity Mapping)

| Matchup ID | Chủ đề đối đầu | `Deck_Alpha` (Ẩn danh) | `Deck_Beta` (Ẩn danh) | Kích thước Alpha / Beta |
| :--- | :--- | :--- | :--- | :--- |
| `M1_Editorial_vs_Wireframe` | Kể chuyện dữ liệu 61 phút vs khung chữ nhật `T115` | `T115_Candidate_X` (PR #104 baseline) | **`T116_Flagship_1`** (`Flagship_1_Editorial_61st_Minute.pptx`) | 67,938 B / 65,373 B |
| `M2_Editorial_vs_BakedMedia` | Kể chuyện dữ liệu 61 phút vs ảnh đóng cứng `T113` | **`T116_Flagship_1`** (`Flagship_1_Editorial_61st_Minute.pptx`) | `T113_CinemaV3` (PR #102 baseline) | 65,373 B / 1,527,743 B |
| `M3_DeviceSim_vs_FakeGeneva` | Mô phỏng cơ cấu cơ khí vs Geneva giả `T115` | `T115_Exp5A_Geneva` (PR #104 Exp 5A) | **`T116_Flagship_2`** (`Flagship_2_Editable_Device_Sim.pptx`) | 37,254 B / 171,995 B |

## 2. Kết quả chấm mù đảo thứ tự (`Order_AB` và `Order_BA`, Skia 2x HiDPI)

| Matchup | Thắng lượt A/B (Trái → Phải) | Thắng lượt B/A (Đảo ngược) | Tính bất biến thứ tự | Lý do thị giác & kỹ thuật (đối chiếu ảnh Skia + Evaluator khóa) |
| :--- | :--- | :--- | :--- | :--- |
| `M1_Editorial_vs_Wireframe` | **Deck Beta** (`T116_Flagship_1`) | **Deck Beta** (`T116_Flagship_1`) | **2/2 nhất quán** | Đồng hồ 61 phút `<a:custGeom>` trên bìa tối, luồng Sankey cong bậc 3 minh họa nghịch lý Simpson tức thì, điểm tựa 50/50 sạch sẽ, 0 nút pill đáy trang (so với 8 pill và 86 khung chữ nhật wireframe ở Alpha). |
| `M2_Editorial_vs_BakedMedia` | **Deck Alpha** (`T116_Flagship_1`) | **Deck Alpha** (`T116_Flagship_1`) | **2/2 nhất quán** | Đạt chiều sâu màu biên tập bằng 100% vector `<a:custGeom>` chỉnh sửa được (304 đường Bézier, 0 lỗi tràn chữ, 0 lỗi tương phản, 12/12 biến động dữ liệu); Beta (`T113`) có ánh sáng bìa đẹp nhưng vi phạm `D009` (36.75% ảnh đóng cứng, 0 `<a:custGeom>`), 6 lỗi tràn tiếng Việt và 9 lỗi tương phản. |
| `M3_DeviceSim_vs_FakeGeneva` | **Deck Beta** (`T116_Flagship_2`) | **Deck Beta** (`T116_Flagship_2`) | **2/2 nhất quán** | Bánh chữ thập Geneva thật có 4 cung lõm khóa + đĩa cam khuyết + mặt cắt vỏ ISO 45° + đồ thị $\beta(\theta), \omega(\theta)$ + phóng đại 400% + cặp bánh răng thân khai 12×20 chuẩn (0.000% xuyên thấu 120 bước); Alpha chỉ là hình tròn xanh đè chữ `X` và chấm đỏ (100% veto vật lý). |

> **Ghi chú tầng bằng chứng (`D001`):** Kết quả trên là vòng chấm mù tầng Rung 2 trên ảnh kết xuất Skia 2x HiDPI (Linux VM). Phán quyết cuối cùng tầng Rung 4–6 trên Windows PowerPoint 16+ thuộc toàn quyền chủ dự án.
