Bạn là cộng tác viên độc lập, phiên mới. Không sửa file, không gọi tác nhân khác, không Ollama/GPU. Tiếng Việt, tối đa ~800 từ. KHÔNG đọc obs_140_256.json, *_140_256.txt hay câu E2 thứ 140 trở đi.
Người dùng yêu cầu: không vội loại ý tưởng; hiểu vì sao chạy/không chạy, sửa đúng thành phần hỏng, nhưng không cứu bằng mọi giá.
Tài liệu: research/round_04/39_belief_failure_analysis.md. Mã: research/round_04/supporting/belief/ (why.py, why_lib.py, repair.py, filt.py, ladder.py, obs_e2.py nhánh p7, confirm3.sh, phần cuối CRITERIA.md) và obs_0_140.json, why_0_140.txt, filt_0_140.txt, ladder.txt.
Làm hai vai:
A. Phản biện: lỗi mã hoặc lập luận có thể đổi kết luận (tính nhân quả của cập nhật F theo thời gian, rò rỉ nhãn, cách chọn ngưỡng, so sánh "giữ r% vòng trúng", ladder có đúng Bayes không, tỉ số trúng/dự đoán có bị thiên lệch chọn mẫu). Kiểm số trong tài liệu. Tiêu chí C5–C7 và 112K có dễ đạt giả không, và có tự mâu thuẫn không?
B. Phát triển: nếu BẮT BUỘC làm phương pháp này chạy tốt, sửa đúng một thứ gì tiếp theo, vì sao, dự đoán có số, phép thử rẻ nhất? Có thể tự chạy thử trên obs_0_140.json (nhớ đó là tập thăm dò).
Mỗi lỗi: mức, bằng chứng, sửa tối thiểu.
