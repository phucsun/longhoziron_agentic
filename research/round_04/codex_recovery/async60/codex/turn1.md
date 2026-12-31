## 1. Giải chính xác theo hành động

Với mỗi hành động \(a\), đặt \(S_a=\operatorname{supp}(Safe_a)\). Lập CSP \(\Phi_a\) gồm:

- các lựa chọn factual và ràng buộc factual trên tổ tiên của quan sát \(O\);
- các lựa chọn và nút phản thực trên tổ tiên của \(S_a\);
- cùng biến lựa chọn \(c_j\) cho hai lần chạy;
- các giá trị log đã quan sát.

Loại các nút ngoài hai miền phụ thuộc này. Mã hóa \(Safe_a\) bằng mạch vị từ của nó.

```text
CERTIFY(a):
    nếu Φa không khả thi: trả INCONSISTENT_LOG
    nếu Φa ∧ ¬Safe_a(y′) khả thi:
        trả NOT_COMMON_SAFE, kèm thế giới phản ví dụ
    trả COMMON_SAFE
```

Mã hóa đúng ngữ nghĩa choice circuit nên mỗi thế giới hợp lệ tương ứng với một nghiệm của \(\Phi_a\), và ngược lại. Do đó, một nghiệm của \(\Phi_a \land \neg Safe_a\) đúng chính xác là phản ví dụ cho COMMON-SAFE. UNSAT chứng minh tính an toàn chung; thuật toán vừa sound vừa complete. Tách trường hợp log bất nhất tránh gọi tính đúng rỗng là một chứng nhận hữu ích.

Đặt \(w_a\) là treewidth của đồ thị CSP sau khi cắt theo hành động, gồm cả mạch \(Safe_a\). Với miền lựa chọn kích thước tối đa \(d\), quy hoạch động trên decomposition giải được trong \(O(\mathrm{poly}(N_a)d^{w_a+1})\); với mã hóa Boolean, là \(O(\mathrm{poly}(N_a)2^{w_a})\). Đây là tham số cấu trúc phụ thuộc truy vấn: nó có thể nhỏ hơn \(k_c\) nhiều. Ví dụ, có \(N\) latch ẩn độc lập \(x_i\), mỗi latch có lựa chọn 0/1 và quan sát \(z_i=x_i\lor1=1\). Khi ấy \(k_c=N\), nhưng truy vấn \(Safe(y'_1)=y'_1\) chỉ chạm một thành phần; treewidth vẫn hằng số.

Chọn hành động tốt nhất cần một hàm lợi ích đã định nghĩa. Với lợi ích \(U(a,y')\), tính \(V(a)=\min_{w\in\Omega_{\rm obs}}U(a,y'(w))\), rồi lấy \(\arg\max_a V(a)\). Có thể giải bằng CSP tối ưu trên từng truy vấn; chi phí tổng là tổng chi phí theo \(w_a\) của các hành động. Nếu chỉ có tiêu chí an toàn, trả tập hành động COMMON-SAFE; không có tiêu chí phụ thì không có nghĩa duy nhất cho “tốt nhất”.

**Giới hạn quan trọng:** kích thước support \(|S_a|\) tự nó không đủ làm tham số dễ. THEORY59 nêu coNP-đầy đủ cho truy vấn một latch dưới log thiếu, kể cả \(F\subseteq M\) hoặc \(F\subseteq L\). Cận ETH cũng loại khả năng tổng quát có thời gian \(2^{o(k_c)}\mathrm{poly}\). Treewidth truy vấn giúp khi cấu trúc phù hợp, không xóa độ khó xấu nhất.

## 2. Khi nào hành động dễ hơn trạng thái?

Một trạng thái có thể không xác định mà vị từ hành động vẫn xác định: nếu các trạng thái phản thực khả dĩ là \(10,01,11\), thì trạng thái chưa biết nhưng \(Safe(y')=y'_1\lor y'_2\) đúng trong mọi thế giới.

- **Đơn điệu:** nếu tập trạng thái phản thực có một phần tử nhỏ nhất \(m\) theo thứ tự từng bit, thì với \(Safe\) đơn điệu, COMMON-SAFE tương đương \(Safe(m)\). Khi factual log đầy đủ làm các lựa chọn còn lại tách độc lập, có thể tính \(m\) bằng truyền lo/hi trên mạch đơn điệu. Log thiếu có thể phá điều kiện này: với \(x_1,x_2\) tự do, quan sát \(x_1\lor x_2=1\) cho các trạng thái \(10,01,11\), không có phần tử nhỏ nhất. THEORY59 cho phản ví dụ độ khó mạnh hơn: ngay cả \(Safe(y')=y'_e\), đơn điệu và một bit, vẫn coNP-đầy đủ khi log thiếu với \(F\subseteq M\).
- **Affine:** nếu tập trạng thái khả dĩ có bao affine \(L\) tính được, thì predicate affine \(b\cdot y'\oplus c\) hằng trên tập đó khi và chỉ khi hằng trên \(L\); kiểm tra bằng khử Gauss. Với log đầy đủ, THEORY58 nêu Karr cho trường hợp \(F\subseteq L\). Với log thiếu, việc tính thông tin cần thiết có thể vẫn coNP-khó: THEORY59 cho kết quả này ngay với truy vấn một latch affine.

Vậy cấp hành động thường dễ hơn khi vị từ gộp nhiều trạng thái hoặc cấu trúc reachable set thuận lợi; hai lớp predicate nêu trên **không** bảo đảm tractable khi log factual thiếu.

## 3. Chọn log bổ sung

Cần phân biệt: nếu yêu cầu hành động an toàn trong **mọi thế giới ban đầu**, đọc thêm log không thể đổi kết luận đó—hợp mọi posterior vẫn là tập thế giới ban đầu. Bài toán có ý nghĩa là chọn log để sau khi đọc, ta biết hành động an toàn hay không: mỗi kết quả đọc phải tạo một posterior thuần nhãn SAFE hoặc UNSAFE.

Với lựa chọn **không thích nghi**, tạo vũ trụ các cặp \((w,u)\) có nhãn an toàn trái nhau. Mỗi mục log phân biệt một số cặp, cụ thể các cặp mà hai thế giới cho giá trị đọc khác nhau. Chọn log chi phí nhỏ nhất sao cho mọi cặp trái nhãn bị phân biệt—đúng là weighted test cover/hitting set. Bài toán hiển thị tường minh là NP-khó. Với biểu diễn choice circuit gọn, công thức quyết định có dạng \(\exists S\,\forall(w,u)\); nó thuộc \(\Sigma_2^P\), và ít nhất NP-khó. Tôi chưa kiểm chứng phân loại completeness cho đúng ngữ nghĩa async này. Nếu liệt kê được các cặp, greedy theo số cặp chưa phân biệt trên mỗi đơn vị chi phí có bảo đảm \(H_P\le \ln P+1\), với \(P\) là số cặp. Với biểu diễn gọn, vũ trụ có thể mũ và tính độ phủ có thể khó; không tự động có thuật toán greedy đa thức.

Với lựa chọn **thích nghi**, chính sách đọc log là cây quyết định. Trên tập thế giới tường minh, quy hoạch động chính xác là: dừng khi posterior đồng nhãn; nếu chưa, chọn log có chi phí nhỏ nhất cộng chi phí tệ nhất trên các kết quả có thể xảy ra. Tối ưu cây quyết định nhìn chung khó và có thể tốn mũ. Greedy có bảo đảm logarithmic chỉ khi chứng minh được các giả định như adaptive submodularity/stochastic cover; tính chất chứng nhận an toàn ở đây chưa đủ để suy ra các giả định đó.

## 4. Công trình gần và đóng góp có thể có

Các nền gần nhất là SAT/model checking và CEGAR cho tìm phản ví dụ; cutset conditioning, backdoor và treewidth cho khử biến; test cover và decision-tree learning cho chọn log; CQA cho câu trả lời đúng trong mọi repair; conformant/robust planning cho quyết định dưới bất định. Đây là định vị khái niệm, chưa tra cứu và xác minh thư mục trong lượt bị giới hạn tài liệu.

Các thành phần CSP, treewidth và test cover đều có tiền lệ rõ; không nên nhận mới cho riêng chúng. Phần có thể đáng kiểm tra tính mới là phép nối ngữ nghĩa đọc bất đồng bộ, lựa chọn dùng chung factual/phản thực và chứng nhận hành động theo predicate, cùng cận cấu trúc cụ thể. Tính mới này chưa được xác minh.

**Phản ví dụ mạnh nhất:** \(Safe(y')=y'_e\) chỉ xét một bit, vừa đơn điệu vừa affine, nhưng THEORY59 nêu vẫn coNP-đầy đủ với log thiếu cho hai lớp hàm đơn điệu và affine. Vì vậy support hành động nhỏ hoặc họ hàm “dễ” không thay thế được cấu trúc quan sát.

**Kiểm chứng bằng máy:** trên CC nhỏ, đối chiếu vét cạn với CSP/DP cho COMMON-SAFE, witness, lợi ích robust và tập log tối ưu; kiểm chính sách thích nghi bằng duyệt mọi posterior. Với từng tuyên bố hardness, kiểm gadget reduction bằng oracle độc lập. Tôi chưa chạy các kiểm chứng này trong lượt hiện tại; các kết quả số trong hai THEORY chỉ được xem là nội dung tài liệu, không phải kiểm chứng độc lập của tôi.
rc 0
