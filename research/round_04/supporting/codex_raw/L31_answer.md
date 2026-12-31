**Kết luận trước chạy: cần sửa P9 trước khi dùng để quyết định REJECT.** Thiết kế hiện tại có thể đảo kết luận theo cả hai hướng.

Đã đọc đủ 6 file, chạy Python CPU chỉ đọc trên 58 câu với mô hình giả tự tạo. Không sửa file, gọi mô hình thật, GPU, mạng hay tác nhân khác.

### 1. Kiểm mã

| Mô hình giả | Mở rộng top-20 | Reader |
|---|---:|---:|
| Mở rộng bằng kim, reader Unknown | 58/58 | 0/58 |
| Mở rộng vô ích, reader đúng | 0/58 | 58/58 |
| Mở rộng vô ích, reader trả lời sai nhưng trích đúng kim | 0/58 | **58/58** |

- `hit()` chấp nhận tên trong evidence dù answer sai. Tách điểm trích dẫn và trả lời, khớp tên nguyên từ. Không thấy tên trùng ở đoạn khác trong 58 mẫu.
- `test_p9.py` chọn kim đầu tiên theo câu hỏi, sai kim ở 34/58 mẫu vì chỉ có 24 câu hỏi phân biệt. Dùng closure theo từng `x`, assert cả hai chiều.
- **Rò nhãn nghiêm trọng:** cả 58/58 kho có đúng một đoạn dài hơn 100 từ, chính là đoạn vàng. Chèn trước khi chia đoạn.

### 2. Công bằng

Reader biết vị trí kim, tra cứu tìm toàn kho. Reader thắng chỉ chứng minh tiềm năng khi biết vị trí. `nhieu` chưa tham gia quyết định. Ngược lại, tìm thấy đoạn chưa bảo đảm trả lời đúng. Bỏ suy luận REJECT trực tiếp, so cùng đầu ra và ngân sách token.

### 3. Khả năng phân xử

10 khuôn thực chất gồm 5 cặp thuận/nghịch. Bootstrap riêng từng khuôn dễ đánh giá thấp bất định. Gộp cặp, kiểm bỏ từng cặp, tính khoảng tin cậy cho `mở rộng − 0,8 × reader`. Chưa kết luận nếu dấu không ổn định. Ưu tiên nhánh reader <50% để tránh tiêu chí chồng lấn.

### 4. Đối thủ rẻ

Thêm BM25 chỉ dùng từ mở rộng, hợp nhất thứ hạng RRF giữa gốc và mở rộng, cùng top-20. `min(r0,r1)` hiện có thể tiêu tới 40 đoạn.