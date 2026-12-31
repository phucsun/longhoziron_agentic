# 00 · Nhật ký nghiên cứu

Ngày lập: 25/12/2026. Nhật ký được tổng hợp lại từ ghi chép làm việc sau khi các phase đã chạy, không phải ghi trực tiếp từng bước.

## Trạng thái
Đủ 6 phase. Còn thiếu lượt Codex rà soát bản tích hợp cuối. Không hướng nào đạt INVESTIGATE. D2 thu hẹp ở mức REVISE và có pilot. Dừng để thảo luận.

`RESEARCH_TASK.md` được nhắc trong yêu cầu nhưng không có trong thư mục, nên dùng bản đặc tả đã dán. Các file gốc của dự án không bị sửa.

## Phase 1 · Đọc SkillForge
- **Đã làm:** đọc toàn văn, đối chiếu research note, tính lại Table 1, kiểm tính khả dĩ của tỷ lệ báo cáo, tìm repo.
- **Phát hiện:** cổng Stage 3 rất nhiễu; vài số liệu không khớp nhau; không tìm thấy code công khai.
- **Chưa xác minh:** nguồn của Table 2, số lượt thật đứng sau Table 1 và Table 4.

## Phase 2 · Tài liệu
- **Đã làm:** 73 bài trong ma trận, ghi mức đọc từng bài.
- **Phát hiện:** RQ1 và phần toán của RQ2 đã có tiền lệ trực tiếp.
- **Chưa xác minh:** 43 bài chỉ đọc abstract và mở đầu; nhiều venue chỉ theo comment của tác giả.

## Phase 3 · Codex độc lập (A, B, C)
- **Bất đồng chính:** conditioning có đổi dấu không. Phân xử bằng phản ví dụ, mô phỏng và 2609.33153: Codex B đúng.
- **Lỗi quy trình đã sửa:** Claude từng báo ba output đã có khi file còn rỗng. Đã đính chính và chờ kết quả thật.

## Phase 4 · Gap
- **Loại RQ1:** đã công bố.
- **Loại RQ2:** hệ quả toán học, mô phỏng bất lợi 6/6.
- **Gap mới:** regression thật hay nhiễu; điểm phân kỳ có phải nguyên nhân; tổn thất do cổng duyệt.

## Phase 5 · Ba hướng
- D1, D2, D3 được viết và gửi ba phiên Codex riêng.
- Phân tích thăm dò trên dữ liệu SkillsBench công khai, Codex tái lập khớp.

## Phase 6 · Phản biện
- **D1 REJECT:** Kline & Walters 2021 (Codex tìm), 2611.33943 (Claude tìm).
- **D3 REJECT:** đóng góp nhỏ, mô phỏng ngược giả thuyết. Rút số 0,65 so với 0,38.
- **D2 REVISE:** đổi từ câu hỏi về nhãn sang quan hệ giữa δ và transfer.
- **D2 thu hẹp REVISE:** Codex tìm ra CoEvolve; Claude tìm ra DCB, 2612.10564, CreditBench. Bỏ tuyên bố "lần đầu".

## Rà soát cuối
- Lượt Codex kiểm bản tích hợp **chưa hoàn tất** do hết hạn mức tài khoản. Chưa thay bằng nhận xét nào khác.
- Claude tự kiểm: sửa số tác giả WebXSkill, tổng số lượt chạy của pilot, và bổ sung miền giá trị của Eq. 3.

## Giả thuyết bị loại
| Giả thuyết | Lý do |
|---|---|
| Conditioning theo lượt mở là phát hiện mới | 2609.33153 §3.5, Skill Following |
| Nhắm thẳng Pass^5 chọn skill tốt hơn | Thua 6/6 cấu hình mô phỏng |
| Phần lớn regression là nhiễu, và đó là đóng góp mới | 2611.33943 |
| Contrastive learning không cần nhãn kết quả | Demystifying §5.4 cho kết quả trái chiều |

## Điều chưa xác minh
- Quan hệ giữa δ của quyết định và transfer: chưa có dữ liệu.
- Tốc độ chạy trên RTX 5060 Ti: chưa đo.
- Khả năng dùng lại nhãn CreditBench: chưa kiểm.

## Quyết định tiếp theo
Chờ người dùng chọn: chạy Gate −1 và Gate 0 của D2, hoặc bỏ D2 và tìm vấn đề khác.


## #0053 · 31/12/2026 · Runtime thật và xác nhận seed mới
- **Đã làm:** nối Direct24 vào runtime STRATUS, bật audit thật, khóa protocol, chạy 5.280 ô live, ablation 8.000 lần rút offline, sáu rehearsal, bốn lượt Codex.
- **Phát hiện:** Unified 465/480 đúng, 0 ghi sai; Owner 451 đúng, 29 ghi sai. Lợi thế trước Owner + Direct24 chỉ đến từ provenance thiếu, và một quy tắc hậu nghiệm ngắn tái tạo được toàn bộ.
- **Lỗi đã sửa:** #0052 chấm từ chối là đúng và cài sai Owner; ba hàng của bảng cũ superseded.
- **Giả thuyết bị bác:** cần solver tổng quát để đạt kết quả trên tám nhóm này.
- **Chưa xác minh:** họ cơ chế sai, controller native có response nội sinh, miền thứ hai, LLM tự chủ.

## #0054 · 31/12/2026 · Phục hồi khi hợp đồng cơ chế có thể sai
- **Đã làm:** đọc phương pháp các công trình nền, chứng minh, prototype, hai lần xác nhận khóa trước trên mô phỏng, bốn lượt Codex.
- **Phát hiện:** #0053 trùng quy tắc đơn giản vì đồ thị là rừng. Chịu được sai lệch chưa phát hiện thì chỉ giữ giá trị cũ hoặc lặp lại tiền lệ.
- **Giả thuyết bị bác:** suy luận chung trên đồ thị là nguồn lợi ích chính (thêm 0–0,8 điểm coverage khi tin hợp đồng, 0,3–4,9 khi chịu một sai lệch); chạy thử theo đồ thị rẻ hơn hẳn chạy lại có ghi nhớ ở `b=1`.
- **Mất tính mới:** tiêu chí đồng thuận, do arXiv 2612.48887.
- **Chưa xác minh:** tần suất vi phạm hợp đồng và lặp đầu vào ở controller thật; runtime.

## #0055 · 31/12/2026 · Controller thật đọc trễ
- **Đã làm:** đo lặp đầu vào và mâu thuẫn đầu ra trên audit log #0053; hai lượt Codex.
- **Phát hiện:** mâu thuẫn khớp với đọc trễ 1–2 phiên bản, không cần giả định hàm sai.
- **Giả thuyết bị bác:** mỗi lần ghi đọc trạng thái ngay trước nó.
- **Chưa phân xử:** bất đồng có mất khi hệ thống đã lắng hay không.

## #0056 · 31/12/2026 · Phục hồi khi controller đọc trễ
- **Đã làm:** thí nghiệm khóa trước trên namespace riêng (180 trial, 720 pod), mô hình vị trí đọc ẩn, tám định lý, solver, mô phỏng khóa trước 8 seed, năm lượt Codex.
- **Phát hiện:** đọc trễ quan sát được trực tiếp; tự hết ở controller điều hòa, để lại hậu quả ở giá trị đọc một lần. Chỉ riêng vị trí đọc ẩn đã gây coNP-khó.
- **Giả thuyết bị bác:** chờ lắng luôn đủ; một độ trễ cố định là đủ; lịch phản thực bằng lịch thật (33 quyết định sai).
- **Phân xử câu hỏi mở của #0055:** bất đồng công thức mất khi đã lắng (96/96).
- **Chưa xác minh:** latch mà đọc lại không đủ; cluster khác; tần suất trong thực tế; tính mới.

## #0057 · 31/12/2026 · Suy luận phục hồi theo cấu trúc
- **Đã làm:** kiểm lại T12; ngữ nghĩa phản thực; L1; T2–T8; thuật toán ve57; protocol khóa trước, 8 seed decide, scale, hard; bốn lượt Codex; ablation hậu nghiệm.
- **Phát hiện:** độ khó cần đồng thời trễ, hội tụ đường và hàm không đơn điệu; lợi thế thực tế đến từ thu gọn về vùng còn bất định; SAT #0056 có lỗi an toàn tiềm ẩn với đọc trùng level.
- **Giả thuyết bị bác:** khử biến theo cấu trúc là nguồn lợi ích (lan truyền + SAT nhanh ngang); độ khó coNP là kết quả mới.
- **Chưa xác minh:** dichotomy theo họ hàm; workload thật thuộc lớp khó; log thiếu giá trị factual.

## #0058 · 31/12/2026 · Phân loại theo clone và log thiếu
- **Đã làm:** A1 (năm câu hỏi, bốn loại nhận dạng); Định lý D; Định lý H; Định lý S; kiểm bằng máy (dich58, hid58, adv58).
- **Phát hiện:** tractable đến từ log đầy đủ, không từ họ hàm; XOR-only tractable khi log đầy đủ (Karr), không còn khi log thiếu.
- **Giả thuyết bị bác:** "họ hàm dễ thì log thiếu vẫn dễ".
- **Chưa xác minh:** nhúng chiều khó D và gadget H vào ngữ nghĩa bất đồng bộ; cận ETH; k trên workload thật. Codex lượt 1 thất bại (hết hạn mức).

## #0059 · 31/12/2026 · Tham số chặt cho log thiếu
- **Đã làm:** chạy lại Codex lượt 1 (#0058); S′ (k_c, AC); điều kiện chữ nhật; E (cận ETH); H một thoát; nhúng G-M/G-L theo SPEC; oracle Codex; bốn lượt Codex.
- **Phát hiện:** XOR-only khó khi log thiếu ngay trong mô hình thật; k_c là tham số chặt.
- **Giả thuyết bị bác:** "F = {id} khó trong mô hình đơn-writer" (chỉ đúng ở mức CC); "F ⊆ M ∪ L là đủ" (sai với {AND, XOR}).
- **Chưa xác minh:** COMMON-SAFE khi log thiếu; θ chưa biết; k_c trên workload thật.

## #0060 · 31/12/2026 · Cấp hành động và chọn log
- **Đã làm:** SCR; SAT trực tiếp; so sánh quy mô; MINLOG-IHS; hai lượt Codex.
- **Phát hiện:** truy vấn coNP đơn lẻ bị CDCL áp đảo; phần Σ₂ (chọn log) là chỗ SAT không làm trực tiếp được.
- **Giả thuyết bị bác:** SCR tốt hơn SAT (trên phân phối đã thử).
- **Chưa xác minh:** độ khó Σ₂ của MINLOG; chế độ nhiều truy vấn; workload thật.

## #0061 · 31/12/2026 · Xác nhận có kiểm soát
- **Đã làm:** PROTOCOL61 khóa trước; E1 (MINLOG, 320 instance); E2 (nhiều truy vấn, 200 instance); Track C proxy trên trace DeathStarBench.
- **Phát hiện:** P1, P2 đạt; P3 không đánh giá được (bộ sinh); Q1 đạt; Q2 bị bác; 0 lần đọc mơ hồ ở thang RPC.
- **Giả thuyết bị bác:** SCR thắng SAT khi có nhiều truy vấn.

## #0062 · 31/12/2026 · Hợp nhất và strategic review
- **Đã làm:** P1–P6 (log giá trị và provenance, bất biến, cận online); kiểm toán ETH/SETH; đánh giá phương án paper lý thuyết; trả lời 13 câu; hai lượt Codex.
- **Phát hiện:** độ khó do log giá trị một phần; provenance an toàn; không có lợi thế runtime trước SAT.
- **Giả thuyết bị bác:** cận online |U| − K tổng quát (Codex); "2^{k_c} khớp ETH" theo nghĩa cơ số.
- **Chưa xác minh:** Σ₂-hardness của MINLOG; workload khó thật; θ chưa biết.
