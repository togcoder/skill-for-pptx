# 15. Hiện trường: bộ đã giao, người dùng sửa tay, bản song ngữ

Dùng mục này khi công việc không còn là "dựng một bộ mới" mà là **giữ một bộ đã được duyệt**:
người dùng đã sửa tay vài chỗ, bộ có hàng trăm hiệu ứng, hoặc mỗi slide phải thành hai bản
Anh–Nhật. Đây là các lỗi đã làm mất một vòng duyệt thật (bộ QCC 30–40 slide, 2026-11); chi tiết
và bằng chứng ở [knowledge/case_studies/qcc-2026.md](../../../knowledge/case_studies/qcc-2026.md).

Luật nền vẫn là mục 10, 11, 13: giữ ruột, dựng từ bản gốc, kiểm bằng ảnh. Mục này thêm phần
"nhìn thấy mà không thấy" của chuyển động và của người dùng.

Đồ nghề chưa có lệnh **so từng run** hay lệnh **nhân đôi slide**. Hai việc đó là hợp đồng cho script
dựng, không phải lệnh có sẵn; đừng viết checker thứ hai để thay `glance`/`check` (D011).

## 1. Người dùng đã sửa tay: so từng đoạn, đừng so khối

Khi bản mới phải dựng từ file người dùng vừa sửa:

- **Không** so bằng "cùng chữ, cùng vị trí" rồi kết luận không đổi. Người dùng sửa cả **màu**,
  **cỡ chữ**, **đậm/nhạt**, chữ trong **biểu đồ** và nhãn trục.
- So từng run: chữ, font, cỡ, màu, bold/italic; rồi tới từng chart: loại, dữ liệu, nhãn, định
  dạng chữ trong chart.
- Khác ở đâu thì mặc định đó là ý người dùng, không phải lỗi cần "chuẩn hoá lại". Muốn đổi thì
  hỏi, và ghi lý do.
- Giữ bản người dùng sửa làm nguồn cho vòng sau; đừng lấy bản dựng cũ của mình làm nền
  (luật 1 của mục 11).

## 2. Lưu file bằng `python-pptx`: hai lỗi làm PowerPoint từ chối mở

Mở được bằng LibreOffice **không** chứng minh PowerPoint mở được. Trước khi giao, kiểm:

1. **Quan hệ ảnh trỏ vào hư không.** Một `a:blipFill` có `r:embed` nhưng relationship đã bị bỏ
   (ví dụ target `NULL` trong file gốc) làm PowerPoint đòi sửa file. Trong script dựng, thay
   `a:blipFill` đó bằng `a:noFill` hoặc bỏ cả khung; đừng để `python-pptx` tự lưu.
2. **Đuôi file viết hoa.** Part tên `….MOV` nhưng content type khai `mov`; PowerPoint từ
   chối. Đổi mọi phần mở rộng của part về chữ thường trước khi `save`.
3. **Biểu đồ xếp chồng còn `dLblPos="outEnd"`.** Đã có trong guide 13 và `glance` báo trước khi
   mở PowerPoint; đừng bỏ qua.

Sau khi lưu: mở đúng file đó bằng PowerPoint một lần, xem có hộp sửa file không. Đó là cổng tối
thiểu; `glance`/`check` không thay được nó.

## 3. Vật hiện sẵn từ đầu: ba nguyên nhân, cùng một triệu chứng

Triệu chứng: slide vừa mở đã thấy một vật lẽ ra phải chờ lần bấm. Kiểm lần lượt:

1. **Vật không có hiệu ứng vào.** Mọi thứ người nói sắp nói tới phải có entrance; thứ đứng sẵn
   phải là thứ đọc được ngay (tiêu đề, khung, trục). Xem danh sách vật theo thứ tự đọc, đánh dấu
   vật nào hiện ở `t=0`.
2. **Vật nằm trong `mc:AlternateContent`.** `python-pptx` không liệt kê nó trong `slide.shapes`,
   nên vòng lặp gắn hiệu ứng bỏ sót. Phải duyệt `p:cNvPr` trong toàn bộ XML của slide, kể cả
   alternate content, rồi mới quyết định vật nào cần hiệu ứng.
3. **Hai hiệu ứng nguyên hình dùng chung `grpId`.** Nếu một hình có entrance rồi motion path mà
   cả hai mang `grpId="0"` (hoặc cùng một số), PowerPoint coi là một build và đặt hình vào trạng
   thái cuối ngay từ đầu. Mỗi hiệu ứng nguyên hình trên cùng một hình phải có `grpId` riêng;
   `p:bldLst` phải có đúng cặp `(spid, grpId)` như trong cây timing. Build theo đoạn văn
   (`txEl`) thì được dùng chung `grpId`.

Kiểm bằng khung hình, không bằng XML: xuất/ quay khung đầu của slide và khung sau từng lần bấm;
vật nào có mặt ở khung đầu mà không phải nền thì sửa.

## 4. Nhịp: đo từ cuối nhịp trước, không đo từ đầu

- Gom hiệu ứng thành **nhịp**: hiệu ứng bắt đầu trong khoảng 450 ms quanh nhau là một nhịp.
- Khoảng chờ giữa hai nhịp đo từ **hiệu ứng cuối của nhịp trước**, tối đa **1,0 giây**. Đo từ
  lúc nhịp trước *bắt đầu* thì nhịp sau chen vào giữa một cây/biểu đồ đang dựng.
- Khối mô phỏng (một chuỗi hiệu ứng liên tục) di chuyển **nguyên khối**, không cắt vào giữa.
- Ngoại lệ phải đặt tay và ghi lý do: ví dụ chờ 4 giây giữa hai video để người xem so sánh,
  hoặc lớp làm xám hiện ở giây thứ 5.
- Ước lời nói: khoảng **3,3 từ/giây** tiếng Việt; cho chuyển động xong trong khoảng **80%** thời
  gian lời. Đây là ước lượng để xếp nhịp, không phải số đo. Slide nhanh (một câu ngắn) thì các
  nhịp nối đuôi, đừng chờ.

## 5. Nhân đôi slide cho bản song ngữ

Mỗi slide nội dung thành hai slide: bản tiếng Anh trước, bản tiếng Nhật sau; cùng bố cục, cùng
hình, cùng số, cùng chuyển động; chỉ chữ khác.

- Sau khi nhân đôi, **đổi mọi `spid` trong `p:timing` và `p:bldLst`** sang id của hình trên bản
  sao. Hiệu ứng còn trỏ id cũ làm PowerPoint từ chối mở **cả file**.
- Bỏ mọi hiệu ứng trỏ tới hình đã bị xoá ở bản sao.
- Chạy lại luật `grpId` ở mục 3 cho bản sao; `grpId` được nhân bản theo và rất dễ trùng.
- Font: giữ **font Latin** gốc cho số và chữ Latin; chỉ đặt font Đông Á (`ea`) cho chữ Nhật.
  Đặt font Latin thành một face Nhật (Meiryo UI…) làm số rộng ra, xuống dòng và nhãn trục xoay.
- Tiêu đề một dòng: bản Anh dùng dòng Anh, bản Nhật dùng dòng Nhật, cùng vị trí/cỡ/đậm.
- Đo **cả hai** slide của cặp: `glance` và phép đo tràn chữ trên từng bản; chữ Nhật và chữ Anh
  dài ngắn khác nhau.

## 6. Kiểm chuyển động bằng bản quay, không bằng ảnh tĩnh

Ảnh `look`/`glance` là trạng thái **sau cùng**. Ba lỗi thứ tự không bao giờ hiện ở đó: vật hiện
trước khung chứa nó, khung đứng trống chờ nội dung, đường chỉ dẫn tới chỗ chưa có.

- Quay trình chiếu thật bằng PowerPoint `CreateVideo`, rồi cắt thành ảnh có ghi thời gian; xem
  từng slide như người ngồi dưới.
- Kiểm: không vật nào hiện trước khung của nó; không khung nào trống quá ~0,5 giây; đường/mũi
  tên không trỏ vào chỗ trống; chờ giữa hai nhịp không quá ~1 giây.
- Slide đứng ngay sau một slide có video có thể trễ 1–2 giây trong bản quay (cách xuất video).
  Quay riêng slide đó trước khi kết luận nó lỗi.
- `watch` có thể bỏ sót một nhóm bấm trên vài bố cục: nếu nó báo `NOTHING CHANGES` mà slide có
  hiệu ứng, đếm `TimeLine.MainSequence.Count` trong PowerPoint hoặc quay riêng slide đó; đừng
  xoá lần bấm chỉ vì `watch` nói không đổi.

## 7. Giao hàng

- Tên file mới cho mỗi lần giao (`_v2`, `_v3`…); **không ghi đè** file đã giao, kể cả file người
  dùng đang mở.
- Không tự render video, không tự đổi số liệu, không đưa bản vẽ/tài liệu mật lên dịch vụ web.
- Báo ngắn: file để mở, hai chỗ đáng xem, chỗ còn chờ người dùng quyết. Không mở đầu bằng mã
  lỗi hay số hiệu task.
- Ghi rõ đã kiểm ở đâu: cấu trúc, ảnh từng slide, bản quay, hay mới chỉ mở được file. Không nói
  "đã kiểm PowerPoint" nếu chưa thật sự mở và bấm.

## Checklist trước khi giao một bộ đã có người dùng sửa

1. Đã so từng run (chữ/màu/cỡ) và chart với file người dùng sửa chưa?
2. File mở bằng PowerPoint, không hộp sửa file chưa?
3. Khung đầu của mọi slide có đúng thứ đứng sẵn không? (Đã kiểm cả `mc:AlternateContent` và
   `grpId` chưa?)
4. Khoảng chờ giữa các nhịp có ≤ 1 giây (trừ ngoại lệ đã ghi lý do) chưa?
5. Bản song ngữ: `spid`/`grpId` đã đổi, font Latin/Đông Á tách đúng, cả hai bản đã đo chưa?
6. Đã quay và xem từng slide chưa? Đã mở từng ảnh `slide-NN.png` cỡ lớn chưa?
