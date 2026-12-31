# #0057 · Checkpoint (đọc tệp này trước khi làm tiếp)

**Trạng thái (31/12/2026):** đã nhận /goal; CHỜ prompt chi tiết #0057 của người dùng. Chưa có protocol, thuật toán hay thí nghiệm nào.

**Bài toán duy nhất:** suy luận hành động phục hồi an toàn và hiệu quả dưới bất định về thời điểm đọc.

**Ràng buộc:** giữ nguyên protocol #0053–#0056; không API trả phí; không đổi cluster, kernel, ledger, production runtime. Phép dùng namespace ở #0056 không áp dụng cho #0057. Không commit khi chưa được yêu cầu.

**Kế thừa từ #0056** (`../async56/THEORY.md`, `solve56.py`, `oracle_codex.py`, `asim.py`)
- T12: coNP-đầy đủ chỉ do vị trí đọc ẩn. Cần người/Codex kiểm độc lập lại phép quy.
- T13c: biết hàm + tổ tiên rời nhau thì lan truyền cục bộ chính xác.
- T15: bản cuối (drain cả nón nhân quả) chưa được rà lại.
- Điểm yếu chính: phần thuật toán chỉ là gộp trạng thái + SAT; "đọc mọi latch" cũng đúng hoàn toàn trên cluster.

**Câu hỏi ứng viên, chưa chốt**
1. Khoảng giữa T12 và T13c: tham số cấu trúc nào làm bài toán dễ, và có thuật toán chính xác theo tham số đó không?
2. Khi được đọc thêm với chi phí: chọn ít lượt đọc nhất để chứng nhận mọi hành động. Độ khó, thuật toán, cận so với tối ưu?
3. Khi nào đọc latch cũng không đủ (T10), và hành động nào vẫn an toàn?

**Bước tiếp:** đọc prompt chi tiết, đối chiếu với danh sách trên, giao Codex giải độc lập trước khi chốt thiết kế.

## Checkpoint 1 (sau khi nhận prompt chi tiết)
- Codex lượt 1 (giải độc lập) đang chạy nền: codex/turn1.md.
- ve57.py: thuật toán cấu trúc (bổ đề độc lập thời gian → CSP trên DAG read-from + θ; lan truyền tập; khử bucket trên vùng còn bất định). check57.py: khớp SAT #0056 trên 119.445 ca, khớp oracle Codex trên 15.632 ca (seed v1–v4, dev).
- theory57.py: hard (δ=1, D=2, một write agent, copy/NOT/AND/OR; 641 ca, 0 lệch), mono (đơn điệu: bounds chính xác trên 1,05 triệu latch; không đơn điệu sai 3.247), struct (θ đã biết + độ sâu 1: lan truyền chính xác 38.235/38.235; θ chưa biết thì không).
- Literature: CQA dưới khóa chính (Koutris–Wijsen; Figueira et al. ICDT'23, arXiv 2301.08482): mỗi khối chọn một tuple = mỗi write chọn một lớp; OR-databases (Imielinski–van der Meyden–Vadaparty JCSS 1995); bucket elimination (Dechter AIJ 1999); maximal causal model (Huang–Meredith–Rosu PLDI 2014).
- Tiếp: gen57.py (copy asim + lpool, kinds), exp57.py (scale + decide), dev → khóa → seed xác nhận.

## Checkpoint 2
- Codex lượt 1 xong (codex/turn1.md): cùng ranh giới độ khó δ=1; gadget OR/XOR (gadget_codex.py, 714 ca, 0 sai).
- Đã khóa PROTOCOL57.md (lock57.sha256, sửa đổi 1 → lock57b.sha256). Xác nhận xong: conf/ (decide, check, theory_*, scale_*, hard.*), conf/summary.txt. P1–P6 đạt.
- THEORY57.md viết xong (L1, T2–T8, bảng độ phức tạp, ngữ nghĩa).
- Báo cáo nháp: codex/0057_2026-12-31_structure_aware_async_recovery.md (mục 15, 17 chờ Codex).
- Codex lượt 2 (lý thuyết) và 3 (cài đặt) đang chạy nền → codex/turn2.md, turn3.md. Sau đó: sửa theo phản biện, lượt 4 (phản biện A*), cập nhật METHOD/HANDOVER/STATUS/log/README, manifest evidence.sha256.

## Checkpoint 3 · #0057 HOÀN TẤT một chu kỳ
Codex 4 lượt xong; sửa theo phản biện; ablation hậu nghiệm (post/); báo cáo, METHOD, HANDOVER, STATUS, log, README đã cập nhật; evidence.sha256 đã tạo. Bước tiếp: xem mục cuối báo cáo #0057.
