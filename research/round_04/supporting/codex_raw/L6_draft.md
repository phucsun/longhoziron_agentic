BÀI TOÁN: agent đọc tài liệu dài theo từng phần, chỉ mang theo memory nhỏ bị ghi đè, cuối cùng trả lời câu hỏi nhiều bước chỉ từ memory. Khó: (1) không ghi vì chưa biết quan trọng; (2) đã ghi rồi mất do ghi đè; (3) hết chỗ; (4) ghi sai/nối sai.
HƯỚNG HIỆN TẠI: A. ghép fact trước khi xoá: A→X, X→B thành A→B. Tổng hợp, đọc ngược, 45%: +0,575 so với không ghép; MuSiQue tạm 47 câu +0,02 [-0,06;+0,13]; 100 câu đang chạy. B. ghi câu trích trước, gán chủ thể sau: bỏ. C. dành một phần memory cho thông tin chưa rõ liên quan: chưa thử, chỉ dựa trên một câu sai.
SO SÁNH (nhược điểm; [TG]=tác giả nêu, [SL]=Claude suy luận từ cơ chế, chưa đo)
- MemAgent 2507.02259 (ICLR 2026 oral): ghi đè một khối memory, RL. MHM-LRU đo giữ thông tin <30% ở 896K token.
- ReMemR1 2509.23040 (ICLR 2026): cho gọi lại memory cũ. Nêu đích danh "premature pruning of latent evidence". [SL] chỉ gọi lại được điều từng ghi, điều chưa từng ghi thì mất.
- InfMem 2602.02704 (COLM 2026): tự kiểm đủ bằng chứng, tìm lại trong tài liệu bằng BM25, nén, dừng sớm. [SL] phải truy cập lại toàn văn, không hợp dữ liệu chỉ đến một lần; tìm theo từ khoá yếu khi chưa biết tên trung gian (số của ta: recall@3 0,40 chưa biết tên, 0,87 đã biết).
- GRU-Mem 2602.10560 (preprint): cổng cập nhật/dừng. [SL] cổng đóng nhầm thì mất bằng chứng, dừng sớm có thể bỏ lỡ.
- MHM-LRU 2607.01523 (NeurIPS 2026): chia memory nhiều ngăn, mỗi lượt chỉ sửa một ngăn. [TG] số ngăn cố định. [SL] không sửa lỗi chưa từng ghi.
- PGM 2611.39321 (preprint): đọc lướt cả tài liệu rồi đọc kỹ lần hai. [TG] chưa hỗ trợ context tăng dần. [SL] cần hai lượt.
- PARSER 2609.06702 (preprint): agent con đọc song song mọi đoạn, agent chính hỏi nhiều vòng. [SL] phải giữ toàn văn và gọi lại mọi đoạn mỗi vòng.
- MemDuet 2610.19928 (preprint): model nhỏ chọn đoạn, model lớn ghi. [TG] model nhỏ bỏ sót thì không cứu được; kém lợi thế ở input ngắn.
- 2607.17545 (preprint): chọn giữ hay nén theo ngân sách. [TG] tách khỏi khâu tìm kiếm. Trùng một phần với hướng A.
- CLM 2609.37725 (Meta, preprint): model tự sửa context như sửa file. [SL] xoá nhầm vẫn mất.
- LCLM 2606.09659 (Meta, preprint): model nhỏ 0,6B nén văn bản thành vector cho model 4B. [SL] không đọc/kiểm được bằng mắt, cần pre-train gần 400B token.
KHOẢNG TRỐNG: các bài cứu thông tin bỏ sót đều cần đọc lại nguồn (PGM, InfMem, PARSER) hoặc chỉ cứu được cái đã ghi (ReMemR1, MHM). Còn hở: chỉ đọc một lượt, không giữ nguồn, bằng chứng chưa rõ liên quan. Vấn đề không mới (ReMemR1, PGM đã nêu), chỉ cách xử lý có thể mới, chưa kiểm novelty. Hướng A nhiều khả năng không đủ thành đóng góp.
