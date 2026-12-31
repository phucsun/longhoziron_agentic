**Kết luận: HOLD với B, REVISE với P-1 vẫn hợp lý.** Bản sửa đã xử lý đúng lỗi chính của H0, nhưng P-1 còn lỗi logic ảnh hưởng trực tiếp đến tính khả thi.

### 1. H0 và hai cận

Chưa thấy lỗi toán học với điều kiện mốc \(a_0\) được chốt độc lập, ước lượng từng nhánh không chệch và seed đánh giá độc lập với seed chọn nhánh. Jensen cho cận trên, còn nhánh được chọn không thể vượt xác suất đúng tối đa theo câu nên có cận dưới về kỳ vọng.

Hai lưu ý:

- \(H_0=H+(\max_a E[p_{ia}]-E[p_{ia_0}])\). H0 dương vẫn có thể hoàn toàn do mốc chọn kém, ngay cả khi không có bổ trợ.
- `headroom_fix.py` đúng cho S=2,4. S=1 in `cf=0` dù không thể chọn chéo. Với S lẻ ≥3, chia cả hai fold cho `h` gây sai chuẩn hóa.

### 2. P-1 còn bốn lỗi

- **Vòng tròn thông tin:** muốn chọn thuộc tính chia đều nhất phải biết giá trị thuộc tính của từng ứng viên trước khi hỏi. Chưa có cơ chế thu được chúng và tính chi phí.
- `H_q` chỉ chứa chủ thể, nên bỏ sót hai giả thuyết cùng chủ thể nhưng khác giá trị. Ngược lại, câu so sánh hai người có thể kích hoạt loại nhầm một người cần giữ.
- Chưa cập nhật rõ `L` sau khi hỏi hoặc loại giả thuyết. `C_q` có thể đưa ứng viên đã loại trở lại.
- Hai truy vấn không thêm cặp mới vẫn có thể bổ sung quan hệ hoặc nguồn xác nhận quyết định.

**Hại câu vốn đúng:** ứng viên nhiễu trùng tên kích hoạt hỏi thêm, kết quả sai loại ứng viên đúng hoặc tiêu hết ngân sách suy luận. P6 cần đếm cả chiều B1f đúng → P-1 sai.

### 3. Prior work phản biện kín

Gần nhất tôi xác minh được là [CAmbigNQ, Findings EMNLP 2023](https://aclanthology.org/2023.findings-emnlp.772/), kết hợp đoạn liên quan, nhiều đáp án và câu hỏi phân biệt ý định người dùng. [EMNLP 2021](https://aclanthology.org/2021.emnlp-main.44.pdf) đã chọn câu hỏi theo information gain trong tìm kiếm hình ảnh.

Phần còn đáng kiểm chứng là duy trì giả thuyết gắn nguồn xuyên bước và **hỏi lại chính tài liệu** để phân biệt dưới ngân sách cố định. Chưa đủ căn cứ nhận mới.

### 4. Nói quá

MuSiQue đạt 0,38 chưa xác định được lead là nút thắt. Gọi chi phí P-1 “rất thấp” cũng quá sớm khi chưa giải quyết vòng tròn thông tin.