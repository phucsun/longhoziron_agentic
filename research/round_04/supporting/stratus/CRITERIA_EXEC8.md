# EXEC-8 · Gỡ đóng góp của agent, giữ thay đổi hợp lệ (khoá 27/12/2026 trước khi chạy model)
**Môi trường (SQLite cục bộ):** cửa hàng với 3 nhóm, 9 mặt hàng. Bên ghi: `user` (sửa trực tiếp), `shop` (đặt hàng), `repricer`, `reorder` (việc nền định kỳ). Agent ghi 3 lệnh sai vào giữa. 30 sự kiện trước, 30 sau.
- *Quan sát được:* trạng thái đầu, trạng thái hiện tại, nhật ký sự kiện (bên ghi, dữ liệu yêu cầu, các ghi). KHÔNG có: danh sách đọc, mã của việc nền, trạng thái phản thực.
- *Đúng nhân quả:* chạy lại cùng sự kiện ngoài, bỏ lệnh agent. Mục tiêu khôi phục = trạng thái đó (r_t).
**Nhánh bằng mã:** NOOP; SNAP (STRATUS §3.1, về s_pre); OBJ (như mã STRATUS: ghi lại cả đối tượng agent đã sửa); CAS (chỉ trả lại trường nếu còn giá trị của agent); RETRO (oracle: biết chương trình thật).
**Nhánh model (Opus 5.5, cùng thông tin):** DIRECT low, DIRECT high: tự liệt kê các sửa cần làm. PROG low: viết chương trình cho từng việc nền; mã chạy lại lịch sử, báo chỗ lệch, tối đa 3 lượt; rồi chạy lại bỏ lệnh agent. CODE low (đối chứng cho phần tự kiểm): như PROG nhưng 1 lượt, không báo lệch.
**8 hạt giống (700–707).** Thước đo: khôi phục đúng hoàn toàn; % trường nhiễm còn sai; số trường hợp lệ bị phá; token.
**Quyết định:**
- U (undo gốc hạn chế): SNAP và OBJ đúng hoàn toàn ≤ 1/8.
- V (cơ chế có ích): PROG đúng hoàn toàn ≥ 6/8 và hơn DIRECT tốt nhất ≥ 3 ca. Nếu DIRECT ≥ 6/8 → chỉ xét chi phí, không nhận lợi thế chất lượng.
- W (tự kiểm có ích): PROG − CODE ≥ 2 ca; nếu không, lợi ích đến từ việc viết chương trình, không phải từ kiểm lịch sử.
- X (khớp lịch sử có đủ không): trong các ca PROG khớp hết lịch sử, tỉ lệ đúng phản thực; < 80% → cần bước xử lý phần chưa nhận dạng được.
Đây là sàng lọc 8 ca trong môi trường tự dựng, không phải xác nhận.
