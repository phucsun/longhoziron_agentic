Bạn là người phản biện độc lập, phiên mới. Không sửa file, không gọi tác nhân khác, không Ollama/GPU, mã tự viết < 1 phút. Tiếng Việt, tối đa ~650 từ, lỗi quan trọng nhất trước. Thư mục research/round_04/.
Kiểm 40_stopping_reformulation.md và supporting/stopping/ (build.py, levels.py, est.py, theory.py, hazard.py, lossy.py, exh.py, stop_global.py, p7_room.py, replay.py, e2_prompt_check.py, an_st.py, test_st.py, CRITERIA.md, queue_st.sh và các .txt). ST-1 CHƯA chạy; đây là lúc sửa.
1. Mã: lỗi nào đổi được kết luận hoặc làm hỏng ST-1? Đặc biệt an_st.py (học SB bằng hồi quy, chi phí, nội suy, K0–K3, bootstrap, rò nhãn hay tương lai trong đặc trưng), replay.py (so với parser_pilot/e2.py), queue_st.sh (có chen vào hàng đợi đang chạy không).
2. Tính lại độc lập ít nhất ba số: 36% số vòng của câu hết lượt; trần 6 bớt 27% và 3,5% câu mất bằng chứng; 66/87 so với 9/49; 59/13/52.
3. Câu nào nói quá? Nhất là "trần đã lấy phần lớn dư địa", đánh giá H1–H10, "chỉ còn khoảng 3 điểm", bảng mục 6, và quyết định ngừng luật dừng đặc trưng rẻ: có loại sớm không?
4. Kết quả lý thuyết mục 2 đúng trong điều kiện nào, sai khi nào (ví dụ nhiều dữ kiện, d đổi theo truy vấn)?
5. Cơ chế mục 7: phản ví dụ mạnh nhất, khác RA (arch_pilot/p8_closed.py) thật không, và phép thử rẻ nhất để bác bỏ.
Nói rõ phần không thấy lỗi. Mỗi lỗi kèm sửa tối thiểu.
