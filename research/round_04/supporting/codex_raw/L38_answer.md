**Phán quyết: chưa nên chạy X1. X2 cần sửa hai chốt phán quyết trước khi tin kết quả.**

### Lỗi còn lại

| Mức | File:dòng | Tái hiện và sửa tối thiểu |
|---|---|---|
| **CRITICAL** | `cfgx/cfgx.py:80–85,112–117` | Workspace hiện thiếu `sensitivity/cache.jsonl` và `sensitivity/b.jsonl`. X1 vẫn tiêu tốn lượt sinh rồi thiếu cả A và B. Khôi phục dữ liệu và kiểm đủ khóa trước khi chạy. |
| **MAJOR** | `recov/recov.py:119` | `xet((4,0,15),(0,0,0),5,5)` thực tế trả “dư địa nhỏ”, dù cận trên 15 > 10. Thêm `h[2]<=10` cho nhánh ít nhóm. |
| **MAJOR** | `recov/recov.py:64,124–138` | Xóa bớt câu Wiki hoặc thay một dòng NoLiMa bằng dòng trùng, vẫn có thể in phán quyết. Kiểm tập ID, nhóm và truy vấn dự kiến, tính duy nhất, đủ sáu hạng trước phân tích. |
| **MAJOR** | `cfgx/cfgx.py:92–110,116` | A đủ nhưng B thiếu vẫn in “CÓ hiệu ứng”. Nếu áp dụng quy tắc thiếu mẫu cho toàn X1, cần kiểm cả hai trước phán quyết. |
| **MAJOR** | `cfgx/cfgx.py:108` | Dựng bảng `phu` đảo hạng nhưng `phuloc` trái dấu. Mã chỉ in CI, chưa phát hiện bất đồng hoặc phân loại đảo hạng theo tiêu chí. Thêm hàm quyết định và cảnh báo. |
| **MAJOR** | `queue_x.sh:4,7–9` | P9 chết trước khi ghi JSON thì chờ vô hạn. X1/X2 lỗi vẫn có thể trả mã thoát 0 vì `mf` cuối. Dùng trạng thái hoàn thành P9 và tích lũy mã lỗi, vẫn cho X1 độc lập chạy. |
| **MINOR** | `recov/recov.py:39` | Hai danh sách `[0,1]`, `[1,0]` cho RRF hòa, ưu tiên vị trí 0. Dùng cùng khóa hòa giả ngẫu nhiên như `order`. |
| **MINOR** | `recov/recov.py:20,48,88` | Chi phí bỏ sót BM25 mở rộng, token reader và lượt trúng cache. Lưu thống kê theo loại lời gọi, phân biệt chi phí thực chạy và chi phí logic. |
| **MINOR** | `runtime_manifests/make_manifest.py:31–33` | X1 thiếu vai reader khép kín, X2 ghi cấu hình embedding cố định, thiếu digest và hash mã P9 phụ thuộc. Bổ sung để truy nguyên kết quả. |

### Những điểm đã kiểm

- **Rò vàng:** chưa thấy lỗi trong lựa chọn chính sách chính. Chia nhóm, chuẩn hóa, chọn baseline và huấn luyện logistic đều dùng tập huấn luyện. Mẫu phụ dùng vàng đã được ghi rõ.
- **X2:** chưa thấy lỗi ở sáu hoán vị, lưu đầy đủ B/X/D và chỉ số vàng, tỷ lệ 1/3 cùng baseline, cách gọi `items`, `scores`, `parse_sub`, `sub_prompt`.
- **X1:** chưa thấy lỗi công thức tương tác, cách lấy nhiễu nền lớn nhất và tính trung bình hai lần lặp.
- **Queue:** `&&` và `pipefail` đúng cho việc ngăn phân tích bước chạy hỏng.
- **P9:** regex hiện dùng `re.escape` và biên từ Unicode. Cả 58 mẫu hiện có chỉ chứa tên ASCII, nên chưa kiểm chứng thực nghiệm trường hợp tên có dấu.

### Chất lượng test

Đã chạy CPU với `-B`, hai test đều **ĐẠT**, Wiki đủ 140 câu. Test có giá trị thực qua dữ liệu giả dự đoán được, nhiễu và hành động trội. Tuy nhiên:

- `test_cfgx.py:6–22` chưa kiểm nhánh phán quyết, thiếu mẫu, đảo hạng hoặc tương tác khép kín.
- `test_recov.py:21–35` chưa bắt lỗi cận trên ở 5 nhóm, dữ liệu trùng/thiếu hoặc kiểm tra bất biến lựa chọn khi thay nhãn tập giữ lại. `FAKE` còn bỏ qua kiểm tra số mẫu.

`fidelity_e2.py` chạy được, ghi nhận 3.296 phản hồi, 83,9% mảnh khớp nguyên văn. Chưa chạy `truncation_e2.py` vì import `e2.py:12` mở cache ở chế độ ghi nối. Chưa xác minh backend, embedding thật, manifest runtime hay kết quả sinh.

Không sửa file, không gọi Ollama/GPU hoặc tác nhân khác.