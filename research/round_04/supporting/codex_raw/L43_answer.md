**Kết luận: REFORMULATE hợp lý, nhưng REJECT hẹp là quá sớm.** Không thấy lỗi số học lớn. Có hai chỗ trích chọn lọc làm lệch chẩn đoán.

### 1. F, I — Chưa đủ điều kiện loại belief

Tiêu chí khóa yêu cầu **cả C1a và C1b** đều không có lợi đáng kể. C1b chưa kết luận. C6 cũng chưa kết luận. Riêng C1a đủ để bác lợi ích đáng kể của biến thể Bayes đã kiểm.

**Sửa:** HOLD belief vị trí, giảm ưu tiên ở 14K vì gần trần. Ngưỡng mở lại 1,3 là quyết định mới, cần ghi rõ và giữ nguyên quy tắc P7 đã khóa ở 1,1.

### 2. E — Trích chọn lọc oracle

−1,7% và −2,7% là **oracle có sàn 0,6**, tốt nhất trong ba mức sàn. Oracle không sàn thực tế là **+59,0% [36,0; 102,8]** và **+16,0% [−10,5; 49,8]**.

**Sửa:** báo cả hai. Chỉ kết luận biết mục tiêu đổi chưa đủ cứu bộ lọc này. “Nhu cầu” cũng chỉ là đoạn vàng còn thiếu có hạng BM25 tốt nhất.

### 3. C — Chưa xác định tín hiệu nằm ở đâu

C5' kiểm thông tin tăng thêm của im lặng trong mẫu còn thiếu, với biến kiểm soát khác phép đo lịch sử tổng thể. Không suy ra tín hiệu chỉ thuộc việc dừng. Bị bỏ qua là chi phí của chính mô hình lịch sử có cổng **+18,1% rồi −12,7%**, cả hai khoảng chứa 0.

**Sửa:** gọi “đã đủ chưa” là giả thuyết. Bổ sung đối chứng số vòng và độ giống trên tập xác nhận. Chưa kiểm chứng được −0,030, vòng 8–14 và oracle 2,2% từ các tệp yêu cầu.

### 4. Mã và bản sửa G

- `orc.py` khớp chéo trên chính tập xác nhận, khác giao thức `filt.py`, và dùng nền xác suất khác M0. Chạy lại cùng tập khớp và nền để cô lập hiệu ứng oracle.
- `ladder2.py` không thấy lỗi đổi kết luận chính. Tuy nhiên điểm được lấy mẫu mới kể cả khi câu chữ giữ nguyên. Nêu rõ giả định này.
- G nhắm đúng dư địa dừng. Nhưng `u` đã là xác suất trúng vô điều kiện, nhân `m` dễ tính trùng. Khớp `u` có điều kiện còn thiếu. Mức 5–12% hợp lý để đặt cược, chưa có căn cứ dự báo. Khoảng chứa 0 nên là HOLD.

**Không thấy lỗi** ở phán quyết từng hàng B, số liệu D, bảng giả lập và `accum`. C4 thăm dò cần sửa “0,70 chunk” thành “tỉ lệ 0,70”, tức 1,40 chunk/vòng.