**Còn một lỗi có thể đổi kết luận từ 4 sang 3.**

Đã chạy thật `test_p9.py` bằng Python CPU, kết quả **ĐẠT**, 58 câu.

- ✅ Hết rò độ dài theo số từ, cả 58 đoạn vàng đều đúng 100 từ.
- ✅ Chấm `answer` nguyên từ, loại khớp chuỗi con và trường hợp chỉ đúng `evidence`.
- ✅ Gộp đúng 5 cặp khuôn.
- ✅ Kiểm tra độc lập xác nhận `tra` đọc đúng top-20 BM25 của câu hỏi + từ mở rộng.
- ✅ Tiêu chí 1–4 loại trừ nhau khi xét đúng thứ tự quy định.

**Lỗi còn lại:** `an()` kiểm tra dấu bằng `> 0`, nên gộp số 0 với số âm.

Đã tái hiện bằng dữ liệu giả lập 58 câu, đúng kích thước 5 nhóm. Đọc 72%, tra 50%, bỏ một nhóm cho hiệu đúng bằng 0, nhưng chương trình báo dấu ổn định `True`. Đúng ra phải thuộc tiêu chí 4.

Không sửa file, không gọi mô hình/GPU/mạng/tác nhân khác.