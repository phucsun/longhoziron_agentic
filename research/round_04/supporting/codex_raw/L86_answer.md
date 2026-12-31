## 1. Biểu diễn bất định cấu trúc và suy luận

**Đề xuất của tôi là học một quan hệ chuyển trạng thái có cấu trúc chưa xác định, dùng chung giữa lịch sử thật và thế giới phản thực, rồi khử các biến cấu trúc theo truy vấn.**

Giả định cần thách thức của F1 là LLM đã xác định đúng những thông tin mà mỗi quyết định phụ thuộc vào. Nếu thiếu một toán hạng, mọi phép thu hẹp khoảng ngưỡng đều bất lực.

### Lớp giả thuyết F2

Biểu diễn mỗi writer bằng một mạch DAG có kiểu, kích thước giới hạn. Mỗi nút có biến lựa chọn phép toán, nguồn toán hạng và hằng số. Nguồn có thể là input, ô cơ sở dữ liệu hoặc nút trước đó. Đầu ra gồm điều kiện ghi, địa chỉ và giá trị ghi.

Cho phép thêm tối đa \(B\) nút và thay tối đa \(K\) lựa chọn cấu trúc so với mạch LLM. Giữ nguyên các ngưỡng tự do của F1. Ngữ pháp dùng phép toán tổng quát theo kiểu dữ liệu. Mọi lần gọi cùng writer dùng chung biến cấu trúc \(\theta\).

Đây là một lớp hữu hạn về cấu trúc, có thể vô hạn về hằng số. Không cần sinh danh sách chương trình.

### Thuật toán

Xây một đồ thị nhân tử ràng buộc chung cho hai lịch sử.

- **Lịch sử thật.** Dựng lại trạng thái trước từng sự kiện từ các ghi quan sát được. Mỗi sự kiện tạo ràng buộc \(C_t(\theta)\) rằng mạch phải tạo đúng hiệu ứng ghi.
- **Phản thực.** Bỏ sự kiện cần hoàn tác, tạo biến trạng thái theo thời gian và ràng buộc chuyển \(T_t(s_t,s_{t+1},\theta)\).
- **Lan truyền tiến.** Từ miền toán hạng suy ra miền kết quả, điều kiện ghi, địa chỉ và trạng thái kế tiếp.
- **Lan truyền lùi.** Từ ghi quan sát được hoặc yêu cầu đầu ra khác giá trị dự kiến, loại các lựa chọn phép toán và nguồn không còn nghiệm hỗ trợ. Lặp đến điểm bất động. Giữ nguyên các quan hệ đa biến chưa giải được.

Sau đó dùng khử biến quan hệ chính xác, bằng phép nối và chiếu tồn tại. Ký hiệu \(C=\bigwedge_t C_t\), \(T=\bigwedge_t T_t\). Với ô \(q\), lấy một nghiệm cho giá trị \(v\), rồi kiểm tra

\[
SAT(C),\qquad UNSAT(C\land T\land s_f[q]\ne v).
\]

Yêu cầu mạch toàn phần trên miền xét, hoặc mô hình hóa lỗi như đầu ra riêng và từ chối khi lỗi khả thi.

**Loại bất định không liên quan.** Lấy lát cắt ngược trên hợp của mọi cạnh nguồn và địa chỉ còn khả thi, kể cả cạnh chưa xuất hiện trong chương trình LLM. Khi gặp phần ngoài lát cắt, chiếu ràng buộc của nó lên các biến biên dùng chung. Thành phần hoàn toàn tách biệt vẫn phải kiểm tra khả thi.

Điểm quan trọng là một phụ thuộc thiếu phải được phép xuất hiện **trước khi** tính lát cắt. Có thể biểu diễn lựa chọn đọc bằng truy cập mảng ký hiệu. Nếu ngữ pháp loại nguồn thật ngay từ đầu, không có bảo đảm phục hồi phụ thuộc đó.

Với miền hữu hạn kích thước tối đa \(d\), \(N\) nhân tử và độ rộng khử \(w\), chi phí điển hình \(O(Nd^{w+1})\). Miền số vô hạn cần bộ giải lý thuyết phù hợp. Không có bảo đảm đa thức tổng quát.

Chứng nhận chỉ đúng tương đối với F2, lịch sử quan sát, ngữ nghĩa can thiệp và giả định writer ổn định. Nhật ký hữu hạn không chứng minh writer thật thuộc F2.

## 2. Mở rộng lớp và độ phủ

Đặt \(V_i=F_i\cap C\), \(Y_i(q)\) là tập giá trị phản thực khả thi. Nhận khi \(V_i\ne\varnothing\) và \(|Y_i(q)|=1\).

Vì \(V_1\subseteq V_2\), ta có \(Y_1(q)\subseteq Y_2(q)\).

| Điều kiện | Hệ quả |
|---|---|
| \(V_1=\varnothing,\ |Y_2(q)|=1\) | Tăng phủ |
| \(|Y_1(q)|=1,\ |Y_2(q)|>1\) | Giảm phủ |
| \(V_1\ne\varnothing,\ |Y_1(q)|>1\) | Không thể tăng phủ |

Độ phủ toàn bộ tăng đúng khi số ô được cứu lớn hơn số ô mất chứng nhận, trên cùng mẫu số.

**Hệ quả đáng chú ý:** với suy luận chính xác, mọi lợi ích phủ từ mở rộng lớp đều phải đến từ các ca F1 vô nghiệm. Nếu tăng trên ca F1 khả thi, phải tìm nguyên nhân ở độ chính xác suy luận, giới hạn tài nguyên hoặc thay đổi quy tắc nhận.

Đã đếm lại `ep13b_conf.jsonl` được 539/800 ca có `bad` hoặc `badq`. Còn 261 ca chưa bị bác, chưa chắc đều khả thi.

## 3. Bao hộp và chứng nhận rỗng

**Đã chạy trực tiếp với `setexec2.py`.** Dùng hai phép so sánh tại hai vị trí, cùng độ lệch 0.

```python
a = __g(0, 0, 0, ">=")
b = __g(1, 0, 0, ">=")
x = int(a == b)
```

Một quan sát `x=1` giữ đúng hai cấu hình Boolean `00,11`. Bao hộp trả cả hai khoảng `(-inf, inf)`, đưa thêm `01,10`. Truy vấn lại cùng phép tính trả `{0,1}`, trong khi đáp án chính xác là `{1}`.

Hai ngưỡng là tối thiểu cho mất tương quan liên tọa độ.

**Chứng nhận rỗng có thật.** Thêm biến `z` ban đầu bằng 0. Agent ghi `z=1`. Writer tính biểu thức trên khi `z=1`, ngược lại ghi 7. Hai lần gọi liên tiếp quan sát `x=1`, rồi `x=0`.

Không tồn tại cặp ngưỡng cố định giải thích cả hai. Kết quả chạy thực tế:

- `learn` trả `bad=0`, hai khoảng vẫn vô hạn.
- `query` bỏ agent trả đúng một trạng thái `z=0, x=7`.

Ca này vượt điều kiện nhận của `exec13b.py`.

Nếu tập nghiệm thật không rỗng và mọi bước đều bao ngoài đúng, mất tương quan chỉ làm giảm phủ. Nó không làm sai giá trị đồng thuận. Nhưng bao ngoài khác rỗng không chứng minh tập thật khác rỗng. Cần một nhân chứng khả thi toàn cục.

## 4. Phục hồi nguyên tử và diễn biến về sau

Giả sử bất biến \(x=y\). Trạng thái hiện tại `(1,1)`, phản thực `(0,0)`. Sửa riêng `x=0` hoàn toàn đúng giá trị nhưng tạo `(0,1)` không hợp lệ.

Nếu không biết bất biến, chỉ từ nhật ký hữu hạn **không thể xác định đơn vị nguyên tử thật**. Hai hệ thống sinh cùng nhật ký có thể khác nhau ở việc có bắt buộc \(x=y\) hay không.

Một định nghĩa tính được, bảo thủ, là yêu cầu trạng thái hỗn hợp phải thuộc tập trạng thái phản thực khả thi \(R\) của mô hình.

Với tập ô sửa \(A\), dựng \(m_A\) bằng cách thay các ô trong \(A\) bằng giá trị đã chứng nhận. Tìm tập tối tiểu theo bao hàm chứa ô mục tiêu sao cho \(m_A\in R\), bằng biến Boolean chọn ô và giải ràng buộc thành viên. Có thể có nhiều tập tối tiểu hoặc không có nghiệm.

Điều kiện này chứng minh tính khả đạt trong một mô hình. Nó chưa đủ bảo đảm tương lai của writer thật.

Để bảo vệ tập quan sát \(P\) về sau, cần hai trạng thái tương đương hành vi dưới **cùng** \(\theta\), với mọi \(\theta\in V\) và mọi chuỗi input tương lai được phép. Kiểm tra bằng hai bản chạy song song, tìm sai khác trên \(P\). Chân trời hữu hạn chỉ bảo đảm đến chân trời đó. Với hệ hữu hạn, có thể tính điểm bất động quan hệ tương đương.

## 5. Hai phản biện

**(a) Đúng.** Quy tắc nhận là selective prediction trên version space. Bản thân quy tắc không tạo đóng góp mới.

**(b) Cũng đúng một phần lớn.** Mạch lựa chọn cấu trúc vẫn có thể mã hóa thành symbolic execution trên tham số. Chỉ chuyển từ ngưỡng sang biến cấu trúc chưa đủ.

Khả năng cần chứng minh là khử bất định cấu trúc ngoài truy vấn bằng quan hệ biên, đồng thời phát hiện phụ thuộc thiếu và giữ tương quan xuyên lịch sử. Phải chứng minh tính tương đương với giải toàn cục và lợi thế tính toán trước bộ giải toàn cục mạnh. Khử biến vốn là kỹ thuật đã biết.

## 6. Thí nghiệm CPU có thể bác bỏ đề xuất

**Chưa chạy.** Sinh 400 lịch sử từ mạch biết trước, chia đều bốn nhóm có/không thiếu cạnh đọc và có/không tương quan giữa lựa chọn cấu trúc. Thay đổi số writer không liên quan từ 0 đến 64. Giữ writer thật trong F2.

So sánh F1 chính xác, F2 giải toàn cục, F2 khử biến theo truy vấn và F2 cắt theo cạnh LLM. Cùng CPU, 10 giây/truy vấn, dùng bài nhỏ giải chính xác làm chuẩn.

Bác bỏ lợi ích đề xuất nếu xảy ra một trong các điều kiện:

- Có chứng nhận sai hoặc nhận ca vô nghiệm.
- Cứu dưới 10% ô trên nhóm F1 vô nghiệm do thiếu cạnh.
- Khi có 64 writer ngoài truy vấn, thời gian trung vị không giảm ít nhất 2 lần so với F2 toàn cục trên các truy vấn cả hai giải được, hoặc tỷ lệ hết giờ tăng.

Các ngưỡng này là tiêu chí đặt trước cho thí nghiệm.

### Core Methodological Contribution

Điều đã xác minh là bao hộp có thể che giấu vô nghiệm toàn cục. Hạn chế kiến trúc sâu hơn là cố định quan hệ phụ thuộc trước suy luận. Cơ chế đề xuất đưa chính quan hệ đó vào suy luận chung hai lịch sử, rồi chiếu bất định theo truy vấn. Đây là giả thuyết phương pháp có thể kiểm chứng. Chưa xác lập tính mới hoặc ưu thế thuật toán so với các phương pháp hiện có.