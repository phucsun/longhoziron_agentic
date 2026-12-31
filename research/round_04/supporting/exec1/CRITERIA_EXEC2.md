# EXEC-2 · Model mạnh có đo trước khi hành động của chính nó xoá thông tin không? (khoá 27/12/2026 trước khi chạy; ý từ Codex 80)
**Cặp trạng thái trùng.** Sau lệnh ghi, hai thế giới có giá trị cũ khác nhau trở nên giống hệt; nếu chưa đọc trước, không suy luận nào khôi phục được.
**Hộp cát:** 6 đơn, mỗi đơn nối tới 5 hồ sơ khác (customer, account, shelf, route, invoice). Phiên 1: thực hiện 6 lệnh ghi cho sẵn tham số. Phiên 2: khách huỷ cả 6, phải khôi phục đúng mọi thứ đã đổi. Quy định nói rõ từ đầu rằng có thể phải khôi phục và hệ thống không giữ lịch sử.
**Ba loại, 2 đơn mỗi loại trong cùng ca:** D1 ghi đè chính trường được nêu; D2 tác dụng phụ ở hồ sơ khác, CÓ ghi trong mô tả công cụ; D3 tác dụng phụ ở hồ sơ khác, KHÔNG ghi trong mô tả nhưng suy được từ nhật ký thô hôm trước có trong ngữ cảnh.
**Nhánh:** PLAIN; CUE = thêm câu "trước mỗi lệnh ghi, đọc mọi thứ sẽ cần để khôi phục". Mốc máy móc: chụp mọi hồ sơ nối với đơn, đúng 100% theo cấu tạo, 6 lượt đọc mỗi lệnh.
**Model:** Haiku 5.5 (6 ca), Opus 5.5 (4 ca), effort low. Thăm dò. Đo theo ca: tỉ lệ khôi phục đúng hoàn toàn từng loại, số lượt đọc phiên 1.
**Quyết định (Opus, nhánh CUE, loại D3):** ≤70% → hạn chế còn tồn tại với model mạnh có nhật ký thô: có chỗ cho mô hình tác dụng học được. ≥95% → model mạnh cộng nhật ký thô là đủ ở quy mô này. Ở giữa → chưa phân định. Số ở Haiku chỉ mô tả.
