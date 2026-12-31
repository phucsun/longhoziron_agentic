**Phán quyết: số chính tái lập được, nhưng khoảng tin cậy sát 0 chưa vững. Không thấy lỗi mới trong `an_st.py` buộc hoãn ST-1.**

### 1. Số liệu và diễn giải

- Mục 1, 4 và phần thêm ở 39.G khớp nguồn. Đã phân biệt đúng ba tín hiệu với G đầy đủ.
- Mục 5 vẫn nói quá ở “nguyên nhân chính”, “đều sai” và H1–H3. Đổi thước giải thích sự thay đổi kết quả, chưa loại trừ thiếu mẫu hay thông tin.
- Mục 7 ghi “24 câu hết lượt chỉ đúng 1”, nhưng theo `strict0` mà mục 10 chọn thì **0/24**. Câu đúng duy nhất thuộc quy tắc cứu vàng đã bỏ.
- Nên bổ sung kết quả chỉ tính chi phí vòng ≥2 là −4,8%/−23,2% để tránh diễn giải quá mạnh phản ví dụ.

### 2. `cover.py`

Tái lập **−17,6% [−27,7; −0,1]**. Không thấy lỗi dựng sổ hay ghép mẫu theo câu. Tuy nhiên:

- `co()` chọn chi phí thấp nhất đạt mức phủ, không nội suy. Ngưỡng quét trên tập đo, trái với docstring.
- `d()` bỏ mức không đạt trong từng mẫu. **65/300** mẫu thiếu mức chung. Giữ đủ năm mức còn 235 mẫu, khoảng [−27,8; −0,3].
- Đổi seed sang 7, cận trên thành **+0,63%**. Nên tăng bootstrap và cố định tập mức trước khi khẳng định khoảng dưới 0.

### 3. ST-1

Các sửa K2, `df` và báo sai lệch trước giảm tốc đã đúng. `queue_st.sh` vẫn chưa bảo đảm tuyệt đối vì `an.txt` có thể cũ hoặc ghi dở, khóa chưa dùng chung. Nên sửa trước khi chạy tự động không giám sát.

Không sửa file, không gọi Ollama/GPU.