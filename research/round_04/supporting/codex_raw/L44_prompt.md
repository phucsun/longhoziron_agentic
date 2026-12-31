Bạn là người phản biện độc lập, phiên mới. Không sửa file, không gọi tác nhân khác, không Ollama/GPU. Tiếng Việt, tối đa ~350 từ, lỗi quan trọng nhất trước.
Bối cảnh: research/round_04/39_belief_failure_analysis.md vừa sửa theo lượt trước (codex_raw/L43_answer.md trong research/round_04/supporting/). Phần mới: mục G và quyết định F, I, dựa trên supporting/belief/gstop.py, gstop.txt, gwhy.py, gwhy.txt (và carry2.py, why_lib.py, carry_fit.py mà chúng import).
1. gstop.py có lỗi (rò nhãn, thông tin tương lai, ngưỡng, bootstrap, oracle, hoà điểm, logit chưa hội tụ) đổi được kết luận "không ổn định giữa hai nửa" không? Nếu được, tự chạy một biến thể nhỏ (<1 phút, chỉ đọc).
2. Giải thích "vài vòng đuôi còn thiếu bằng chứng, lệch từ ngữ" có được gwhy.txt ủng hộ, hay có giải thích khác mạnh hơn (ví dụ mẫu nhỏ ở mức giữ 90–99%)?
3. Các điểm của L43 đã được sửa đúng chưa? HOLD/REFORMULATE có hợp tiêu chí khoá không?
Nói rõ phần không thấy lỗi. Mỗi lỗi kèm sửa tối thiểu.
