Bạn là cộng tác viên độc lập. Không sửa file, không gọi tác nhân khác, không gọi server Ollama.
Bối cảnh: agent hỏi đáp nhiều bước trên tài liệu dài (kho đoạn văn). Mỗi bước có truy vấn q và trạng thái s (đoạn đã lấy, điểm tìm kiếm, phản hồi rỗng...). Khi tra cứu hụt có các hành động phục hồi: lấy sâu hơn (top-20/50), mở rộng từ khoá bằng LLM (1 lượt gọi ngắn), viết lại truy vấn, tra dense, tra lai, LLM đọc có chọn chunk, LLM đọc hết. Chi phí LLM rất khác nhau; BM25/dense gần như miễn phí so với token LLM.
Giả thuyết cần phản biện: "hành động phục hồi tối ưu phụ thuộc cơ chế gây hụt; agent nên chẩn đoán vì sao hụt rồi chọn hành động dưới ngân sách".
Nhiệm vụ (tự giải, có toán):
1. Phân biệt phát hiện hụt, chẩn đoán, chọn hành động. Nêu điều kiện CẦN VÀ ĐỦ (hoặc cần) để chẩn đoán tường minh có giá trị hơn (a) dây chuyền cố định tốt nhất, (b) chính sách chọn hành động trực tiếp từ trạng thái quan sát. Cho phản ví dụ khi chẩn đoán vô ích dù loại lỗi khác nhau thật.
2. Loại lỗi nào quan sát được TRƯỚC can thiệp, loại nào chỉ biết SAU, dùng tín hiệu gì không cần đáp án vàng.
3. Thiết kế phép thử rẻ nhất (model 4B chạy máy cá nhân, vài trăm truy vấn, có đoạn vàng để CHẤM chứ không để chọn) phân biệt: một hành động luôn trội; bổ trợ thật; khác biệt do ngẫu nhiên; khác biệt do nhiều compute hơn. Nêu ước lượng (chống lệch của oracle), đối chứng, cỡ mẫu và ngưỡng dừng.
4. Nếu có tín hiệu: đề xuất MỘT thuật toán cụ thể (trạng thái, giá trị hành động, bất định, chi phí, quy tắc dừng, cập nhật), nói rõ phần nào là đóng góp, phần nào kế thừa (vd Pandora/Weitzman, value of information, algorithm selection, learning to defer, CRAG, Self-Route, Adaptive-RAG).
5. Điều gì khiến ta nên bỏ hướng này?
Trả lời tiếng Việt, gọn, cụ thể. Đánh dấu điều dựa trên trí nhớ, chưa kiểm nguồn.
