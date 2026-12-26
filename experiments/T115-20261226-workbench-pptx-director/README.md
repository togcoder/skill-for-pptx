# T115 — Kiến trúc Đạo diễn, Kiểm định Ngữ nghĩa và Luật Chuyển động cho PowerPoint (`skill-for-pptx`)

Thư mục này chứa toàn bộ sản phẩm hoàn chỉnh, có thể mở chiếu trực tiếp và tái lập độc lập cho chương trình nghiên cứu theo chỉ đạo `docs/CSW_RESEARCH.md` và `docs/CSW_PROMPT.md` (commit `0c5eaccd`).

## 1. Mở chiếu ĐẦU TIÊN trên Windows PowerPoint 16+ (`D001`)

1. **`blind_pair/Candidate_X.pptx`** và **`blind_pair/Candidate_Y.pptx`** — Cặp tác phẩm ẩn danh hoàn toàn cho **Mục 8 (*"Ai đã lấy mất phút thứ 61?"*)**, `100%` đối tượng gốc sửa trực tiếp được, `76` liên kết phân nhánh ngoại tuyến, `0` lỗi tràn khung/tương phản.
2. **`blind_pair/SEALED_KEY.md`** — Khóa giải mật *(chỉ mở sau khi đã chiếu xong cả hai tệp trên)*.
3. **`DIRECTOR_GUIDE_V4.md`** — Tài liệu hướng dẫn đạo diễn tinh gọn đã được khóa cứng và chứng minh thắng `5/5` đồng thuận trên 5 lĩnh vực chưa từng thấy.
4. **`REPORT.md`** — Báo cáo khoa học đầy đủ từ Mục 1 đến Mục 9.

## 2. Cấu trúc thư mục

| Thư mục / Tệp | Nội dung |
| :--- | :--- |
| `blind_pair/` | Cặp ẩn danh `Candidate_X.pptx`, `Candidate_Y.pptx` và `SEALED_KEY.md`. |
| `decks/` | Bản chính thức `Deck_Alpha_AreaMosaic.pptx`, `Deck_Beta_FulcrumLever.pptx`; các bộ thí nghiệm `exp4a_*`, `exp4b_*`, `exp5a_*`, `exp5b_*`; và 5 bộ `holdout_H1..H5_treatment_v4.pptx`. |
| `decks/rivals/` | 3 bộ đối thủ độc lập của Đấu trường Mục 8 (`Rival1_BareAI.pptx`, `Rival2_MainSkill.pptx`, `Rival3_CinemaV3.pptx`) để chủ dự án tự mở đối chứng. |
| `decks/holdout_control/` | 5 bộ Control dựng từ skill nhánh `main` hiện tại (`H1_control_main.pptx` – `H5_control_main.pptx`) để so trực tiếp từng cặp với `holdout_H1..H5_treatment_v4.pptx`. |
| `scripts/` | Toàn bộ mã kiểm định ngữ nghĩa 3 trạng thái (`truth_verifier.py`), động cơ biên dịch + hòa trộn 3 chiều (`simpson_director_engine.py`), bộ render OOXML (`pptx_visual_renderer.py`), và các kịch bản chạy thực nghiệm (`run_sec4_sec5_experiments.py`, `run_sec8_stress_and_audit.py`, `run_sec8_arena_audit.py`). |
| `results/` | Toàn bộ JSON kết quả định lượng, 5 đề holdout (`briefs_5domain.json`) và khóa chấm mù (`sealed_arena_key.json`, `sealed_holdout_key.json`). |
| `assets/` | 2 hình tổng hợp xuất bản (`.png` + `.svg`), contact sheets của Alpha/Beta và 2 bảng đối chứng cơ cấu Geneva 4 khe. |
