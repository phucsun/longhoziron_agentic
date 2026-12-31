Bạn là người phản biện độc lập, phiên mới. Không sửa file, không gọi tác nhân khác, không Ollama/GPU, mã < 1 phút. Tiếng Việt, tối đa ~500 từ. Thư mục research/round_04/.
Yêu cầu người dùng (tóm tắt): tách phủ/đủ/trả lời được; mổ 59 vòng mở lại; phân loại 24 câu hết lượt; can thiệp ghép cặp; phân bố tiết kiệm; baseline mạnh, tách lợi ích ép trả lời; tính sạch dữ liệu; ra phương pháp chạy được; không bịa, không nói quá.
Phản biện 41_actions_and_termination.md và mã supporting/actions/{loop,test_loop,ax1,an_ax,test_ax,gate_fit}.py, CRITERIA_AX1.md, OVERLAP.md, queue_ax.sh.
1. Lỗi MÃ làm sai kết quả: loop.py nhánh PARSER/B1 có tương đương e2.py (KEEP=0/1) không (thứ tự, lọc unknown, điều kiện 55000 ký tự, cách chấm có quy tắc in đậm)? CLOSE có đúng pseudocode, có rò nhãn vàng? Baseline có bị làm yếu không? chạy test nếu được (PYTHONDONTWRITEBYTECODE=1).
2. AX-1: trạng thái, ngân sách khớp, tiêu chí, phép chọn theo tầng, an_ax có tính đúng không; nhầm lẫn nào làm O hoặc N trông tốt giả?
3. Số nào trong 41 lệch nguồn (summary.txt, savings.txt, labels*, reopen_codex.txt)? Câu nào nói quá? Đặc biệt chặn dừng 2·(2N+1), "7 câu đều tự lấy lại", 26 câu dư địa, so với CGDP (bản text: /private/tmp/claude-501/s/857008143190/scratchpad/r9/2605.07042.txt), ACE và A-RAG (…/r11/2601.08747.txt, 2602.03442.txt).
Nêu CRITICAL/MAJOR/MINOR kèm cách sửa tối thiểu, và nói rõ có phải hoãn AX-1 không.

Bổ sung: loop.py CLOSE là bản 2 (mở mọi đoạn điểm cao chưa xem). Kiểm trigger.py và bảng "bản 1 hỏng" (22/10/5/18/2 câu), parity.py, và việc bản 2 được chọn sau khi nhìn dữ liệu đã nêu đủ rõ chưa.

Thêm: kiểm arch_pilot/p5a_p6.py và p6.py theo tiêu chí P5a, P6 khoá ở arch_pilot/CRITERIA.md, tiêu chí nhánh S ở parser_pilot/CRITERIA.md dòng 29, và mục "B1 xong" cuối research_log.md (tự tính lại từ e2.jsonl, e2s.jsonl).

CẬP NHẬT QUAN TRỌNG. Đọc thêm 42_close_dissection.md và supporting/close/ (dissect, progress, guard_log, fair_cap, frontier, look2, strong_bm25, an_dev1, CRITERIA_DEV1.md, queue_dev1.sh). loop.py đã thêm look=. Giới hạn trả lời nâng lên ~800 từ. Ưu tiên:
(a) TỰ VIẾT ít nhất 5 phản ví dụ/test mới (heredoc, không ghi file) cho loop.py: CLOSE khớp đặc tả trong 41 mục 6; look khớp 42 mục 6; nhiều truy vấn trong một lượt; đáp án rỗng; hết lượt đúng lúc đang xem lại; look khi còn 0 lượt.
(b) Bảng V1→V2 (17→6→2), "trần 4–5 + 5 đoạn BM25" thắng CLOSE: cách tính có công bằng không? kết luận REJECT luật dừng có quá mạnh khi chỉ dựa trên cắt log?
(c) DEV-1: có phân biệt được H-a..H-d không, tiêu chí có kẽ hở không, có phải hoãn không?
(d) Câu nào trong 42 nói quá hoặc lệch số.
