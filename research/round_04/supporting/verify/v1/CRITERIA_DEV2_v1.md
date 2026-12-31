# DEV-2 · kiểm đúng mắt xích thiếu trước khi nhận đáp án (khoá 26/12/2026, trước khi chạy)
**Dữ liệu:** MuSiQue 16K `diag`, 100 câu, tập **phát triển**, cùng câu với DEV-1. Tập xác nhận 397 câu không mở.
**Mã:** `actions/loop.py` + `verify/links.py`. Phần đầu quỹ đạo của mọi nhánh trùng T5; chỉ khác bước ngay trước khi nhận.

| Nhánh | Lượt gọi thêm | Đoạn đưa ra | Báo trạng thái mắt xích |
|---|---|---|---|
| T5 | 0 | 0 | không |
| T5-check | 1 | 0 | không |
| T5-src | 1 | ≤5 đoạn **đã trích**, nguyên văn | không |
| T5-ans | 1 | 5 đoạn mới, truy vấn chung | không |
| V-state | 2 | 0 | có |
| V-gen | 2 | 5 đoạn mới, truy vấn chung | có |
| **V-tgt** | 2 | 5 đoạn mới, theo mắt xích thiếu, bù bằng truy vấn chung | có |

**Mỗi hiệu số đo một nguồn lợi ích**
suy luận thêm = check − T5 · nguyên văn của nguồn đã có = src − check · truy hồi thêm = ans − check · báo trạng thái = state − check và gen − ans · **nhắm đích = tgt − gen** · thêm vòng = B1F − T5.

**Dự đoán trước**
- check ≤ T5 (bài SAFE đo tự kiểm làm Qwen3-4B giảm từ 67,3 xuống 64,6).
- ans > check: trên diag, truy vấn chung lấy được nguồn thiếu 78% số bước.
- tgt > gen: nếu mắt xích thiếu được nêu đúng, tỉ lệ lên 92% (3 chung + 2 nhắm) tới 95% (cả 5 nhắm). Đây là trần dùng câu hỏi con đúng của bộ dữ liệu.

**Quy tắc**
1. tgt − gen ≥ +4 **và** tgt − check ≥ +4 → đưa V-tgt vào ST-2.
2. state − check ≥ +4 và gen − state < +2 → lợi ích đến từ suy luận có cấu trúc; chưa được nói truy hồi có ích.
3. tgt − gen < +4 → chưa loại. Định vị theo thứ tự: (a) mắt xích thiếu có được nêu không, (b) đoạn vàng thiếu có vào 5 đoạn nhiều hơn gen không, (c) có vào mà không đổi đáp án, (d) đáp án đúng bị đổi thành sai.
   - (b) không tăng do (a) → chạy thêm nhánh oracle dùng câu hỏi con vàng để tách "nêu sai" khỏi "nhắm đích vô ích".
   - (b) tăng ≥5 điểm mà strict không tăng → nút thắt là bước sửa đáp án.
4. Chỉ loại nhắm đích khi nhánh oracle cũng có hiệu số ≤ +2 so với gen.
**Chính sách sửa đáp án** (tính lại từ log, không chạy thêm; mang tính thăm dò): R0 nhận đáp án mới · R1 chỉ đổi khi đáp án mới có nguyên văn trong đoạn vừa xem hoặc trong mảnh · R2 chỉ đổi khi có mắt xích chưa vững · R3 cả hai. Đưa một chính sách vào ST-2 nếu nó hơn R0 ≥ +2 điểm.
**Hợp lệ:** đủ 100 câu mỗi nhánh; phần đầu trùng T5 ≥95%; không đọc được danh sách mắt xích ≤10%.
**Báo:** strict, F1, token, bốn chuyển trạng thái (đúng→đúng, đúng→sai, sai→đúng, sai→sai) so với T5.
**Công suất:** 100 câu chỉ thấy được chênh cỡ 9–13 điểm. Kết quả là sàng lọc, không phải bằng chứng.
