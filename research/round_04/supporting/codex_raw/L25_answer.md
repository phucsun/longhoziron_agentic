## Kết luận phản biện

**Nên chạy P8 sau khi xử lý ba vấn đề dưới đây.** Tôi đồng ý đưa BM25 đoạn thành đối thủ chính. Chưa đủ căn cứ để kết luận phải đổi dữ liệu hoặc giải thích hoàn toàn chênh lệch với L24.

### 1. R5 thực tế có thể trả 10 đoạn — nghiêm trọng

`p8_closed.py:23–25` lấy 5 đoạn mới **cộng thêm** tối đa 5 đoạn cũ thuộc top-5 thô. Trong khi đó `norag.py:7–10` chỉ lấy 5 đoạn mới và `CRITERIA.md:39` mô tả 5 đoạn.

R5 vừa được thêm bằng chứng vừa chịu thêm nhiễu, tốn cửa sổ lead và có thể chạm `context_full` sớm hơn (`p8_closed.py:50`). Chiều sai lệch chưa biết.

**Sửa tối thiểu:** trả đúng `new` như phép thăm dò, giữ k=5 đã khoá. Ghi số đoạn thực trả và tỷ lệ `context_full`.

### 2. Bộ chấm biết đáp án vàng

`p8_closed.py:12–13,51` và `e2.py:36–38` dùng gold để chọn giữa `<answer>` và phần in đậm cuối cùng trong toàn bộ trace. Đây là rò rỉ ở khâu chấm, dù hai bên cùng dùng. Nhánh sinh nhiều suy luận hoặc nhiều đáp án ứng viên có thể hưởng lợi khác nhau.

Ngoài ra, `e2.py:67` lọc alias ngắn khi tính strict, còn `p8_closed.py:51` không lọc.

**Sửa tối thiểu:** giữ nguyên Sub_EM chính đã khoá, bổ sung đối chiếu ghép cặp chỉ dùng `answer(trace)` cho cả hai, thống nhất strict và báo số câu được gold cứu theo nhánh. Nếu quyết định đảo chiều, chưa tuyên bố reader thừa.

### 3. P7 đo độ giữ lại có điều kiện, và sổ có thể ghi quá tay

`p7_supp.py:48–57` chia cho số đoạn vàng **reader toàn phần trích được**. Do đó 96% là tỷ lệ giữ lại, khác mẫu số với 94% của `norag.py:10–14`. Hơn nữa, `p7_supp.py:27,51` dựng sổ từ `raw`, trong khi E2 có thể loại phản hồi chứa Unknown (`e2.py:51–53`). Sổ có thể ghi bằng chứng lead chưa nhận.

**Sửa tối thiểu:** kiểm lại bằng `found` đúng nhánh B1, báo thêm phủ tuyệt đối trên toàn bộ `gp`. Con số 16% cũng lấy mẫu số prefill lạnh (`p7_supp.py:52–55`), chưa chứng minh chi phí cache thực bằng nhau.

### 4. Tiêu chí quyết định và diễn giải

- `CRITERIA.md:39–43` dùng CI gộp để loại cả hai tập. Một tập có thể bù cho tập kia. Giữ quyết định chính đã khoá nhưng giới hạn phát biểu ở hỗn hợp được thử. `p8_closed.py:53–60` còn thiếu kiểm định dấu RA–R5 và kiểm tra đủ 116 ID xác nhận.
- `L24_answer.md:69–91` đo log-loss dự báo từng lượt trên lịch sử đọc hết. P7 đo phủ tích luỹ dưới chọn lọc. **Chưa cô lập nguyên nhân (b).** Phép bổ sung rẻ nhất là so lịch sử đếm chunk và phần dư trên cùng 133 câu, cùng ngân sách, cùng `found`.
- `norag112.py:8–12` nối nhiễu sau kho gốc và phá hoà theo vị trí, ưu tiên đoạn gốc. Xáo trộn cố định trước xếp hạng để kiểm độ bền của 95%.

### Một dạng dữ liệu thử D

**QuALITY — truyện dài với câu hỏi diễn giải động cơ, hành vi nhân vật.** Khớp từ dễ hụt khi câu hỏi diễn đạt lại tình huống mà reader có thể nhận ra trong một đoạn ngắn.

Sàng lọc CPU trên mẫu nhỏ có người đánh dấu đoạn chứng cứ, đo recall@5 BM25 và độ dài cửa sổ chứng cứ tối thiểu. Ưu tiên mẫu có recall thấp nhưng chứng cứ nằm gọn trong một chunk 4K. Sau đó mới kiểm reader nhỏ trên chunk vàng trước khi đầu tư D.