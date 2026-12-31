# EXEC-12 · Factorial, độ phức tạp cơ chế, cơ chế đổi giữa chừng, và xác nhận chứng chỉ biên (khoá 27/12/2026 trước khi chạy)
Opus 5.5. Ghi đủ: token vào/ra/suy nghĩ/cache, số lượt, số chương trình hỏng, thời gian gọi model, thời gian chạy chương trình, chi phí quy đổi do CLI báo.
**F. Factorial bổ sung** (cơ chế gốc): DIRECT low ở N = 240, 480 (hạt 800–804); PROG_H ở N = 60 (hạt 700–707). Ghép với ô đã có thành 2×2 {DIRECT, PROG} × {low, high} ở N = 60, 240, 480.
**C. Độ phức tạp**, N cố định 240: cơ chế L3 (ngưỡng, mức, trần khác nhau theo nhóm hàng, hai bậc; khoảng gấp 3 số điều kiện). Nhánh DIRECT_H, PROG_H; hạt 820–824.
**D. Cơ chế đổi giữa chừng**, N = 240: cơ chế gốc, nhưng từ một sự kiện ngẫu nhiên sau lệnh agent, mức chiết khấu và ngưỡng xả hàng đổi, không báo trước. Nhánh DIRECT_H, PROG_H; hạt 840–844.
**Dự đoán khoá:**
- H-cơ-chế: chi phí của cách chương trình theo độ phức tạp cơ chế, không theo N. Được ủng hộ nếu token ra PROG_H (L3)/(L1) ≥ 1,5 trong khi (N=480)/(N=240) ≤ 1,3 (đã thấy 1,23). Nếu tỉ lệ L3/L1 < 1,2 → giả thuyết không được ủng hộ.
- Đối thuyết "DIRECT tốn hơn chỉ vì phải in nhiều sửa đổi": ước lượng token phần đáp án (JSON) và so với tổng.
- D: báo số ca đúng; nếu PROG_H ≤ 2/5 mà DIRECT_H ≥ 4/5 → cách chương trình hỏng khi cơ chế đổi.
**X. Xác nhận chứng chỉ biên** (không gọi model): mọi chương trình khớp lịch sử của C và D (PROG_H), mang sang 30 vết mới 60 sự kiện cùng cơ chế (D: vết mới cũng có đổi tại sự kiện cùng số thứ tự).
- Đạt nếu: trong các lần KHÔNG cờ, sai ≤ 2%; VÀ ≥ 95% lần sai bị cờ; VÀ có ≥ 50 lần không cờ, ≥ 20 lần sai. Thiếu số lượng → chưa phân định.
- Báo tỉ lệ cờ thừa. Lần sai không cờ phải đọc từng ca: thiếu luật (ngoài lớp giả thuyết) hay lỗi cài.
