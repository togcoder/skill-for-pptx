# Sổ đóng góp · Contribution records

**Mỗi ý tưởng có một nơi để tìm lại. Mỗi người và mỗi AI giữ được phần công của mình.**
Một đề xuất có thể bị bác, một nhánh có thể phải đóng, một bot có thể hết phiên. Người đến sau
vẫn cần biết ai đã thử gì, học được gì và nên tiếp tục từ đâu.

[Xem ví dụ có thật](T109.md) · [Cách nghiên cứu](../../docs/PPTX_RESEARCH.md) · [Quy trình chung](../../lab/PROTOCOL.md)

## Giao việc để mỗi người đều tạo được giá trị

Trước khi giao, nói rõ quyết định đang vướng, đầu vào sẵn có và bằng chứng còn thiếu. Chọn
người theo khả năng đã thể hiện và môi trường họ có. Tên model, độ dài câu trả lời và số dòng
mã không cho biết một ý tưởng có đúng không.

| Khi người hoặc AI có thể… | Phần việc có giá trị độc lập |
|---|---|
| Đọc rộng nhưng không có PowerPoint | Tìm nguồn gốc và phản ví dụ, kiểm tra phép tính, chuẩn bị đầu vào nhỏ để người có PowerPoint thử. |
| Quan sát tốt nhưng chưa dựng được | Chỉ đúng khung hình gây hiểu sai, mô tả mắt đi đâu và đề xuất cách phân biệt hai nguyên nhân. |
| Dựng được mẫu nhưng chưa hoàn thiện cả bài | Bàn giao một đoạn chạy được, phông cần có, vật nào sửa được và lỗi còn lại. |
| Phản đối phương án được ưa thích | Viết điều kiện khiến phương án sai, thử cùng dữ kiện, giữ nguyên kết quả kể cả khi trái dự đoán. |
| Có thể tái hiện hoặc tổng hợp | Thử trên đề lạ, nối các công trình rời rạc và viết chỉ dẫn để người khác dùng lại. |

Nếu có nhiều người được giao cùng vấn đề, mỗi người cần một câu hỏi riêng hoặc một phép
kiểm độc lập có chủ đích. Khi hai cách làm cùng xuất hiện, so điểm mạnh từng phần. Có thể giữ
kịch bản của A, phép kiểm của B và phản ví dụ của C, ghi công cả ba. Khi một người gặp giới hạn,
bàn giao đúng phần còn thiếu để người khác không phải bắt đầu lại.

## Một ý được tiếp nhận thế nào?

1. **Người nhận việc tìm trước.** Tra theo triệu chứng, từ đồng nghĩa, người đóng góp và mã
   nhiệm vụ trong sổ, báo cáo, phản biện, PR đã đóng và nhánh chưa nhập. Đọc cả lý do bác bỏ.
   Nêu ý nào mình kế thừa và phép thử nào sẽ khác. Nếu chưa ai thử, ghi điều đó trong phạm vi
   những nơi đã tìm.
2. **Người nhận được đề xuất ghi lại.** Dùng một tệp `research/ideas/Txxx.md` theo mã nhiệm vụ
   đã có. Một dòng cho một ý có thể kiểm chứng, quyết định, tài liệu, bản nháp, trường hợp lỗi
   hay phản biện độc lập. Một câu hỏi chưa thành hình vẫn có thể ở trạng thái `open`. Ghi sớm
   trước khi đổi hướng hoặc hết phiên. Không đợi tác giả viết xong mã mới ghi công.
3. **Người phản biện đọc từng phần.** Nêu cách hiểu có lợi nhất cho ý tưởng, thử điểm có thể
   sai và ghi riêng điều đáng giữ. Dùng cùng đầu vào và tiêu chuẩn cho các tác giả. Tách đề xuất
   khỏi cách triển khai, phép kiểm khỏi kết quả, nhận định khỏi chứng cứ. Một PR có thể chứa
   một lỗi nghiêm trọng, một mẫu tốt và một câu hỏi mới. Cả ba có thể có kết luận khác nhau.
4. **Người tích hợp đối chiếu trước khi đóng.** So danh sách ý với thay đổi, nhận xét và phần
   chưa hoàn tất. Mỗi ý phải có nơi sử dụng hoặc lý do chưa dùng, người hoặc vai trò tiếp nhận
   và điều kiện xem lại. Nếu nhánh không nhập, giữ bản ghi đã làm sạch và liên kết cố định đến
   bằng chứng trên `main` qua thay đổi tài liệu riêng. Không nhập mã chưa duyệt để cứu một ý.
   Nếu phải đóng gấp vì lộ dữ liệu, ưu tiên an toàn và chỉ ghi mô tả vô hại sau đó.
5. **Người tiếp nối trả kết quả về nguồn.** Dẫn mã ý cũ trong phần mở đầu báo cáo mới, ghi phần
   bổ sung và bằng chứng mới. Dùng dòng mới trong tệp của nhiệm vụ mới khi khác người viết.
   Khi tích hợp, nối ngược từ bản ghi cũ đến bản mới. Không sửa mất tác giả, kết luận cũ hay
   ý kiến thiểu số. Nếu chưa có người nhận, vai trò điều phối giữ việc phân loại, không tự gán
   một người cụ thể đã đồng ý.

Ý ngoài nhiệm vụ chưa có nơi nhận được ghi ngay vào
`research/ideas/inbox-YYYYMMDD-<tác-giả>.md` bằng mẫu bên dưới. Dùng ngày, bí danh và số
thứ tự làm mã. Khi có nhiệm vụ nhận, nối hai chiều, giữ nguyên nguồn. Phiếu này không đặt
chỗ nhiệm vụ hoặc cho phép tự mở nhánh sản phẩm. [Phản hồi chủ dự án](../feedback/README.md) giữ nguyên nơi ghi và
quyền đóng. Dẫn liên kết, không sao chép thành một phiếu yêu cầu thứ hai.

## Cách ghi ngắn nhất

```markdown
# Txxx · Chủ đề
| Mã và ý | Ai góp gì, nguồn | Trạng thái và căn cứ | Ai tiếp nhận, bước sau hoặc điều kiện xem lại |
|---|---|---|---|
| Txxx-01 · … | … | open · … | … |
```

Mã dùng để nối bằng chứng, không thay mã công việc của [INDEX](../tasks/INDEX.md). Ghi tên hoặc
bí danh công khai mà người đóng góp dùng, vai trò, đường dẫn tệp, PR, nhận xét hoặc commit.
Với AI, ghi tên công cụ nếu biết. Để trống phiên bản model chưa xác minh. Khi có nhiều người,
phân biệt người nêu vấn đề, người thử, người tìm phản ví dụ và người tổng hợp. Tôn trọng yêu cầu
ẩn danh. Chỉ lưu kết quả công việc có thể chia sẻ. Không thu thập hội thoại riêng, suy luận nội
bộ, dữ liệu khách hàng hoặc nội dung chưa được phép lưu.

| Trạng thái | Điều phải để lại |
|---|---|
| `open` | Câu hỏi chưa phân xử và nơi có thể tìm câu trả lời. |
| `testing` | Nhiệm vụ đã nhận, phép thử và điểm dừng hiện tại. |
| `used` | Đường dẫn đến phần thực sự được dùng và phạm vi đã được xác nhận. Dùng làm phản ví dụ cũng có giá trị. |
| `combined` | Mã ý hoặc tệp tiếp nhận, đóng góp riêng của từng nguồn và khác biệt còn lại. |
| `parked` | Thiếu điều gì, biến cố nào khiến việc thử lại đáng làm và ai sẽ xem khi đó. |
| `ruled-out` | Phản chứng hoặc ràng buộc, phạm vi bác bỏ và điều gì có thể khiến kết luận thay đổi. |

Đây là trạng thái của **từng ý**. Trạng thái PR, mức bằng chứng, quyết định phản biện và quyền
đưa vào sản phẩm giữ nguyên nghĩa riêng. Chỉ ghi `used` cho phần có đích đến thật.
Một ý trùng được nối với ý trước, giữ cả cách phát hiện độc lập và phần mới. Nếu không có ý mới,
dẫn bản ghi đã dùng và phần đã kiểm tra trong báo cáo. Không tạo tệp rỗng hoặc chép lại báo cáo.

## Khi một phiên bị ngắt

Để lại trong claim hoặc báo cáo ngắn nhất có thể gồm nhánh và commit có thể truy cập, trạng thái
tệp chưa lưu, bước đã kiểm tra, điều chưa biết và thao tác đầu tiên để tiếp tục. Trước khi đổi
người, lưu phần có thể chia sẻ vào nhánh công việc theo quyền hiện có. Đường dẫn chỉ tồn tại
trên máy cá nhân phải được đánh dấu. Nếu tác giả vắng mặt, người điều phối dựng lại từ phần
thực sự còn đọc được, đánh dấu khoảng trống và không đoán ý tác giả.

## Đừng để sổ thành nơi cất việc quên lãng

Khi bắt đầu một việc liên quan và trước mỗi kỳ tổng hợp phát hành, người điều phối rà cả
các dòng còn mở, nhánh dở, PR bị thay thế, phản biện chưa trả lời và trường hợp chỉ có claim.
So với [INDEX](../tasks/INDEX.md), không dựa riêng vào cửa sổ thời gian của `coord.py board`.
Kiểm tra liên kết tới bằng chứng còn đọc được. Ưu tiên cứu phần có nguy cơ mất, sau đó chọn
phép thử nhỏ nhất có thể quyết định giữa hai cách hiểu. Đưa phần còn thiếu và vai trò nhận tiếp
vào báo cáo kỳ đó. Không hứa làm tất cả, không đóng vì tuổi của ý tưởng.

```sh
git grep -in -e "Morph" -e "chữ đè" -- research/ideas research/reviews "experiments/*/REPORT.md"
git grep -n -E "(open|testing|parked) ·" -- "research/ideas/T*.md" "research/ideas/inbox-*.md"
git branch -r --no-merged origin/main
```

**Phép thử bàn giao** — Người chưa tham gia có thể lần từ một ý bị bác đến chứng cứ, nói đúng
ai đã góp phần nào và bắt đầu phép thử kế tiếp mà không cần hỏi lại lịch sử. Nếu không làm được,
sửa liên kết hoặc lời giải thích. Không chấm năng suất bằng số dòng trong sổ.

## For contributors working in English

Search the records and prior reviews before starting. Keep one short row per distinct contribution
in `research/ideas/<task ID>.md`. Include a stable idea ID, contributor and credit, evidence link,
decision with scope, receiving role and next test or reopening condition. Use `open`, `testing`,
`used`, `combined`, `parked` or `ruled-out`. Credit independent discoveries and dissent. Link
duplicates in both directions at integration. Carry a sanitized record into main even when code
is rejected. Reconcile open records with the task index, interrupted work and closed PRs at release
review. Keep confidential material out of the public record. A record confers no product approval.
