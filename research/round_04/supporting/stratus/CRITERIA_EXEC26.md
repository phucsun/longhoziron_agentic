# EXEC-26 · Quyết định theo hành động khi cơ chế chưa xác định (khoá 27/12/2026, TRƯỚC khi sinh chương trình)
**Phát triển (đã nhìn):** EXEC-15, 17, 23 và ep26_dev (120 ca, 24 cơ chế). **Xác nhận:** 12 cơ chế mới, hạt 1400–1411, cùng bộ sinh luật exec15.rules (nên chỉ xác nhận TRONG họ luật này), mỗi cơ chế một chương trình Opus 5.5 low, 20 vết mới 11000–11019, chạy bước 1 (đủ 240 ca nếu cả 12 chương trình hợp lệ). Đơn vị thống kê: CƠ CHẾ (bootstrap ghép cặp 1.000 lần). Đích cố định cho mọi phương pháp: R(0), tức agent chưa từng ghi.
**Cùng suy luận:** mọi hàng dùng f5c, trừ "τ sớm nhất (EXEC-23)" (dùng `mien`) và "phản thực cố định, một nghiệm" (dùng `mot`). Ràng buộc ghép dùng phụ thuộc đọc-ghi khai báo sẵn cho mọi hàng "nhóm đọc-ghi".
**ĐỀ XUẤT:** "TRỘI, nhóm đọc-ghi": mẫu V tối đa 120 cơ chế khớp nhật ký; chỉ nhận hành động x có L(x,Z_h) ≤ L(không sửa,Z_h) với mọi h trong mẫu; nếu không áp dụng được thì dùng "đọc-ghi, sớm nhất". V là MẪU nên KHÔNG có bảo đảm hình thức.
- **H1 (nhận dạng hành động có ích hơn nhận dạng trạng thái):** hư hại gỡ được, đề xuất − "đọc-ghi, sớm nhất": cận dưới > 0.
- **H2 (giá của việc mở độ phủ):** phá ô đúng, cùng hiệu: cận trên ≤ 1 điểm phần trăm (% hư hại gốc).
- **H3 (giữ tập có tác dụng so với một nghiệm, cùng cổng, cùng nhóm):** phá ô đúng: cận trên < 0. Báo kèm hiệu gỡ hư hại.
- **H4 (luật TRỘI có lợi thế riêng so với đa số, cùng mẫu, cùng nhóm):** đạt CHỈ khi (gỡ: cận dưới > 0) hoặc (phá ô: cận trên < 0 và gỡ: cận dưới > −2). Trên dev KHÔNG đạt (đa số nhỉnh hơn). Không đạt → không nhận luật trội là đóng góp thực nghiệm.
- **H5 (chọn thời điểm bù còn dư địa không):** tiên tri τ − sớm nhất f5c: cận trên < 1 điểm → kết luận hết dư địa trong họ này.
- **H6 (trạng thái ghép có cùng tồn tại không):** xung đột mặt ghép của "τ sớm nhất (f5c)" ≥ 50% ca; của mọi hàng nhóm đọc-ghi = 0; vi phạm bất biến (không đưa cho phương pháp) của đề xuất ≤ 1% ca.
Báo mọi tiêu chí kể cả không đạt; mọi hàng trong an26.py; theo loại luật; không đổi định nghĩa sau khi xem. Chương trình LLM không khớp lịch sử bị bỏ theo đúng luật cũ (khop) và được đếm.
