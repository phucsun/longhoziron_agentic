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

---
# Phụ lục sửa tiêu chí (26/12/2026, sau Codex lượt 39, tập 140–256 VẪN CHƯA MỞ)
Bản trên giữ để truy vết và **bị thay bằng bản này**. Lý do: C1 cũ có thể vừa "giữ" vừa "đảo"; hai bản "Bayes" cũ dùng P(trích được) thay cho độ nhạy và phạt cả chunk đã trả thông tin; sổ cũ tính cả phản hồi mà lead không nhận được; C4 cũ không có khoảng tin cậy.
**Chạy:** `carry2.py obs_140_256.json obs_0_140.json`; mọi tham số, kể cả κ, khớp trên 0–140. Sổ = đúng thứ lead nhận (`loc`). Phán quyết do mã in ra.
| | Đo | Quyết định, theo thứ tự |
|---|---|---|
| C1a | số chunk tới khi trúng, Bayes κ học được − quên lịch sử, đích `det` | cận dưới > −0,05: không có lợi đáng kể; cận trên < 0 và điểm ≤ −0,05: có lợi; còn lại chưa kết luận |
| C1b | AUC đoán "đọc chunk này sẽ có đoạn mới", thêm lịch sử − chỉ BM25, mọi vòng | cận dưới > 0 và điểm ≥ 0,02: có lợi; cận trên < 0,02: không có lợi đáng kể; còn lại chưa kết luận |
| C2 | xếp chunk từng im lặng xuống cuối − quên lịch sử | cận dưới > 0: luật cụ thể này có hại (không nói về mọi mô hình reader hoàn hảo) |
| C3 | không sổ − có sổ | cận dưới > 0: sổ có lợi |
| C4 | ngưỡng 0,1 so với cố định 2 chunk, mọi vòng, bootstrap ghép theo câu | cận trên tỉ lệ chunk ≤ 0,8 và cận dưới chênh giữ ≥ −2 điểm: giữ |
**Quyết định:** chỉ bỏ belief xuyên truy vấn khỏi phương pháp ở kho 4 chunk khi C1a VÀ C1b đều "không có lợi đáng kể". Một trong hai "có lợi" → giữ và đo trên log 112K. Mọi trường hợp vẫn phải đo lại ở 112K trước khi phát biểu chung.
Ngưỡng 0,1 được chọn sau khi xem 0–140, nên chỉ phần xác nhận mới tính là bằng chứng.

**Sửa lần 2 trước khi mở (Codex lượt 40):** tỉ số khả dĩ khớp theo đích ở vòng hiện tại; kiểm đúng danh sách và thứ tự 256 ID, đủ 116 câu sau xử lý, không giao với tập khớp. C4 "không giữ" khi cận dưới tỉ lệ chunk > 0,8 hoặc cận trên chênh giữ < −2 điểm; còn lại chưa kết luận. Kho có 3–5 chunk/câu, không phải đúng 4.
