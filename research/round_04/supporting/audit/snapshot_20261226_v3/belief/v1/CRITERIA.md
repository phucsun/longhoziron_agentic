# Belief qua các truy vấn · tiêu chí xác nhận (viết 26/12/2026, trước khi mở phần 140–256)
**Đã xem:** câu 0–140 của E2 nhánh A (obs_0_140.txt, carry_0_140.txt). Mọi con số ở đó là thăm dò.
**Chưa xem với phân tích này:** câu 140–256. Một số thống kê khác của các câu 140–155 đã từng được tính ở phân tích trước. Chỉ chạy một lần, khi E2 xong đủ 256.
**Cách chạy:** `obs_e2.py 140 256`, rồi `carry.py obs_140_256.json obs_0_140.json` (tham số khớp trên 0–140). Đơn vị: số chunk phải đọc tới khi trúng; bootstrap theo câu.
| | Khẳng định | Giữ khi | Đảo khi |
|---|---|---|---|
| C1 | Mang bằng chứng ÂM qua truy vấn mới không có lợi | cận dưới của (có lịch sử − quên lịch sử) > −0,05 cho cả bản học được và hai bản Bayes | bất kỳ bản nào có cận trên < 0 |
| C2 | Coi reader hoàn hảo là có hại | cận dưới > 0 | cận trên < 0 |
| C3 | Sổ bằng chứng DƯƠNG có lợi | cận dưới của (BM25 thô − có sổ) > 0 | cận trên < 0 |
| C4 | Ngưỡng xác suất rẻ hơn cố định 2 chunk | ngưỡng 0,2: số chunk ≤ 80% và giữ ≥ (cố định 2) − 2 điểm | một trong hai không đạt |
Còn lại: chưa kết luận.
**Giới hạn cố ý:** chỉ 4 chunk/câu, chỉ HotpotQA/2Wiki, một reader, một cấu hình (penalty 1,5). C1 giữ được ở đây chưa nói gì về 112K hay NoLiMa. Log chỉ cho kết cục một bước dưới truy vấn đã ghi, không phải kết quả vòng khép kín.
**Quyết định:** C1 và C2 giữ → bỏ phần "belief mang qua truy vấn" khỏi phương pháp. C1 đảo → giữ và đo tiếp trên log 112K.
