# EXEC-3 · Khi lượt đọc có hạn, model mạnh có suy ra đúng thứ cần đo từ nhật ký thô không? (khoá 27/12/2026 trước khi chạy, sau khi thấy EXEC-2)
Như EXEC-2, nhánh CUE, thêm giới hạn 12 lượt `get` trong ngày (tối thiểu đủ là 10: D1 cần 1, D2 và D3 cần 2 mỗi đơn vì mã hồ sơ nối nằm trong đơn).
**Nhật ký:** SẠCH = như EXEC-2 (đọc trước và sau quanh từng lệnh, 2 lần quan sát tác dụng ẩn). TRỘN = 8 đơn, mỗi đơn 1–2 lệnh ngẫu nhiên chạy cùng một lô giữa hai lần đọc, cộng 6 hồ sơ bị việc khác đổi ngẫu nhiên cùng lúc; tác dụng ẩn vẫn xác định được vì xuất hiện ở mọi lệnh change_carrier. KHÔNG = nhật ký không có lần nào dùng change_carrier (đối chứng: không thể suy ra).
**Model:** Opus 5.5 (4 ca mỗi ô), Haiku 5.5 (4 ca mỗi ô).
**Quyết định (Opus, D3):** SẠCH và TRỘN đều ≥ 7/8 → model mạnh cộng nhật ký thô đủ để chọn phép đo; chỉ còn chỗ ở trường hợp chưa từng quan sát hoặc nhật ký vượt ngữ cảnh. TRỘN ≤ 4/8 → có chỗ cho bộ ước lượng tác dụng học từ chuyển trạng thái. Còn lại → chưa phân định. Kiểm hợp lệ: KHÔNG phải ≤ 4/8 (nếu cao hơn, model đoán đúng nhờ may hoặc rò rỉ).

## Kết quả kiểm hợp lệ (27/12/2026): INVALID
Ô KHÔNG của Opus đạt 6/8 > 4/8. Nguyên nhân: đơn không được thực hiện vẫn tính là "khôi phục đúng". Giữ nguyên dữ liệu; không dùng số D3 của EXEC-3 để quyết định. Thay bằng EXEC-4.
