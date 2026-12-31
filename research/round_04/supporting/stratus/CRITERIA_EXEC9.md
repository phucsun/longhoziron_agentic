# EXEC-9 · Chi phí và độ đúng khi nhật ký dài hơn (khoá 27/12/2026 trước khi chạy)
**Dự đoán từ cơ chế (sinh ra từ EXEC-8).** Suy luận trực tiếp phải mô phỏng từng sự kiện phụ thuộc, nên token ra tăng theo độ dài nhật ký N. Viết chương trình tách việc tìm luật (gần như không đổi theo N) khỏi việc chạy lại (do máy làm).
**Thiết kế:** môi trường EXEC-8, N = 60 (đã có), 240, 480 sự kiện; agent ghi ở giữa. Opus 5.5. Nhánh DIRECT_H (high) và PROG (low, tối đa 3 lượt), thêm PROG_H (high) để tách effort. Hạt giống 800–804. Mỗi lượt gọi tối đa 900 giây; quá hạn tính là không đạt và báo riêng.
**Quyết định:** cơ chế có lợi thế mở rộng nếu ở N = 480: (a) PROG không kém DIRECT_H về số ca đúng, và (b) token ra của PROG ≤ 1/3 DIRECT_H; hoặc (c) PROG hơn ≥ 3/5 ca đúng. Không đạt → cơ chế chưa có lợi thế đo được so với model mạnh ở quy mô này.
**Giới hạn:** cùng họ chương trình nền như EXEC-8, luật đơn giản và tất định; 5 ca mỗi ô là sàng lọc.
