# Một bài trình chiếu có thể tự chứng minh từng quyết định

**Định hướng phát triển · 15/12/2026 · PowerPoint**

[Đề bài cho bot phát triển](#bat-dau) · [Cách tự nghiên cứu](PPTX_RESEARCH.md) · [Sổ đóng góp](../research/ideas/README.md)

Hãy hình dung buổi sáng trước một cuộc họp. Một con số vừa được sửa. AI lần ra câu kết luận nào
đã mất căn cứ, đoạn biểu đồ nào phải vẽ lại, cú nhấn nào bây giờ sẽ dẫn người nghe đến kết luận
sai. Nó sửa đúng những chỗ ấy. Nét bút người dùng đã thêm tối qua vẫn còn. Khi người thuyết trình
bấm lùi để trả lời câu hỏi, mọi thứ vẫn có nghĩa.

Đó là đích đến của dự án. **Làm một việc đến mức người khác có thể lấy nó làm chuẩn cho AI
làm nghề**. Sản phẩm để kiểm chứng là tệp `.pptx` mở, trình chiếu và sửa được trong PowerPoint.
Thứ đáng mang sang lĩnh vực khác là cách quan sát, cách quyết định và cách tự phát hiện mình sai.

Đây là chương trình nghiên cứu. Các khả năng mô tả ở đích đến còn phải được chứng minh.
Tình trạng công cụ hiện có nằm ở [hồ sơ PowerPoint](../domains/pptx/DOMAIN.md) và [danh sách lệnh](CLI.md).

## Ba lời hứa với người nhận file

| Lời hứa | Người nhận có thể kiểm tra bằng cách nào? | Điều buộc phải làm lại |
|---|---|---|
| **Chính xác** | Chọn một kết luận bất kỳ, lần về số gốc, đơn vị, phạm vi, phép tính, nguồn và giả định. Xem cả thời điểm con số xuất hiện. | Sai dấu, sai mẫu số, tráo dự báo với quan sát, mất ngoại lệ, trục hoặc chuyển động làm người xem hiểu sai độ lớn. |
| **Chuyên nghiệp** | Mở trên máy trình bày, bấm tới, lùi, dừng, sửa tiêu đề và một giá trị rồi lưu, mở lại. Đối chiếu với bản người dùng đã sửa. | Mất ghi chú, hỏng liên kết, thay phông làm rơi dấu, chữ hiện trước ngữ cảnh, sửa một chỗ phải dựng lại cả trang. |
| **Thẩm mỹ ở mức cao nhất** | Người xem chỉ ra ngay nơi cần nhìn, kể lại được điều vừa thay đổi và còn nhớ hình ảnh gắn với luận điểm. So hai cách diễn đạt cùng một ý trong đúng căn phòng. | Trang đẹp khi đứng yên nhưng rối giữa hai nhịp. Người xem nhớ kỹ xảo mà quên ý. Đổi tên chủ đề mà mọi hình vẫn dùng được nguyên xi. |

Không cộng ba cột thành một điểm. Chỉ một kết luận sai cũng đủ dừng bàn giao. Một bản đạt mọi
phép kiểm kỹ thuật mới đủ điều kiện để đưa ra so sánh về thẩm mỹ.

## Phần táo bạo nhất nằm trong cách kể

Một người làm báo biết giữ lại một con số. Người dựng phim biết lúc nào phải cắt. Người vẽ bản đồ
biết phần nào cần bỏ để người đi đường tìm được lối. AI của dự án phải học được cả ba và biết
khi nào nên để một trang đứng yên.

- **Từ câu hỏi đến hình ảnh.** Trước khi chọn bố cục, viết ra người nghe đang tin gì, bằng chứng
  nào có thể đổi cách hiểu ấy và sau cùng họ cần quyết định gì. Thử hai cách kể khác hẳn nhau.
  Cả hai dùng chung dữ kiện. Bỏ cách chỉ đẹp khi lược mất điều kiện quan trọng.
- **Từ hình ảnh đến cảnh.** Chọn vật mà mắt người xem có thể bám theo. Viết khung đầu, điểm
  biến đổi, khung dừng và câu nói đi cùng ngay khi soạn [kịch bản](SCRIPT_TRACK.md). Lúc dựng,
  kiểm bố cục tĩnh của từng điểm dừng trước khi thêm chuyển động. Xem cả đường đi ở giữa.
- **Từ cảnh đến toàn bài.** Cho một chi tiết trở lại ở cuối với ý nghĩa mới. Một đường kẻ từng
  là hạn chót có thể trở thành vạch chia hai phương án. Một khoảng trống lúc mở bài có thể được
  lấp bằng chính câu trả lời. Người xem phải hiểu vì sao chi tiết ấy quay lại.
- **Từ toàn bài về một thay đổi nhỏ.** Khi dữ liệu, người nghe hoặc thời lượng đổi, thử xem
  quyết định nào còn đúng. Giữ phần còn hiệu lực, ghi nhận chỗ đã sửa bằng tay, rút lại lời kết
  đã mất căn cứ. Đó là phép thử khó hơn việc tạo một tệp mới.

Một báo cáo để đọc cần tra cứu được. Một buổi họp cần thấy lựa chọn và đánh đổi. Một bài giảng
cần khoảng dừng để người học tự đoán. Một sân khấu lớn có thể dành cả một cảnh cho một chuyển
động. Không áp gu của một căn phòng lên tất cả các phòng.

## Thứ tự đầu tư

| Chặng | Năng lực đáng xây | Bằng chứng để đi tiếp |
|---|---|---|
| 1. Giữ đúng sự thật | Đối chiếu dữ liệu, đơn vị, nội dung song ngữ, chú thích và chỉnh sửa thủ công. Phân biệt số 0 với ô chưa biết. | Cố ý đổi một đơn vị, một dấu và một nhãn. Chỉ đúng chỗ sai, giữ nguyên các thay đổi hợp lệ. Thử lại trên bản đã lưu và mở lại. |
| 2. Làm chủ trang tĩnh | Chữ Việt, nhịp dòng, lề quang học, khoảng trống, độ tương phản, cách cắt ảnh, vai trò của màu và mật độ theo khoảng cách xem. | Trên cùng nội dung, so hai bố cục hoàn chỉnh. Ghi chỗ mắt dừng, chỗ đọc nhầm, kết quả khi tiêu đề dài và khi in hoặc gửi đọc nếu cần. |
| 3. Đạo diễn trong PowerPoint | Vật thể có danh tính qua nhiều trang, chuyển động theo lời nói, thay đổi tỉ lệ, lớp trước sau, Morph, mô hình 3D và nhánh tương tác khi có lý do. | Một đoạn có mở, biến đổi và hồi đáp. Kiểm khung giữa, bấm lùi và thử bỏ chuyển động. Chỉ giữ phần giúp hiểu hoặc tạo cảm xúc đúng lúc. |
| 4. Biết sửa chính mình | Tìm nguyên nhân lỗi, sửa ở nguồn, đối chiếu sau sửa. Nhìn thấy cả chỗ giải pháp mới làm tệ đi. | Đổi dữ kiện để đảo kết luận. Đổi người nghe để đổi cách trình bày. Cả hai lần phải giữ được chứng cứ, công sức người sửa và khả năng biên tập. |
| 5. Truyền nghề | Một AI khác đọc hướng dẫn ngắn, hiểu ví dụ tốt, phản ví dụ và giới hạn, rồi tự chọn cách làm trên đề lạ. | Đề mới dùng dữ liệu, hình ảnh và bố cục khác. Ghi lại nơi AI áp dụng đúng, nơi nó biết từ chối mẹo cũ và nơi vẫn cần người chỉ dẫn. |

Các chặng là thứ tự ưu tiên khi phải chọn việc. Có thể dùng một bài thử ngắn để khảo sát nhiều
chặng. Đừng xây một hệ thống lớn chỉ vì một ví dụ trông thuyết phục.

<a id="bat-dau"></a>
## Đề bài đầu tiên cho bot phát triển · Phút thứ 61

**Câu hỏi nghiên cứu** — Liệu việc giữ nguyên một vạch hạn chót khi đổi cách nhìn có giúp người
nghe hiểu *cả mức trễ lẫn nguyên nhân cần khảo sát* mà không phóng đại một phút?

**Đầu vào giả lập** — Một hồ sơ đi qua ba giai đoạn liên tiếp, không chồng lấn. Tiếp nhận 9 phút,
chờ 41 phút, xử lý 11 phút. Cam kết hoàn tất trong tối đa 60 phút. Đây là một hồ sơ minh họa.
Không suy rộng thành kết luận về cả hệ thống hay quy lỗi cho nhân viên.

1. Đọc [quy trình nghiên cứu](PPTX_RESEARCH.md), tìm các lần thử gần nhất và nhận việc theo
   [quy trình của repo](../lab/PROTOCOL.md). Viết kịch bản ngắn để duyệt theo D003. Chốt câu
   hỏi chấm trước khi dựng.
2. Dựng **A** là bản tĩnh tốt nhất có thể. **B** giữ cùng số, chữ, thang đo, phông và trạng thái
   kết. Thử cho người xem theo một vạch 60 phút từ tổng thời gian sang ba phần cấu thành.
   Tại điểm dừng, 61 phút phải chỉ vượt vạch đúng một phút. Nếu phóng to, giữ hình toàn cảnh
   và ghi rõ thang cục bộ. Để người nói tự quyết lúc tiết lộ.
3. Dùng đối tượng PowerPoint sửa được. So từng nhịp trong trình chiếu thật. Hỏi người xem
   “Trễ bao lâu?”, “Khâu nào dài nhất?” và “Từ một hồ sơ, ta chưa biết điều gì?” trước khi hỏi
   họ thích bản nào. Nếu A rõ hơn, giữ A và ghi vì sao B thua.
4. Thử ba biến thể sau khi đã chốt cách dựng. Với **9 + 40 + 11 = 60**, bỏ cảnh báo trễ.
   Với **9 + 11 + 39 = 59**, đổi cả điểm nhấn sang xử lý và kết luận về hạn. Với **9 + ? + 11**,
   giữ trạng thái thiếu dữ liệu, không suy ra tổng hay tình trạng đúng hạn.
5. Bàn giao cặp `.pptx`, bằng chứng các biến thể, vị trí cần xem khi bấm, điều chưa kiểm chứng,
   phần tái sử dụng và một câu hỏi kế tiếp. Thiếu người chấm thì giữ nguyên hai bản và để ngỏ
   kết luận về thẩm mỹ. Không tự điền kết quả.

Đây là đề xuất đầu tiên, chưa có kết quả. Khi đã hiểu cách làm, thử chuyển nguyên lý sang một
đề khác hẳn, chẳng hạn giữ đường chân trời khi giải thích mực nước thay đổi. Đừng bê nguyên cái
đồng hồ sang bài địa lý.

## Phạm vi sản phẩm

Ưu tiên chữ, bảng, biểu đồ, hình, nhóm, ghi chú và chuyển động có thể chỉnh trong PowerPoint.
Khi một chi tiết phải dùng ảnh hoặc đoạn phim, chỉ rõ phần mất khả năng sửa và thử phương án
đơn giản hơn. Một video phủ kín trang không chứng minh khả năng dựng cảnh PowerPoint.
Không mở nhánh sản phẩm HTML, WebGL, trình phát riêng hay bộ công cụ văn phòng mới.

Đọc rộng, thử hẹp, giữ kết luận đúng phạm vi. Dùng [lộ trình kỹ thuật](ROADMAP.md) để tìm việc
đã có. Hướng này không tự kích hoạt lại đề tài đang đóng băng, thay đổi giao diện lệnh hay nâng
một quan sát thành quy tắc chung. Cách giữ công sức của mọi người và mọi AI nằm ở
[sổ đóng góp](../research/ideas/README.md).
