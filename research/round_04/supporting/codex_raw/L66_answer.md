## Kết luận phản biện

**Không thấy CRITICAL. HOLD hợp lý.** Các lỗi L65 phần lớn đã sửa, nhưng còn ba vấn đề MAJOR làm yếu diễn giải kết quả.

### 1. Kiểm tra sửa lỗi

- **Đã sửa:** `jr1b.py` kiểm hằng đầu, lọc NONE, giữ các đường cạnh tranh, phân xử hòa tất định. Cả 16 câu bất biến qua ba thứ tự hàng. Toronto Coach Terminal được chấm đúng. Công tính lại bằng cách bỏ từng worker, dùng phần thưởng nhị phân.
- **MINOR:** `far()` vẫn cắt 20.000 đường trước khi xếp hạng nên chưa bảo đảm bất biến tổng quát. `step()` chỉ thử tham chiếu khớp đầu tiên làm chủ thể. Không ảnh hưởng phần nhiều tham chiếu trong mẫu này vì có 0 câu loại đó.
- **MAJOR — Khớp mềm nhận sai thực thể.** `ur1.same()` nhận tập từ con. Câu `3hop1__21282` coi Germany đúng với East Germany, rồi nối sang Women's football in East Germany. Điểm đáp án cuối vẫn đúng nhưng đường suy luận và thống kê đọc lại bị thổi phồng. Dùng khớp chính xác hoặc danh sách bí danh xác nhận riêng.
- **MAJOR — MASK-1b chưa chấm đúng giao thức.** `mask1b.py` lấy mã cuối dù trả nhiều mã, cho phép chọn ngoài chặng cuối. `3hop1__79039` được tính đúng dù `một mã=False`. Nếu bắt buộc đúng một mã, CODE còn **9/16**, tên thật 10/16. Giới hạn mã hợp lệ vào chặng cuối và báo riêng lỗi giao thức.

### 2. Đối chiếu số

JR-1 khớp điểm khóa **13/8/2/11/12/11**, điểm nới **14/11/2/12/12/11**, độ sâu, token, 9/23, 15/23, 13/23 và công 2/16. MASK và LASTROW khớp số in. **MINOR:** `cb.py` dùng luật khác `jr1b.cl()` và thiếu kết quả chạy để xác nhận 2/16, 5/16.

### 3. Độ vững kết luận

**MAJOR — Nói quá về lối tắt.** `lastrow_claude.txt` có 8 câu chỉ một giá trị cuối nhưng chỉ **6/8 đúng**. Luật hậu tố đạt 9,4/16 vẫn sử dụng phép nối. Chưa loại trừ suy luận mềm. Sửa thành “mẫu này chưa phân biệt tốt năng lực nối”.

**Bỏ tín hiệu hai phía đúng tiêu chí khóa**, vì 11 < 12. Hai nhánh chỉ khác điểm cuối ở câu Appleton. Chưa đủ kết luận tín hiệu vô ích nói chung.

### 4. Một bộ thử đề xuất

Tạo 24 câu, mỗi câu gồm ba quan hệ song ánh ngẫu nhiên giữa bốn lớp, mỗi lớp tám thực thể hư cấu. Tách các quan hệ sang ba worker, đảo hàng độc lập. Mọi đáp án cuối đều có đường ngược đủ ba chặng. Chỉ hằng đầu phân biệt đường đúng. Cân bằng đáp án, chấm cả đường và đáp án. Đoán cuối đạt kỳ vọng 1/8.