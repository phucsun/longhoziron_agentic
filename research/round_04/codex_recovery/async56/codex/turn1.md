## 1. Current method and hạn chế

#0054 coi đầu vào của mỗi write là trạng thái trước đó trong lần phát lại. #0055 cho thấy giả định này sai với controller đọc trễ. Hạn chế gốc là thiếu biến “thời điểm đọc” trong mô hình; giữ nguyên lịch đọc sau khi bỏ write còn là giả định mạnh hơn, chưa được chứng minh.

## 2. Root-cause analysis

Gọi \(e_i\) là các write theo thứ tự log, \(S_i\) là trạng thái sau write \(i\). Với write \(j\), controller \(m_j\) có thể đọc từng biến \(k\) tại vị trí riêng \(\rho_{jk}\), rồi ghi
\[
y_j=f_{m_j}((S_{\rho_{jk}}[k])_k,U_j;\theta).
\]
\(U_j\) và ngoại sinh chung được giữ nhất quán khi dựng phản thực; cache, hàng đợi, đọc và write nội sinh phải tính lại.

Log chỉ ràng buộc \(\rho\) một phần: write thành công có resourceVersion/CAS thì ràng buộc phiên bản mà writer chấp nhận; cache đơn điệu cấm lùi phiên bản nhưng vẫn cho phép đọc cũ; happens-before giới hạn khoảng đọc–ghi theo các lần phát, nhận và commit đã ghi nhận. Timestamp không tự chứng minh snapshot nhất quán. Nếu log không ghi các sự kiện này, vị trí đọc vẫn là ẩn.

## 3. Proposed architectural improvement

Dựng đồ thị nhân tử theo sự kiện: trạng thái từng biến, vị trí đọc ẩn, điều kiện CAS/cache/HB, phương trình controller và ngoại sinh dùng chung. Can thiệp là xóa write sai rồi phát lại các phương trình nội sinh với lịch hợp lệ; ngoại sinh chung giữ nguyên, còn lịch phản thực được phép đổi.

Giữ nguyên vị trí đọc chỉ hợp lệ nếu chính sách lịch và các lần gọi controller không đổi, đồng thời mỗi lần đọc vẫn nhận cùng giá trị như trong phản thực (hoặc mọi vị trí khả dĩ tương đương qua \(f\)). Chỉ giữ cùng số phiên bản là không đủ.

## 4. Vì sao cơ chế này hợp lý

Nó biểu diễn đúng bất định của #0055: đọc nhiều biến ở các thời điểm khác nhau. Đồng thời nó tránh nhầm “không biết vị trí đọc” với “không biết kết quả phục hồi”: nhiều vị trí có thể còn khả dĩ mà đều dẫn tới cùng hành động.

## 5. Mathematical formulation and algorithm

1. **(a) Immediate-read — định lý có điều kiện.** Nếu mỗi lần đọc tuyến tính hóa ngay trước write, lấy giá trị mới nhất cho mọi biến liên quan, không có write xen giữa, và lịch gọi được giữ cố định, mô hình đọc tức thời là chính xác: thế vào phương trình controller cho đúng đầu ra factual và phản thực. Bỏ điều kiện mới nhất: controller đọc cache \(x=0\), agent đã ghi \(x=1\), controller ghi \(y=0\); immediate-read dự đoán \(y=1\).

2. **(b) Chờ lắng — khi nào đủ.** Nếu sau thời điểm chờ không còn ngoại sinh hay thao tác đang bay, mọi lịch công bằng hội tụ tới cùng điểm cố định và điểm đó không phụ thuộc write sai, trạng thái lắng bằng trạng thái phản thực. Chứng minh: cả hai tiến trình hội tụ tới cùng điểm cố định duy nhất. Bỏ điều kiện điểm cố định chung: hai trạng thái ổn định có thể khác nhau.

3. **(c) Lắng vẫn không khôi phục được.** Agent ghi nhầm \(x=1\); controller một lần đặt latch \(l=1\), và latch không bao giờ được xóa. Hệ lắng ở \((x,l)=(1,1)\); sửa \(x=0\) sau đó vẫn giữ \(l=1\). Nếu write sai chưa xảy ra thì \(l=0\). Lắng không đảo được tác động đường đi hay trạng thái bền.

4. **(d) Hành động xác định dù \(\rho\) mơ hồ.** Gọi \(\Omega\) là mọi gán vị trí đọc/lịch tương thích. Nếu mọi \(\omega\in\Omega\) cho cùng hành động \(A(\omega)=a^*\), thì hành động được nhận diện dù từng \(\rho\) không được. Ví dụ, controller ghi \(y=x\land q\), mọi lần đọc khả dĩ đều có \(q=0\); \(x\) có thể đổi giữa các vị trí nhưng luôn suy ra \(y'=0\). Bỏ tính bất biến: với \(y=x\), \(x\in\{0,1\}\), kết quả không xác định.

5. **(e) Độ khó và ca dễ.** Với trace hữu hạn, miền đọc hữu hạn, controller kiểm tra được đa thức: tìm một phản thực cho kết quả khác là NP, nên chứng nhận kết quả duy nhất thuộc coNP; hardness thừa kế từ #0054 khi cố định mọi vị trí đọc. Nếu đồ thị nhân tử có treewidth \(w\), miền lớn nhất \(d\), variable elimination tốn \(O(|V|d^{w+1})\); rừng là ca dễ. Bỏ giới hạn cấu trúc: #0054 đã coNP-đầy đủ ngay cả khi vị trí đọc cố định.

Thuật toán hỏi solver hai lần cho mỗi giá trị đích: có lịch tương thích sau can thiệp tạo ra giá trị đó không? Cắt theo nón nhân quả, HB và phiên bản cache, rồi khử biến theo treewidth; không liệt kê toàn bộ lịch. Quy về #0054 được khi mỗi \(\rho\) bị ghim, các lần gọi/ghi giữ nguyên và giả định hợp đồng của #0054 đúng. Lịch có thể thêm hoặc bỏ invocation thì không quy nguyên trạng được.

## 6. Experimental evidence

Chưa có chứng minh hay thí nghiệm mới. #0055 hỗ trợ giả thuyết đọc trễ trên panel đã nêu, nhưng không quan sát trực tiếp cache và không kiểm định lịch phản thực.

## 7. So với #0054–#0055

Giữ suy luận từ ràng buộc chung và cấu trúc phụ thuộc của #0054; thay giả định đầu vào tức thời bằng vị trí đọc ẩn. #0055 là bằng chứng chẩn đoán, chưa phải thuật toán recovery đã kiểm chứng.

## 8. Giữ lại, sửa đổi, bỏ

Giữ phương trình controller và ngoại sinh dùng chung. Sửa biểu diễn đọc thành từng biến/từng thời điểm. Bỏ mặc định “vị trí đọc và danh sách write không đổi” trừ khi chứng minh được ổn định lịch.

## 9. Literature và rủi ro patch

Gần nhất theo từng mảnh: ARIES/database recovery xử lý WAL, undo/redo của lịch sử thực; MVCC/CAS ràng buộc phiên bản đọc–ghi; Lamport và partial-order/Dynamic Partial-Order Reduction giảm lịch đồng bộ tương đương; self-stabilization nghiên cứu hội tụ sau nhiễu; accountability trên trace quy trách nhiệm. Controller testing kiểm tra vòng reconcile và eventual consistency. Chúng cung cấp nền cho phục hồi log, nhân quả và hội tụ; tôi chưa xác minh công trình nào giải đúng bài toán xóa write, suy luận các vị trí đọc khác nhau và lịch phản thực. Chưa nhận claim mới.

Patch khi còn read cũ bay có thể bị write trễ ghi đè. An toàn cần barrier/drain hoặc fencing epoch; write chỉ commit nếu phiên bản/epoch của toàn bộ read-set còn hợp lệ, nếu không phải đọc lại và tính lại. CAS trên object đích không bảo vệ stale reads từ object khác nếu các phiên bản phụ thuộc không được kiểm tra.

## 10. Bước tiếp theo

Thiết kế simulator nhỏ có read-set hỗn hợp, cache đơn điệu và lịch thay đổi; khóa trước so sánh #0054, immediate-read, settle và solver đồ thị trên khả năng nhận diện lẫn sai số.

**Core Methodological Contribution:** đóng góp hiện tại là formulation: vị trí đọc và lịch là biến phản thực, còn hành động có thể nhận diện qua bất biến trên mọi lịch tương thích. Đây là thiết kế lý thuyết, chưa có đóng góp thuật toán/thực nghiệm được xác nhận.

Do yêu cầu “chỉ đọc”, tôi không tạo nhật ký lượt mới.
