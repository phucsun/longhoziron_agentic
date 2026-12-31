# #0060 · 31/12/2026 · Chứng nhận cấp hành động và chọn log khi log thiếu

Chỉ offline. Không dùng API trả phí, không chạm cluster, kernel, ledger, EXEC-27 hay runtime. Không commit.
Lý thuyết: [THEORY60.md](../research/round_04/codex_recovery/async60/THEORY60.md). Mã: `research/round_04/codex_recovery/async60/` (`act60.py`, `sat60.py`, `scale60.py`, `obs60.py`).
Codex: lượt 1 giải độc lập, lượt 2 phản biện đối kháng. Cả hai hoàn tất.

## 1. Current method and remaining limitations

#0059 có S′ (chi phí 2^{k_c}), cận ETH và phép nhúng bất đồng bộ. Các kết quả này đều ở cấp trạng thái. Recovery cần cấp hành động: có hành động nào an toàn trên mọi thế giới không, và nên đọc thêm log nào.

## 2. Root-cause analysis

- S′ trả lời được "trạng thái nào có thể xảy ra", nhưng tốn 2^{k_c} ngay cả khi hành động hiển nhiên an toàn.
- Câu hỏi cấp hành động có thể cần ít thông tin hơn. Điều chưa biết là cơ chế nào khai thác được khoảng trống này.

## 3. Proposed architectural improvement

Hai cơ chế được thử:
- **(i) SCR:** nới lỏng bằng tách nút, cộng CEGAR. Kế thừa Clarke và cộng sự (CEGAR) và Choi–Darwiche (relax–compensate–recover).
- **(ii) MINLOG-IHS:** chọn tập log nhỏ nhất để nhãn an toàn được quyết định, giải bằng implicit hitting set trên SAT hai bản sao.

## 4. Why the improvement should work

- **SCR:** nới lỏng cho tập cha của các thế giới thật, nên chứng nhận ở gốc là an toàn. Lá mà mọi nút Z đã được gán hoặc bị buộc là chính xác theo S′.
- **IHS:** mỗi cặp trái nhãn sinh ra một ràng buộc cần thiết D. Hitting set nhỏ nhất của các D đã thu là tối ưu ngay khi SAT trả UNSAT.

## 5. Mathematical formulation and algorithm

Xem THEORY60, mục 1–4.
- COMMON-SAFE ⇔ Φ ∧ ¬Safe UNSAT. Bài toán coNP-đầy đủ; có tham số treewidth w_a theo phần chạm tới hành động (Codex).
- MINLOG ∈ Σ₂P. Độ khó Σ₂ còn mở.

## 6. Experimental evidence

Kiểm đúng đắn và so sánh phát triển, chưa có protocol khóa trước:

| Phép thử | Kết quả |
|---|---|
| SCR so với vét cạn | 102.626 instance, 0 sai; 86% hành động an toàn có k_c > 0 được chứng nhận với ít hơn k_c lần gán |
| SCR so với SAT trực tiếp (n = 30–60, k_c tới 25) | 600/600 trùng kết luận; SAT mất ~0,07 s mỗi nhóm, SCR tới 60,7 s ở nhóm khó nhất |
| IHS so với vét cạn tập con | 330.560 instance (gồm lần chạy lại sau sửa), 0 sai; 24,7% không quyết định được bằng log factual |

## 7. Comparison with previous versions

- Câu hỏi chuyển từ "trạng thái nào" (#0058/#0059) sang "hành động nào, đọc log nào".
- Mẫu "SAT đã đủ cho truy vấn coNP đơn lẻ" lặp lại lần thứ hai, sau #0057.

## 8. What has been retained, modified and removed

- **Giữ:** S′, cận E, H.
- **Bỏ:** giả thuyết "SCR tốt hơn SAT" trên phân phối đã thử.
- **Thêm:** MINLOG-IHS.

## 9. Remaining scientific challenges

1. Độ khó Σ₂ của MINLOG.
2. Chọn log thích nghi (cây quyết định).
3. Chế độ nhiều truy vấn, nơi SCR có thể thắng (Codex).
4. Probe chủ động khi log thụ động không đủ.
5. Mức liên quan trên workload thật.

## 10. Next concrete method-development iteration (#0061)

Xác nhận có kiểm soát, với protocol khóa trước và seed mới:
- **E1:** MINLOG, so IHS với hai baseline: liệt kê tập con theo kích thước kèm SAT, và greedy.
- **E2:** nhiều truy vấn trên cùng log, SCR so với SAT, để kiểm chế độ Codex nêu.
- **Track C:** ánh xạ cơ chế k8s sang (F, log đầy đủ hay thiếu, k_c), chỉ đọc.

## Core Methodological Contribution

- **Học được:**
  - Với truy vấn chứng nhận đơn lẻ, CDCL hiện đại đã nắm cấu trúc. Các cơ chế cấu trúc (khử biến #0057, SCR #0060) chỉ thắng phép liệt kê, không thắng SAT.
  - Phần mà SAT không làm trực tiếp được là bài toán Σ₂: chọn quan sát.
- **Cơ chế:** MINLOG-IHS, chính xác và tối ưu. Kế thừa implicit hitting set, test cover và CEGIS; Codex xếp cơ chế này vào loại lược đồ quen thuộc.
- **Khác công trình gần nhất:** vũ trụ là các cặp thế giới phản thực ẩn trong ngữ nghĩa đọc bất đồng bộ. Gần với diagnosability và đặt cảm biến trong DES, nhưng chưa kiểm tài liệu cụ thể.
- **Tự đánh giá:** chủ yếu là giới hạn cộng ứng dụng cơ chế đã biết. **Chưa có đóng góp thuật toán bảo vệ được trước reviewer A*.**

## Strategic review

- Sau bốn vòng (#0057–#0060), bằng chứng nhất quán cho thấy *phần lý thuyết giới hạn* (dichotomy, H, E, nhúng) là phần vững nhất. Phần thuật toán liên tục bị SAT hoặc kỹ thuật chuẩn phủ.
- Theo mục 20, đây chưa phải lý do đổi hướng. Nhưng #0062 phải đánh giá thẳng: dự án nên định vị là bài phân loại độ phức tạp cộng bộ giải, chứ không phải "thuật toán mới".
