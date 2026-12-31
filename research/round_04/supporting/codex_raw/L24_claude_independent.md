# Claude, phân tích độc lập về lợi ích biên (viết TRƯỚC khi đọc L24_answer.md)

1. **Tỉ số U/C chỉ đúng có điều kiện.** Chọn tham lam theo U/C có bảo đảm khi f đơn điệu, submodular, chi phí cộng tính (và phải so thêm với phần tử đơn lẻ tốt nhất). Đa bước vi phạm submodular: đoạn bắc cầu một mình có lợi ích gần 0, có đoạn kia mới có giá trị (bổ trợ). Chi phí cũng không cộng tính: chunk đã cache rẻ, và khi chạy song song thì latency là max chứ không phải tổng.
2. **Dấu hiệu thay thế khả thi:** tách U thành P(chunk còn đoạn CHƯA gửi khớp nhu cầu hiện tại | q, s) x giá trị. Phần đầu đo được rẻ (BM25 phần dư). Phần sau chưa đo được.
3. **"Đọc lại" gồm hai việc khác nhau.** (a) Lấy đoạn chưa thấy: cần reader. (b) Hỏi lại đoạn đã thấy bằng nhu cầu mới: không cần đọc lại chunk, chỉ cần nguồn nguyên văn trong sổ. 12 lượt đọc lại lần đầu mang chuỗi đáp án thuộc loại (b). Phạt trùng lặp thuần sẽ làm mất loại này.
4. **Im lặng không phải bằng chứng vắng mặt**: im lặng phụ thuộc truy vấn; chỉ hạ ưu tiên cho truy vấn giống, không loại chunk.
5. **Quy tắc dừng quan trọng hơn thứ hạng** ở tài liệu dài: BM25 theo câu gốc giữ 83% đoạn, đủ mọi đoạn 63% → phần đuôi là nơi mất đa bước. Cần mở rộng có điều kiện, không phải K cố định.
6. **Dự đoán bác bỏ:** nếu residual BM25 với K cố định ngang mọi biến thể có mở rộng thích nghi ở cùng số token, không có đóng góp thuật toán.
