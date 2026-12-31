## Phán quyết

**NeurIPS-style: 2/6 — Reject.** Bài có một formulation đáng quan tâm và vài mệnh đề kỹ thuật có thể đứng được, nhưng đóng góp thuật toán hiện chủ yếu là tổ hợp kỹ thuật chuẩn; lợi thế thực nghiệm đến gần như toàn bộ từ lan truyền cục bộ, trong khi workload thuộc lớp khó chưa được kiểm chứng ngoài bộ sinh tự viết.

## 1. Có thể thay bằng thuật toán nào?

- **SAT/CSP thay được phần suy luận chính xác.** Mã hóa các lựa chọn vị trí đọc và ràng buộc phản thực thành CSP/CNF; kiểm tra giá trị có thể xảy ra bằng SAT, rồi kiểm uniqueness bằng các truy vấn SAT cho từng giá trị đầu ra. Đây gần như là thuật toán #0056, và ve57 cũng dùng SAT dự phòng. Phần còn lại là cách mô hình hóa intervention, bổ đề tách nhân tử L1, các lớp dễ và reduction độ khó — không phải một solver mới.
- **#SAT** tính số thế giới hoặc số giá trị đầu ra khả dĩ, nhưng không cần thiết cho quyết định “an toàn hay không”. Không có phân phối xác suất được biện minh thì số mô hình cũng không phải xác suất hậu nghiệm.
- **d-DNNF** có thể thay solver cho nhiều truy vấn trên cùng công thức: compile một lần, rồi hỏi khả năng/độ chắc của nhiều đầu ra. Chi phí compile có thể lớn; đó là cách tổ chức suy luận khác, không xóa nhu cầu về formulation của bài. [Darwiche, IJCAI 1999](https://ijcai.org/proceedings/1999/42)
- **Predictive analysis** cung cấp hướng mã hóa khả năng chạy xen kẽ, nhưng chưa thay nguyên xi semantics can thiệp và tính lại phản ứng nội sinh ở đây. Cần adapter/formulation.
- **CQA** không phải solver thay thế trực tiếp; nó là tiền lệ khái niệm mạnh. “Certain answer” trên các thế giới độc lập đã có kết quả coNP-đầy đủ, nên độ khó coNP không tự tạo novelty. [Abiteboul, Kanellakis & Grahne, 1991](https://users.encs.concordia.ca/~grahne/papers/akg91.pdf)

## 2. Phần nào là engineering?

Mã hóa factor table/CNF, heuristic chọn thứ tự khử, ngưỡng ngân sách, cache, chia thành phần, chuyển sang SAT, và benchmark Python đều là implementation. Việc ve57 chạy nhanh hơn SAT trên bộ sinh **chưa cho thấy lợi thế thuật toán**: `decide.*` có 28.865/28.871 quyết định được lan truyền xử lý trước SAT (99,98%). Baseline còn thiếu là **SAT #0056 cộng đúng cùng bước lan truyền**, cùng preprocessing và ngân sách.

## 3. Lý thuyết và đối chiếu số liệu

Số liệu trong `conf/` nhìn chung khớp báo cáo:

- `check.*`: 107.780 ca, 615.047 latch; không lệch SAT. 14.409 ca oracle tính được cũng không lệch.
- `decide.*`: 32.757 latch; có đúng **một** kết luận sai trong `bound_broken`, ngoài giả định. “Trùng SAT” không chứng minh đúng: ở ca đó hai bộ giải vẫn có thể cùng sai.
- Họ ca khó: 2.234 ca, không sai; nhưng ve57 chậm hơn SAT khoảng 2–16 lần, như bảng báo cáo nêu.
- Trên ca thường, lợi thế tốc độ không quy được cho bước khử: số liệu cho thấy gần như toàn bộ quyết định đã được lan truyền chứng nhận.

Các claim cần sửa hoặc chứng minh chặt hơn:

1. **Ranh giới “δ=0 thì đa thức” đang quá rộng.** T4 chỉ cho θ đã biết; khi θ chưa biết, báo cáo nói phải duyệt tổ hợp θ toàn cục. Do đó tính đa thức chưa được xác lập trong mô hình đầu vào tổng quát.
2. **Cận T3 cho mọi đầu ra chưa đủ chi tiết.** Pseudocode khử theo nón từng đích, còn cận `O(|U| d^(w*+1))` có vẻ cần tái sử dụng message/junction-tree. Hãy nêu thuật toán đa truy vấn và tính chi phí dựng factor; nếu không, cận có thể thiếu hệ số theo số đích.
3. **T4 cần đối chiếu novelty kỹ.** Có kết quả về phân tích chính xác chương trình đơn điệu trong abstract interpretation; bài POPL 2024 nêu một lớp chương trình đơn điệu có complete abstract interpretation. T4 có thể là một định lý riêng trong semantics này, nhưng hiện chưa chứng minh khác biệt đủ rõ. [Campion et al., POPL 2024](https://caterinaurban.github.io/publication/popl2024/)
4. Reduction T2 cần trình bày đầy đủ, đặc biệt gadget OR/XOR; kiểm bằng code không thay cho chứng minh reduction trong paper.

## 4. Baseline và bias thực nghiệm

Đánh giá hiện tại thiên về bộ sinh: dữ liệu tự tạo, số ca timing ít (bảng dùng median 6 ca mỗi cỡ), toàn bộ chạy bằng Python, và `ve57` luôn chạy trước. Báo cáo có nói rõ không suy rộng tốc độ Python, nhưng vẫn chưa có baseline SAT/CSP được tối ưu công bằng, cũng chưa có ablation “SAT + propagation”.

Quan trọng hơn, workload Kubernetes đã đo thuộc lớp độ sâu 1, nơi luật cửa sổ đã chính xác; **chưa có workload thật thuộc lớp hội tụ đường + hàm không đơn điệu** mà T2/T3 nhằm xử lý. Bảng không bù được khoảng trống này.

## 5. Điều kiện để đạt accept

Cần: (i) chốt lại phát biểu/cận lý thuyết, nhất là giả định θ và chi phí đa truy vấn; (ii) so với SAT mạnh có cùng preprocessing, cộng CSP hoặc d-DNNF trên cùng encoding; (iii) đánh giá nhiều cấu trúc khó và workload có cơ sở thực tế; (iv) chỉ ra lợi ích ở recovery correctness, chi phí quan sát hoặc scalability, không chỉ thời gian của một bản Python.

## 6. Một hướng cải tiến

Tập trung vào **log thiếu giá trị factual**. L1 hiện mất tính độc lập khi giá trị không được ghi log; hãy đưa giá trị thiếu thành biến ẩn chung, giữ các tương quan cross-write trong factor graph, rồi xác định trường hợp nào cấu trúc separator/treewidth còn cho phép suy luận chính xác. Kiểm tra bằng cách xóa có kiểm soát trường log trên cùng workload và so với SAT/CSP cùng thông tin. Đây là giới hạn mô hình thật được THEORY57 thừa nhận, không phải thêm heuristic.

### ICML-Level Scientific Contribution Assessment

1. Bài toán tổng quát: phục hồi phản thực khi vị trí đọc bất định và có can thiệp ngoại sinh.
2. Giới hạn hiện tại: cần giá trị factual đầy đủ, lịch bị chặn và cơ chế nằm trong lớp khai báo.
3. Đóng góp chính: L1, reduction T2 và T4; chưa có thuật toán mới vượt solver nền.
4. Không có gì được học; cơ chế và tập θ được khai báo.
5. Bỏ Kubernetes/STRATUS, formulation trừu tượng vẫn tồn tại.
6. Chưa có bằng chứng generalization ngoài bộ sinh; workload thực chưa thuộc lớp khó.
7. Có: SAT/CSP thay được phần suy luận; propagation là baseline đơn giản phải so cùng điều kiện.
8. Chưa có bằng chứng đủ bác bỏ nhận xét “kết hợp engineering của solver chuẩn”.
9. Novelty của L1/T2/T4 và cận đa truy vấn còn cần xác lập; thiếu workload đại diện.
10. Bằng chứng hiện tại hỗ trợ tính đúng trên các lớp đã kiểm tra và độ khó trong reduction; chưa hỗ trợ lợi ích thực tế hoặc lợi thế phương pháp.

Đã chỉ đọc các tài liệu và số liệu được nêu; không sửa file, không mở `.env` hay `api-key.md`.
