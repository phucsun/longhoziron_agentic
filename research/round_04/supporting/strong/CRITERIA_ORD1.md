# ORD-1 · Kiến trúc đọc nối tiếp có phụ thuộc thứ tự một cách cấu trúc không? (khoá 26/12/2026, trước khi chạy)
Gốc: Chain-of-Agents (2406.02818, NeurIPS 2024), lời nhắc worker/manager nguyên văn Bảng 9. Thăm dò, dữ liệu hư cấu, đáp án duy nhất theo cấu tạo.
Câu 3 chặng (tác giả → nơi sinh → sông). 4 đoạn đọc nối tiếp, mỗi đoạn trộn câu đệm. `m` = số dữ kiện cùng quan hệ cạnh tranh ở mỗi chặng. Thứ tự: xuôi (tác giả trước) hoặc ngược (sông trước). Nội dung hai thứ tự giống hệt nhau.
**Nhánh:** COA = nguyên văn. KEEP = COA + một câu "giữ mọi dữ kiện có thể khớp bất kỳ bước nào" (đối chứng heuristic rẻ). REL = kế hoạch từ câu hỏi, 4 worker ĐỘC LẬP liệt kê cặp (chủ thể, giá trị) cho mọi bước với biến để trống, mã nối. FULL = đọc một lần toàn bộ.
Bộ nhớ truyền giữa các tác tử: COA/KEEP tối đa 400 token đầu ra (cùng mức cho mọi m); REL không truyền, mỗi worker tối đa cùng mức x số đoạn như nhau; báo token thật.
**Dự đoán:** (1) COA: xuôi − ngược tăng theo m; (2) REL: xuôi = ngược ở mọi m.
**Bác bỏ hướng:** ở m lớn nhất, COA ngược ≥ COA xuôi − 10 điểm với cả hai model; hoặc KEEP đạt ≥ REL − 5 điểm ở cả hai thứ tự với token không hơn.

**Bổ sung sau 1 câu chạy thử, trước phép chính:** mã cắt cứng tóm tắt COA/KEEP ở 300 từ (CLI không chặn được độ dài). Thêm KEEPX = KEEP không giới hạn độ dài. REL lưu bảng ngoài ngữ cảnh model, nên bộ nhớ ngoài của REL là O(m): phải so với KEEPX. Bác bỏ thêm: KEEPX đúng ≥ REL − 5 điểm ở cả hai thứ tự VÀ token ≤ 1,2 lần REL.
**Thêm nhánh MR (LLM×MapReduce, ACL 2025, lời nhắc nguyên văn từ mã, bỏ mảnh "[NO INFORMATION]" như bản gốc) trước khi xem kết quả nào của m=40.** Dự đoán: MR không phụ thuộc thứ tự nhưng mất dữ kiện chưa gắn biến khi m lớn.
**Thêm MRK (MR không vứt mảnh) SAU khi thấy MR = 0/24:** đối chứng sửa rẻ nhất, chọn sau khi xem số nên chỉ là thăm dò.
