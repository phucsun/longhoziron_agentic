Bạn là người phản biện độc lập, một phiên mới. Không sửa file, không gọi tác nhân khác, không gọi Ollama hay GPU. Trả lời tiếng Việt, ngắn, nêu lỗi quan trọng nhất trước.
Yêu cầu gốc của người dùng: đánh giá thuật toán giữ xác suất vị trí bằng chứng như một bài toán quyết định tuần tự; kiểm prior, reader không hoàn hảo, belief khi nhu cầu đổi, greedy; so với nền tảng cổ điển; kiểm chứng độc lập; không làm phức tạp giả; không cần kết luận tích cực.
Bản cần phản biện: research/round_04/38_belief_search_algorithm.md
Mã và kết quả: research/round_04/supporting/belief/ (obs_e2.py, carry.py, prior.py, bel.py, ref_codex.py, test_bel.py, greedy.py, test_small.py, CRITERIA.md, confirm.sh, các file .txt). Dữ liệu log: research/round_04/supporting/parser_pilot/e2.jsonl. TUYỆT ĐỐI không tính gì trên câu từ thứ 140 trở đi: đó là tập xác nhận chưa mở.
Kiểm:
1. Mã đo: khớp đoạn, sổ nguồn, có rò nhãn vàng vào chính sách không, việc chỉ xét vòng "có thể trúng" có thiên lệch theo hướng có lợi cho "quên lịch sử" không, bản Bayes có được cài công bằng không (có bản Bayes nào mạnh hơn mà tôi chưa thử?). Nếu được, tự cài một bản và chạy trên obs_0_140.json.
2. Có suy diễn nhân quả quá mức ở mục 4 không ("do truy vấn khác đi", "bằng chứng âm hết hạn")? Giải thích thay thế?
3. greedy.py và bảng ở mục 5: đúng mô hình không, số liệu khớp file g0/g3/g8.txt không? Ở đó chính sách "quên bằng chứng âm cũ" thua xa khi d thấp: có mâu thuẫn với kết luận mục 4 không?
4. prior.py: so sánh softmax với "thật" có hợp lệ không?
5. Tiêu chí xác nhận C1–C4 có dễ đạt giả không?
6. Bảng đối thủ và tuyên bố đóng góp có nói quá không?
7. Sửa mới của recov/recov.py (hàm du, xet, rrf) và cfgx/cfgx.py (kc, dao, phan) có đúng không; chạy test CPU của chúng.
Mỗi điểm: mức CRITICAL/MAJOR/MINOR, bằng chứng, cách tái hiện, sửa tối thiểu. Nói rõ phần nào không thấy lỗi.
