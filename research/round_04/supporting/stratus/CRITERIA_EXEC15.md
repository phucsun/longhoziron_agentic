# EXEC-15 · Cấu trúc là ẩn số (F2) trên họ cơ chế mới (khoá 27/12/2026, trước khi sinh chương trình)
**Phát triển:** EXEC-14 trên 800 ca của EXEC-13 (đã sửa hai lần sau khi xem lỗi). **Xác nhận:** 12 cơ chế mới (hạt 1100–1111), luật ghép từ loại KHÔNG có khi phát triển: hàng ngừng bán, giới hạn số lượng, phụ phí đơn nhỏ, giá sàn, lô tối thiểu, không nhập hàng đắt (xen với hết hàng, trần, xả hàng). Nhiều cơ chế có hai luật trong cùng một bên ghi, tức NGOÀI F2. Mỗi cơ chế: một chương trình Opus 5.5 low (như EXEC-10) từ vết 60 sự kiện; chỉ dùng chương trình khớp lịch sử; 20 vết mới (hạt 8000–8019). Mã khoá: f2exec.py, setexec2.py, exec14.py, exec15.py.
**F2:** chương trình + ngưỡng tự do + tối đa một ngoại lệ có điều kiện mỗi bên ghi, gắn với nhánh kết quả của chương trình; chỉ mở khi nhật ký bác F1. Nhận khi mọi khả năng cho cùng trạng thái VÀ có nhân chứng cụ thể khớp cả hai nhật ký.
**Tiêu chí:**
- L1: F2 sai ≤ 2% số ca nhận, với ≥ 50 ca nhận.
- L2: số ca nhận đúng của F2 ≥ F1 (chạy theo tập) + 5 điểm phần trăm.
- L3: chạy một nghiệm trong F2 (đơn giản nhất) sai ≥ 5% số ca nó nhận, và F2-tập loại ≥ 80% số ca sai đó. Không đạt → giữ cả tập không cần thiết.
- L4: báo số ca F1 nhận mà F2 mất, số ca vẫn bác, quá trần, mơ hồ; sai theo cơ chế; bootstrap hai chiều cơ chế × vết. Mọi ca nhận sai phải đọc.
L1 không đạt → F2 không an toàn ngoài dữ liệu phát triển, phải nói rõ.
