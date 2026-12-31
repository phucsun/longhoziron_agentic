Bạn là nhà phát triển phương pháp độc lập, ngang hàng với Claude. Tuân theo mục 19 của RESEARCH_DIRECTIVE.md. Chỉ đọc, không sửa file, không gọi tác nhân khác, không dùng API trả phí. Được chạy Python nhỏ trong sandbox đọc nếu cần (in ra stdout). Đừng đoán ý Claude; Claude cũng đang làm độc lập.

BỐI CẢNH: agent ghi sai vào hệ nhiều bên ghi mà ta không có mã các bên kia. EXEC-9 đến EXEC-26 thử suy luận từ nhật ký để đưa hệ về trạng thái "agent chưa từng ghi" R(0). Đọc research/round_04/48_architecture_research_proposal.md, research/round_04/research_log.md (phần EXEC-9 trở đi) và supporting/stratus/ (exec15.py, exec13.py, an26.txt, an30.txt, CRITERIA_*.md) khi cần.
Người dùng nghi một giới hạn kiến trúc sâu hơn: agent cứ thực thi bình thường rồi mới dùng nhật ký để suy luận cách phục hồi, trong khi hành động trước đó có thể đã làm mất thông tin cần thiết. KHÔNG mặc định điều này đúng; tìm bằng chứng cho cả giả thuyết đối lập.
Ba kiến trúc: A Passive (sau lỗi chỉ dùng lịch sử); B Interactive (sau lỗi được hành động, quan sát, cập nhật); C Recovery-aware execution (ngay khi lập kế hoạch đã cân nhắc khả năng phục hồi). Không mặc định C tốt nhất.

NHIỆM VỤ (giải độc lập):
1. Phân loại giới hạn từ EXEC-9 đến 26 theo: model capacity, lỗi cài đặt, lớp giả thuyết thiếu, thiếu quan sát, không nhận dạng được phản thực, luật quyết định, kiến trúc thực thi, môi trường đánh giá. Lỗi nào thuật toán phục hồi tối ưu vẫn không giải được với thông tin hiện có?
2. Điều kiện chính xác để A, B, C hơn nhau; chứng minh hoặc phản ví dụ nhỏ. Khi nào C không bao giờ hơn B? Khi nào hai hành động cùng kết quả nhiệm vụ có khả năng phục hồi khác hẳn? Thông tin cần và đủ để phục hồi trong một lớp môi trường?
3. Ước lượng khả năng phục hồi trước khi hành động mà không biết cơ chế thật: làm được đến đâu, bất khả ở đâu?
4. Đề xuất MỘT cơ chế kiến trúc/thuật toán của riêng bạn: công thức, thuật toán, tính chất, phản ví dụ mạnh nhất, đối thủ mạnh nhất từ kỹ thuật đã công bố (reversibility-aware RL, relative reachability, attainable utility, safe exploration, Bayes-adaptive/POMDP, dual control, value of information, thiết kế thực nghiệm, saga/canary/transaction), và người có đủ các kỹ thuật đó có tái tạo được hiển nhiên không.
5. Thiết kế thí nghiệm phân xử với oracle, công bằng cho cả ba, kể cả nơi phương pháp đơn giản nhất tối ưu; chi phí trước lỗi phải được tính; tiêu chí GO/REJECT.
6. Phần nào riêng của LLM agent và long-horizon?
Trả lời tiếng Việt, cô đọng. Tách: đã chứng minh, đã chạy, suy đoán, chưa xác minh. Không nêu xác suất được nhận.
