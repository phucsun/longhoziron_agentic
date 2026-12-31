**Kết luận: lỗi CRITICAL P7 đã hết.** Còn hai lỗ hổng kiểm thử đáng kể và một lỗi chọn mẫu trong `an()`.

### 1. P7 — ĐÃ CHẠY KIỂM

Chạy chế độ `p7` với `P7F` giả trong bộ nhớ, reader trả nguyên văn đoạn vàng.

| Kiểm tra | Kết quả |
|---|---:|
| Câu / chunk | 24 / 607 |
| Đoạn khớp nguồn, đúng thứ tự | 19.200/19.200 |
| Truy vấn kiểm tra sổ | 61/61 |
| Phủ vàng khi đọc hết | 60/60 |
| Câu đủ bằng chứng | 24/24 |

`p7_supp.py:10–23,55` sửa đúng. Câu 4554 lặp chỉ số 467 nên 61 lượt vàng tương ứng 60 đoạn duy nhất. `norag.py:4`, `gain_read.py:3` hưởng bản sửa qua import.

### 2. Hành vi khoa học — CHỈ ĐỌC

- `common.py:9–20`, `p7_long.py:26`: không đổi prompt, cấu hình sinh hay cách chấm P4/micro/P7. Retry có thể giảm số câu hoàn thành trong giới hạn bốn giờ.
- **MINOR** `p8_closed.py:11–13`: cache2 áp dụng cho **mọi** prompt trùng, kể cả reader RA. Cache cũ được ưu tiên. Nên ghi nguồn cache, tách thời gian thực khỏi chi phí suy luận.

### 3. Đột biến — ĐÃ CHẠY KIỂM

Bản gốc qua cả tám test liên quan.

| Đột biến | Test bắt được |
|---|---|
| obsR5 trả 4 thay 5 | Có, 3 test |
| obsRA đổi 0,7 thành 0,9 | Không |
| play bỏ cập nhật seen | Không |

**MAJOR** `test_correctness.py:122–133,156–164`: thêm ca điểm tương đối 0,8 và hai lượt mà bỏ đoạn đã gửi bắt buộc đổi chunk được chọn.

### 4. P8 an() — ĐÃ CHẠY KIỂM bằng dữ liệu giả

- **MAJOR** `p8_closed.py:60–61`: thiếu 116/116 vẫn tính một ID ngoài tập xác nhận. Lấy giao đúng `hold`, chặn kết luận khi thiếu.
- **MINOR** `:64,70`: 14K không trả lời vẫn được Sub_EM nếu vàng là `no`. Báo thêm điểm ép trường hợp này sai. 112K nên dùng cùng hàm `tag()` cho hai trace.

### 5. Các điểm hạ mức

**ĐÃ CHẠY KIỂM:** (a,c) đồng ý trên E2 hiện có, 165 trace tái tạo, 0/2.343 chạm 512, tối đa 390, lead 13.389, không `context_full`. (b) đồng ý về recall nhờ cache, nhưng 32 lượt lặp vẫn ảnh hưởng chi phí và nhiễu (`p4_setreader.py:38–47`). (e) chỉ thấy nơi ghi `e2.py:56`, hạ MINOR.

**CHỈ ĐỌC:** (d) `CRITERIA.md:39` ghi mốc 140, chưa chứng minh độc lập thời điểm khóa. Đồng ý hạ mức có điều kiện.

Không sửa file, gọi mạng, mô hình hay tác nhân khác.