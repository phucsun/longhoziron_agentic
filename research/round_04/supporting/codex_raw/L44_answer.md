**Kết luận: HOLD/REFORMULATE hợp lý.** Kết quả G đứng vững, nhưng chẩn đoán nguyên nhân mạnh hơn bằng chứng.

### 1. G — Chưa chứng minh lỗi biểu diễn

- Tám vòng đuôi đều còn thiếu bằng chứng là **đúng theo định nghĩa**: `det=1` chỉ khi tìm được đoạn vàng còn thiếu. Không có giá trị phân biệt.
- `gwhy.txt` không đo độ lệch từ ngữ giữa truy vấn và đoạn vàng. Có vòng đuôi đạt điểm 0,98, độ giống 1,00.
- Chỉ có 88/95 vòng trúng từ vòng hai. Giữ 99% buộc giữ **toàn bộ**, giữ 97% chỉ được hụt hai vòng. Mẫu nhỏ khiến ngưỡng rất nhạy. Hơn nữa, `gwhy` lấy max mọi chunk, còn `gstop` lấy max chunk trúng để xác định ngưỡng và tính cả vòng đầu.

**Sửa:** đổi “representation” thành giả thuyết. Kiểm tra bỏ lần lượt từng câu trên đúng đại lượng `gstop`. Viết “chưa chứng minh tiết kiệm ổn định”, vì khoảng tin cậy chồng lấn chưa chứng minh hai nửa thực sự khác nhau.

### 2. Mã G

Không thấy rò nhãn, nhìn tương lai, sai ngưỡng, xử lý hoà điểm, oracle hay bootstrap ghép cặp theo câu làm đảo kết luận. Bootstrap chỉ phản ánh bất định tập đo khi cố định mô hình.

Tôi chạy Newton 12 bước, cùng L2, chỉ đọc. G đủ cho **−7,74% / +3,81%**, so với −8,5% / +3,8%. Hội tụ chưa hoàn toàn nhưng không đổi dấu.

Lỗi tái lập: `carry2.py` đọc `sys.argv[1]` khi import. **Sửa:** chuyển phần nạp dữ liệu vào `main()`.

### 3. L43 và quyết định

Đã sửa đúng C4, C5’, chi phí lịch sử, hai mức oracle, giả định giả lập, xác suất gộp và P7. Oracle nhu cầu chưa chạy lại cùng nền, đã công khai.

**HOLD đúng tiêu chí khoá** vì C1b chưa kết luận. REFORMULATE hợp lý như hướng nghiên cứu. Sửa mục I thành “lịch sử là tín hiệu ứng viên”, tránh coi hiệu quả đã xác nhận.