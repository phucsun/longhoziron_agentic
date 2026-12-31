**Đã chạy Python CPU chỉ đọc**, cả chế độ thường và `-O`. Không sửa file, gọi mô hình, GPU, mạng hay tác nhân khác. Kiểm bản vá bằng dữ liệu giả trong bộ nhớ, tính lại tín hiệu trên E2 thật.

### 1. P8 — ĐẠT có điều kiện

| Phép thử | Thường | `-O` |
|---|---|---|
| 256 ID duy nhất | Qua | Qua |
| 255 nguồn | Chặn | Chặn |
| Trùng giữa hai tập | Chặn | Chặn |
| ID kết quả trùng | Chặn | Chặn |
| Thiếu mẫu | Cảnh báo | Cảnh báo |

Nguồn thật đủ 256 ID duy nhất. `chot`, `rdu` đạt. `an` ghi rõ cấm phán quyết nhưng vẫn in CI và p-value khi chỉ có 1/116 cặp. **Nếu yêu cầu khóa cứng thống kê thì KHÔNG ĐẠT.** Chưa có file kết quả P8 và `e2s.jsonl` để kiểm đủ mẫu thật.

### 2. Sensitivity — ĐẠT có điều kiện

Đã chạy mẫu giả ba seed, xác nhận phủ thô 66,7%, sau lọc gốc 0%, trích lặp 33% đúng kỳ vọng. Evidence rỗng được loại, tính lặp từng seed rồi lấy trung bình. Khóa B trùng bị chặn. Thiếu mẫu 1/24 vẫn in S1–S5 kèm cảnh báo cấm phán quyết.

### 3. Miss signal — tái lập AUC 0,803

Tự viết lại BM25, ghép trích dẫn và AUC, dùng chung hàm chuẩn hóa, chia chunk và parser.

- 595/710 truy vấn reader trích được vàng, 27 lượt hụt.
- Giữ cả 710, AUC 0,791. Nếu nhãn là thiếu bất kỳ đoạn vàng nào, AUC giảm còn **0,614**.
- Ghép cùng độ dài truy vấn và số đoạn vàng, AUC 0,825. So trong cùng câu đạt 0,767.

Không vòng tròn hoàn toàn, nhưng nhãn phụ thuộc thứ hạng BM25 và khả năng reader. Thử năm đặc trưng trên cùng mẫu, chưa xác nhận độc lập.

**Chọn 25% khoảng cách thấp nhất trên cả 710 truy vấn:**

| Phương án | Vớt đủ lượt hụt | Token tăng thêm ước tính |
|---|---:|---:|
| Top-10 | 14/18 | 138.460 |
| Top-20 | 17/18 | 424.089 |
| Reader | 18/18 | 2.719.248 |

Cùng trần token reader, BM25 đủ đưa toàn bộ đoạn còn lại, vớt 18/18. Token tính theo ký tự/3,75. Đây là độ phủ bằng chứng, chưa chứng minh độ đúng đáp án hay khả năng chứa hết trong ngữ cảnh lead.