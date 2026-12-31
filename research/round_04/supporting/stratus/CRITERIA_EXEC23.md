# EXEC-23 · Phục hồi theo thời điểm bù của từng thành phần (khoá 27/12/2026, trước khi sinh chương trình)
**Phát triển (đã nhìn):** ep21_*, ep22_dev, ep19_*, EXEC-15, EXEC-17. **Xác nhận:** 12 cơ chế mới (hạt 1300–1311, cùng bộ sinh luật exec15.rules), mỗi cơ chế một chương trình Opus 5.5 low, 20 vết mới (10000–10019). Đơn vị thống kê: CƠ CHẾ (bootstrap ghép cặp theo cơ chế). Mã khoá: hash bên dưới.
**Suy luận:** `mien` = F4 giữ tập trong miền (KHÔNG có bảo đảm hình thức: F2 dùng Occam, Codex 87). `f5b` = tập đồng thời, đúng trong lớp "ngưỡng tự do x tối đa một ngoại lệ một điều kiện", đã so với vét cạn 1.312 ca. `mot` = một nghiệm.
**Cách ghi:** o = từng ô; g1/gt = nhóm đồng ghi trực tiếp/bắc cầu; t = một thời điểm bù mỗi hành động; c = thời điểm bù theo thành phần (ĐỀ XUẤT).
Bất biến dùng để chấm (bảo toàn tồn kho, bản ghi đủ trường, đơn không ok thì total = 0) KHÔNG được đưa cho phương pháp.
- **C1 (an toàn trạng thái):** mien-c và f5b-c vi phạm bất biến ≤ 1% ca. Bài toán có thật khi mien-o vi phạm ≥ 5% ca, cận dưới > 0.
- **C2 (hơn đối chứng đơn giản):** hư hại gỡ được mien-c − mien-gt có cận dưới > 0; và f5b-c − f5b-gt có cận dưới > 0. Không đạt → nhóm đồng ghi là đủ, bỏ thời điểm bù.
- **C3 (không trả giá bằng độ phủ):** mien-c − mien-o cận dưới > −2 điểm; f5b-c − f5b-o cận dưới > 0.
- **C4 (đúng đích):** ca có ô sửa không khớp R(t) đã chọn: mien-c ≤ 2%, f5b-c ≤ 1%.
- **C5 (phản biện "chỉ từ chối nhiều hơn"; ngưỡng chọn trên dev):** cùng cổng `mien` và cùng cổng `nhanh|20`, tỉ lệ sửa sai (giữ tập − một nghiệm) có cận trên < 0. Báo thêm mot|nhanh|20 và mot|gan|0.3 so với tap|mien.
Báo mọi tiêu chí, kể cả không đạt.
