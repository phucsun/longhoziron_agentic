**1. `an()` — còn một lỗ hổng kiểm mẫu.** Chạy dữ liệu giả, rút danh sách nguồn xuống 255 câu, nhận `R5 thiếu 0 / 115 câu xác nhận => đủ mẫu`. Hàm chưa bắt buộc đúng 116 ID duy nhất. Với nguồn hiện tại đủ 256 câu, kiểm thử thiếu 6 câu đã đạt. Ghép cặp, chiều chênh, CI bootstrap và dấu hai phía đều đúng trong ca kiểm. Kết quả R5 − B1 là −10,3 [−15,5; −5,2], RA − R5 thắng 12, thua 0, p = 0,0005.

**2. Ba đột biến L27 — đã chạy thật.** Bản gốc qua 11/11 test liên quan, gồm `CheDoP7`.

| Đột biến | Số test bắt |
|---|---:|
| R5 lấy 4 thay 5 | 3 |
| RA đổi 0,7 thành 0,9 | 1 |
| `play` bỏ cập nhật `seen` | 1 |

**3. `trace_check.py` — có kiểm tra yếu.** Tìm chuỗi `ground_truth` không phát hiện đáp án vàng bị chèn trực tiếp. Kiểm finding bỏ qua truy vấn cuối, kể cả khi lead còn lượt trả lời, và chấp nhận finding xuất hiện ở bất kỳ prompt lead nào. Đây là kết quả đọc mã.

**4. Kết luận:** Chưa thấy CRITICAL/MAJOR chặn P4→P8 tự chạy trên dữ liệu hiện tại. Cần khóa đúng 116 ID trước khi tự động phán quyết.

Toàn bộ chạy Python CPU, dữ liệu giả trong RAM, không ghi file, gọi mạng, mô hình hay tác nhân khác.