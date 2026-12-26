# Giao việc cho Co-Scientist Workbench · AI học cách đạo diễn PowerPoint

**Đích cuối** · [Một tác phẩm khiến chủ dự án muốn chiếu lại và vượt các đối thủ đã kiểm chứng](#challenge). Bài *Phút thứ 61* là phép thử mở đầu. Đi tiếp đến màn trình diễn, thử thay dữ liệu bất ngờ và kiểm chứng trên đề lạ.

[Cách chạy lại phép thử sơ bộ](../experiments/T114-20261226-codex-csw-research/REPORT.md#method) · [Nguồn đóng góp](../research/ideas/T114.md)

Hãy nghiên cứu [skill-for-pptx](https://github.com/togcoder/skill-for-pptx) theo câu hỏi sau.

**Với cùng một sự thật, khi nào nên giữ hình tĩnh, khi nào nên cho người nói bấm để biến đổi hình, và khi nào một cảnh phim giúp người xem hiểu điều mà hai cách đầu khó diễn tả?** Mục tiêu là viết được hướng dẫn ngắn để một AI khác chọn đúng ngay lần đầu trên đề lạ. Người nhận vẫn phải sửa được bài trong PowerPoint khi số liệu thay đổi.

Bắt đầu bằng việc kiểm tra bộ chấm của [Cinema v3](https://github.com/togcoder/skill-for-pptx/pull/102). Sau đó dùng bài *Phút thứ 61* để so hai cách kể. Dành lượt tính toán sâu nhất cho việc tìm phản ví dụ, giải thích vì sao một phương án thắng và thử lại trên bài chưa từng thấy. Nếu hết một phiên, bàn giao kết quả và phép thử tiếp theo có khả năng làm thay đổi quyết định.

## 1. Xác định điều đã biết

- Đọc [định hướng sản phẩm](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/docs/PPTX_VISION.md), [cách nghiên cứu](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/docs/PPTX_RESEARCH.md), [nhận xét sau khi xem hai bài](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/research/feedback/2026-11-08-motion-grades.md), [bài học từ bản song ngữ đã giao](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/knowledge/case_studies/qcc-2026.md) và [báo cáo Cinema v3](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/REPORT.md). Đối chiếu thay đổi mới trên GitHub trước khi làm. Giữ liên kết đến ý tưởng, tác giả, ý kiến trái chiều và kết quả âm.
- Kết quả 98,33/100 được báo cáo cho một đề 9 trang với năm kiến trúc. Tám lượt thắng của phương án E đến từ bốn đối thủ đổi thứ tự trình bày. Tìm phiếu chấm, đầu vào, tham số và các bản gốc nếu có. Nêu rõ phần nào tái lập được. Đừng đếm tám lượt đó thành tám người hay tám đề độc lập.
- Theo [quy trình repo](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/AGENTS.md) và [quyết định của nhóm](https://github.com/togcoder/skill-for-pptx/blob/9278a0a27e36043a161f197f2930f0538402b3a6/lab/DECISIONS.md) khi làm việc trong kho. Dùng dữ liệu giả lập, duyệt kịch bản trước khi dựng, giữ nhánh thử nghiệm tách biệt. Không tự đưa thay đổi vào sản phẩm. Chỉ dùng công cụ và quyền thực sự có trong phiên.

<a id="probe"></a>

## 2. Thử làm bộ chấm sai trước khi dùng nó để chọn phương án

**Ca tái hiện** tại [phiên bản đã đọc](https://github.com/togcoder/skill-for-pptx/commit/35ef7907bac3376696a0973fd9fb5d81f65fc07d). Dùng lần lượt cả bảy giá trị `layout` với cùng nội dung sau. Đây là một trang. Khi chạy bộ dựng đầy đủ, đặt trang này trong mảng `slides` của tệp đầu vào và dùng chế độ `v3_strict`.

```json
{
  "id": 1,
  "style": "vintage_lab",
  "layout": "three_column_editorial",
  "title": "Thời gian",
  "body": ["Tiếp nhận 9 phút", "Chờ 41 phút", "Xử lý 11 phút", "Chỉ có một hồ sơ"],
  "visual": {"type": "none"},
  "speaker_notes": "Không suy diễn"
}
```

Phép thử sơ bộ chạy riêng [kiểm tra đầu vào](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/declarative_compiler.py#L56-L98), [hàm chọn nội dung cho hộp chữ](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/declarative_compiler.py#L178-L431) và [công thức điểm dữ kiện](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/arena_judge.py#L745-L755). Phần đo phông và hình trang trí được thay bằng hàm tối giản. Kết quả chỉ phản ánh nội dung chuyển sang hộp chữ. Chưa xuất tệp hay chạy PowerPoint trong phép thử này.

| Bố cục | Số dòng nội dung được giữ khi đầu vào có 4 dòng |
|---|---|
| cover_hero | 2 |
| wide_stage_bottom_cols, stat_hero_split, three_column_editorial, epilogue_quiet | 3 |
| split_left_visual, split_right_visual | 4 |

Tất cả đều qua bước kiểm tra đầu vào. Khi [danh sách dữ kiện mặc định để trống](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/arena_judge.py#L50-L51), công thức trả 10/10 kể cả với văn bản trống. Điều này chưa cho biết bộ tham số được dùng khi chấm năm phương án gốc. [Tiêu chí chấm hiện có](https://github.com/togcoder/skill-for-pptx/blob/35ef7907bac3376696a0973fd9fb5d81f65fc07d/experiments/T113-20261225-workbench-cinema-v3/v3_engine/arena_judge.py#L672-L743) còn thưởng cho đúng 9 trang, số clip, số lần Morph và độ khác màu giữa ba phần. Giữ chúng như yêu cầu riêng khi đề thật sự đòi hỏi.

**Việc cần làm ngay**

1. Chạy lại trên bộ dựng đầy đủ với đầu vào trên và đối chứng có số dòng vừa khung. So dữ kiện từ nguồn qua hộp chữ, tệp đã lưu, phần chữ **nhìn thấy tại đúng nhịp** và ghi chú. Khi nội dung vượt sức chứa, cho phép đổi bố cục, tách trang hoặc báo lỗi cụ thể trước khi xuất. Phải ghi nhận riêng trường hợp báo lỗi đúng và trường hợp thật sự giao được bài.
2. Cho từng cặp bản đúng và sai giữ nguyên từ khóa. Đổi “Chờ 41, xử lý 11” thành “Chờ 11, xử lý 41”. Bỏ câu giới hạn mẫu, chuyển riêng vào ghi chú, thay phút bằng giây, đổi số 0 thành ô trống. Đối chứng hợp lệ gồm thay cách diễn đạt, đổi thứ tự có nhãn rõ và đổi đơn vị kèm quy đổi đúng. Ghi riêng từng lỗi bỏ sót và từng lần báo nhầm.
3. Thay cách chấm dữ kiện bằng các trạng thái **đúng, sai, chưa kiểm**. Đối chiếu quan hệ giữa đại lượng, giá trị, đơn vị, đối tượng, phạm vi, nguồn và thời điểm hiện. Không dùng tổng điểm để bù cho kết luận sai. Tránh cách đạt điểm bằng việc từ chối mọi đề, giấu chữ, co chữ, nhét vào ghi chú hay biến cả trang thành ảnh.
4. Chỉ dùng phép đo đã vượt các cặp thử trên để tìm phương án tốt hơn. Giữ ví dụ thất bại nhỏ nhất, lệnh chạy lại, dữ liệu gốc và kết quả từng ca. Dành một tập ca khác cho người đánh giá độc lập, không tiết lộ cho bên tối ưu trong quá trình tìm kiếm.

## 3. Dùng từng năng lực nghiên cứu vào một quyết định cụ thể

**Đọc và đối chiếu nguồn.** Tìm bằng chứng thuận và nghịch về cách mắt theo dõi một vật, cách người xem so sánh số, điều họ còn nhớ và vai trò của người nói. [Heer và Robertson](https://vis.stanford.edu/papers/animated-transitions.html) tìm thấy lợi ích của một số chuyển cảnh khi đọc biểu đồ. [Robertson và cộng sự](https://pubmed.ncbi.nlm.nih.gov/18988980/) ghi nhận người xem có thể thích chuyển động nhưng mắc nhiều lỗi khi đọc xu hướng. Dùng [Segel và Heer](https://vis.stanford.edu/papers/narrative.html) để đặt câu hỏi về khác biệt giữa bài có người dẫn và bản tự đọc. Với mỗi nguồn, ghi đúng tác vụ, người xem, đối chứng, phép đo, giới hạn và vị trí bằng chứng. Đọc thêm thiết kế báo in, điện ảnh, sư phạm và chữ Việt theo đúng câu hỏi còn mở.

**Tạo và phản biện giả thuyết.** Cho các giải thích cạnh tranh với nhau. Chẳng hạn, mắt theo được vạch vì vạch đứng yên, người xem hiểu nhờ chia nhịp, hoặc họ chỉ được nhìn lâu hơn. Với mỗi giả thuyết, dự đoán trường hợp nó thua. Gộp các biến thể chỉ khác màu. Yêu cầu bên phản biện đưa ra một tình huống phân biệt được hai lời giải thích trước khi xếp hạng. Cho phép hòa hoặc giữ cách cũ.

**Tìm thuật toán bằng thực nghiệm.** Nếu phiên có Computational Discovery, ưu tiên bài toán có thể kiểm chứng bằng máy. Ví dụ, sau khi đổi một con số và kéo dài nhãn tiếng Việt, thuật toán nào cập nhật đủ kết luận, biểu đồ, ghi chú, nhịp nhấn mà làm xê dịch ít nhất phần người dùng sửa tay? So với cách dựng lại từ đầu và cách sửa từng chỗ hiện có. Thử lần lượt thay quy tắc chọn bố cục, ngắt dòng, giữ vị trí và cập nhật phần phụ thuộc. Tách bộ sinh khỏi bộ chấm. Lưu phiên bản cha, thay đổi, chi phí và ca thắng hoặc thua. Bỏ từng cải tiến khỏi bản thắng để tìm thành phần thật sự có ích.

**Điều chỉnh công sức.** Dùng phép kiểm rẻ trên nhiều đầu vào tổng hợp. Chỉ dựng và xem kỹ các biến thể đại diện cho cách kể khác nhau, các ca sát ngưỡng hoặc nơi hai phép đo mâu thuẫn. Nếu thiếu mô-đun chuyên biệt, dùng cùng quy trình với công cụ sẵn có và ghi rõ giới hạn. Dừng mở rộng khi một lượt mới chỉ lặp lại bằng chứng cũ. Nếu còn bất đồng, chọn thử nghiệm nhỏ nhất có thể phân xử.

## 4. Thử nghiệm đầu tiên · Phút thứ 61

Một hồ sơ qua ba bước liên tiếp, cam kết hoàn tất trong tối đa 60 phút. Chốt câu hỏi và đáp án trước khi dựng. Bài thử này đã công khai nên chỉ dùng để phát triển phương pháp.

Cho cả A và B cùng một người dẫn, cùng nhịp bấm, lời nói, thời gian xem, thang đo, nhãn và hai khung hình đầu, cuối. Khung đầu cho thấy thanh tổng vượt vạch 60 đúng một phút. Khung cuối chia thanh này thành ba phần. Vạch 60 ở cùng tọa độ trong cả hai khung.

- **A, hai hình tĩnh.** Bấm để chuyển thẳng từ hình tổng sang hình chia ba phần.
- **B, chuyển động có chủ đích.** Khi bấm, giữ vạch 60 đứng yên và cho người xem thấy thanh tổng tách thành ba phần. So sánh này đo tác dụng của chuyển động khi đã có vạch. Muốn đo riêng tác dụng của vạch đứng yên, thử tiếp một cặp chỉ thay đổi vị trí vạch trên đường chuyển.
- **C, thử riêng khả năng điện ảnh.** Chỉ thêm khi dự đoán được thông tin mới mà cảnh động giúp nhận ra. Nếu thay cả góc nhìn, nhịp và chất liệu, chỉ kết luận về cả phương án. Với bài này, có thể chính A là bản tốt nhất.

| Tiếp nhận / chờ / xử lý, phút | Kết luận đúng và thay đổi cần thấy |
|---|---|
| 9 / 41 / 11 | Tổng 61, trễ 1 phút. Chờ lâu nhất. Chưa thể kết luận nguyên nhân hay quy lỗi. |
| 9 / 40 / 11 | Tổng 60, vừa đúng hạn. Bỏ cảnh báo trễ ở mọi nơi. |
| 9 / 11 / 39 | Tổng 59, sớm 1 phút. Nhấn vào xử lý thay cho chờ. |
| 9 / chưa biết / 11 | Chưa biết tổng, tình trạng đúng hạn hay khâu dài nhất. |
| 9 / 0 / 11 | Tổng 20, sớm 40 phút. Giữ thông tin không phải chờ. |

**Thử trực tiếp.** Mở, chiếu, bấm tới, lùi, dừng giữa các nhịp, sửa một nhãn và một con số, lưu, mở lại. Kiểm tra cả phần người dùng từng chỉnh màu hoặc thêm ghi chú. Ghi riêng những gì chỉ kiểm được qua mã, ảnh kết xuất, PowerPoint thật hoặc người xem. Thiếu PowerPoint thì để trống phần xác minh đó và bàn giao tệp cùng thao tác cần kiểm.

**Thử với người.** Ẩn tên phương án. Với cùng dữ kiện, dùng lần xem đầu để đo khả năng hiểu, chia đều bản xem đầu giữa người tham gia khi có thể. Hỏi “Có trễ không, bao nhiêu?”, “Bước nào dài nhất?” và “Ta chưa thể suy ra điều gì?”. Sau đó mới cho xem bản kia và hỏi thích bản nào, chi tiết nào đáng nhớ. Ghi câu trả lời đầu, thời gian trả lời đúng, số người, số đề độc lập, trường hợp hòa và bất đồng. Nếu chỉ có một người, ghi nhận xét cá nhân. Nếu chưa có người, để kết quả mở.

## 5. Các hướng nghiên cứu tiếp theo

Tiếp tục những nhánh độc lập ngay cả khi một phép kiểm còn vướng. Chỉ sử dụng một bộ chấm để xếp hạng sau khi đã xác minh nó phát hiện được các lỗi liên quan. Khi so nhiều cách kể, cho hình tĩnh, hiệu ứng theo nhịp bấm, Morph, cảnh phim và phương án do AI tự chọn lần lượt đối đầu theo cặp. Dùng cùng đầu vào và một đối chứng mạnh cho mỗi cặp. Chỉ thử những phương án thực sự phù hợp với đề.

| Hướng | Phép thử có thể khiến phương án mới thua |
|---|---|
| Học thẩm mỹ theo bối cảnh | Một bộ dữ kiện cho phòng họp, lớp học và bản tự đọc. So cách kể bắt đầu từ quyết định với cách để người học tự dự đoán. Đo riêng điều nhớ đúng và lý do thích. |
| Đạo diễn cảnh khó | Dùng một cơ cấu cơ khí giả lập để so hình cắt lớp tĩnh, chuyển động PowerPoint và đoạn chuyển động dựng sẵn. Hỏi bộ phận nào kéo bộ phận nào và dự đoán trạng thái kế tiếp. Ghi rõ phần mất khả năng chỉnh sửa. |
| Giữ bản người dùng đã sửa | Đổi số làm đảo kết luận trong bài song ngữ giả lập. Kiểm cả hai ngôn ngữ, biểu đồ, ghi chú, điểm nhấn và phần sửa tay. Nếu xung đột ý nghĩa, đánh dấu để phân xử. |
| Truyền lại cho AI khác | So hướng dẫn hiện tại với hướng dẫn mới trên đề được giữ kín, cùng công cụ và ngân sách. Đánh giá bản đầu tiên trước chỉnh sửa. Ghi số lỗi nghiêm trọng, thời gian sửa và những lần AI biết bỏ qua mẹo cũ. |

## 6. Bàn giao sau mỗi vòng

1. Đặt tệp PowerPoint cần mở trước tiên nếu đã dựng bài. Chỉ ra trang, lần bấm và chi tiết cần xem. Đính kèm kết quả đối chứng và một lần thất bại có ích.
2. Tách bằng chứng về tính đúng, khả năng trình chiếu và sửa, mức hiểu, mức nhớ, sở thích và công sức làm lại. Không gộp thành một điểm. Báo số đếm trên tổng số ca, kể cả ca chưa xác minh.
3. Đề xuất một đoạn hướng dẫn ngắn gồm hoàn cảnh, lựa chọn, lý do, phản ví dụ và cách tự kiểm. Nêu phần nào lời văn chưa giải quyết được trước khi đề xuất viết công cụ.
4. Nộp bằng chứng để người khác tái lập, ghi công từng đóng góp và chuyển cho người phản biện độc lập theo quy trình. Kết bằng một câu hỏi còn mở. Nếu chưa có bằng chứng trên đề mới, giữ kết luận ở phạm vi ví dụ.

## 7. Quyền tự quyết và điều kiện kết thúc

**Chỉ hỏi khi thiếu một quyết định thuộc về chủ dự án.** Đọc tài liệu, kiểm tra tài nguyên và xem lại các câu trả lời cũ trước. Nếu còn vướng, gom mọi câu hỏi thiết yếu vào **một lượt duy nhất** kèm lý do, đề xuất mặc định và phần việc phụ thuộc. Nếu đủ thông tin, bắt đầu luôn. Sau đó, tự xử lý lựa chọn có thể đảo ngược. Khi thiếu quyền hoặc phê duyệt thật sự, giữ riêng phần đó, ghi cách kiểm tiếp và làm hết phần còn lại.

**Khi phân vân, tự cho A và B thi đấu.** Ghi trước điều kiện loại, thước đo chính, mức khác biệt đáng quan tâm và cách phân xử nếu hòa. Hai phương án có cùng dữ kiện, thời lượng và cơ hội sửa. Loại phương án làm sai nghĩa, mất dữ kiện bắt buộc hoặc làm hỏng phần cần biên tập. Với những bản còn lại, xét độ hiểu đúng theo mục đích, sau đó xét khả năng nhớ, mức phù hợp, công sửa và chi phí. Khi chưa tách được hai cách, chọn ca khiến dự đoán của chúng khác nhau nhất rồi thử lại. Nếu vẫn ngang nhau, dùng bản đơn giản, dễ sửa hơn làm mặc định tạm thời. Nếu cả hai đều sai, sửa nguyên nhân rồi tái đấu. Được phép chọn khác nhau cho từng bối cảnh.

**Chạy liên tục đến khi đã xử lý hết các hướng trong phạm vi.** Ghi ca có thể đánh lừa bộ chấm, đối chứng sạch và điều có thể làm thay đổi kết luận vào báo cáo ngay từ đầu. Mỗi mốc là lúc lưu kết quả và chuyển tiếp. Không chờ duyệt kế hoạch hay hỏi có tiếp tục không. Nếu phiên buộc phải kết thúc, lưu phiên bản, kết quả đã kiểm, việc chưa xong và lệnh tiếp theo để phiên sau nối lại. Phân biệt kết quả đã chứng minh với việc cần PowerPoint, người xem hoặc phản biện độc lập.

Tham chiếu về cách dùng Workbench trong [Google Labs](https://labs.google/science/) và [mô tả phương pháp Co-Scientist của Google Research](https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/). Đây là kế hoạch nghiên cứu đề xuất, không giả định mọi chức năng đều đã mở trên tài khoản.

<a id="challenge"></a>
## 8. Đích xa · Tạo ra một tác phẩm khiến chủ dự án muốn chiếu lại ngay

**Đích chủ dự án đặt ra là một bài trình chiếu khiến chính họ kinh ngạc và có năng lực mà một AI đơn lẻ chưa tự làm được trong các phép thử công bằng.** Hãy tìm ra ranh giới đó, vượt qua nó và để người khác thử đánh bại kết quả. Bản hướng dẫn chỉ có giá trị khi nó giúp tái tạo được năng lực này trên một đề khác.

### Một màn trình diễn để vượt qua · Ai đã lấy mất phút thứ 61?

Đây là thử thách sáng tạo đề xuất. Dựng thêm một kịch bản đối thủ có cách kể khác hẳn. Có thể thay toàn bộ ý tưởng dàn dựng dưới đây nếu kịch bản kia thắng. Giữ nguyên độ khó của phép thử.

1. **Mở từ một chi tiết nhỏ.** Một hồ sơ dừng ở phút 61. Người xem nhìn thấy đúng một phút trễ và khoảng chờ 41 phút. Để họ tự dự đoán. Chưa quy lỗi cho ai.
2. **Đổi quy mô trong một cú chuyển liền mạch.** Giữ hồ sơ đó trong tầm mắt khi nó thu lại thành một dấu giữa 10.000 hồ sơ. Từ dấu được chọn có thể trở lại đúng ba giai đoạn ban đầu. Đề nghị khán giả chọn giữa hai đội. Trên toàn bộ mẫu, A đạt 87% đúng hạn, B chỉ đạt 68%.
3. **Để người xem tự phát hiện nghịch lý.** Một lần bấm tách chính tập hồ sơ ấy theo độ khó, không tráo số hay đổi mẫu. B hơn A 5 điểm phần trăm ở cả hai nhóm. Dành một khoảng dừng cho người xem nhận ra vì sao kết luận ban đầu phải xét lại. Hình ảnh phải tự giải thích được sự đổi chiều trước khi lời bình xuất hiện.
4. **Trao quyền chất vấn ngay trong buổi chiếu.** Người thuyết trình có thể chọn xem một nhóm, đổi sang phép so với tỷ trọng hai nhóm bằng nhau, quay về tổng thể hoặc lần lại hồ sơ mở đầu. Thử cả thứ tự bấm bất ngờ và quay lui. Khi trở lại cảnh mở, cùng một vạch 60 phút nay giúp người xem phân biệt điều biết về một hồ sơ với điều chưa biết về cả hệ thống.
5. **Cho tác phẩm chịu một thay đổi chưa tập trước.** Sau khi khóa bản dựng, người kiểm thử đổi cơ cấu hồ sơ hoặc số đúng hạn, giữ ràng buộc dữ liệu hợp lệ. Có lần phải đảo kết luận, có lần phải giữ nguyên. Cập nhật từ nguồn rồi mở lại bài. Tiêu đề, tỷ lệ, vị trí nhấn, đường đi, ghi chú và bản dịch phải cùng thay đổi đúng chỗ. Một ghi chú và một chỉnh sửa hình thức được thêm thủ công trước đó phải còn nguyên.

**Dữ liệu chuẩn do Codex đề xuất cho thử nghiệm, hoàn toàn giả lập**

| Đội | Hồ sơ đơn giản đúng hạn / tổng | Hồ sơ phức tạp đúng hạn / tổng | Toàn bộ | Nếu hai nhóm có trọng số bằng nhau |
|---|---|---|---|---|
| A | 4.050 / 4.500 = 90% | 300 / 500 = 60% | 4.350 / 5.000 = 87% | 75% |
| B | 475 / 500 = 95% | 2.925 / 4.500 = 65% | 3.400 / 5.000 = 68% | 80% |

Hồ sơ 61 phút thuộc nhóm đơn giản bị trễ của A, đã tính trong 10.000 hồ sơ. Nếu sinh từng dòng, dùng mã ổn định và lưu cách sinh. Nếu gộp điểm để hiển thị, ghi tỷ lệ và kiểm tra bảo toàn số lượng từng nhóm. Phép so 50/50 là tình huống giả định. Chênh lệch quan sát chưa chứng minh nguyên nhân hoặc năng lực của đội. Khi mẫu số bằng 0, ghi chưa xác định.

### Năm điều phải chứng minh cùng lúc

| Điều phải chứng minh | Cách thử để loại một bản chỉ có vẻ thuyết phục |
|---|---|
| **Có một phát hiện sáng tạo riêng** | Nộp hai cách kể khác nhau từ kịch bản, hình chủ đạo đến nhịp tiết lộ. Chọn một cảnh mà nếu bỏ đi, người xem sẽ mất một phát hiện. Thử cắt cảnh đó và đo lại. Thay tên đề tài mà vẫn dùng nguyên mọi hình ảnh thì phải thiết kế lại. |
| **Dùng được trong phòng họp** | Giao một tệp `.pptx` trình chiếu ngoại tuyến, không cần cài thêm công cụ lúc chiếu. Người nói tự quyết thời điểm tiết lộ và nhánh rẽ. Có đường kể 90 giây và đường giải thích 7 phút dùng cùng nguồn. Giữ số, nhãn, biểu đồ chính và điều hướng sửa được. Không chấp nhận một phim toàn màn hình thay cho cả bài. |
| **Chịu thay đổi bất ngờ** | Sau khi khóa, thử tối thiểu 12 thay đổi độc lập thuộc các nhóm đổi kết luận, đổi cách diễn đạt, thiếu dữ liệu và sửa tay. Đích là 12/12 đúng, không mất sửa tay hợp lệ, không để lọt một kết luận cũ. Báo thời gian thật từ lúc đổi dữ liệu đến khi mở lại. Chỉ rõ bước nào cần công cụ bên ngoài trước buổi chiếu. |
| **Vượt cách làm mạnh nhất tìm được** | So với skill hiện hành, Cinema v3 và ít nhất một AI đơn lẻ mạnh nhất có thể thử công bằng. Cho đối thủ cùng đề, dữ liệu và cơ hội tự sửa. Đo riêng lượt đầu và lượt sau khi đã dùng cùng ngân sách. Giữ phiên bản, ngày, thời gian, chi phí, tệp gốc và cả đối thủ thắng. Nếu chưa truy cập được đối thủ thì để ngỏ kết luận so sánh ấy. |
| **Truyền được năng lực** | Sau khi khóa hướng dẫn, dùng năm đề chưa tiết lộ thuộc ít nhất ba lĩnh vực. Đề mới phải thay đổi cả dữ kiện, hình chủ đạo và cấu trúc kể. Đích là không có lỗi nghiêm trọng trên cả năm và được chọn mù ở ít nhất bốn trên năm đề trước đối thủ mạnh nhất đủ điều kiện. Hòa không tính thắng. Ghi rõ ai chấm, số người và số đề. Đây là mốc thử thách, chưa phải bằng chứng về mọi đề. |

### Kiểm tra tính mới và quyền quyết định cuối

Trước khi dựng, tìm những sản phẩm, công trình và bản trình diễn gần nhất có thể kiểm tra. Lập bảng cho từng năng lực và tổ hợp năng lực. Phân biệt điều đã thấy trực tiếp, điều chỉ được quảng cáo và điều chưa thử được. Khi đã có người làm được một phần, dùng kết quả của họ làm mốc để vượt. Tạo ví dụ gốc, giữ nguồn và quyền sử dụng. Nếu đối thủ tái tạo được điều tưởng là mới, ghi nhận và nâng thử thách tiếp.

Giao **hai tệp ẩn tên** với thứ tự ngẫu nhiên và một bản riêng ghi khóa đối chiếu. Cả hai đều phải hoàn chỉnh. Xem lần đầu không được biết bản nào do Workbench tạo. Để chủ dự án tự lật, chọn đường đi, yêu cầu đổi dữ liệu và chỉ ra khoảnh khắc muốn xem lại. Đánh giá mức hiểu trước khi tiết lộ đáp án. Kết quả tự động và ý kiến của AI để ở cột riêng.

**Chỉ chủ dự án mới xác nhận “đã khiến tôi ấn tượng”.** Khi chưa có nhận xét đó, ghi “đã bàn giao, chờ đánh giá trực tiếp”. Đây là nghiệm thu cuối, không phải yêu cầu duyệt từng bước. Nếu người xem không thấy điều đáng nhớ hoặc đối thủ thắng, giữ bằng chứng, tìm điểm thất bại, đổi cách kể rồi thử lại trong phạm vi phiên được giao. Không hạ tiêu chí sau khi xem kết quả. Chỉ tuyên bố vượt những đối thủ đã thử, trên đúng đề và điều kiện được ghi nhận.
