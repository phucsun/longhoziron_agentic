## Phán quyết: THU HẸP

V2 đạt toàn bộ tiêu chí khóa trước, nhưng chưa chứng minh được lợi ích riêng của quy tắc ghép theo kế hoạch. Có một đóng góp tiềm năng về nén bộ nhớ khi bằng chứng đến ngược chiều truy vấn.

### 1. Kiểm toán kết quả

Tôi tính lại từ 40 dòng `main.jsonl`, seed 100–139, bootstrap ghép cặp 4.000 lần, seed 0. SHA-1 của cả bốn file mã nguồn khớp `CRITERIA.md`.

| Điều kiện | Chênh lệch | CI95 | Đạt |
|---|---:|---:|:---:|
| (a) reverse − none | +0,575 | [0,425; 0,725] | Có |
| (b) random − none | +0,100 | [0,025; 0,200] | Có |
| (c) late − none | 0,000 | [0; 0] | Có |
| (c) late − blind | +0,825 | [0,700; 0,925] | Có |
| (d) reverse − llm | +0,800 | [0,675; 0,925] | Có |

Cổng 100% đạt 33/40 = 0,825. **Khớp `result40.txt`.** V1 vẫn trượt, giữ riêng.

### 2. Sai lệch có thể đổi kết luận

- **Đối chứng blind bị thiệt nghiêm trọng.** `p2.py:42–45` cho blind nhận cả quan hệ ngoài kế hoạch. Tôi phát lại `ext` với blind được lọc cùng plan, giữ `fit2(...,1,None)`. Late cho memory giống hệt plan **40/40**, nên chênh lệch về 0. Điều kiện (c) không cô lập tác dụng của plan-adjacent.
- **None thiếu luật loại ứng viên chết.** `cbe2.py:24–27` xóa thành phần không nối câu hỏi đầu tiên, kể cả ứng viên còn khả thi. Đây là baseline yếu, dù hai nhánh dùng chung luật.
- **LLM chịu bất lợi định dạng.** `p2.py:30–35,45–46` cắt cứng `[:B]`, dùng nhãn dài và đưa thẳng bộ ba cho reader, trong khi code được chuyển thành văn xuôi. Seed 100 reverse bị cắt `Lagos` thành `Lago`. Có 17/40 reverse và 33/40 random chạm trần. Chưa định lượng riêng tác động.
- **Reader có thể đoán.** Đếm thành phố từ `CI` trong memory, none chỉ còn một thành phố ở 40/40 reverse và 29/40 random. Tuy nhiên, kiểm lại bằng `sim2.derive`, mọi câu đúng của none và plan đều có đường suy diễn hợp lệ. Ngược lại, late blind đúng 7/40 dù không còn đường hợp lệ nào, ví dụ seed 104.
- **CI mong manh.** `an2.py:6–7` đúng quy trình, nhưng random chỉ có 4 thắng, 0 thua. McNemar exact hai phía cho p=0,125. Kết luận (b) phụ thuộc cách suy luận thống kê.
- Không thấy trùng tên hoặc thành phố trong từng mẫu. Tái tạo `p2.inst`, đối chiếu toàn bộ `ext` với câu gốc sau bỏ `works with`, không thấy sai khác.

### 3. Baseline mạnh hơn dead

Tôi chạy mô phỏng chỉ đọc, seed 40000–40149, n=4, ngân sách 45% theo `sim4.py`. Baseline mới giữ nguyên từng cạnh, tuần tự hóa mỗi đường thành `x|r|y|s|z`, lưu nút giữa một lần. Khi tràn, ưu tiên xóa thành phần chết rồi thành phần dài nhất ngoài truy vấn.

| L, thứ tự | Plan | Dead | Baseline mới |
|---|---:|---:|---:|
| 3 reverse | 150 | 68 | 117 |
| 3 random | 143 | 146 | 150 |
| 4 random | 148 | 138 | 148 |
| 5 random | 149 | 117 | 149 |
| 5 reverse | 150 | 32 | 109 |

Đơn vị là số đường suy diễn đúng trên 150.

**Không có ưu thế phổ quát trước mọi baseline không ghép.** Với từ điển thực thể công khai của `sim2.world`, mã hóa tên và họ mỗi phần một ký tự, công ty và thành phố mỗi loại một ký tự, giữ nguyên quan hệ, toàn bộ dữ liệu chỉ cần 52/72/92 ký tự cho L=3/4/5, dưới ngân sách 109/155/198. Cần tính phí từ điển nếu thực thể chưa biết.

Giới hạn lý thuyết có điều kiện vẫn tồn tại. Reverse trước khi biết đầu chuỗi, nếu B chỉ chứa được k trong n hậu tố nguyên vẹn, truy vấn đều và không có bộ nhớ phụ, xác suất suy diễn tối đa là k/n. Ghép có thể tăng k.

### 4. Phép thử quyết định

Dùng 100 câu đa bước từ MuSiQue có bằng chứng thật, đảo thứ tự đoạn hỗ trợ, thêm đoạn nhiễu gốc, ngân sách 45% theo token. Giữ kế hoạch cho sẵn để giảm chi phí. So với dead kết hợp lưu đường không mất thông tin và blind cùng bộ lọc, dùng chung reader.

Khóa trước **EM tăng ≥10 điểm phần trăm trước cả hai, CI95 ghép cặp loại 0**, đồng thời kiểm tra đường suy diễn. Trượt thì bỏ tuyên bố đóng góp riêng của plan-adjacent.

Chưa xác minh tính mới so với công trình gần nhất, khả năng tự sinh kế hoạch hoặc hiệu quả trên dữ liệu thật. Các tài liệu được giao chưa đủ để kết luận ba điểm này.