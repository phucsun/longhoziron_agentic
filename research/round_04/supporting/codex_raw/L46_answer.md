## Kết luận kiểm độc lập

**1. Có, tài liệu 39 vẫn quy nguyên nhân quá bằng chứng.** Mục G, dòng 91 viết “chắc chắn có vấn đề *measurement* (mẫu nhỏ ở đuôi)”. Jackknife chứng minh độ nhạy khi bỏ từng câu, chưa chứng minh mẫu nhỏ là nguyên nhân khiến G không tiết kiệm ổn định. Đề nghị sửa thành “Đã quan sát thấy độ nhạy với thành phần mẫu. Chưa xác định nguyên nhân thất bại.”

**2. Mục G, dòng 88 dùng sai mẫu số để giải thích kết quả.** 88/95 vòng trúng chỉ tính từ vòng hai. `gstop.py` và `gjack.py` tính cả vòng đầu, có **192/224** vòng trúng. Giữ 97% được hụt **5/6** vòng, không phải 2/2. L44 đã cảnh báo khác biệt này.

**3. Tính lại độc lập** bằng Python đọc JSON, xếp theo `loc`, lấy ngưỡng trên chunk trúng, tính cả hòa điểm, trung bình 10 mức 90–99%. Không import `gstop` hay `repair`.

| Tập đo | Chỉ loc | Oracle miss | Thay đổi |
|---|---:|---:|---:|
| 140–256 | 1,30649 | 1,00962 | −22,72% |
| 0–140 | 0,98203 | 0,78439 | −20,13% |

**Khớp cả hai nửa.** Các số trong bảng G, thống kê 7/8 và khoảng jackknife đều khớp log.

**4. Mã và tài liệu còn lại**

- `gstop.py`, `gjack.py` chưa thấy lỗi tính toán làm đảo kết luận. Lỗi tái lập L44 vẫn còn do `carry2.py` đọc `argv` khi import. Hai script còn cố định tên JSON, không thực sự chọn dữ liệu theo đối số.
- 38 cập nhật đúng hướng, nhưng C8 nên ghi rõ +0,07 là **chênh phần dư**, chênh thô là +0,0616.
- H, I và Giới hạn nhìn chung hợp lý. H nên nhắc đủ điều kiện P7 ≥20 vòng trúng thuộc ≥10 câu.
- Hàng audit khớp L44, nhưng nên ghi thêm mô hình chưa hội tụ hoàn toàn (−7,74% so với −8,5%).

**HOLD/REFORMULATE vẫn hợp lý.** Không sửa file, không dùng GPU/Ollama hay tác nhân khác.