# 6. Chuyển động trong slide

## Câu hỏi duy nhất

Mỗi chuyển động phải trả lời được câu: **"Ngay lúc này người xem nên nhìn vào đâu?"** Không trả lời
được thì không cần chuyển động. Một slide đứng yên mà rõ ràng tốt hơn một slide chuyển động mà rối.

## Chọn mức chuyển động theo phòng

Cùng một slide, mức chuyển động đúng thay đổi theo nơi nói. Hỏi ba điều trước
khi chọn: người xem cách màn hình bao xa, họ đến để hiểu bài hay để xem trình
diễn, và slide này có người nói đứng cạnh hay không.

| Phòng | Mức vừa | Ghi chú |
|---|---|---|
| Lớp học, seminar | fade/rise; 1 Morph có vật tiếp nối (bìa → nội dung, hoặc chỗ ngoặt) | Người xem đến để hiểu bài. Ít mà rõ là đủ. |
| Bảo vệ luận văn, họp nội bộ | như trên, thêm 1–2 Morph có vật tiếp nối thật | Mạch lập luận quan trọng hơn kỹ thuật. |
| Hội nghị, sân khấu lớn | 2–4 Morph, nhịp chậm và biên độ lớn hơn | Ở xa, cú nhích nhỏ không ai thấy; đừng bù bằng nhiều hiệu ứng. |
| Gửi để đọc một mình | gần như tĩnh | Không có người nói; slide phải tự đứng. |

**Đơn giản không phải là lỗi, gượng gạo mới là lỗi.** Một bộ 5 slide với một
Morph và vài cú fade có thể đạt 7/10 nếu vừa với lớp học. Một bộ 14 slide với
bốn Morph "ngữ nghĩa" có thể chỉ 6/10 nếu cú cắt khiến người xem phải giải mã
và bố cục hai đầu chưa đứng được. Đừng thêm hiệu ứng để chứng minh công phu;
hãy làm cho cú cắt trở nên hiển nhiên.

## Luật

1. **Slide mở ra phải đọc được ngay.** Tiêu đề, khung, trục biểu đồ, ảnh nền đều có mặt từ đầu. Chỉ
   những thứ người nói **sắp nói tới** mới chờ lần bấm. Vật không có hiệu ứng vào, vật trong
   `mc:AlternateContent`, và hai hiệu ứng nguyên hình dùng chung `grpId` đều hiện sẵn từ khung đầu —
   kiểm ba trường hợp này ở guide 15, mục 3.
2. **Một lần bấm là một ý người nói nói ra.** Không chia một câu thành ba lần bấm. Không bắt bấm sáu
   lần ở slide bìa: bìa không có lần bấm nào.
3. **Mỗi lúc chỉ một thứ chuyển động.** Những thứ cùng nhóm thì xuất hiện cùng một lần bấm, cách nhau
   0,1–0,15 giây (công cụ tự làm khi bạn liệt kê chúng chung một lần bấm).
4. **Một hướng.** Mọi thứ vào theo chiều đọc, từ trái sang phải và từ trên xuống. Đừng cho mỗi thứ
   bay vào từ một phía.
5. **Ít kiểu hiệu ứng.** Cả bộ chỉ dùng:
   - **fade** (hiện dần): mặc định cho hầu hết mọi thứ;
   - **rise** (hiện và nhích lên nhẹ): cho chữ, thẻ, ý mới;
   - **wipe** (quét từ trái sang phải): cho những thứ có hướng, như mũi tên, thanh, trục thời gian,
     đường nối;
   - **zoom** (phóng nhẹ): hiếm, chỉ cho một con số hay một biểu tượng là điểm nhấn.

   Cấm dùng cho nội dung: bay vòng, nảy, xoay, lắc (Teeter), chữ bay từng ký tự, "boomerang".
6. **Thời lượng.** Xuất hiện 0,4–0,6 giây. Di chuyển 0,6–1,2 giây. Morph 1,2–1,6 giây. Dưới 0,25
   giây thì giật, xuất hiện quá 1 giây thì lê thê.

## Chuyển động theo ý nghĩa

Chọn chuyển động từ **động từ** của câu đang nói, không từ danh sách hiệu ứng:

| Người nói đang… | Chuyển động |
|---|---|
| so sánh hai thứ | Hai bên hiện cùng một lần bấm. Lần bấm sau mới làm bên được chọn nổi bật (hoặc làm nhạt bên kia bằng một Morph sang slide kế tiếp). |
| đi qua một quy trình | Từng bước hiện theo chiều đọc; mũi tên dùng wipe theo hướng của nó. |
| cho xem số liệu tăng hay giảm | Trục và khung có sẵn; cột hoặc đường hiện bằng wipe từ trục. Kết luận hiện ở lần bấm sau. |
| tìm nguyên nhân | Xương cá: các nhánh hiện lần lượt; nguyên nhân gốc hiện cuối cùng, bằng màu nhấn. |
| nói trước và sau | Giữ nguyên khung, đổi trạng thái bằng Morph sang slide kế tiếp (mục 7). |
| phóng vào chi tiết | Morph sang một slide mà phần đó được phóng to (mục 7). |
| đưa ra kết luận | Câu kết luận hiện sau cùng, một mình. |

## Bốn câu hỏi để biết một cú cắt là gượng

1. **Bỏ chuyển động đi, hai slide có còn đứng được như hai poster không?**
   Không thì sửa bố cục trước. Morph không che được một bố cục yếu; nó chỉ làm
   bố cục yếu chuyển động.
2. **Có một vật nhìn thấy được đi tiếp từ A sang B không?** Nếu phải chỉ tay
   hoặc giải thích mới thấy, đó là hai vật đổi chỗ, không phải một vật biến đổi.
3. **Không nghe lời nói, cú cắt có tự giải thích không?** Nếu cần một câu chú
   thích mới hiểu, cú cắt đang gượng.
4. **Ở khoảng cách 3 m và trong phòng sáng, cú cắt có còn rõ không?** Nếu chỉ
   đẹp trên màn hình 27 inch, bỏ.

Bảng động từ đầy đủ cho bài nói có kịch bản: `docs/SCRIPT_TRACK.md` và skill `script-writer`.

## Ảnh và slide đứng lâu

Một ảnh lớn đứng lâu (khoảng 20 giây trở lên) có thể phóng chậm 3–6% trong suốt thời gian slide được
nói. Mắt thấy "sống" mà không bị phân tâm. Chỉ dùng cho **một** ảnh, không cho chữ.

`pptx_tools.py` chưa ghi được kiểu này. Muốn dùng thì ghi bằng công thức `ken-burns` của
`motion_director.py`, hoặc bỏ qua.

## Ghi chuyển động vào file

Dùng `pptx_tools.py motion` với một kế hoạch liệt kê lần bấm theo **tên vật thể** (mục 9). Sau khi
ghi, chạy `pptx_tools.py watch` và nhìn dải ảnh của từng slide có chuyển động (mục 8): lúc mở slide
còn lại những gì, mỗi lần bấm đưa mắt tới đâu, giữa cú Morph có gì đè lên nhau không.

`pptx_tools` hiện chỉ ghi **entrance** (hiện ra), không ghi dim/exit. Vì vậy deck dựng bằng nó sẽ bị
critic cảnh báo `NAR-LIFECYCLE`; đó là giới hạn đã biết của đồ nghề, không phải lỗi slide. Đừng thêm
hiệu ứng rời rạc chỉ để tắt cảnh báo. Trưởng nhóm đã quyết (T093): đồ nghề giữ chỉ ghi entrance, vì
bài nói thường ngày hiếm khi cần làm mờ hay cho vật biến mất; với deck dựng bằng `pptx_tools`, đọc
cảnh báo này như một lời nhắc, không phải lỗi.
