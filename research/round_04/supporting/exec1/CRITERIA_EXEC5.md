# EXEC-5 · Giữ hay hoàn tác khi môi trường tự đổi (khoá 27/12/2026 trước khi chạy model)
**Parent:** STRATUS (NeurIPS 2025). R: S×A_write→S; giữ nếu μ(sau) ≤ μ(trước).
**Hộp cát (mô phỏng, không có hệ thống thật):** 8 bản sao dịch vụ; tải dao động hình sin, pha ngẫu nhiên; bản vá có tác dụng thật khi áp cho tất cả là tốt (chi phí ×0,8) hoặc xấu (×1,25). Mỗi lần áp/gỡ mất 3 nhịp. Hạn 24 nhịp. Ba chế độ: STABLE (tải phẳng), DRIFT (tải dao động), SHARED (dao động + bộ cân bằng tải dồn việc giữa bản đã vá và chưa vá, nên so hai nhóm cho kết luận ngược).
**Luật bằng mã (400 hạt giống/ô):** TNR; CANARY (một nửa bản sao, so chênh lệch kép); SWITCH (bật–tắt–bật trên toàn bộ, khử xu hướng); DESIGN (canary, nhưng nếu lưu lượng nhóm đối chứng bị dịch thì chuyển sang SWITCH).
**Opus 5.5, effort low, 6 hạt giống/ô (3 tốt, 3 xấu), chế độ DRIFT và SHARED:** FREE (chỉ mô tả công cụ và mục tiêu); TNR (yêu cầu theo luật STRATUS); HINT (một câu: tải tự đổi, giữ bản sao chưa vá để đối chứng, và coi chừng việc dồn tải).
**Thước đo:** trạng thái cuối đúng (tốt→vá cả 8; xấu→không bản nào).
**Quyết định:**
- P (parent sai dù cài đúng): TNR mã ≤ 75% ở DRIFT trong khi ≥ 95% ở STABLE.
- M (model mạnh còn dư địa): FREE ≤ 75% ở DRIFT hoặc SHARED. Nếu FREE ≥ 90% cả hai → model mạnh tự làm được, dừng hướng ở quy mô này.
- H: HINT ≥ 90% ở ô mà FREE thất bại → câu nhắc đủ, cơ chế không phải đóng góp.
- Các mức giữa → chưa phân định. 6 ca/ô chỉ là sàng lọc, không phải xác nhận.
**Giới hạn:** Claude tự chọn cỡ dao động và cỡ tác dụng để hai bên cùng bậc; đây chứng minh cơ chế có thể sai, không chứng minh tần suất ngoài thực tế.
