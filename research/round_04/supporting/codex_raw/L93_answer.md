**Kết luận:** Các số đã sửa khớp tệp kết quả. P1 đúng, P3 còn thiếu giả định, P5 đúng về lượng từ. Hai vấn đề lớn nhất là diễn giải nhân chứng H6 và tính mới của C.

### 1. Số liệu và `an30.py`

- **Mục 5, 12.1, 12.2, 13.3:** Khớp `an26–30.txt`, kể cả 101/77/87/83 ca, sáu ca H6, 157/267 ô và chênh 27 ô phá. TOP dài 6 ký tự được xác nhận.
- **`an30.py:16` — R(t) chung:** Phép `any(all(...))` đúng trên tập khóa của các nhóm có trong `tt`. Tuy nhiên, mã không kiểm từng nhóm riêng có khớp một R(t) nào hay không. Vì vậy 101 và 87 chưa chứng minh lỗi *do ghép*. Sửa mục 5 thành “Không khớp R(t) chung trên các nhóm đã chọn”, giữ cảnh báo ở 12.2.
- **`an30.py:23–25` — nhân chứng:** Đã truy đúng đồng thời toàn nhóm, với 1/41/42/1/68/2 nhân chứng. Nhưng mã xóa TOP khỏi thế giới rồi kiểm `inv > 0` toàn cục, không kiểm đúng bất biến và đối tượng gây lỗi quan sát. Ghép riêng nhóm vào R(0) cũng có thể tạo lỗi xuyên biên nhóm. Bỏ câu **“lỗi nằm trong nhóm, không do ghép”**. Chỉ kết luận rằng thay riêng nhóm đó vào R(0) đã đủ gây một vi phạm.
- **Mục 12.2:** `random.sample` là một lần hoán vị, không phải đảo ngược thứ tự. Chưa có bằng chứng mẫu đầu là “nhân chứng cực đoan”. Bản 120 mẫu cuối không xuất H2, H5 và toàn bộ H6, nên bỏ “kết luận đạt hay không đạt giữ nguyên” cho cả sáu tiêu chí.

### 2. P1, P3, P5

- **P1:** Đúng cả hai phạm vi lượng từ.
- **P3:** Thêm điều kiện mỗi đầu vào chưa chứng nhận có ít nhất hai đầu ra hợp lệ, giá trị đọc phải nhất quán với trạng thái ngay trước sự kiện và hiệu ứng ghi phải đầy đủ. Nếu miền đầu ra chỉ có một giá trị, chiều cần sai.
- **P5:** Đúng. Cần ghi rõ bảo đảm trên V chỉ chuyển sang hệ thật khi cơ chế thật thuộc V. Câu “can thiệp duy nhất” cần giới hạn trong tập hành động hiện đã đặc tả.

### 3. Lối C và Core Methodological Contribution

**C hợp logic nhưng chưa có cơ chế mới.** Chọn hành động an toàn cho mọi kết quả, quan sát rồi phân nhánh đã thuộc [Strong planning under partial observability](https://www.sciencedirect.com/science/article/pii/S0004370206000075), có thuật toán AND–OR trên không gian trạng thái niềm tin. Đã xác minh sự trùng ở cấp formulation, chưa xác minh trùng toàn bộ bài toán phục hồi.

Hai sửa tối thiểu:

- Bỏ **“C là lối duy nhất”**. P5 cho phép ghi một x chung khả thi với mọi h dù mỗi h cần một can thiệp khác nhau.
- Đặc tả các hành động khả thi ngoài bù ngay trước khi vét cạn chính sách sâu 1–3. Nếu chỉ có một hành động, chưa có bài toán lựa chọn chính sách đáng kể. Thêm strong planning làm đối chứng trực tiếp.

### 4. Câu còn quá mức

- Mục 12.1, “hư hại gỡ được không khác” → “chưa phát hiện khác biệt”.
- Mục 13.3, “8,7 trên 9,2 điểm nằm ở nhóm chưa nhất trí” → “chênh lệch giữa hai chính sách là 8,7 điểm”. `an29.txt` chỉ báo hiệu tổng.
- Mục 16, “hai mục tiêu xung đột” → “quan sát thấy đánh đổi giữa hai chính sách đã thử”. Không vi phạm bất biến đo được chưa chứng nhận khả thi.

**Phạm vi kiểm:** Đã đọc diff, L92 và các tệp được giao, kiểm tĩnh mã và đối chiếu kết quả. Không chạy lại dữ liệu gốc, không sửa file.