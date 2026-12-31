## 1. M2 đúng về toán, nhưng chỉ đúng cho một loại quy công

**Chắc chắn.** Gọi \(T=\biguplus_i T_i\) là đa tập các bộ có định danh nguồn, \(J\) là bộ thực thi phép nối, \(g\) là hàm chọn đáp án và \(r\) là hàm chấm điểm. Đặt

\[
R(T)=r(g(J(T)),y),\qquad
D_t=R(T)-R(T\setminus\{t\}).
\]

\(D_t\) là đóng góp biên chính xác của việc giữ \(t\), **với tất cả đầu ra khác được cố định**, nếu:

- Toàn bộ đường tính từ \(T\) đến thưởng là xác định, hoặc dùng chung ngẫu nhiên khi so sánh.
- Xóa đúng một lần xuất hiện, bảo toàn các bản sao từ nguồn khác.
- Việc xóa không đòi hỏi worker khác thay đổi hành vi.
- Hàm chấm cũng không cần gọi LLM nếu muốn tuyên bố không phát sinh lượt gọi.

Ở cấp worker, nếu chính sách phân rã độc lập có điều kiện theo đầu vào, \(R(T_{-i})\) là baseline độc lập với hành động của worker \(i\). Khi đó:

\[
\mathbb E[D_i\nabla_\theta\log\pi_\theta(T_i|x_i)]
=\mathbb E[R(T)\nabla_\theta\log\pi_\theta(T_i|x_i)].
\]

Đây là cơ sở policy gradient vững chắc, kể cả khi worker dùng chung tham số. **Không tự động suy ra kết quả tương tự ở cấp bộ** khi các bộ được sinh tự hồi quy và phụ thuộc nhau.

| Phản ví dụ | Hệ quả |
|---|---|
| Hai worker cùng xuất một dữ kiện đủ dùng | Cả hai nhận 0 dù dữ kiện thiết yếu. |
| Bộ cần thiết chưa từng được xuất | Không có đối tượng để tính \(D_t\). |
| Đường suy luận sai tình cờ cho đáp án đúng | Bộ sai có thể nhận \(+1\), bộ đúng nhận 0. |
| Hai cạnh cùng thiếu, thưởng nhị phân | Thêm riêng từng cạnh vẫn nhận 0. Mọi phép xóa cũng có thể nhận 0. |

Phản ví dụ nặng nhất là **thiếu đồng thời nhiều cạnh**. Khi đó M2 có thể hoàn toàn mất tín hiệu đúng vào giai đoạn worker yếu nhất, lúc cần học nhất.

**Shapley** chia được công cho bản sao và các cạnh bổ sung nhau đã xuất hiện. Tính tổng quát cần đánh giá tới \(2^n\) liên minh, lấy mẫu \(K\) hoán vị cần khoảng \(Kn\) lần thực thi. Nó không tự phát hiện bộ vắng mặt hay đường sai.

**Provenance** biểu diễn các chứng minh dưới dạng AND/OR, giúp tái sử dụng tính toán, nhận diện đường thay thế và bộ thiết yếu. Nó không tự định nghĩa cách chia công. Số chứng minh có thể tăng theo hàm mũ. Với truy vấn có cấu trúc thích hợp, biểu diễn phân nhân tử có thể giảm đáng kể chi phí.

## 2. M2 khác DSR-LM/Scallop đến đâu?

**Suy luận từ mô tả được giao.** Ở mức nguyên lý, khác biệt yếu. Cả hai đều dùng cấu trúc thực thi ký hiệu để truyền giám sát đáp án xuống bộ trích quan hệ.

Khác biệt kỹ thuật khả dĩ là M2 dùng phản thực rời rạc trên đầu ra thực tế của worker sinh văn bản, còn hướng khả vi truyền gradient qua trọng số các sự kiện ứng viên. Nhưng difference reward và leave-one-out vốn là những ý tưởng quen thuộc. Ghép chúng với phép nối chưa đủ để bảo vệ tính mới cấp thuật toán.

**Chưa xác minh** các bài có sẵn thuật toán tương đương hay không. Tôi không đọc thêm ngoài nội dung được giao.

## 3. Phép thử bác M2 không cần huấn luyện

Dùng khoảng 100 câu có đáp án và bằng chứng chuẩn, ưu tiên câu nhiều bước. Giữ nguyên bảng đã trích, tính toàn bộ \(D_i,D_t\). Nếu có thể, lấy thêm 4 mẫu mỗi worker ở nhiệt độ dương, rồi thay từng đầu ra bằng mẫu khác trong khi cố định các worker còn lại.

Đo ba chỉ số:

- **Độ phủ tín hiệu:** tỷ lệ câu có ít nhất một \(D_i\ne0\).
- **Độ chính xác quy công:** tỷ lệ bộ nhận thưởng dương thực sự thuộc chứng minh hợp lệ, kiểm thủ công tối đa 50 trường hợp.
- **Khả năng phân biệt hành động:** trên câu ban đầu sai, tỷ lệ câu mà thay một worker bằng mẫu khác làm thay đổi thưởng.

**Ngưỡng bác đề xuất trước thí nghiệm:** bỏ M2 dạng hiện tại nếu độ phủ dưới 20% và khả năng phân biệt dưới 10%, hoặc độ chính xác quy công dưới 80%. Đây là ngưỡng quyết định nghiên cứu, chưa phải định lý. Báo riêng theo số bước nối và khoảng tin cậy.

## 4. Lựa chọn

**Chưa có đóng góp bảo vệ được.** Tôi ưu tiên thử M2 trước vì chi phí bác thấp và có đẳng thức policy gradient rõ ràng. M1 chịu áp lực trùng lặp lớn từ các bài gần được mô tả.

**Trả lời phản biện, tối đa 4 câu:**

Phép nối đóng vai trò bộ thực thi phản thực trong quá trình học chính sách của các worker. Nó cho phép tính chính xác phần thưởng khi loại từng worker mà không phải chạy lại mô hình ngôn ngữ, đồng thời bảo toàn kỳ vọng gradient dưới điều kiện độc lập có điều kiện. Tuy nhiên, cơ chế hiện tại vẫn thất bại khi nhiều quan hệ cùng vắng mặt hoặc bằng chứng dư thừa. Muốn bảo vệ đóng góp cấp thuật toán, chúng tôi cần giải quyết được ít nhất một trong hai thất bại này và chứng minh lợi thế so với difference reward thông thường và suy luận khả vi.