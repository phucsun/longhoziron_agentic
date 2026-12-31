# 07 · Phản biện của Codex và cách xử lý

Mọi kết quả dưới đây lấy từ lượt chạy `codex exec` thật ở chế độ read-only. Output nguyên văn nằm trong `supporting/codex_raw/`. Đồng thuận giữa hai mô hình không được dùng làm bằng chứng; mỗi điểm quan trọng được kiểm lại từ bài gốc, phép tính hoặc mô phỏng.

| Lượt | File | Nhiệm vụ |
|---|---|---|
| Task A | `A.md` | Phủ định novelty của RQ1, RQ2 |
| Task B | `B.md` | Kiểm toán học, thống kê, kiến trúc |
| Task C | `C.md` | Reviewer khó tính |
| Review D1, D2, D3 | `RD1.md`, `RD2.md`, `RD3.md` | Ba phiên mới, độc lập |
| Review D2 bản thu hẹp | `RD2p.md` | Phiên mới sau khi đổi câu hỏi |
| Rà soát bản tích hợp | không có output | **Chưa hoàn tất.** Lệnh dừng giữa chừng vì tài khoản Codex hết hạn mức |

**Chưa có phản biện Codex cho bản tích hợp cuối.** Codex đã phản biện độc lập cả ba hướng và bản D2 thu hẹp, nhưng chưa kiểm cách viết lại trong 00–09, các gate trong 09, và ba bài Claude tìm thêm sau `RD2p` (DCB, 2612.10564, CreditBench). Claude tự đối chiếu một số con số chính với bài gốc và chạy lại `flips.py`, `replicate.py`; việc đó không thay được một phản biện độc lập. Prompt để chạy lại: `supporting/final_review_prompt.txt`.

## Điểm theo 10 tiêu chí (1–5)
Bảy tiêu chí đầu: cao là tốt. Hai tiêu chí rủi ro: cao là xấu. Riêng Compute cost, các lượt chấm không thống nhất chiều thang, nên đọc kèm ghi chú.

| Tiêu chí | D1 | D2 bản đầu | D2 thu hẹp | D3 |
|---|---:|---:|---:|---:|
| Originality | 2 | 2 | 3 | 2 |
| Scientific significance | 4 | 4 | 4 | 3 |
| Technical depth | 3 | 2 | 3 | 2 |
| Soundness | 2 | 2 | 2 | 2 |
| Generalizability | 2 | 2 | 2 | 2 |
| Feasibility | 4 | 3 | 3 | 3 |
| Reproducibility | 4 | 2 | 4 | 3 |
| Compute cost | 2 (nhẹ) | 2 (ghi là tốn) | 4 (tốn) | 4 (tốn) |
| Risk of incremental | 5 | 5 | 4 | 5 |
| Risk of concurrent | 4 | 5 | 5 | 4 |
| **Phán quyết của Codex** | **REJECT** | **REVISE** | **REVISE** | **REJECT** |

Điểm originality 3 của D2 thu hẹp được chấm khi Codex chưa nêu DCB (2612.36782), 2612.10564 và CreditBench (2612.35807). Claude cho rằng mức hợp lý sau khi tính ba bài này là 2 đến 3.

## Phản biện làm thay đổi kết luận
1. **RD1: Kline & Walters 2021 đã có phần toán.** Claude kiểm bài gốc, đồng ý. Claude tìm thêm 2611.33943, bài lấy nốt phần thực nghiệm. D1 bị loại.
2. **RD1: không vượt mốc A/A không có nghĩa là vô hại.** Phản ví dụ: 80% task có (p₀,p₁) = (0,2; 0,1), 20% có (0,8; 1), hiệu bằng −0,016. Đúng. Cách diễn giải đã sửa.
3. **RD3: số 0,65 so với 0,38 gây hiểu nhầm.** Luôn giữ đạt 0,92. Đúng, đã rút.
4. **RD2: đảo nhãn không xoá thông tin nhãn.** Đúng. D2 đổi từ câu hỏi về nhãn sang câu hỏi về δ và transfer.
5. **RD2p: CoEvolve là tiền lệ gần hơn mọi bài đã nêu.** Claude đọc bài gốc, xác nhận. Tuyên bố "lần đầu" bị bỏ.
6. **RD2p: hai lượt cùng prefix chỉ có một điểm phân kỳ đầu tiên.** Muốn so điểm δ cao với điểm ngẫu nhiên phải có nhiều cặp lượt chạy cho mỗi task. Pilot đã thêm điều kiện này.
7. **RD2p: cận trên dưới +5 điểm không chứng minh "attribution không quan trọng".** Đúng. Kết luận bác bỏ đã thu hẹp theo.

## Bất đồng và cách phân xử
| Vấn đề | Các bên | Bằng chứng phân xử | Kết quả |
|---|---|---|---|
| Conditioning có đổi dấu lợi ích không | A, C: không, nếu skill không tác động khi chưa mở. B: có | Phản ví dụ trạng thái ẩn, mô phỏng, 2609.33153 §3.5 | B đúng với baseline độc lập như SkillForge |
| Hướng nào nên ưu tiên | A: admission regret. C: RQ2 trước | Mô phỏng 6/6 bất lợi; COBRA, PAWL, PACE | Cả hai bị loại |
| "3/172 contrast khác 0" trong 2608.19760 | Claude dùng để lập luận replay rất nhiễu. Codex: số này theo khoảng tin cậy đồng thời cho năm nhánh | Codex đọc đúng định nghĩa | Không áp thẳng con số này cho thiết kế hai nhánh |
| D2 có đáng làm tiếp không | Codex: REVISE, đáng pilot rẻ. Claude: nghiêng về REJECT vì SkillSandbox §5.1 | Chưa có dữ liệu ở cấp quyết định | Cho phép đúng một phép thử rẻ, xem 08 |

Chưa có bằng chứng phân xử dòng cuối. Phép thử loại sớm trong 09 là cách rẻ nhất để có.
