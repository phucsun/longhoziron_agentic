# UR-1 · Trích để ngỏ và hỏi có gắn biến sót khác nhau thế nào trên văn bản thật? (khoá 26/12/2026 trước khi chạy)
MuSiQue diag 16K (đã dùng phát triển; không đụng 397 câu). Kế hoạch VÀNG để cô lập khâu đọc. Mỗi ngữ cảnh chia 4 đoạn ~4K token như PARSER.
U = một lượt mỗi đoạn, liệt kê mọi (chủ thể, giá trị) cho MỌI quan hệ, biến để [any]. B = mỗi chặng một câu hỏi đã điền chủ thể VÀNG, chỉ hỏi trên đoạn chứa bằng chứng.
Đo theo chặng: r_u (U có bộ đúng quan hệ, đúng chủ thể, đúng giá trị), r_uv (chỉ đúng giá trị và quan hệ: lỗi do khớp chủ thể), r_b, bảng 2×2 U×B, n_j (số bộ mỗi quan hệ trên cả ngữ cảnh), token ra. Theo câu: nối đủ bằng U; nối đủ khi vá chặng đứt bằng B; chỉ B.
**Dự đoán (cơ chế "đọc hai kiểu bù nhau"):** P(B đúng | U sót) ≥ 60% và P(U đúng | B sót) ≥ 40%; câu nối đủ: U rồi vá > chỉ B ≥ 5 điểm.
**Bác bỏ:** U rồi vá ≤ chỉ B. Khi đó đọc song song chỉ mua được số lượt, không mua được độ đúng.
B dùng chủ thể vàng nên là cận trên của đọc nối tiếp. So khớp chuỗi là cận dưới.
