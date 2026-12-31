# 10 · Nhật ký khám phá, round 02

Bắt đầu 25/12/2026. Theo chỉ dẫn mới của người dùng: không gọi Codex trong session này. Lượt Codex đang chờ nền đã được dừng. Phản biện dùng Claude subagent có context riêng; đây **không** phải external independent review.

## Discovery 1 · Lịch sử lỗi làm hỏng quyết định sau
- **Ý ban đầu:** tách tác hại của lỗi thành phần do môi trường hỏng, phần do thông tin, phần do ngữ cảnh bị nhiễm; rồi học policy bất biến giữa các lịch sử tương đương.
- **REJECT.** 2611.35727 đã chèn và xoá lượt lỗi khi giữ nguyên trạng thái môi trường và có đối chứng cùng số token. 2611.14654 đã tách record khỏi world và cho thấy dấu của tác động đảo chiều. 2602.03664 (ICML 2026) đã học preference từ cặp ngữ cảnh dài/ngắn ở cùng trạng thái.

## Discovery 2 · Phạm vi áp dụng không xác định được từ tương phản cùng task (đã loại, xem quyết định bên dưới)
- **Ý:** cùng task thì ngữ cảnh cố định, nên tương phản đúng/sai cho biết *làm gì* nhưng không cho biết *khi nào*.
- **Bằng chứng thuận đã đọc:** 2610.22984 có loại lỗi "Distorted Consolidation" (mất điều kiện); SkillGen 2605.10999 phụ lục nêu overgeneralization là lỗi còn lại.
- **Bằng chứng ngược đã đọc:** 2608.11888 chỉ xếp 2/125 lỗi (1,6%) vào Applicability Mismatch. Nhóm lớn nhất là dùng mặc định của skill như yêu cầu của task.
- **Đang chạy:** subagent tìm bài phủ định, subagent tìm vấn đề khác, probe local (`scope_probe.py`).
- **REJECT Discovery 2.** Subagent tìm ra FGSE 2611.14326 (Claude mở PDF xác nhận bài và phần probe/precondition): lesson có precondition, probe ranh giới, chạy có/không lesson, thu hẹp precondition. 2612.10564 phụ lục B đã có mệnh đề không phân biệt được ở dạng hẹp; EXPO (Gil 1994) là gốc cổ điển. Tiền đề của ta cũng mô tả sai TRACE và SkillGen (hai bài này không chỉ tương phản cùng task).

## Discovery 3 · Phân rã độ thiếu nhất quán theo bước (đã loại, xem quyết định bên dưới)
- **Ý:** Pass@1 − Pass^2 = E[p(1−p)] = tổng E[(V_t − V_{t−1})²]. Độ thiếu nhất quán quy được chính xác về từng bước.
- **Đã kiểm:** mô phỏng chuỗi Markov cho hai vế bằng nhau tới 6 chữ số.
- **Loại nhánh splitting:** variance reduction tối đa 1,8 lần khi hàm điểm hoàn hảo, dưới 1 khi hàm điểm nhiễu hoặc p trung bình (`split_sim.py`, `split_sim2.py`). Điểm rẽ nhánh "nhiều bất định nhất" cũng không hơn rẽ đều một cách đáng kể.
- **Đang chờ:** subagent kiểm novelty của đồng nhất thức và phần attribution.
- **Probe phạm vi (dừng sớm, 19/40 kịch bản, chỉ qwen3.5:4b):** tăng lượt cùng task 4→12 làm áp dụng sai ngoài phạm vi từ 0,68 lên 0,87. Ghi lại để tham khảo; hướng đã bị loại vì trùng.

## Discovery 4 · Compaction phải giữ cách đổi ý, không chỉ hành động kế tiếp (đã loại, xem quyết định bên dưới)
- **Nguồn:** đề xuất của subagent Research Scientist; Claude kiểm RECAP và SuffiCE từ PDF. SuffiCE Theorem 2 giả định "history primarily governs immediate actions within σ". RECAP đo KL trên đoạn sinh từ chính policy đã nén (Eq. 8).
- **Kill-test, tiêu chí ghi trước khi chạy** (`compact_probe.py`): game chẩn đoán có posterior chính xác; mỗi lịch sử có 4 bản tóm tắt; chọn bản tốt nhất theo từng điểm số; đo xác suất trả lời đúng sau 8 quan sát mới.
  - Điểm R: KL trên 4 quan sát thật kế tiếp (1 chuỗi). Điểm O: 3 chuỗi thường lấy từ posterior predictive. Điểm C: 3 chuỗi trái ngược, mỗi chuỗi dồn về một giả thuyết khác. Mọi chuỗi dài bằng nhau.
  - **Loại** nếu C không hơn O về chất lượng bản được chọn, hoặc C chỉ giúp khi giả thuyết ban đầu sai nhưng làm hại tương đương khi giả thuyết đúng.

### Quyết định Discovery 3 · REJECT
- **Lý do:** đẳng thức là tính trực giao của gia số martingale (kiến thức sách giáo khoa). Tách policy/environment đã có ở *Skill or Luck?* (2402.12874, Eq. 6–7). Phân bổ variance bằng nested resampling ở 2610.24048; ước lượng V theo prefix ở 2610.17633 và CreditBench 2612.35807; phân bổ nhánh ở EPIG-Tree 2609.20004; huấn luyện theo bước critical ở CARL 2512.04949.
- **Lỗi logic của đề xuất ban đầu:** p(1−p) cũng bằng 0 khi p=0, nên tối ưu khoảng cách Pass@1−Pass^2 có thể chỉ làm giảm success.
- **Phần còn lại:** bộ ước lượng splitting cho agent, thuần evaluation-efficiency; mô phỏng của Claude cho lợi ích tối đa ~1,8× với score hoàn hảo. Không đủ main track.
- **Mức kiểm chứng:** subagent đọc method các bài trên; phần Claude tự đối chiếu ghi ở 11_expanded_literature_review.md.
- **Phản biện novelty (subagent, Claude kiểm lại PDF):** REVISE, chưa đạt.
  - RECAP Eq. 8 tính đến lần nén kế tiếp, nên phát biểu "RECAP mù với quan sát bác bỏ" là **sai**; chỉ còn vấn đề lấy mẫu thiếu. SuffiCE Eq. 27 đã viết phần đuôi mà Theorem 2 giả định bằng 0.
  - Slipstream 2605.08580 (đã kiểm): lệch hành vi đầu tiên ở BrowseComp 97% tại k=1, 100% tại k≤2; SWE-bench Verified 60% tại k=1, 88% tại k≤3, 96% tại k≤6. Chống lại giả thuyết "lỗi đến muộn". Lưu ý: đây là lệch *đầu tiên*, không phải lỗi quyết định kết quả.
  - KEEPER 2610.41482 đã đưa AIS vào bộ nhớ văn bản; predictive preservation kém reward prediction.

## Discovery 5 · Trạng thái bàn giao: qua kiểm tra hiện tại nhưng làm hỏng việc sau
- **Giả thuyết:** skill/subtask nên được học theo giá trị của trạng thái cuối đối với việc kế tiếp, không chỉ theo postcondition của chính nó.
- **Bằng chứng ủng hộ vấn đề:** SlopCodeBench 2603.24755 (có trang poster NeurIPS 2026; agent tốt nhất qua 14,8% checkpoint); FeatureArc 2610.37434 (62,7% ở stage đầu, 28,5% cho cả feature).
- **Counterexample quyết định:** SWE-Maintain 2610.14768 chạy cùng task, agent, test từ hai lịch sử khác nhau (1.996 cặp). Khi repo kế thừa vẫn qua mọi test cũ và task kế chưa được giải sẵn, bất lợi biến mất: +2,7 điểm, 95% CI [−0,5; +6,1]. 2605.20049: 660 lượt, độ sạch của code không đổi pass rate. SlopCodeBench App. B.3: tương quan erosion với pass rate checkpoint kế gần 0.
- **Nguyên nhân gốc thực sự:** lỗi kế thừa không được phát hiện. FeatureArc: không nhận ra ở 94,9% stage sau một stage hỏng; tỷ lệ qua stage kế 22,6% so với 70,2% (quan sát, chưa kiểm soát độ khó).
- **Prior về cơ chế:** T-STAR 2111.07999 (điều chỉnh phân phối trạng thái cuối theo initiation set của skill sau), ViSkill 2307.16503 (dùng value của toàn task), Deep Skill Chaining; 2607.06256 đặt đúng vấn đề này cho skill VLA do agent điều phối.
- **Quyết định: REJECT.** Tiền đề nhân quả sai trong coding; cơ chế đã có trong robotics.
- **Nhánh phái sinh, lỗi kế thừa:** vấn đề có thật nhưng đã đông: 2610.14768, 2610.37434, 2611.13254, Verify–Backtrack Loop 2610.41564, 2608.25553, 2611.03192. Chưa có insight khác biệt; không mở thành ứng viên.

### Kết quả kill-test và quyết định Discovery 4 · REJECT
- **Đã chạy:** 40 lịch sử (20 có giả thuyết dẫn đầu sai) × 8 summary, qwen3.5:4b. **Lệch so với ghi trước:** 8 summary mỗi lịch sử (4 kiểu × 2), không phải 4. Có xem số liệu giữa chừng ở 8 lịch sử nhưng không đổi thiết kế và không dừng sớm.
- **C trừ O, P(đúng) của bản được chọn:** −0,031 [−0,073; +0,007] toàn bộ; **−0,101 [−0,165; −0,040]** khi giả thuyết sai; +0,038 [+0,016; +0,063] khi giả thuyết đúng. Dấu ngược với giả thuyết. **Tiêu chí loại thứ nhất kích hoạt.**
- **Quan sát phụ (không ghi trước):** summary trung bình tốt hơn lịch sử đầy đủ +0,097 [+0,073; +0,123], đúng ở 37/40 lịch sử. Chọn summary giống lịch sử đầy đủ nhất trên chính chuỗi đánh giá lại làm giảm P(đúng) −0,061 [−0,085; −0,037].
- **Hệ quả cho P5 ("teacher đủ ngữ cảnh có hợp lệ không", đã loại trước đó):** lịch sử trong game không chứa cam kết nào của agent, nên cách giải thích "lịch sử lẫn cam kết" không áp dụng ở đây.

## Tổng kết
Năm vòng, năm hướng bị loại, không có MAIN-TRACK CANDIDATE. Dừng theo điều kiện B. Để tiếp tục, xem mục "Cần thêm bằng chứng gì" trong 18.
