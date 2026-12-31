**Còn 3 lỗi chặn khoá.**

1. **IND3 vẫn đọc lại mã từ phản hồi** — `hoi.py:34`, `doichung.py:12`. Có thể đổi H2 nếu lấy nhầm chương trình. Sửa bằng `co('IND3')` khi xác nhận, dùng trực tiếp mã đã lưu tại `doi.py:75`.

2. **Đối chứng hoán vị dùng điểm khác H1** — `doichung.py:38–40` so với `hoi.py:59`. H1 tính cả h0, đối chứng chỉ tính đối thủ. Khi số đối thủ hợp lệ khác nhau giữa các cơ chế, thứ hạng và phán quyết định vị có thể đổi. Sửa mẫu số thành `1+len(R)` và duyệt `sorted(set(cur)|set(r0))` để hoán vị tái lập được.

3. **Bootstrap chưa tuân thủ tiêu chí** — `hoi.py:52–53,68,73`. H1 dùng chung bộ lọc mẫu số của H2, chỉ số cận cố định dù đã bỏ mẫu, và chỉ in cận làm tròn. Tách bộ lọc theo mẫu số từng phép đo, tính phân vị theo số mẫu hợp lệ, đếm mẫu bỏ và in phán quyết từ cận chưa làm tròn.

**Không chặn:** `doichung.txt:13–14` cho thấy TGTA V đạt 87,5% so với 87,0% cục bộ. Nên kết luận chưa có bằng chứng vượt ổn định, thay vì khẳng định V không hơn.

Chỉ đọc, không chạy model hay sửa file.