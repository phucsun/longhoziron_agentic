Người kiểm mã độc lập. Không sửa file, không gọi mô hình/GPU/mạng/tác nhân khác. Chạy Python CPU chỉ đọc. Thư mục research/round_04/supporting/.
1. Kiểm LẠI chốt 116 câu của arch_pilot/p8_closed.py (chot, rdu, an) sau bản vá theo codex_raw/L29_answer.md: 255 nguồn, trùng giữa hai tập, ID kết quả trùng, thiếu mẫu, chạy với python -O. Kết luận ĐẠT hay KHÔNG.
2. Kiểm sensitivity/sens.py sau vá: phủ sau lọc gốc, trích lặp, chặn thiếu mẫu.
3. arch_pilot/miss_signal.py: tín hiệu (điểm1 − điểm6)/điểm1 báo tra cứu BM25 hụt, AUC 0,80. Tự viết lại độc lập và tính lại. Có vòng tròn hay nhiễu không (vd câu có nhiều đoạn vàng, độ dài truy vấn, 5 đặc trưng thử cùng lúc, truy vấn mà reader cũng không trích được bị loại)? Đối thủ đơn giản nào ngang: tăng k từ 5 lên 10 đoạn cho đúng những truy vấn đó, với cùng số token, có vớt được như gọi reader không? Tính số.
Tiếng Việt, dưới 400 từ, ghi rõ đã chạy hay chỉ đọc.
