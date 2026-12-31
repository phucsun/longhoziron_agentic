# EXEC-13 · Chạy theo tập (cấu trúc giữ, hằng số so sánh là khoảng) so với các đối chứng rẻ (khoá 27/12/2026, trước khi chạy phần xác nhận)
**Đã nhìn trước khi khoá (phát triển):** 700 ca từ EXEC-8/9 (`an13_dev.txt`). Ở đó phép kiểm rẻ "chương trình khớp nhật ký thật của chính vết mới" nhận 518/700, 0 sai, HƠN chứng chỉ cũ (276) và ngang set_own (505).
**Xác nhận:** 40 chương trình khớp lịch sử của EXEC-10 (10 cơ chế tham số khác nhau, 4 mẫu/cơ chế) × 20 vết mới (hạt 7000–7019) = 800 ca. Không gọi model. Đơn vị độc lập chính: 10 cơ chế.
**Lớp giả thuyết H0:** cùng cấu trúc với chương trình; mỗi phép so sánh thứ tự và min/max hai ngôi có một độ dịch ngưỡng hằng chưa biết; mọi thứ khác đúng. Nhánh nào đã chạy KHÔNG được coi là quan sát được (sửa lỗi Codex 84).
**Tiêu chí:**
- K1 (đúng đắn): set_own sai ≤ 2% trong số nhận, có ≥ 100 lần nhận. Lần sai nào cũng phải đọc: ngoài lớp H0 hay lỗi cài.
- K2 (đáng có hơn đối chứng rẻ): nhận-đúng của set_own ≥ own_replay + 5 điểm VÀ sai không cao hơn; HOẶC own_replay sai ≥ 2% số nhận và set_own giảm ≥ một nửa với nhận-đúng mất ≤ 5 điểm. Không đạt cả hai → trong môi trường này chứng chỉ KHÔNG hơn phép kiểm rẻ.
- K3 (sửa không cần model): trong các ca own_replay từ chối mà cấu trúc không bị bác, set_own ra trạng thái đúng ở ≥ 50%.
- K4 (thô, báo cáo): union_own (hợp các cấu trúc còn sống của 4 mẫu) so với agree_own (các chương trình còn sống cho cùng một kết quả).
