# #0063–#0064 · Checkpoint (đọc trước khi làm tiếp)

**Goal (31/12/2026):** hai vòng chuyên sâu cho bài toán "The Complexity of Counterfactual Recovery and Observability in Asynchronous Agents". Sau #0064 làm strategic review rồi dừng.

**Ưu tiên:**
1. Phân loại độ phức tạp của chọn log.
2. Tách giá trị thông tin khỏi độ khó tính toán.
3. Log giá trị so với log provenance.
4. Hardness, tractability và structural separation trong các lớp cơ chế có ý nghĩa.
5. Phần thật sự khác literature.

**Ràng buộc:** không phát triển solver cạnh tranh SAT; không đổi hướng; không engineering. Không API trả phí; không đổi Kubernetes, kernel, ledger, runtime, EXEC-27 hay protocol đã khóa. Không commit. Nếu Codex hết hạn mức thì Claude làm tiếp một mình.

**Kế thừa:**
- D, H, S′, E (đã kiểm toán, 2^{Θ(k_c)});
- THEORY62: P1 (k_c không đơn điệu), P2 (provenance an toàn), P3 (bất biến), P4 (đã sửa), P5, P6;
- MINLOG ∈ Σ₂P, giải bằng IHS (THEORY60).

**Câu hỏi mở chính:**
- (a) MINLOG có Σ₂-đầy đủ không, và trong lớp cơ chế nào (M, L)?
- (b) Phân loại chọn log giá trị theo cấu trúc.
- (c) θ chưa biết.

**Trạng thái:** chờ prompt chi tiết. Đã gửi Codex lượt 1 (giải độc lập câu (a)).
