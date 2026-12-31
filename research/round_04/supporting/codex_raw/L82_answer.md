**Khuyến nghị giữ HOLD.** Chưa đủ bằng chứng để đi tiếp với kiến trúc, cũng chưa đủ để bác toàn bộ hướng nghiên cứu. Có sáu điểm cần sửa.

1. **D, I — Sai số đếm.** `kiem_L81.txt` cho Opus 95/95 và Haiku 78/78, tổng **173/173**, không phải 137/137. Mã chỉ kiểm công cụ và giá trị của lệnh đầu, chưa kiểm trạng thái cuối phiên một. Sửa cả số và phạm vi kết luận. Các tỷ lệ và khoảng bootstrap khác ở D, I khớp kết quả được giao.

2. **C, I — Mệnh đề và ví dụ chưa khớp.** Hai ví dụ cho chênh lệch −10 và +10, chưa minh họa hai thế giới cùng quan sát. Dùng `(τ,d)=(20,−20)` và `(−20,20)`, cùng chênh lệch 0. Nêu rõ lớp môi trường cho phép cả hai và luật buộc chọn giữ/bỏ. Bổ sung phản ví dụ bước đọc của Bổ đề 3.1 mà I nói đã đưa vào C. EXEC-5 chấm dấu tác dụng toàn hệ thống, chưa chứng minh vi phạm bảo đảm gốc.

3. **F — Bảo đảm đúng có điều kiện nhưng dễ bị hiểu quá rộng.** Chỉ chặn xác suất giữ khi **tác dụng kỳ vọng** dương, không chặn xác suất thiệt hại thực tế. Kiểm định mức α từng bước chưa đủ cho bảo đảm đồng thời. Cần quy định `M=∅` thì dừng an toàn. Đổi “luôn chứa cả hai dấu” thành “có thể chứa cả hai dấu”.

4. **D, J — “Từ chối là hợp lý” chưa được chứng minh.** Nhật ký RAW-H hạt 13 xác nhận lý do thận trọng, nhưng `exec4.py` tính mọi lệnh chưa làm là từ chối. Chưa có hàm mất mát để kết luận quyết định tối ưu. HINT vừa cung cấp thông tin vừa chỉ chiến lược, nên 100% so với 47% chưa tách được hai tác dụng. Sửa thành “phù hợp với cách diễn giải thận trọng; chưa xác định nguyên nhân”. Bỏ kết luận bắt buộc phải tạo thêm quan sát.

5. **H — Chưa phân định được nhu cầu kiến trúc.** Oracle biết phương trình hoặc nhãn có thể đạt 95% dù agent không thể nhận dạng từ dữ liệu được phép. Oracle thất bại cũng chưa chứng minh bất khả thi. Cần khóa quyền quan sát, cách chấm thiệt hại và lượt đọc, số ca, đối chứng thích nghi có sẵn và bộ sinh chưa thấy. Chỉ dùng ngưỡng để quyết định thử nguyên mẫu. Điều kiện về `M(h)` phải chuyển sang sau khi có nguyên mẫu.

6. **Mở đầu, J — Nói quá bằng chứng.** EXEC-4 chưa có đối chứng rẻ không đặc quyền đạt cao. EXEC-6 theo tiêu chí đã khóa là **chưa phân định**. Sửa “mọi môi trường ... đã lấp được” thành “chưa chứng minh được lợi thế của cơ chế đề xuất”. EXEC-1–3 ngoài phạm vi tài liệu được giao nên chưa thể xác nhận các kết luận tương ứng.