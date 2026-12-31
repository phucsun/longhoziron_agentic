## A. Đo giá trị của tiền lệ trên controller thật

**Đầu vào \(X\):** trạng thái controller thực sự đọc lúc bắt đầu reconcile: Deployment, ReplicaSet liên quan, pod metadata hiện có, sự kiện kích hoạt và thứ tự sự kiện, cùng phiên bản/cấu hình controller và trạng thái cache mà nó nhìn thấy. Chỉ đưa vào trường controller có thể quan sát. **Đầu ra \(Y\):** cả lô write có thứ tự trong một reconcile, gồm đích ghi và delta trên spec/status; phân biệt write với không write. Tách Deployment controller và ReplicaSet controller.

Chuẩn hóa bằng JSON chuẩn; bỏ timestamp, `managedFields`, `resourceVersion` dạng giá trị tuyệt đối và metadata truyền tải nếu chúng không đổi quyết định. Alpha-rename namespace/UID nhưng giữ nguyên quan hệ tham chiếu. Giữ trường rỗng/khuyết, annotation và trạng thái nếu controller có thể đọc chúng. Chuẩn hóa output tương tự, so cả request và response để phát hiện defaulting của API server.

Đơn vị độc lập là **workload lineage × episode × cache epoch**, gom retry và reconcile liên tiếp của cùng episode. Namespace gần giống do cùng panel tạo không phải mẫu độc lập. Chia tập theo lineage và khối thời gian, không chia ngẫu nhiên từng dòng. Baseline tầm thường: mode output toàn cục theo controller/operation, rồi memo hóa \(X\) chuẩn hóa → output trên tập train; báo riêng độ bao phủ đầu vào trùng và độ đúng trên nhóm holdout.

Audit hiện có chỉ đủ làm **proxy**: write đầy đủ không cho biết chắc snapshot đầu vào hay ranh giới reconcile; pod chỉ có metadata. Cần trace reconcile kèm snapshot cache để kết luận về “cùng đầu vào”. Lặp workload, retry và cache ấm có thể làm kết quả đẹp giả; cache cũ cũng có thể che phản ứng với trạng thái mới. Ngược lại, bỏ sót trường controller đọc hoặc trộn write của nhiều reconcile làm một đầu vào có vẻ cho nhiều đầu ra. So sánh cả cache ấm/lạnh và thứ tự sự kiện để phân biệt các trường hợp này.

## B. Định giá vi phạm theo bằng chứng

Gọi \(H_m\) là hợp đồng cơ chế \(m\). Với mỗi cơ hội kiểm tra độc lập \(i\) nằm trong miền hỗ trợ, đặt \(q_i\) là xác suất một cơ chế sai thuộc lớp đối thủ đã định trước sẽ bị bản ghi đó bác bỏ; \(\eta_i\) là xác suất nhiễu khiến hợp đồng đúng có vẻ sai. Định giá việc bỏ hợp đồng bằng log-odds tích lũy:

\[
c_m(\bot)=\lambda\max\!\left(0,\log\frac{P(H_m)}{P(\neg H_m)}
+\sum_i\log\frac{1-\eta_i}{1-q_i}\right).
\]

Bản ghi lặp không tăng giá nếu không tạo cơ hội kiểm tra độc lập mới. Nếu chưa biết \(q_i\), không gán điểm chứng cứ tùy tiện: dùng cận dưới bảo thủ đã khóa trước hoặc coi hợp đồng chưa được xác nhận.

Bảo đảm kiểu #0054 chỉ chuyển thành **bảo đảm xác suất**: cần log đầy đủ, lớp hợp đồng định trước, cơ hội kiểm tra độc lập/exchangeable và cùng phân phối với truy vấn phản thực. Nếu mọi hợp đồng sai bị bác với xác suất ít nhất \(\epsilon\), xác suất một hợp đồng sai sống qua \(n\) cơ hội là nhiều nhất \((1-\epsilon)^n\); với nhiều hợp đồng cần hiệu chỉnh đồng thời. Khi truy vấn phản thực ra ngoài miền đã thấy, cận này không áp dụng.

Phản ví dụ: mọi bản ghi đều là rollout với `maxSurge`; phản thực đổi sang `Recreate` và đổi template hash, khiến controller tạo ReplicaSet mới và scale ReplicaSet cũ xuống. Chứng cứ dày trong miền rollout cũ không bảo đảm tiền lệ cho đầu vào mới.

Ý tưởng tích lũy chứng cứ gần với Bayes factor/kiểm định tuần tự; theo #0054, tiêu chí đồng thuận cũng đã có prior work (Huang, arXiv:2612.48887). Chưa nên nhận tính mới cho phép định giá này. Thí nghiệm bác bỏ: khóa trước lineage/time split, so giá phẳng \(b=1\), giá có trọng số và baseline memo hóa; kiểm tra calibration cùng coverage tại cùng tỷ lệ ghi sai trên replay có can thiệp. Nếu trọng số không tăng coverage ở cùng rủi ro, hoặc đánh giá quá tự tin trên đầu vào phản thực ngoài hỗ trợ, giả thuyết thất bại. 

*Theo yêu cầu chỉ đọc, tôi không ghi nhật ký tệp.*
