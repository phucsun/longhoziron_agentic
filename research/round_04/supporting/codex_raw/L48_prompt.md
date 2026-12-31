Bạn là người phản biện độc lập, phiên mới. Không sửa file, không gọi tác nhân khác, không Ollama/GPU, mã tự viết < 1 phút. Tiếng Việt, tối đa ~550 từ, lỗi quan trọng nhất trước. Thư mục research/round_04/.
Kết luận chính của 40_stopping_reformulation.md vừa ĐẢO: đổi thước đo từ "vòng còn ≥1 chunk trúng" sang "từng chunk trúng" làm bộ ước lượng dừng cục bộ từ không ổn định thành −15,5%/−21,6%. Hãy cố bác bỏ.
1. Tự viết mã riêng (chỉ đọc supporting/belief/obs_0_140.json, obs_140_256.json; không import est/strict_*): khớp logit det ~ [loc, min(t,8)/8, độ giống Jaccard lớn nhất với truy vấn cũ, bỏ stopword] trên một nửa, đo nửa kia; số chunk/vòng để giữ 90–99% chunk det; so chỉ-loc và oracle miss. Khớp số trong strict_check.txt không?
2. Thước mới có thiên vị gì không (vòng đầu chiếm nhiều chunk trúng; một đoạn có thể được tính nhiều lần vì hụt rồi trúng; loc phụ thuộc sổ lấy từ việc đọc hết)? Có thước thứ ba hợp lý nào (ví dụ độ phủ đoạn vàng cuối cùng theo câu) làm kết luận đổi lại không? Tự tính nếu được.
3. Mục 5 (H1–H10), "+0,1% [−1,4; 1,1]" cho belief vị trí, và mục 7 có nói quá không? Có đang chọn thước có lợi không?
4. Các lỗi của lượt 47 (codex_raw/L47_answer.md) đã sửa đúng trong supporting/stopping/an_st.py, build.py, queue_st.sh, CRITERIA.md, test_st.py chưa? Còn lỗi nào chặn việc chạy ST-1?
Nói rõ phần không thấy lỗi. Mỗi lỗi kèm sửa tối thiểu.
