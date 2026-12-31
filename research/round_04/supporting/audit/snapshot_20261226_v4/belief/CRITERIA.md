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

---
# Bản sửa "belief có đổi mục tiêu" · khoá 26/12/2026, E2 mới 245/256, tập 140–256 CHƯA mở
**Bộ lọc LS (`filt.py`):** F ← F·(1−δ·d(bm)) sau mỗi lần đọc; F ← s+(1−s)·F khi sang truy vấn mới, s = 1 − γ·độ giống truy vấn. Tham số khớp trên 0–140 (ở đó chọn γ=1, δ=1). So M0 (quên hẳn) và S0 (mục tiêu đứng yên). Chỉ có M0, S0, LS vào phán quyết; mọi biến thể khác là mô tả.
| | Đo trên 140–256 | Quyết định |
|---|---|---|
| C5 | trúng thật / dự đoán chỉ-BM25, trên chunk vòng trước im lặng (`why.py`) | nhóm "sửa một phần" có cận trên < 1: bằng chứng âm còn giá trị khi truy vấn gần như cũ. Nhóm "đổi hẳn" có cận dưới < 1 < cận trên: phù hợp với hết giá trị (không chứng minh bằng 0) |
| C6 (chính) | chunk/vòng trung bình để giữ 90–99% vòng trúng, LS so M0 | ≤ −5% và cận trên < 0: có lợi; cận dưới > 0: có hại; cận trên < +5%: không hại, lợi không đáng kể; còn lại chưa kết luận |
| C7 | như C6, LS so S0 | cận trên < 0: thêm khả năng đổi mục tiêu là sửa đúng chỗ |
**Dự đoán trước:** C5 giữ; C6 "không hại, lợi không đáng kể" (tập thăm dò −2,4%); C7 hướng âm, có thể chưa đủ mẫu.

## Log 112K (P7), khoá trước khi P7 chạy
`obs_e2.py p7`, rồi `filt.py obs_p7_.json` (chia fold theo câu; điểm và độ nhạy khớp lại ở cỡ kho này). Dự đoán từ thang giả lập (`ladder.txt`, dòng "giống 112K"): thứ tự đọc ở vòng ≥2, LS giảm ≥10% số chunk so với quên; S0 kém hơn quên.
- LS giảm ≥10% và cận trên < 0 → belief đáng phát triển tiếp ở kho lớn (REFINE).
- Cận dưới > −10% → ở điều kiện này không đáng làm phần chính; giữ dạng CONDITIONAL USE, nêu điều kiện mở lại.
- Còn lại, hoặc dưới 20 vòng trúng ở vòng ≥2 → HOLD. 24 câu chỉ là sàng lọc.
Oracle "tiên nghiệm đúng đoạn" cho biết dư địa: nếu quên hẳn đã đọc ≤ 1,1 lần mức tối thiểu thì kết quả trung tính là do chạm trần, không phải do belief vô ích.

**Sửa trước khi mở 140–256 (Codex lượt 42), thay C5–C7 ở trên:**
- C5 → **C5'** (`c58.py`): log-loss khi thêm quan sát "im lặng" vào mô hình đã có điểm hiện tại, điểm cũ, độ giống, số vòng. Cận trên < 0: im lặng có tin riêng. Ngược lại: chưa thấy.
- **C8** (`c58.py`): chunk chứa đoạn thiếu, vừa im lặng: truy vấn đổi chữ (<0,4) trúng nhiều hơn truy vấn gần như cũ, sau khi trừ mức do điểm BM25. Cận dưới > 0: giữ; cận trên < 0: đảo. Dự đoán: giữ (thăm dò 39/74 so với 14/62).
- **C6**: có lợi: ≤ −5% và cận trên < 0; ngang nhau: cả khoảng trong ±5%; có hại: cận dưới > 0 mà không ngang nhau; còn lại chưa kết luận.
- **C7** chỉ mô tả. `orc.py` chạy lại để xem nút thắt có lặp lại không (mô tả).
- **112K**: xét chạm trần TRƯỚC. Quên hẳn ≤ 1,1 lần tối thiểu → không phán quyết về belief. Dùng chênh phần trăm, và cần ≥ 20 vòng trúng thuộc ≥ 10 câu; thiếu → HOLD.
