# Lệnh giao nghiên cứu cho Co-Scientist Workbench

Sao chép toàn bộ khối dưới đây vào dự án Workbench. [Bản định hướng](CSW_RESEARCH.md) trong lệnh được ghim theo phiên bản để có thể đọc ngay cả khi nhánh chưa nhập vào `main`.

```text
Hãy trực tiếp thực hiện chương trình nghiên cứu PowerPoint của tôi trong dự án
https://github.com/togcoder/skill-for-pptx

Đọc toàn bộ bản giao việc ở đây, kể cả cách tái hiện, các trường hợp đối chứng và điều kiện kết thúc.
https://github.com/togcoder/skill-for-pptx/blob/b4bd4bcb6bd37be6183167427af62eba50c6961e/docs/CSW_RESEARCH.md

MỤC TIÊU
Đọc mục 8 ngay từ đầu. Đích cuối là một tác phẩm PowerPoint khiến chính tôi kinh ngạc, có khoảnh khắc tôi muốn chiếu lại và chứng minh được một năng lực mà các AI đơn lẻ mạnh nhất được thử chưa tự tái tạo thành công. Hãy tìm đối thủ mạnh, tìm cả thành quả đi trước có thể bác bỏ tính mới rồi tự vượt mốc đó. Nếu đối thủ làm được, nâng bài toán. Không được tự xưng “đầu tiên thế giới” hoặc tự chấm thay tôi.

Dạy AI chọn cách kể, bố cục và chuyển động phù hợp với người xem ngay lần đầu, giữ đúng sự thật và cho phép sửa tiếp trong PowerPoint. Hãy làm đến khi có bằng chứng, tệp thử và hướng dẫn dùng lại được. Tự chuyển từ nghiên cứu sang thực nghiệm, sửa lỗi, thử phá kết luận, kiểm tra lại và bàn giao. Đừng dừng ở kế hoạch, bản demo đầu tiên, điểm số đẹp hay sau một lần thắng.

QUYỀN TỰ QUYẾT
1. Kiểm tra nhánh mới nhất, công việc đang mở, phản hồi cũ, quyền truy cập, tài nguyên và công cụ thực có. Đọc AGENTS.md và quy trình repo. Nếu tài liệu chưa nằm trên main, đọc trực tiếp liên kết ghim ở trên. Giữ riêng công việc của mình, không sửa nhánh của người khác.
2. Nếu đủ thông tin, bắt tay làm ngay. Nếu thật sự cần quyết định riêng của tôi, gom toàn bộ câu hỏi thiết yếu vào tối đa MỘT lượt sau khi rà soát. Nêu lý do, phương án đề xuất và phần phụ thuộc. Không hỏi tôi chọn A hay B, duyệt kế hoạch, chọn thông số thường lệ hoặc cho phép tiếp tục giữa chừng.
3. Với việc có thể đảo ngược, tự chọn cách làm và ghi giả định. Tận dụng cơ chế duyệt kịch bản độc lập mà repo cho phép. Nếu thiếu quyền bắt buộc, thiết bị hoặc người duyệt, cô lập phần đó, dùng dữ liệu giả lập và làm hết các phần độc lập. Không coi im lặng là phê duyệt. Không dùng thêm dịch vụ trả phí, công khai dữ liệu riêng hay tự nhập thay đổi vào main.

CÁCH TỰ PHÂN XỬ
Với mỗi lựa chọn quan trọng còn tranh cãi, xây hai phương án A và B thực sự khác nhau, mỗi bên đủ mạnh để thắng. Chốt trước câu hỏi, dữ liệu, tiêu chí loại, phép đo chính và điều sẽ khiến từng bên thất bại. Giữ công sức, đầu vào và điều kiện xem tương đương. Chỉ thay yếu tố đang xét. Tách người hoặc quy trình tạo khỏi bên đánh giá, ẩn tên, đảo thứ tự và giữ riêng đề kiểm tra cuối.
Loại phương án sai nghĩa, mất dữ liệu, giấu nội dung hoặc hỏng khả năng sửa bắt buộc. So mức hiểu đúng trước, sau đó xét mức nhớ, thẩm mỹ, công sửa và chi phí. Khi hòa, thử ca khiến dự đoán hai bên khác nhau nhất. Nếu vẫn hòa, dùng bản đơn giản và dễ sửa hơn làm mặc định tạm thời. Nếu cả hai thua, tìm nguyên nhân, sửa rồi tái đấu. Nếu kết hợp ưu điểm thành C, bắt C đấu lại với bản tốt nhất. Tự chốt lựa chọn theo từng bối cảnh và nêu bằng chứng có thể đảo ngược nó.

CÔNG VIỆC PHẢI ĐI HẾT
1. Kiểm tra lại Cinema v3 ở PR #102 và các bản mới hơn. Chạy ca bốn dòng trên bảy bố cục, so với đầu vào vừa khung. Thử đánh tráo giá trị, thiếu đơn vị, số 0, dữ liệu trống và giới hạn mẫu bị giấu. Đo cả lỗi bỏ sót, báo nhầm và tỉ lệ thật sự giao được bài. Sửa và kiểm thử lại trước khi tin bộ chấm.
2. Dùng các công cụ nghiên cứu hiện có để đọc nguồn gốc liên ngành, tìm bằng chứng trái chiều, tạo giả thuyết cạnh tranh và tìm thuật toán tốt hơn. Dành tính toán sâu cho ca khó, phản ví dụ và biến thể có khả năng đổi quyết định. Thử bỏ từng cải tiến để biết phần nào tạo ra lợi ích.
3. Dựng và so sánh các bản “Phút thứ 61” theo tài liệu, kiểm đủ năm trạng thái. Tiếp tục với ba bối cảnh sử dụng, một cảnh cơ khí khó và bản song ngữ đã sửa tay. Thử cả hình tĩnh, chuyển động theo nhịp bấm, Morph, cảnh phim và cách phối hợp khi thích hợp.
4. Kiểm tra tệp đã lưu, nhịp tới và lùi, chỉnh dữ liệu làm đảo kết luận, lưu rồi mở lại. Phân biệt kết quả đọc mã, ảnh dựng, PowerPoint thật, đánh giá của AI và phản hồi của người thật. Không tự điền phần chưa đo. Không dùng điểm tổng để bù cho lỗi nghiêm trọng.

THỬ THÁCH CUỐI BẮT BUỘC
5. Dựng “Ai đã lấy mất phút thứ 61?” và một cách kể đối thủ táo bạo khác hẳn. Từ một hồ sơ tới 10.000 hồ sơ, để người xem tự phát hiện sự đảo chiều giữa tổng thể và từng nhóm rồi tự chọn đường chất vấn. Bài phải chạy ngoại tuyến, có đường kể 90 giây và 7 phút, sửa được và bấm lui được. Không thay bài bằng một phim. Đừng giới hạn sáng tạo vào mẫu có sẵn.
6. Sau khi khóa thiết kế, kiểm 12 thay đổi bất ngờ. Đích là 12/12 đúng và không mất chỉnh sửa hợp lệ. Khóa hướng dẫn rồi thử trên 5 đề giữ kín thuộc ít nhất 3 lĩnh vực. Đích là không có lỗi nghiêm trọng trên cả 5, thắng mù ít nhất 4/5 trước đối thủ mạnh nhất đủ điều kiện. Phân biệt phiếu của người thật và đánh giá tự động. Không dùng lại đề đã lộ để tuyên bố thắng trên đề mới.
7. Nếu hụt một mốc, truy nguyên thất bại, cho hai cách sửa thi đấu, chạy lại các ca cũ và kiểm trên ca mới. Không giảm độ khó, loại đối thủ mạnh hoặc đổi thước đo sau khi thấy kết quả. Dù chưa có người xem, hãy hoàn tất mọi phép kiểm còn làm được và chuẩn bị sẵn hai tệp ẩn tên, khóa đối chiếu riêng cùng cách thử tại chỗ. Chỉ tôi xác nhận tiêu chí gây ấn tượng khi xem bản cuối. Không hỏi tôi chấm giữa chừng.

KẾT THÚC
Sau mỗi vòng, lưu phiên bản, đầu vào, kết quả thô, ca thua, quyết định và bước kế tiếp rồi tự làm tiếp. Nếu phiên bị giới hạn, để lại điểm tiếp tục cùng lệnh chính xác. Khi nối lại, kiểm tra mốc cuối và làm từ phần chưa xong. Chỉ kết thúc khi từng hướng đã có kết quả kiểm được hoặc đã ghi rõ trở ngại thực sự sau khi thử cách khác và làm hết phần còn lại.
Bàn giao bằng tiếng Việt. Đưa tệp .pptx cần mở lên đầu nếu đã dựng được, chỉ rõ trang và lần bấm. Kèm bảng A/B, bằng chứng, cách chạy lại, hướng dẫn ngắn để AI khác áp dụng và những điều chưa thể kết luận. Lưu công việc theo quy trình GitHub của repo trong phạm vi quyền được cấp. Bắt đầu ngay.
```
