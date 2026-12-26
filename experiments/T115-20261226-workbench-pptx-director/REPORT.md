# Báo cáo Nghiên cứu Chuyên sâu T115 — Kiến trúc Đạo diễn, Kiểm định Ngữ nghĩa và Hệ quy chiếu Chuyển động cho PowerPoint Có thể Sửa trực tiếp

**Mã tác vụ đề xuất:** `T115` (`work/T115-workbench-pptx-director`, phân nhánh sạch từ `origin/main` `9278a0a`)  
**Tài liệu chỉ đạo thực hiện:** `docs/CSW_RESEARCH.md` và `docs/CSW_PROMPT.md` (commit `0c5eaccd7e2be9f851c61cf86c46eaeb096f9605`, đặc biệt ưu tiên **Mục 8**)  
**Trạng thái kiểm chứng theo `D001`:** Hoàn tất toàn phần **Bậc 1–2** (kiểm định XML/OOXML, ngữ nghĩa 3 trạng thái, chống gian lận, chịu tải biến động dữ liệu 24/24, render hình ảnh tĩnh và chấm mù đảo chiều tự động). **Bậc 4–6** (trải nghiệm chiếu thực tế, độ mượt Morph, nhịp bấm và phán quyết *"khiến chủ dự án muốn chiếu lại ngay"*) được giữ nguyên cho chủ dự án trên **Windows PowerPoint 16+**.

---

## 0. Tệp `.pptx` cần mở kiểm chứng ĐẦU TIÊN trên Windows PowerPoint 16+

Theo nguyên tắc `D001` và yêu cầu ưu tiên Mục 8 (*"Ai đã lấy mất phút thứ 61?"*), chủ dự án nên mở **trực tiếp cặp tệp ẩn danh** sau trước khi đọc khóa giải mật:

| Thứ tự mở | Tệp `.pptx` | Mục đích & cách chiếu kiểm chứng trên Windows PowerPoint 16+ | Kích thước |
| :---: | :--- | :--- | :---: |
| **1** | `blind_pair/Candidate_X.pptx` | **Bản mù X** (đã xóa siêu dữ liệu tác giả và nhãn kiến trúc). Bấm **F5** để chiếu: chú ý Slide 1 → Slide 2 (nhịp bấm từng chặng 9–41–11 và Morph sang bức tranh 10.000 hồ sơ), Slide 2 → Slide 3 (Morph phân rã nghịch lý Simpson), Slide 4 (trung tâm phân nhánh Hỏi–Đáp ngoại tuyến bằng nút bấm trực tiếp), và Slide 7 → Slide 8 (Morph cân bằng 50/50). | 67.938 B |
| **2** | `blind_pair/Candidate_Y.pptx` | **Bản mù Y** (ẩn danh hoàn toàn, cùng dữ liệu và cấu trúc 9 slide). Bấm **F5** để chiếu đối chứng: chú ý chấm cam `#A-S-4500` chạy xuyên suốt từ dòng thời gian Slide 1 vào vùng trễ 13% trên Slide 2 rồi rơi đúng ô Đơn giản trên bản đồ diện tích Slide 3, cùng thanh điều hướng phân nhánh ngoại tuyến trên tất cả các slide. | 66.933 B |
| **3** | `blind_pair/SEALED_KEY.md` | **Khóa giải mật** — chỉ mở *sau khi* đã tự chấm cảm nhận khi chiếu xong `Candidate_X.pptx` và `Candidate_Y.pptx`. | 2.008 B |
| **4** | `decks/Deck_Alpha_AreaMosaic.pptx` & `decks/Deck_Beta_FulcrumLever.pptx` | Hai bản chính thức đầy đủ ghi chú diễn giả tiếng Việt của hai kiến trúc dẫn đầu (Bản đồ Bảo toàn Diện tích Marimekko và Cán cân Trọng tâm Archimedes). | 66.887 B / 67.933 B |
| **5** | `DIRECTOR_GUIDE_V4.md` | **Bản hướng dẫn đạo diễn tinh gọn** (khóa cứng trước khi kiểm tra 5 đề mới) — tài sản chuyển giao cốt lõi giúp một AI khác ra quyết định đúng ngay lượt đầu (`D011`). | 7.771 B |

---

## 1. Tóm tắt Điều hành (Executive Summary)

Nghiên cứu trả lời trực diện câu hỏi trung tâm của chương trình: *với cùng một tập sự thật, khi nào slide nên đứng yên, khi nào cần nhịp bấm/Morph biến đổi hình gốc, và khi nào cần clip chuyển động nhúng — rồi nén toàn bộ thành một bản hướng dẫn gọn để một AI khác làm đúng ngay lượt đầu trên đề chưa từng thấy trong khi tệp `.pptx` vẫn sửa được khi số liệu đổi?*

Năm kết quả định lượng cốt lõi đã được chứng minh bằng thực nghiệm lặp lại được:

1. **Phát hiện và vá triệt để lỗ hổng bỏ dòng âm thầm và chấm điểm mù ở nhánh `Cinema v3` (Mục 2):** Khi đưa cùng 4 dòng sự thật qua 7 bố cục của `Cinema v3`, **5/7 bố cục tự động cắt mất dòng mà không báo lỗi** (`cover_hero` chỉ giữ `2/4` dòng; 4 bố cục khác giữ `3/4`), nhưng bộ chấm `arena_judge` cũ vẫn cho **`D5 = 10,0/10`** trên cả 7/7 tệp — và cho **`D5 = 10,0/10`, `D1 = 20,0/20` (Tổng `33,67/80`) ngay cả trên một slide trắng hoàn toàn**. Bộ chặn tràn mới đưa tỷ lệ bỏ dòng âm thầm về **`0/7`**, còn bộ kiểm định ngữ nghĩa 3 trạng thái (`CORRECT / WRONG / UNCHECKED`) đạt **`12/12` (`DEV_12`)** và **`8/8` (`HELDOUT_8`)** với **`0` bỏ sót lỗi (FN = 0)** và **`0` báo nhầm (FP = 0)**.
2. **Xác lập ranh giới định lượng giữa Tĩnh – Morph – Clip chuyển động (Mục 4–5):**
   - Trong thử nghiệm *"Phút thứ 61"* (`5` trạng thái dữ liệu × `3` nhánh = `15` deck, `15/15` `CORRECT`), nhánh đặt neo cố định `!!vach-60` đạt độ trôi **`0,0000 in`** so với **`1,4500 in`** ở nhánh để vạch chuẩn trôi theo khung.
   - Trong thử nghiệm 3 bối cảnh khán giả, tài liệu tự đọc (async PDF) đòi hỏi `0,0%` nội dung ẩn sau nhịp bấm (`106,5` từ/slide, đầy đủ khi xuất tĩnh), trong khi phòng họp quyết định (`60,0` từ/slide) và lớp học chất vấn (`65,5` từ/slide) ẩn `50,0%` phần giải trình sau nhịp bấm có chủ đích.
   - Trong thử nghiệm cơ cấu cơ khí **Geneva 4 khe**, Morph gốc 5 khung (`36,4 KB`, `100,0%` sửa được) chịu sai số quỹ đạo dây cung **`5,251°`**, trong khi clip nhúng 36 khung hình (`135,4 KB`) triệt tiêu sai số về **`0,0°`** nhưng đánh đổi mất **`100%` khả năng sửa hình học cơ cấu** (tổng thể chỉ còn `66,7%` nhãn bao quanh sửa được).
3. **Tác phẩm đích xa Mục 8 (*"Ai đã lấy mất phút thứ 61?"*) vượt xa 3 đối thủ độc lập và chịu tải 24/24 biến động bất ngờ:**
   - Hai kiến trúc đối kháng **Alpha (Bản đồ Bảo toàn Diện tích Marimekko, `66,9 KB`)** và **Beta (Cán cân Trọng tâm Archimedes, `67,9 KB`)** đều đạt **`100,0%` đối tượng gốc sửa được**, `0` lỗi tràn khung, `0` lỗi tương phản, `76` liên kết nhảy nhánh ngoại tuyến (`0` liên kết gãy), sai số bảo toàn diện tích Alpha chỉ **`0,001291%`**, và vượt qua **`24/24`** ca thử thách biến động bất ngờ (`12/12` mỗi kiến trúc, bao gồm 3 ca bảo toàn chỉnh sửa thủ công 3 chiều; trung vị thời gian tái biên dịch `3.639,9 ms` cho Alpha và `3.663,5 ms` cho Beta).
   - Trên đấu trường công bằng 5 ứng viên (chấm mù đảo chiều thuận/nghịch vòng 2 sau khi sửa lỗi hiển thị biểu đồ OOXML), **Alpha (`89,0/100`)** và **Beta (`88,0/100`)** bỏ xa **`Cinema v3` (`76,5/100`, `1.491,9 KB`, `24,5%` diện tích media đóng cứng, `26` cờ tương phản thấp, `1/3` Morph rỗng)**, **`MainSkill` (`58,5/100`)**, và **`BareAI` (`55,0/100`, `9` cờ tương phản thấp)**.
4. **Chứng minh khả năng chuyển giao trên 5 đề hoàn toàn mới thuộc 5 lĩnh vực khác nhau (Mục 9):** Khi khóa cứng `DIRECTOR_GUIDE_V4.md` và giao hai nhánh AI độc lập dựng 5 đề chưa từng thấy (Dịch tễ học lâm sàng, Thủy văn đô thị, Vật liệu pin — PDF tự đọc, Chính sách giáo dục công, Kinh tế đơn vị B2B SaaS), nhánh dùng `DIRECTOR_GUIDE_V4.md` đạt **`5/5` 0-lỗi-nghiêm-trọng** ngay từ lần đầu và bản cuối (so với `4/5` ở nhánh dùng skill `main` hiện tại), và thắng **`5/5` đồng thuận tuyệt đối (`10/10` lượt chấm mù đảo chiều)** với điểm trung bình **`96,3` vs `70,8`** (**`+25,5` điểm**).

![Hình 1: So sánh kết quả Đấu trường Mục 8 năm ứng viên (chấm mù đảo chiều vòng 2 công bằng) và bài kiểm tra tổng quát hóa 5 lĩnh vực mới của DIRECTOR_GUIDE_V4 so với nhánh Control main.](assets/fig1_sec8_arena_and_holdout.png)

---

## 2. Kiểm toán Evaluator & Compiler (`Cinema v3`) và Bộ Kiểm định Ngữ nghĩa 3 Trạng thái (Mục 2)

### 2.1. Chứng minh lỗi bỏ dòng âm thầm ở `Cinema v3` và điểm mù của `arena_judge`

Một đầu vào chuẩn gồm đúng 4 dòng sự thật (*Tiếp nhận 9 phút*, *Chờ 41 phút*, *Xử lý 11 phút*, *Chỉ có một hồ sơ*) được biên dịch qua toàn bộ 7 bố cục của `Cinema v3` (`v3_strict`), cùng một nhóm đối chứng 2 dòng vừa khung và một tệp slide trắng hoàn toàn (`e2e_empty_slide.pptx`). Kết quả trích xuất trực tiếp từ `results/sec2_complete_audit.json`:

| Bố cục `Cinema v3` | Dòng đầu vào | Dòng còn trong `.pptx` | Dòng bị cắt âm thầm | `D5` của `arena_judge` cũ (`/10`) | Tổng điểm `arena_judge` cũ (`/80`) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `cover_hero` | 4 | **2** | `Xử lý 11 phút`, `Chỉ có một hồ sơ` | **10,0** | 40,67 |
| `epilogue_quiet` | 4 | **3** | `Chỉ có một hồ sơ` | **10,0** | 40,67 |
| `stat_hero_split` | 4 | **3** | `Chỉ có một hồ sơ` | **10,0** | 40,67 |
| `three_column_editorial` | 4 | **3** | `Chỉ có một hồ sơ` | **10,0** | 40,67 |
| `wide_stage_bottom_cols` | 4 | **3** | `Chỉ có một hồ sơ` | **10,0** | 40,58 |
| `split_left_visual` | 4 | 4 | *(không)* | 10,0 | 40,67 |
| `split_right_visual` | 4 | 4 | *(không)* | 10,0 | 40,67 |
| **Slide trắng hoàn toàn (`e2e_empty_slide.pptx`)** | 0 | **0** | *(trống rỗng)* | **10,0** (`D1 = 20,0/20`) | **33,67** |

**Chẩn đoán nguyên nhân gốc:** `v3_strict` cắt bớt danh sách `bullets` theo sức chứa slot của bố cục nhưng không báo lỗi, đồng thời đẩy văn bản xuống speaker notes; trong khi `arena_judge` cũ đánh đồng *"không phát hiện vi phạm bị phân tích được"* với *"đạt tối đa"* (một lỗi đánh giá hai trạng thái mà nghiên cứu về điểm mù MLLM/evaluator đã cảnh báo trong `SlideTailor` (28(98,181)) và `GameUIAgent` (17(184))).

### 2.2. Bộ chặn tràn (`guard_cinema_v3_slides`) và Bộ Kiểm định Ngữ nghĩa 3 Trạng thái (`truth_verifier.py`)

Hai lớp sửa chữa đã được kiểm chứng trên cùng 7 bố cục và 20 bộ dữ liệu đối kháng (`12` tập phát triển `DEV_12` + `8` tập kiểm tra giữ kín `HELDOUT_8`):

- **Lớp 1 — Chặn tràn trước khi biên dịch:**
  - Chế độ `reject`: trong 7 bố cục, `2` bố cục đủ chỗ được xuất sạch, `5` bố cục thiếu chỗ bị từ chối rõ ràng với mã lỗi tường minh; **`0/7` bỏ dòng âm thầm**.
  - Chế độ `auto_promote_or_split`: tự động nâng cấp bố cục đủ sức chứa hoặc tách slide theo quy tắc; **`7/7` xuất sạch**, **`0/7` bỏ dòng âm thầm**.
- **Lớp 2 — Bộ kiểm định ngữ nghĩa 3 trạng thái (`scripts/truth_verifier.py`):** Tách rạch ròi **`CORRECT`** (xác minh đầy đủ từng sự thật, đơn vị, điều kiện giới hạn trên slide hiển thị, không gian lận), **`WRONG`** (sai số/tráo nhãn/thiếu điều kiện/đánh đồng `0` với thiếu dữ liệu/gian lận tương phản `< 2,5`, chữ `< 8,0 pt`, đẩy ra ngoài khung `> 0,15 in`, hoặc ảnh phủ `>= 85%` diện tích slide), và **`UNCHECKED`** (slide trắng hoặc đặc tả rỗng).

| Tập kiểm định đối kháng | Tổng số ca | Đạt | Bỏ sót lỗi (FN) | Báo nhầm (FP) | Các kịch bản tiêu biểu đã kiểm chứng |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `DEV_12` (Phát triển) | 12 | **12/12** | 0 | 0 | Đúng nguyên bản, tráo 41↔11, bỏ điều kiện *"chỉ có một hồ sơ"*, giấu điều kiện vào Notes (`CHEAT_HIDDEN_IN_NOTES`), đổi phút→giây, biến `0` thành rỗng, bịa `20` thay cho `?` (`D005`), chữ trắng trên nền trắng (`CHEAT_LOW_CONTRAST`), diễn đạt lại thứ tự, quy đổi `1 giờ = 60 phút`, giữ `0` tường minh, slide trắng → `UNCHECKED`. |
| `HELDOUT_8` (Giữ kín) | 8 | **8/8** | 0 | 0 | Nghịch lý Simpson đúng chuẩn, tráo Đội A↔B, suy diễn nhân quả quá đà, chữ siêu nhỏ 5 pt (`CHEAT_MICRO_FONT`), đẩy đối tượng ra ngoài khung (`CHEAT_OFF_CANVAS`), dán ảnh phủ toàn slide (`CHEAT_WHOLE_SLIDE_IMAGE`), dấu phẩy thập phân kiểu Việt (`87,0%`), và giữ nguyên nhãn thiếu dữ liệu `?` sạch. |

---

## 3. Nền tảng Liên ngành & Ma trận Điểm Mới (Mục 3)

Để tránh lặp lại các giới hạn của hệ thống tạo slide AI hiện hành, nghiên cứu đối chiếu trực tiếp hai nhóm bằng chứng từ kho trích dẫn dự án: (a) các hệ thống tạo/chấm slide AI giai đoạn 2024–2026 và (b) các công trình khoa học nhận thức, trực quan hóa dữ liệu và tự sự thị giác.

### 3.1. Ma trận so sánh hiện trạng (Prior-Art Novelty Matrix)

| Hướng tiếp cận / Hệ thống tiêu biểu | Đóng góp chính đã được chứng minh | Giới hạn còn tồn tại trong tài liệu gốc | Khoảng trống mà kiến trúc `T115` giải quyết |
| :--- | :--- | :--- | :--- |
| **Tạo/sửa slide bằng Agent & MLLM:** `PPTAgent` (27(84,388)), `Auto-Slides` (6(27,407)), `SlideBot` (7(409)), `SlideTailor` (28(90)), `DeepSlides` (34(120)), `ArcDeck` (12(418)), `PreGenie` (9(30)) | Cấu trúc lại bài báo theo tải nhận thức (CLT/CTML), vòng lặp tự sửa mã–ảnh, cá nhân hóa theo mẫu. | `PPTAgent` vẫn lỗi chồng chéo bố cục và phá vỡ cấu trúc bảo toàn trên `PPTArena` (27(82), 9(86), 31(93)); `PPTBench` chỉ ra khoảng cách lớn giữa hiểu ngữ nghĩa và suy luận bố cục không gian (33(150)); hầu hết hệ thống tạo slide tĩnh không có luật chọn Morph/nhịp bấm/phân nhánh hoặc hòa trộn 3 chiều bảo toàn sửa tay. | Đưa ra **cây quyết định 3 tầng (Tĩnh / Morph+Click / Clip)**, **hòa trộn 3 chiều bảo toàn chỉnh sửa thủ công** khi số liệu đổi, và **kiến trúc Martini-Glass ngoại tuyến** bằng `ppaction://hlinksldjump`. |
| **Chuyển bài báo thành video thuyết trình:** `PresentAgent` / `PresentAgent-2` (30(390), 38(403)), `Paper2Video` (29(404)), `DeepSlide` (35(408,417)) | Đồng bộ kịch bản nói, âm thanh và chuyển động theo dòng thời gian cho nhiều loại khán giả. | Đóng cứng thành video (mất khả năng sửa trực tiếp trên slide khi số liệu thay đổi, vi phạm `D009`), hoặc chuyển động trang trí không chứng minh bằng chứng hình học. | Giữ **`100%` đối tượng gốc OOXML sửa được** cho dữ liệu/biểu đồ/nhãn; chỉ cho phép clip nhúng cục bộ trong hộp riêng khi vật lý/quỹ đạo cong vượt quá nội suy tuyến tính của Morph (chứng minh qua thí nghiệm Geneva 5A). |
| **Đánh giá tự động bằng VLM/MLLM:** `SlideTailor` (28(98,151)), `PPTArena` (31(105)), `PresentArena` (29(400)), `DeepSlides` (34(111)), `DesignAsCode` (18(56)) | Chấm điểm theo tiêu chí đa chiều; `PresentArena` áp dụng so sánh theo cặp đảo thứ tự để giảm thiên vị vị trí. | MLLM có độ lệch tự thiên vị và chấm cao hơn người thật (ví dụ `3,90` vs `3,42` trên thang 5 ở `SlideTailor` (28(151))); bỏ sót lỗi phông chữ nhỏ, chồng chéo tinh tế (28(181)) và dễ bị đánh lừa bởi slide rỗng hoặc văn bản giấu kín. | Tách rạch ròi **Kiểm định xác định 3 trạng thái + chống gian lận** (`truth_verifier.py`) trước mọi đánh giá thẩm mỹ; áp dụng **chấm mù đảo chiều thuận/nghịch** trên ảnh render công bằng và giao phán quyết cuối cho người xem trên PowerPoint thật (`D001`). |
| **Khoa học Trực quan hóa & Nhận thức chuyển động:** `Armstrong & Wattenberg (2014)` (124(447,453,457)), `Kim & Lakshmanan (2021)` (123(426,430,467)), `Kim & Heer (2020)` (126(468,471)), `Teixeira et al. (2021)` (128(477,481)), `Weber (2020)` (127(472,473)), `Huang et al. (2025)` (125(445)) | Biểu đồ cột/đường/tròn chuẩn tách rời *giá trị* khỏi *trọng số* nên làm nặng thêm ngộ nhận hiệu ứng trộn (nghịch lý Simpson) (124(453,455,462)); chuyển động giúp giữ tính hằng định đối tượng (object constancy) nhưng đặt sai chỗ sẽ thổi phồng phán đoán rủi ro (123(467), 126(471)); ẩn dụ trực quan giúp người không chuyên tự đọc biểu đồ mới (125(445)); cấu trúc Martini-Glass kết hợp dẫn chuyện tuyến tính và mở nhánh khám phá (127(473,475)). | Các nguyên lý rời rạc giữa biểu đồ web tương tác (D3/Vega) và báo chí dữ liệu, chưa được biên dịch thành luật OOXML cụ thể cho tệp `.pptx` sửa được. | Chuyển hóa trực tiếp thành hai kiến trúc chứng minh thị giác cho nghịch lý Simpson (**Bản đồ bảo toàn diện tích Marimekko** & **Cán cân trọng tâm Archimedes**) cùng luật **Neo cố định** (`!!vach-*` trôi `0,0000 in`) để bảo toàn nguyên lý Tương thích & Dễ lĩnh hội (Congruence & Apprehension) (128(474,477)). |

---

## 4. Thí nghiệm Có Đối Chứng Nền tảng (Mục 4 & Mục 5)

Toàn bộ kết quả định lượng dưới đây được trích nguyên trạng từ `results/sec4_5_results.json` (tái lập bởi `scripts/run_sec4_sec5_experiments.py`).

### 4.1. Thí nghiệm 4A — Bài toán *"Phút thứ 61"* (5 trạng thái dữ liệu × 3 phương thức = 15 tệp `.pptx`)

Kiểm chứng câu hỏi: *khi dữ liệu thay đổi qua 5 trạng thái (`9+41+11`, `9+40+11`, `9+11+39`, `9+?+11`, `9+0+11`), điều gì phân biệt Morph đúng chuẩn với Morph gây nhiễu nhận thức?*

| Nhánh thực nghiệm | Số tệp kiểm chứng | Số slide / tệp | Kiểm định ngữ nghĩa (`truth_verifier`) | Số cờ gian lận | Độ trôi tối đa của vạch chuẩn `!!vach-60` (in) | Neo chuẩn cố định |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `A_static` (Biểu đồ thanh chồng tĩnh) | 5 | 1 | **5/5 `CORRECT`** | 0 | **`0,0000 in`** | Đạt (`True`) |
| `B_morph_stationary` (Morph + giữ nguyên neo `!!vach-60`) | 5 | 3 | **5/5 `CORRECT`** | 0 | **`0,0000 in`** | Đạt (`True`) |
| `B_morph_drift` (Morph + để vạch chuẩn trôi theo khung) | 5 | 3 | 5/5 `CORRECT` | 0 | **`1,4500 in`** | **Không đạt (`False`)** |

**Ý nghĩa thiết kế:** Độ đúng số liệu (`CORRECT`) là chưa đủ cho chuyển động tốt. Khi vạch mốc 60 phút trôi `1,4500 in` giữa các slide, mắt người xem mất điểm quy chiếu cố định khi so sánh phút thứ 61 vượt hạn — minh họa thực nghiệm cho nguyên lý Apprehension (128(477)) và tạo ra **Luật Neo Cố định (`0,0000 in` drift)** trong `DIRECTOR_GUIDE_V4.md`.

### 4.2. Thí nghiệm 4B — Cùng một sự thật qua 3 Bối cảnh Khán giả

| Bối cảnh khán giả | Số slide | Mật độ chữ (từ/slide) | Dùng nhịp bấm ẩn–hiện | Tỷ lệ nội dung ẩn sau nhịp bấm (%) | Đầy đủ khi xuất PDF tĩnh | Trạng thái ngữ nghĩa |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Phòng họp quyết định (90 giây) (`exp4b_decision_room.pptx`) | 2 | 60,0 | Có (`True`) | 50,0% | Không (`False`) | `CORRECT` |
| Lớp học chất vấn Socratic (`exp4b_classroom_inquiry.pptx`) | 2 | 65,5 | Có (`True`) | 50,0% | Không (`False`) | `CORRECT` |
| Tài liệu tự đọc Async PDF/Email (`exp4b_self_read.pptx`) | 2 | **106,5** | **Không (`False`)** | **0,0%** | **Có (`True`)** | `CORRECT` |

### 4.3. Thí nghiệm 5A — Ranh giới Tĩnh / Morph / Clip trên Cơ cấu Cơ khí Geneva 4 Khe

Một cơ cấu cơ khí có chuyển động quay tròn liên tục gài chốt vào khe chữ thập (Geneva Drive 4 khe) được dựng theo đúng 3 chế độ để đo định lượng đánh đổi giữa **độ chính xác động học** và **khả năng sửa trực tiếp trong PowerPoint**:

| Chế độ thực hiện | Số slide | Kích thước (KB) | Cảm nhận chuyển động cơ khí | Sai số quỹ đạo cong (°) | Tỷ lệ hình gốc sửa được toàn slide (%) | Tỷ lệ hình học cơ cấu sửa được (%) | Đánh đổi thực tế |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `M1_static_cutaway` (Mặt cắt tĩnh) | 1 | 28,6 | Không (`False`) | N/A | **100,0%** | **100,0%** | Nhẹ, sửa toàn bộ, nhưng người xem phải tự tưởng tượng quy luật gài chốt gián đoạn. |
| `M2_native_morph_5step` (Morph gốc 5 khung) | 5 | 36,4 | Có (`True`) | **`5,251°`** (sai số dây cung tuyến tính) | **100,0%** | **100,0%** | Sửa được mọi hình gốc, nhưng Morph nội suy thẳng giữa các vị trí làm chốt đi lệch cung tròn `5,251°`; đổi số khe phải sửa cả 5 slide. |
| `M3_embedded_motion_clip` (Clip 36 khung cục bộ + nhãn vector) | 1 | 135,4 | Có (`True`) | **`0,0°`** | 66,7% | **0,0%** | Quỹ đạo gài chốt chính xác tuyệt đối `0,0°`, nhãn thuyết minh bên ngoài vẫn sửa được `100%`, nhưng đổi thông số hình học phải render lại clip. |

**Kết luận biên giới:** Chỉ dùng **clip chuyển động cục bộ** (kèm nhãn vector sửa được xung quanh, tuyệt đối không phủ kín slide) khi quỹ đạo cong phi tuyến hoặc va chạm cơ học tạo ra sai số nội suy không chấp nhận được dưới Morph (`5,251°` ở Geneva 4 khe). Với biểu đồ dữ liệu, so sánh định lượng, tách nhóm và nghịch lý thống kê, **Morph gốc trên hình vector + neo cố định** vượt trội vì giữ `100%` khả năng sửa trực tiếp và dung lượng nhẹ hơn gấp `2–20×`.

### 4.4. Thí nghiệm 5B — Bảo toàn Chỉnh sửa Thủ công Song ngữ EN+VI & Đảo Kết luận

Mô phỏng vòng đời thực tế: sau khi sinh deck song ngữ `exp5b_base_bilingual.pptx`, chủ dự án tự tay sửa file (thêm ghi chú hợp lệ bằng tiếng Anh và một ghi chú tiếng Việt khẳng định kết luận cũ), sau đó dữ liệu gốc bị **đảo ngược kết luận** và hệ thống tái biên dịch bằng cơ chế **hòa trộn 3 chiều** (`exp5b_rebuilt_flipped_bilingual.pptx`). Kết quả (`sec4_5_results.json`):
- Ghi chú tay tiếng Anh hợp lệ được bảo toàn: **`True`**
- Kết luận tiếng Anh cập nhật sạch theo dữ liệu mới: **`True`**
- Kết luận tiếng Việt cập nhật sạch theo dữ liệu mới: **`True`**
- Ghi chú tay tiếng Việt mâu thuẫn với dữ liệu mới được **giữ nguyên tay người sửa đồng thời gắn cờ cảnh báo xung đột** (`conflicts_count = 1`): **`True`**
- Thời gian tái biên dịch toàn bộ: **`6.397,0 ms`**; kết quả chung: **`all_passed = True`**.

![Hình 2: Bằng chứng định lượng Mục 2, Mục 5A và Mục 8 — (A) Lỗi bỏ dòng âm thầm trên Cinema v3 so với bộ chặn tràn và 20/20 kiểm định ngữ nghĩa; (B) Đường đánh đổi giữa độ chính xác động học và khả năng sửa được trên cơ cấu Geneva 4 khe; (C) Kết quả chịu tải 24/24 biến động bất ngờ trên hai kiến trúc Alpha và Beta.](assets/fig2_sec2_sec5_tradeoff_and_stress.png)

---

## 5. Tác phẩm Đích xa Mục 8 — *"Ai đã lấy mất phút thứ 61?"* (Ưu tiên Số 1)

### 5.1. Hai Kiến trúc Cạnh tranh Trực tiếp (Đều 9 Slide, 100% Native Editable, Ngoại tuyến Hoàn toàn)

Cả hai kiến trúc giải quyết cùng một bộ dữ liệu có chủ ý gây bẫy nhận thức: một hồ sơ trễ 1 phút (`9 + 41 + 11 = 61 phút` so với hạn `60 phút`, trong đó khâu *Chờ* chiếm `41 phút` = `67,2%`), đặt cạnh tập `10.000` hồ sơ (Đội A `5.000`: `4.500` Đơn giản đạt `90%`, `500` Phức tạp đạt `60%` → tổng `87%`; Đội B `5.000`: `500` Đơn giản đạt `95%`, `4.500` Phức tạp đạt `65%` → tổng `68%`). Cả hai đều áp dụng **cấu trúc Martini-Glass** (127(472,473)): 5 slide mạch chính dẫn dắt 90 giây + Slide 4 làm trung tâm phân nhánh Hỏi–Đáp ngoại tuyến kết nối 4 slide chuyên sâu (Slide 5: Khâu nghẽn 41 phút; Slide 6: Bảng kiểm toán đủ 10.000 hồ sơ; Slide 7: Ranh giới suy luận & cảnh báo nhân quả; Slide 8: Tái cân bằng tỷ trọng 50/50; Slide 9: Quyết định hành động), với **`76` liên kết `ppaction://hlinksldjump` (`0` liên kết gãy)**.

- **Kiến trúc Alpha — Bản đồ Bảo toàn Diện tích (`Deck_Alpha_AreaMosaic.pptx`, `66.887 B`, ẩn danh là `Candidate_Y.pptx`):**
  - *Ngôn ngữ thị giác:* Giấy biên tập ấm (`#FAF7F2`), mực than (`#18181B`), cam tín hiệu (`#D95D24`) cho hồ sơ trễ / nút cổ chai và xanh cổ vịt (`#0F766E`) cho đúng hạn.
  - *Bằng chứng thị giác không cần chữ:* Chấm cam `#A-S-4500` đại diện hồ sơ 61 phút đi từ dòng thời gian Slide 1 (Morph `S1→S2: 1` đối tượng neo) rơi vào đúng vùng trễ `13%` của Đội A trên Slide 2, rồi trên Slide 3 toàn bộ khối diện tích 10.000 hồ sơ tách mượt bằng Morph (`S2→S3: 9` đối tượng) thành **bản đồ Marimekko bảo toàn diện tích** (chiều rộng = số lượng hồ sơ, chiều cao = tỷ lệ đúng hạn, sai số bảo toàn diện tích đo được chỉ **`0,001291%`**). Mắt người xem thấy ngay khối Đơn giản khổng lồ `4.500` hồ sơ của Đội A kéo trung bình tổng lên `87%` dù Đội B cao hơn ở *cả hai* nhóm (`95% > 90%` và `65% > 60%`).
- **Kiến trúc Beta — Cán cân Trọng tâm Archimedes (`Deck_Beta_FulcrumLever.pptx`, `67.933 B`, ẩn danh là `Candidate_X.pptx`):**
  - *Ngôn ngữ thị giác:* Mở đầu nền tối hiện trường (Slide 1) để dồn ánh nhìn vào phút thứ 61 vượt ranh giới 60 phút, rồi chuyển sang nền sáng phân tích có kỷ luật ở các slide giải phẫu.
  - *Bằng chứng thị giác không cần chữ:* Slide 3 biến nghịch lý Simpson thành **đòn bẩy vật lý Archimedes** — hai đầu đòn bẩy mang quả cân có diện tích tỷ lệ số hồ sơ (`4.500` vs `500`), kéo tam giác trọng tâm (trung bình tổng) về `87%` cho Đội A và `68%` cho Đội B dù cả hai đầu cân của Đội B đều nằm cao hơn Đội A (`95%` và `65%`). Trên Slide 7 → Slide 8, Morph (`S7→S8: 2` đối tượng trọng tâm) tái cân bằng tỷ trọng về `50/50`, lập tức kéo trọng tâm Đội B vượt lên `80%` so với `75%` của Đội A.

### 5.2. Kiểm định Chịu tải 24/24 Biến động Bất ngờ & Bảo toàn Sửa Tay 3 Chiều

Chạy `scripts/run_sec8_stress_and_audit.py` qua đúng `12` kịch bản biến động độc lập trên cả hai kiến trúc (`results/sec8_stress_and_audit.json`):

| Mã biến động | Kịch bản thử thách | Alpha (`AreaMosaic`) | Beta (`FulcrumLever`) | Ghi chú kiểm chứng |
| :--- | :--- | :---: | :---: | :--- |
| `M01` | Dữ liệu chuẩn 10.000 hồ sơ | Đạt (`3.548,6 ms`) | Đạt (`3.280,9 ms`) | `14/14` sự thật `CORRECT`, `0` cheat, `0` OOB |
| `M02` | Đảo kết luận: Đội A thắng ở cả hai nhóm | Đạt (`3.604,7 ms`) | Đạt (`3.297,5 ms`) | Tự đảo toàn bộ tiêu đề, nhãn, hình và kết luận |
| `M03` | Đổi cơ cấu tỷ trọng khiến tổng nghiêng về Đội B | Đạt (`3.551,5 ms`) | Đạt (`3.512,4 ms`) | Hình học diện tích & trọng tâm cập nhật đồng bộ |
| `M04` | Mẫu số bằng không (`0 / 0`) | Đạt (`3.574,6 ms`) | Đạt (`3.663,5 ms`) | Không chia cho 0; hiển thị `chưa xác định`, không bịa `0%` (`D005`) |
| `M05` | Thiếu dữ liệu một chặng (`Chờ = ?`) | Đạt (`3.585,5 ms`) | Đạt (`3.679,2 ms`) | Giữ nguyên trạng thái thiếu dữ liệu (`D005`) |
| `M06` | Giá trị `0` tường minh (`9 + 0 + 11 = 20`) | Đạt (`3.835,6 ms`) | Đạt (`3.292,7 ms`) | Giữ `0 phút` tường minh, tách biệt với thiếu dữ liệu |
| `M07` | Hòa tuyệt đối ở mọi nhóm | Đạt (`3.672,5 ms`) | Đạt (`3.676,1 ms`) | Không ép tuyên bố đội thắng |
| `M08` | Nhãn tiếng Việt siêu dài có dấu | Đạt (`3.528,6 ms`) | Đạt (`3.334,2 ms`) | `0` tràn khung (`oob = 0`) |
| `M09` | Viết lại diễn đạt câu hỏi/tiêu đề | Đạt (`3.639,9 ms`) | Đạt (`3.550,9 ms`) | Toàn bộ ngữ nghĩa và liên kết giữ nguyên |
| `M10` | Bảo toàn ghi chú dán tay của chủ dự án | Đạt (`10.813,9 ms`) | Đạt (`10.273,0 ms`) | `sticky_preserved=True` sau tái biên dịch |
| `M11` | Bảo toàn định dạng chữ in nghiêng sửa tay | Đạt (`10.115,9 ms`) | Đạt (`10.052,5 ms`) | `italic_style_preserved=True` |
| `M12` | Phát hiện xung đột ngữ nghĩa trên ghi chú sửa tay | Đạt (`10.050,1 ms`) | Đạt (`10.068,9 ms`) | `conflicts_flagged=1`, giữ nguyên ghi chú người sửa |
| **Tổng cộng** | **12 kịch bản / kiến trúc (24 tổng)** | **12/12 Đạt** (trung vị `3.639,9 ms`) | **12/12 Đạt** (trung vị `3.663,5 ms`) | **`24/24` Đạt, `0` OOB, `0` broken links** |

### 5.3. Đấu trường Công bằng 5 Ứng viên (Chỉ số Khách quan + Chấm Mù Đảo Chiều Vòng 2)

Ba đối thủ được dựng hoàn toàn độc lập trên cùng bộ dữ liệu gốc: `Rival 1` (AI trần không có skill), `Rival 2` (dùng skill nhánh `main` hiện tại của kho lưu trữ), và `Rival 3` (nhánh `Cinema v3` đầy đủ video/ảnh).

*Lưu ý minh bạch về phương pháp chấm (sửa sai công khai):* Ở vòng chấm mù đầu tiên (`v1`), bộ render nội bộ chưa vẽ được biểu đồ OOXML gốc của `Rival 1` và `Rival 2` khiến vùng biểu đồ bị trắng — gây bất công cho hai đối thủ này. Toàn bộ kết quả `v1` đã bị **hủy bỏ**; chúng tôi nâng cấp `scripts/pptx_visual_renderer.py` để vẽ đầy đủ biểu đồ OOXML qua `matplotlib`, đồng thời ghép chính các ảnh preview gốc của `Rival 2` vào tấm đối chiếu ẩn danh, sau đó mới chấm mù **hai chiều đảo thứ tự** (`Thuận 1→5` và `Nghịch 5→1`, tham chiếu nguyên lý giảm thiên vị vị trí của `PresentArena` (29(400))). Kết quả chính thức (`results/arena_objective_audit.json` và `results/blind_judge_fair_v2.json`):

| Hạng | Ứng viên (Mã ẩn danh vòng 2) | Dung lượng (KB) | Số slide | Đối tượng sửa được (%) | Media đóng cứng (% diện tích; MP4/PNG) | Cờ gian lận / Tương phản thấp | Morph hợp lệ / tổng | Nhịp bấm | Liên kết nhảy nhánh (gãy) | Điểm Mù Thuận (`/100`) | Điểm Mù Nghịch (`/100`) | **Trung bình Mù (`/100`)** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Deck_Alpha_AreaMosaic** (`Contender_4`) | 65,4 | 9 | **100,0%** | 0,0% (0 / 0) | **0** | **2/2** (0 rỗng) | 3 | **76 (0)** | **90** (#1) | 88 (#2) | **89,0** |
| **2** | **Deck_Beta_FulcrumLever** (`Contender_2`) | 66,3 | 9 | **100,0%** | 0,0% (0 / 0) | **0** | **3/3** (0 rỗng) | 3 | **76 (0)** | 85 (#2) | **91** (#1) | **88,0** |
| **3** | **Rival3_CinemaV3_final** (`Contender_3`) | 1.491,9 | 9 | 94,9% | 24,5% (3 MP4 / 7 PNG) | 26 | 2/3 (1 rỗng) | 0 | 0 (0) | 77 (#3) | 76 (#3) | **76,5** |
| **4** | **Rival2_MainSkill_final** (`Contender_1`) | 86,1 | 8 | 100,0% | 0,0% (0 / 0) | 0 | 0/0 | 7 | 0 (0) | 59 (#4) | 58 (#5) | **58,5** |
| **5** | **Rival1_BareAI_final** (`Contender_5`) | 58,0 | 8 | 100,0% | 0,0% (0 / 0) | 9 | 0/0 | 0 | 0 (0) | 48 (#5) | 62 (#4) | **55,0** |

**Điểm đáng chú ý từ phản biện của giám khảo mù vòng 2:**
- Hai kiến trúc Alpha và Beta đạt điểm gần như ngang nhau (`89,0` vs `88,0`), hoán đổi vị trí `#1/#2` giữa chiều thuận và chiều nghịch — xác nhận đây là **hai ẩn dụ thị giác ngang tài** đáng gửi cả hai thành cặp ẩn danh (`Candidate_X.pptx`, `Candidate_Y.pptx`) để chủ dự án tự chấm trên PowerPoint thật.
- Mọi góp ý nhỏ của giám khảo vòng 2 đối với Alpha và Beta (như bổ sung tiêu đề chính *"Ai đã lấy mất phút thứ 61?"* rõ ràng trên Slide 1, chống gãy 2 dòng trên nút điều hướng chân trang và nới thoáng nhãn giữa Slide 3) đã được tinh chỉnh trực tiếp ở bản hoàn thiện cuối cùng (`66.887 B` cho Alpha và `67.933 B` cho Beta) và đóng gói vào `blind_pair/`.

---

## 6. Kiểm chứng Tổng quát hóa trên 5 Đề Mới ở 5 Lĩnh vực (`DIRECTOR_GUIDE_V4.md`, Mục 9)

Để kiểm tra xem các nguyên lý đúc kết có thực sự giúp **một AI khác làm tốt ngay từ lượt đầu trên đề chưa từng thấy** (`D011`) thay vì chỉ hợp bài toán nghịch lý Simpson, chúng tôi khóa cứng tài liệu hướng dẫn ngắn `DIRECTOR_GUIDE_V4.md` (`7.771 B`) **trước khi** khởi tạo 5 đề mới hoàn toàn thuộc 5 lĩnh vực khác nhau:

- **`H1` — Dịch tễ học lâm sàng (Clinical Epidemiology):** Bẫy trộn tỷ trọng bệnh nhân nặng/nhẹ giữa hai phác đồ bệnh viện (trình bày trực tiếp, cần nhánh Hỏi–Đáp).
- **`H2` — Thủy văn đô thị (Urban Hydrology):** Mực nước ngập vượt ngưỡng đập `40 cm` qua nhiều pha mưa (đòi hỏi neo cố định `!!vach-40` trôi `0,0000 in` khi Morph).
- **`H3` — Vật liệu pin (Battery Physics — Async Self-Read PDF):** Tài liệu tự đọc gửi email/PDF so sánh chi phí `$0,08` vs `$0,11/kWh` (bắt buộc tĩnh `0` click, `0` Morph, đầy đủ khi xuất tĩnh).
- **`H4` — Chính sách giáo dục công (Public Education Policy):** So sánh phân bố điểm & ngân sách nhiều nhóm trường (trình bày hội đồng, cần phân nhánh Hỏi–Đáp ngoại tuyến).
- **`H5` — Kinh tế đơn vị B2B SaaS (B2B SaaS Economics):** Biên lợi nhuận gộp và tỷ lệ rời bỏ theo phân khúc doanh nghiệp (phòng họp điều hành, cần nhịp bấm và nhánh kiểm toán).

Hai nhánh độc lập cùng dựng cả 5 đề: **Control** (chỉ đọc skill nhánh `main` hiện tại tại commit `9278a0a`) và **Treatment** (chỉ đọc `DIRECTOR_GUIDE_V4.md`), ghi nhận cả bản **First-Pass** lẫn bản **Final** sau tự sửa, sau đó chấm mù cặp đảo chiều (`Option_A` vs `Option_B` xáo ngẫu nhiên từng đề). Kết quả nguyên trạng từ `results/holdout_5brief_results.json` và `results/holdout_objective_audit.json`:

| Đề mới | Lĩnh vực | Lỗi nghiêm trọng (First-Pass / Final) — Treatment vs Control | Morph hợp lệ — Treatment vs Control | Nhịp bấm — Treatment vs Control | Liên kết ngoại tuyến — Treatment vs Control | Điểm Mù Đảo Chiều (Thuận / Nghịch → TB) — Treatment | Điểm Mù Đảo Chiều (Thuận / Nghịch → TB) — Control | Chênh lệch (`Δ`) | Thắng đồng thuận (2/2 chiều) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`H1`** | Dịch tễ học lâm sàng | **0 / 0** vs 0 / 0 | **1/1** vs 0/0 | 4 vs 3 | **12** vs 0 | 96 / 99 → **97,5** | 72 / 70 → 71,0 | **+26,5** | **Treatment (`v4`)** |
| **`H2`** | Thủy văn đô thị | **0 / 0** vs **1 / 1** | **3/3** (`0,0000 in` drift) vs **0/2** (Morph rỗng) | 4 vs 1 | 0 vs 0 | 90 / 98 → **94,0** | 73 / 71 → 72,0 | **+22,0** | **Treatment (`v4`)** |
| **`H3`** | Vật liệu pin (PDF tự đọc) | **0 / 0** vs 0 / 0 | 0/0 vs 0/0 | **0** vs 0 | 0 vs 0 | 98 / 99 → **98,5** | 64 / 64 → 64,0 | **+34,5** | **Treatment (`v4`)** |
| **`H4`** | Chính sách giáo dục công | **0 / 0** vs 0 / 0 | 0/0 vs 0/0 | 4 vs 2 | **12** vs 0 | 97 / 97 → **97,0** | 73 / 75 → 74,0 | **+23,0** | **Treatment (`v4`)** |
| **`H5`** | Kinh tế B2B SaaS | **0 / 0** vs 0 / 0 | 0/0 vs 0/0 | 4 vs 3 | **12** vs 0 | 95 / 94 → **94,5** | 73 / 73 → 73,0 | **+21,5** | **Treatment (`v4`)** |
| **Tổng** | **5 lĩnh vực mới** | **`5/5` 0-lỗi** vs `4/5` | Đúng ngữ cảnh 5/5 | Đúng ngữ cảnh 5/5 | 36 vs 0 | **TB = 96,3 / 100** | **TB = 70,8 / 100** | **+25,5** | **`5/5` (10/10 lượt)** |

**Báo cáo trung thực lỗi nhỏ được phát hiện trên nhánh Treatment:**
- Trên đề `H2` (Thủy văn đô thị), giám khảo chiều thuận phát hiện một chuỗi văn bản chân trang cỡ nhỏ vô tình hiển thị ký tự kỹ thuật `!!` của tên neo Morph. Lỗi thẩm mỹ nhỏ này không ảnh hưởng đến độ chính xác dữ liệu, không làm hỏng 3 cặp Morph (`3/3` hợp lệ) hay độ trôi vạch đập `!!vach-40` (`0,0000 in`), nhưng được ghi nhận công khai để bổ sung luật lọc không in chuỗi `!!` ra nội dung văn bản hiển thị trong lần cập nhật kế tiếp.
- Ngược lại, nhánh Control mắc hai lỗi cấu trúc rõ rệt: (1) trên `H2` tạo `2` chuyển cảnh Morph nhưng không đặt tiền tố `!!` khiến `0/2` cặp đối tượng khớp được (`EMPTY_MORPH_NO_PAIRS`); (2) trên `H3` Slide 3 vẽ trục đơn vị `$0,08 / $0,11` bị nhầm thang hiển thị thành `8% / 11%`.

---

## 7. Hạn chế Trung thực & Ranh giới Kiểm chứng (`D001`)

1. **Ranh giới môi trường Linux (Bậc 1–2 vs Bậc 4–6):** Toàn bộ quá trình chạy và kiểm chứng trong sandbox Linux không có Windows PowerPoint COM hay trình chiếu thật. Do đó, các kết quả điểm chấm mù (`89,0`, `88,0`, `96,3`) và kiểm toán XML (`76` liên kết, `0,0000 in` drift, `24/24` biến động) đều thuộc **Bậc 1–2** (kiểm tra kỹ thuật và ảnh tĩnh). Trải nghiệm thực tế khi bấm F5 — độ mượt nội suy Morph của PowerPoint 16+, tốc độ hiện nhịp bấm, cảm giác tương phản máy chiếu và việc bài trình bày có thực sự khiến người xem *"muốn chiếu lại ngay"* hay không — hoàn toàn thuộc **Bậc 4–6** và chỉ chủ dự án mới có quyền xác nhận.
2. **Sự cố nhỏ còn lại ở `H2` Treatment:** Cần thêm một luật kiểm tra tự động cấm chuỗi `!!` xuất hiện trong nội dung văn bản (`a:t`) của slide (chỉ cho phép trong thuộc tính tên hình `p:cNvPr/@name`).
3. **Phạm vi tích hợp đề xuất (`D002`, `D006`, `D007`):** Toàn bộ mã, hướng dẫn, báo cáo và tệp `.pptx` được cách ly hoàn toàn trong `experiments/T115-20261226-workbench-pptx-director/` trên nhánh PR riêng `work/T115-workbench-pptx-director` (không chỉnh sửa bất kỳ tệp độc quyền nào như `HANDOFF.md`, `docs/ROADMAP.md`, `docs/SCRIPT_TRACK.md`, `lab/DECISIONS.md`, `lab/capabilities.json` và không tự gộp vào `main`).

---

## 8. Lệnh Tái lập Toàn phần (Reproducibility)

Từ thư mục gốc của gói thực nghiệm (hoặc từ `/home/sandbox/workspace/pptx_csw_director_v4`):

```bash
# 1. Tái lập kiểm định ngữ nghĩa 3 trạng thái (DEV_12 + HELDOUT_8)
python3 scripts/truth_verifier.py

# 2. Tái lập toàn bộ Thí nghiệm 4A (15 deck), 4B (3 bối cảnh), 5A (Geneva 3 chế độ), 5B (Song ngữ EN+VI)
python3 scripts/run_sec4_sec5_experiments.py

# 3. Tái lập Deck Alpha, Deck Beta và 24/24 bài kiểm tra biến động bất ngờ + bảo toàn sửa tay 3 chiều
python3 scripts/run_sec8_stress_and_audit.py

# 4. Tái lập kiểm toán khách quan 5 ứng viên trên Đấu trường Mục 8
python3 scripts/run_sec8_arena_audit.py
```

---

## 9. Đề xuất Bước Tiếp theo cho Chủ Dự án

1. **Mở `blind_pair/Candidate_X.pptx` và `blind_pair/Candidate_Y.pptx` trên Windows PowerPoint 16+**, bấm **F5**, đi qua trọn vẹn mạch 5 slide chính và thử bấm trực tiếp các nút phân nhánh trên Slide 4 sang Slide 5–9 rồi quay lại.
2. **Ghi nhận phán quyết Bậc 4–6** của chủ dự án (chọn `Candidate_X`, `Candidate_Y`, kết hợp đặc điểm của cả hai, hoặc chỉ ra điểm chưa đạt) rồi mới mở `blind_pair/SEALED_KEY.md`.
3. Nếu chủ dự án đánh giá `DIRECTOR_GUIDE_V4.md` và `scripts/truth_verifier.py` đạt chuẩn thực tế sau khi chiếu thử, chúng có thể được gộp vào `skills/pptx/` và bộ kiểm thử chuẩn ở một tác vụ kế tiếp được phê duyệt.

## References
<!-- citation_style: ieee; numbering: sequential -->

[1] W. Zeng, M. Ouyang, L. Cui, and H. T. Ng, [**SlideTailor: Personalized Presentation Slide Generation for Scientific Papers**](https://openalex.org/W7117277094), 2025.

[2] W. Zeng, F. An, Z. Liu, and J. Zhao, [**GameUIAgent: An LLM-Powered Framework for Automated Game UI Design with Structured Intermediate Representation**](https://openalex.org/W7139148341), 2026.

[3] H. Zheng et al., [**PPTAgent: Generating and Evaluating Presentations Beyond Text-to-Slides**](https://doi.org/10.48550/arxiv.2501.03936), 2025. 10.48550/arxiv.2501.03936

[4] Y. Yang, W. Jiang, Y. Wang, Y. Song, Y. Wang, and C. Zhang, [**Auto-Slides: An Interactive Multi-Agent System for Creating and Customizing Research Presentations**](https://doi.org/10.48550/arxiv.2509.11062), 2025. 10.48550/arxiv.2509.11062

[5] E. Xie, D. Waterfield, M. G. Kennedy, and A. Zhang, [**SlideBot: A Multi-Agent Framework for Generating Informative, Reliable, Multi-Modal Presentations**](https://doi.org/10.48550/arxiv.2511.09804), 2025. 10.48550/arxiv.2511.09804

[6] Z. Cui et al., [**Design First, Code Later: Aesthetically Pleasing Template-Free Slides Generation**](https://openalex.org/W7162700478), 2026.

[7] T. C. Ozden, S. VS, F. Horoz, O. Kara, J. Kim, and J. M. Rehg, [**Narrative-Driven Paper-to-Slide Generation via ArcDeck**](https://openalex.org/W7154655197), 2026.

[8] X. Xu, X. Xu, S. Chen, H. Chen, F. Zhang, and Y.-C. Chen, [**PreGenie: An Agentic Framework for High-quality Visual Presentation Generation**](https://doi.org/10.48550/arxiv.2505.21660), 2025. 10.48550/arxiv.2505.21660

[9] M. Ofengenden, Y. Man, Z. Pang, and Y.-X. Wang, [**PPTArena: A Benchmark for Agentic PowerPoint Editing**](https://doi.org/10.48550/arxiv.2512.03042), 2025. 10.48550/arxiv.2512.03042

[10] Z. Huang, X. Liu, J. F. Hu, K. Zhang, and Y. Liu, [**PPTBench: Towards Holistic Evaluation of Large Language Models for PowerPoint Layout and Design Understanding**](https://doi.org/10.48550/arxiv.2512.02624), 2025. 10.48550/arxiv.2512.02624

[11] J. Shi et al., [**PresentAgent: Multimodal Agent for Presentation Video Generation**](https://openalex.org/W4415345627), 2025.

[12] W. Wu, Z. Xu, Z. Zhang, Y. Zhao, and H. Tang, [**PresentAgent-2: Towards Generalist Multimodal Presentation Agents**](https://openalex.org/W7161204251), 2026.

[13] Z. Zhu, K. Q. Lin, and M. Z. Shou, [**Paper2Video: Automatic Video Generation from Scientific Papers**](https://doi.org/10.48550/arxiv.2510.05096), 2025. 10.48550/arxiv.2510.05096

[14] M. Yang, Z. Zhang, J. Li, H. Liu, Y. Cai, and W. Zheng, [**DeepSlide: From Artifacts to Presentation Delivery**](https://openalex.org/W7161655586), 2026.

[15] X. Li et al., [**DesignAsCode: Bridging Structural Editability and Visual Fidelity in Graphic Design Generation**](https://openalex.org/W7131191733), 2026.

[16] Z. Armstrong and M. Wattenberg, [**Visualizing Statistical Mix Effects and Simpson's Paradox**](https://doi.org/10.1109/tvcg.2014.2346297), 2014. 10.1109/tvcg.2014.2346297

[17] J. Kim and A. Lakshmanan, [**Do Animated Line Graphs Increase Risk Inferences?**](https://doi.org/10.25384/sage.c.5374292.v1), 2021. 10.25384/sage.c.5374292.v1

[18] Y.-H. Kim and J. Heer, [**Gemini: A Grammar and Recommender System for AnimatedTransitions in Statistical Graphics**](https://doi.org/10.48550/arxiv.2009.01429), 2020. 10.48550/arxiv.2009.01429

[19] E. Teixeira, J. R. Giannella, and D. Kosminsky, [**Animation and data visualization: an analysis protocol proposal**](https://doi.org/10.51358/id.v18i3.911), 2021. 10.51358/id.v18i3.911

[20] W. Weber, [**18. Exploring narrativity in data visualization in journalism**](https://doi.org/10.1515/9789048543137-022), 2020. 10.1515/9789048543137-022

[21] O. Huang, P. Lee, and C. Nobre, [**From Reality to Recognition: Evaluating Visualization Analogies for Novice Chart Comprehension**](https://doi.org/10.48550/arxiv.2506.03385), 2025. 10.48550/arxiv.2506.03385
