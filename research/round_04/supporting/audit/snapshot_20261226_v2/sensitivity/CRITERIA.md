# Độ nhạy với cấu hình sinh · viết trước khi chạy (26/12/2026)
**Vì sao:** E2 khác bài gốc ở reader temperature (0 so với 0,7), lượng tử 4 bit (Ollama báo `nvfp4`, chạy bằng MLX) và một sai lệch mới thấy: Ollama tự đặt `presence_penalty` 1,5 cho mô hình này, mã gốc không đặt.
**Mẫu:** 24 câu (12 mỗi tập) ngẫu nhiên, seed 2027, trong 140 câu đầu E2; không chạm 116 câu xác nhận của P8. Mọi so sánh ghép cặp theo câu, bootstrap theo câu. Mẫu nhỏ: chỉ thấy lệch lớn.
**Phần A** (cùng truy vấn, cùng chunk, ~3.088 lượt gọi): c0 = E2; c1 = T0, penalty 0; c2 = reader T0,7 penalty 0 (gần bài gốc nhất), 3 seed; c3 = T0,7 penalty 1,5, 3 seed.
**Phần B** (khép kín): c0 chạy mới, c1, c2 × 3 seed; bộ lọc unknown gốc của PARSER.
- S1: phủ đoạn vàng c2 − c0 ≥ +3 điểm và cận dưới CI > 0 → quan sát E2 về "reader bỏ sót" bị cấu hình làm lệch; phải mở lại mọi kết luận dùng nó.
- S2: gộp 3 lần đọc hơn một lần ≥ +5 điểm và cận dưới > 0 → đọc lặp có cho bằng chứng mới; mở lại giả thuyết "đọc lại có chọn lọc" (S, P-2) vốn dựa trên temperature 0.
- S3: BM25 − reader (c2) có cận dưới CI ≤ 0 → hạ phát biểu "BM25 phủ hơn reader" xuống "chưa xác nhận ở cấu hình gốc".
- S4: báo tỉ lệ trace c0 chạy mới trùng hệt E2. Đây là khả năng tái lập suy luận mới, khác với phát lại cache.
- S5: chênh Sub_EM chỉ mô tả.
- **Chốt với P8:** S1 dương thì không dùng P8 để kết luận "reader không cần thiết" cho tới khi B1 được chạy lại ở c2 trên câu xác nhận.

**Sửa trước khi chạy (Codex lượt 29, ngưỡng giữ nguyên):** S1 dùng phủ thô (như B1); báo thêm phủ sau bộ lọc gốc. Thiếu câu nào thì không phán quyết. Trích lặp chỉ tính câu trích thật, trung bình theo seed. Tỉ lệ im lặng là trung bình theo câu. **Không đạt S1 KHÔNG chứng minh hai cấu hình tương đương**, chỉ là chưa thấy lệch lớn. Gộp nhiều seed không thể giảm, nên S2 cần ngưỡng +5.
