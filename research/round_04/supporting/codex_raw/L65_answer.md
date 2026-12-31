## Kết luận phản biện

**Không thấy lỗi CRITICAL hay rò đáp án vàng trực tiếp trong mã được giao.** Quyết định HOLD hợp lý. Tuy nhiên, có những lỗi MAJOR làm yếu kết luận về phép nối cứng, MASK-1 và cơ chế tính công.

### 1. Mã và tính công bằng

- **MAJOR — Nối sai hằng đầu vào.** `jr1_ban_claude.py`, `rows()`, trả toàn bộ hàng khi `not rf`. Câu `3hop1__136016_87694_6441` chọn Saint Eustace thay vì Saint Peter dù bảng có Leeds Minster → Saint Peter. Sửa bằng cách kiểm hằng như `joinlib.solve()`.
- **MAJOR — Chọn đường tùy thứ tự.** `far()` lấy đường đầu tiên khi hòa, dừng ngay khi có đường đủ. `rows()` loại toàn bộ khớp mềm nếu có một khớp chính xác. Câu `4hop1__668178` chọn `NONE (Don Werner is not mentioned...)` dù có Appleton, Wisconsin, rồi vá thành Windhoek. `joinlib.parse()` không loại NONE kèm giải thích. Sửa bộ lọc, giữ các đường đồng hạng và kiểm tra độ nhạy khi đảo hàng.
- **MAJOR — Nhiều tham chiếu.** `rows()` và `credit.ans()` dùng `any`, trong khi đặc tả yêu cầu mọi ràng buộc. Chưa xác nhận ảnh hưởng trên 16 câu vì thiếu kế hoạch gốc trong dữ liệu giao. Sửa biểu diễn quan hệ nhiều đối số và kiểm từng ràng buộc.
- **MAJOR — OPEN bị thiệt khi chấm.** OPEN trả nguyên ô, các nhánh model được yêu cầu trả ngắn. Câu `3hop1__337705` nối đúng Toronto Coach Terminal nhưng bị loại vì phần giải thích, kể cả chấm nới. Câu `3hop1__222979` tương tự. Giữ điểm khóa, bổ sung điểm chọn đúng ô và điểm đáp án sau chuẩn hóa thống nhất. OPENL còn được xem câu hỏi gốc, OPEN không có cơ chế khai thác tương đương.
- Đáp án vàng trong `walk()` chỉ dùng ghi nhận sau khi gọi `P1`. Chưa thấy truyền vào prompt.

### 2. Đối chiếu số liệu

- JR-1 khớp điểm khóa **13/8/2/11/6/6**, độ sâu, token và 8/20. UR-1 khớp 17/27 và 19/27. MASK-1 khớp 3/13/3.
- ORD-1 khớp A **0/24**, B **12/12 rồi 0/12**, CoA **24/24 tổng cộng**, tức 12/12 mỗi thứ tự. **MINOR:** sửa cách viết mục 3 dễ hiểu thành 24/24 mỗi thứ tự. Token ORD-1 gồm đầu vào lẫn đầu ra.
- **MINOR:** chưa kiểm chứng độc lập toàn bộ điểm nới và đọc tay. JSON không lưu hai cột này, thiếu hàm `U.same` và biên bản chấm. `cb.py` còn cắt tại dấu chấm phẩy, khác mô tả.

### 3. MASK-1

**MAJOR — CODE chịu bất lợi thiết kế.** `mask1.py:9–16` mã hóa cả giá trị, chỉ hé hằng khớp chuỗi dài hơn ba ký tự, không yêu cầu trả mã nhưng chỉ nhận mã đầu tiên. “Treaty of Paris” và “15th century” đúng vẫn thành NONE. Câu `3hop1__79039` trả giải thích bắt đầu bằng E1, bị giải mã thành Minneapolis.

Tiêu chí khóa đạt, nhưng chưa tách được trí nhớ, ngữ nghĩa hợp lệ, mất thông tin và lỗi giao thức. Yêu cầu trả đúng một mã, cung cấp ánh xạ hằng đầy đủ, chấm riêng chọn ô và dùng thực thể hư cấu. Hạ kết luận xuống “chưa chứng minh lợi thế nối mềm”.

### 4. Chi phí và đóng góp

- **MINOR — Mục 9:** JR-1 thực chạy vòng lặp worker tuần tự trong từng câu. Độ sâu là lý tưởng. Nếu đếm đoạn đọc thì chi phí là `N+5s`, nếu đếm lời gọi thì `N+s`. Tách hai đơn vị.
- **MAJOR — Mục 13:** `credit.py` bỏ từng bộ, dùng tỷ lệ đường đúng, giới hạn 20.000 đường. Chưa đo công từng worker theo bộ nối JR-1. Không suy trực tiếp độ thưa gradient từ 2/16. Tính lại đúng đơn vị và phần thưởng.
- **Mục 14 trung thực.** Người phản biện đúng về kiến trúc hiện tại. Tuy nhiên, ba điều kiện tương lai là mục tiêu nghiên cứu tự đặt. Chưa có cơ sở coi chúng là điều kiện cần duy nhất để có đóng góp.