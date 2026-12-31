## 1. PARSER — chưa nên chạy tập chính

**Thiết kế hiện tại không phân xử được hai giả thuyết.** B có thể thắng dù agent đọc hoàn toàn đúng; D có thể thua dù Claude đúng.

### Các lỗi có thể đảo kết luận

1. **B vô tình cấp cả năng lực lập kế hoạch.** `oracle.py:46–52` cấp mắt xích tiếp theo bất kể agent chính hỏi gì, kể cả khi chưa từng hỏi đúng thực thể. B−A đo đồng thời lỗi truy vấn, đọc và định hướng suy luận. Sửa bằng cách chỉ cứu `Unknown` khi truy vấn thực sự đòi hỏi mắt xích đó. Gắn nhãn thủ công trên 40 câu nếu cần. Giữ B hiện tại làm oracle rộng.

2. **B xoá bằng chứng đúng rồi ghi nhận như đã giao.** `oracle.py:52–55` thay toàn bộ finding cùng chunk, nhưng `got` vẫn tính `new`. Ngay lượt đầu của B trong `dev16.jsonl`, Pakistan bị thay bằng câu về Hindu trong cùng chunk. **29/40 câu chính có ít nhất hai mắt xích chung chunk** theo cách chia hiện tại. Sửa bằng cách giữ danh sách finding và tính `got` từ nội dung thực sự hiển thị.

3. **Không quan sát được chính biến đang tranh luận.** `oracle.py:40–44` gộp `Unknown`, lỗi parse và phản hồi bị loại. Bản gốc `subagent_sp.py:49–55,72–74` dùng stop sequence và `matched_stop`; pilot tìm `'nknown'` ở bất kỳ đâu. Lưu phản hồi thô, phân biệt từ chối thực sự, chuỗi dừng giữa câu, lỗi định dạng và trả lời sai. `run.py:128–135` cũng cần kiểm tra trường stop thực tế.

4. **D chỉ lọc nhiễu.** `oracle.py:20–21,43–46` dùng độ phủ từ 90%, không kiểm tra quan hệ, còn loại finding hữu ích ngoài đoạn vàng. `sent():18–19` có thể chọn câu chứa đáp án nhưng thiếu quan hệ. Kiểm tra thủ công các trích dẫn quyết định. Thêm nhánh **B+D** để đo tương tác và nhánh cho agent chính trả lời lại một lần từ toàn bộ finding A đã nhận, trên các câu xác nhận đủ bằng chứng. Nhánh sau trực tiếp kiểm tra Claude.

5. **Cổng năng lực bị nhiễu bởi hành vi gọi tool.** `oracle.py:32–57` chỉ giao vàng khi có truy vấn. Cả sáu dòng `dev16` đều hết vòng; E3 đã nhận đủ vẫn không trả lời. Dòng đầu `dev16b` cũng hết 16 lượt. Thêm E3 một lượt, giao đủ ngay từ đầu, bắt buộc trả lời. Tách thất bại kết thúc khỏi thất bại suy luận. Đồng bộ chỉ số phụ với `eval.py:570–578` vì `oracle.py:58` thiếu fallback `**...**`.

6. **Ngưỡng bỏ quá mạnh.** `CRITERIA.md:8–11` cho bỏ khi ≤3 điểm dù n=40, tức chỉ một câu thắng ròng. Dùng khoảng tin cậy ghép cặp; chỉ bỏ khi cận trên dưới mức lợi ích đáng theo đuổi. Khóa trước kiểm định một/hai phía và quy tắc xem lại ở n=100. So trực tiếp B−D, tránh suy ra ưu thế từ hai kiểm định riêng.

## 2. Hướng A — bỏ cấu hình đã khóa, giữ câu hỏi nghiên cứu

Kết quả bác bỏ lợi ích +10 điểm của **phép co chuỗi hiện tại** trong điều kiện đã thử. Cả hai nhánh đều nối chuỗi (`arms.py:10–26`); khác biệt là xoá nút trung gian (`30–32`). Chưa bác bỏ việc nối trước khi xoá, mọi cơ chế nén, hay bài toán memory dài hạn.

**Phát hiện quan trọng từ 100 dòng:** trong 55 câu cả hai còn đường suy luận, ghép thắng 1, thua 15. Tổn thất tập trung ở khả năng sử dụng biểu diễn. `derivable` cho phép nhảy qua nút đã xoá (`arms.py:45–56`), còn Gemma phải hiểu ký pháp ghép (`main.py:7–25`). EM đủ 38% củng cố nghi vấn này. LLM 5% cũng chịu bất lợi ngân sách vì `main.py:38–43` tính trên văn bản dài hơn `arms.py:7–9`.

**Thử rẻ nhất:** dùng bộ giải tất định duyệt chuỗi, không xem đáp án vàng, đo số đích khả dĩ và độ chính xác khi đích duy nhất. Nếu ghép không cải thiện cả độ phủ lẫn tính duy nhất, dừng cơ chế này. Nếu cải thiện, thử riêng cách trình bày trên dev trước khi đầu tư tiếp. Giữ nguyên kết luận âm đã khóa.