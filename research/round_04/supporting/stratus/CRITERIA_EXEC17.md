# EXEC-17 · Chỉ mô hình hoá đơn vị phân kỳ, chứng nhận theo ô (khoá 27/12/2026, trước khi sinh chương trình)
**Phát triển (đã nhìn):** `an17_dev.txt` trên ba bộ (EXEC-13, EXEC-12C, EXEC-15). **Xác nhận:** 12 cơ chế mới (hạt 1200–1211, cùng bộ sinh luật với EXEC-15 nhưng tham số và tổ hợp mới), mỗi cơ chế một chương trình Opus 5.5 low, 20 vết mới (hạt 9000–9019). Mã khoá: f2exec.py, f3exec.py, f4exec.py, exec17.py, exec17s.py, an17.py.
**Bốn chế độ:** khong (chép quan sát + lan ⊤, không mô hình), mien (F2 ở đơn vị phân kỳ, chỉ trong miền đã thấy), tap (F2 ở đơn vị phân kỳ), mot (một nghiệm).
**Giả định chung:** các bên tất định; đầu ra của một đơn vị chỉ phụ thuộc các trường với tới được từ khoá/input của đơn vị; dấu chân ghi nằm trong các mẫu ô đã thấy của bên ghi đó.
**Tiêu chí:**
- M1: mien sửa sai ≤ 0,5% số ô nó sửa, với ≥ 300 ô sửa.
- M2: tap chứng nhận đúng ô cần sửa ≥ khong + 20 điểm, cận dưới 95% (bootstrap cơ chế × vết) của HIỆU > 0.
- M3: tỉ lệ sửa sai của mot ≥ 2 lần của tap. Không đạt → giữ cả tập không cần thiết ở mức ô.
- M4: khong phải có 0 ô sai; có ô sai → giả định hoặc cài đặt bị vi phạm, phải đọc.
