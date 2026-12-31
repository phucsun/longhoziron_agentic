**Kết luận độc lập:** Tôi đề nghị chuyển trọng tâm sang cải tiến S2G-RAG, giữ PARSER làm hệ đối chứng. Chưa có hướng nào trong tài liệu 43 đủ mạnh cho hội nghị hàng đầu. Hướng đáng đầu tư nhất là học chính sách truy hồi dựa trên **giá trị của bằng chứng đối với quyết định trả lời**.

### 1. Vấn đề khoa học quan trọng nhất

Tác tử chưa phân biệt được bằng chứng liên quan với bằng chứng có khả năng sửa sai quyết định hiện tại.  
Trong 16 ca sai được chọn, hai bên đồng thuận 6 ca thiếu bằng chứng và 5 ca đủ nhưng sử dụng sai. Truy hồi thêm chỉ giải quyết được một phần.  
Đây là vấn đề phối hợp truy hồi với suy luận dưới ngân sách hữu hạn.  
**Bằng chứng:** `43_verify_before_accept.md` §2, §4; `42_close_dissection.md` §4.

### 2. Có tồn tại ngoài PARSER và ngoài 4B không?

Có cơ sở nghi ngờ tính phổ quát, nhưng chưa chứng minh được cùng cơ chế lỗi.  
[S2G-RAG](https://aclanthology.org/2026.acl-long.1185/) nghiên cứu tính đầy đủ của bằng chứng trên kiến trúc khác và thử cả GPT-4o-mini trong Bảng 5.  
Còn thiếu phép đo cùng trạng thái, cùng ngân sách, cùng cách chấm trên nhiều kiến trúc và kích thước model.  
`IMPLEMENTATION_AUDIT.md` §5, §9 còn cho thấy cấu hình E2 khác bài gốc đáng kể.

### 3. Phương pháp gốc nên cải tiến

**S2G-RAG — ACL 2026, main conference, long paper. Tôi chắc chắn về nơi đăng**, đã đối chiếu [ACL Anthology](https://aclanthology.org/2026.acl-long.1185/).  
Chọn bài này vì nó đã có biểu diễn thông tin thiếu, bộ điều khiển và vòng truy hồi nhiều bước rõ ràng.  
Có thể thay trực tiếp thuật toán điều khiển và giữ nguyên các thành phần còn lại để xác định nguồn lợi ích.

### 4. Hạn chế cụ thể của thuật toán gốc

[S2G-RAG §3.3–3.4](https://aclanthology.org/2026.acl-long.1185.pdf) lấy K mục thiếu đầu tiên, ghép vào câu hỏi gốc, truy hồi rồi trích câu.  
Giả định ngầm là mục thiếu được dự đoán có ích và truy vấn ghép sẽ tìm được bằng chứng phù hợp.  
Khi cầu nối sai, mục thiếu sai hoặc nguồn mới gây nhiễu, thuật toán không ước lượng được hậu quả của từng lựa chọn.  
`43` §4 cho thấy thay cầu nối vàng bằng tiêu đề đoạn vừa đọc làm T5-last giảm từ 211 xuống 79/222.

### 5. Phần thuật toán cần thay

Thay §3.3 và quyết định tiếp tục bằng chính sách học từ các nhánh phản thực trên cùng trạng thái \(s=(q,C,G,a)\).  
\(\mathcal A(s)=\{\mathrm{STOP},\mathrm{READ\_SOURCE},\mathrm{RETRIEVE}(g_i),\mathrm{RETRIEVE}(q\oplus G)\}\).  
\(Y(s,u)=F_1(a_u,y)-F_1(a,y)-\lambda\,\mathrm{cost}(u)\).  
Học \(\hat V_\theta(s,u)\approx E[Y\mid s,u]\) bằng mô hình nhỏ, chọn \(u^*=\arg\max_u\hat V_\theta(s,u)\), cập nhật trạng thái và lặp.  
Nhãn vàng chỉ dùng khi huấn luyện trên tập riêng. Model 4B đóng băng, không cần API.

### 6. Vì sao có thể vượt bản gốc?

Cùng một mục thiếu có thể dẫn đến sửa đúng, giữ nguyên hoặc phá đáp án đúng. Chính sách mới học trực tiếp cả ba hậu quả.  
Nó cũng có thể chọn đọc lại nguồn khi thông tin bị mất trong quá trình trích, hoặc dừng khi truy hồi thêm có lợi ích kỳ vọng âm.  
Dự đoán phân biệt được là giảm đúng→sai mà vẫn giữ phần lớn sai→đúng ở cùng ngân sách.  
`43` §2, §6 và `research_log.md` mục micro cho thấy cần đo cả hai chiều. Đây vẫn là giả thuyết.

### 7. Điểm mới còn bảo vệ được và đối thủ gần nhất

Ứng viên đóng góp là **học giá trị phản thực của từng hành động truy hồi theo từng mục thiếu**, bằng cách phân nhánh từ cùng trạng thái và đo thay đổi chất lượng đáp án.  
[BeliefRAG](https://arxiv.org/abs/2609.39139) là đối thủ nguy hiểm nhất vì đã điều khiển hành động theo trạng thái niềm tin và khả năng đổi đáp án.  
[ACE](https://arxiv.org/abs/2601.08747) cũng đe doạ phần lựa chọn hành động.  
Chưa đủ căn cứ tuyên bố mới. Nếu đã có phương pháp học cùng hiệu ứng phản thực ở cấp mục thiếu, cần bỏ tuyên bố này.

### 8. Thực nghiệm nhỏ nhất đủ bác bỏ

Lấy 100 câu MuSiQue phát triển, chạy S2G-RAG với 4B tại máy, phân nhánh từ cùng trạng thái theo các hành động ở câu 5.  
So bốn chính sách gồm bản gốc, hành động cố định tốt nhất, chính sách học dự đoán ngoài mẫu và oracle chọn hành động tốt nhất.  
Chia theo câu hỏi, khớp ngân sách, đo F1, đúng→sai, sai→đúng và token. Oracle chỉ dùng chẩn đoán.  
Nếu oracle cũng không hơn hành động cố định đáng kể, giả thuyết về giá trị của lựa chọn thích nghi mất cơ sở. Tham chiếu `43` §6.

### 9. Nếu kết quả xấu thì sửa thế nào và khi nào bỏ?

Oracle tốt nhưng chính sách học kém thì kiểm tra khả năng nhận diện trạng thái, thử đặc trưng quan hệ, lịch sử truy hồi và nguồn gốc câu trích.  
Nếu truy hồi trúng nhưng F1 không tăng, chuyển sang học lựa chọn bằng chứng cho reasoner.  
Tôi đề xuất bỏ hướng nếu oracle hơn dưới 4 điểm F1 hoặc chính sách ngoài mẫu liên tục thua hành động cố định ở cùng chi phí sau một vòng sửa.  
Đây là tiêu chí đề xuất riêng, chưa phải kết quả thực nghiệm. Cần báo khoảng tin cậy theo câu hỏi.

### 10. Tiếp tục PARSER hay chuyển?

**Chuyển phương pháp nghiên cứu chính sang S2G-RAG. Giữ PARSER làm môi trường chẩn đoán và kiểm tra khả năng chuyển giao.**  
PARSER đang giúp phát hiện vấn đề, nhưng bằng chứng hiện tại chưa đủ tách lỗi kiến trúc khỏi lỗi model và cấu hình suy luận.  
Ưu tiên chứng minh có dư địa lựa chọn hành động trước khi xây dựng thuật toán học phức tạp.  
`IMPLEMENTATION_AUDIT.md` §9–10; `43` §9–10. Không sử dụng hay suy đoán kết quả P7, P8, AX-1, DEV-1, DEV-2.