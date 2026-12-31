# #0023 · Cơ chế khôi phục độc lập với chẩn đoán · DEV

Không gọi mô hình hay benchmark E2E. Cluster riêng stratus23effects, node kindest/node v1.32.2, HTTP busybox 1.37.0. Mỗi lượt có namespace và UID mới, tên không tiết lộ điều kiện. Hai lần lặp mỗi lịch cho từng phương pháp. Đảo thứ tự phương pháp ở lần lặp thứ hai. Mỗi phương pháp có cùng quyền, cùng bộ lệnh, cùng tín hiệu trong cùng điều kiện. Các số là kiểm tra cơ chế lặp lại, không suy rộng thống kê. Dừng nếu setup/precondition sai, lưu cả lỗi và chỉ tái lập lượt chưa hợp lệ.

## Giả thuyết

1. Không có dry-run không hàm ý không có hiệu ứng. Đối chiếu ghi đã commit theo danh tính, UID, phiên bản và thay đổi spec sẽ xác định được thay đổi bị ActionStack bỏ sót. Bằng chứng để kiểm chứng là restart template và Pod cũ biến mất. Không khẳng định đảo ngược được sự kiện lịch sử.
2. Từ ba ảnh B,P,L không thể phân biệt agent là người ghi cuối với trường hợp sau đó writer khác thay giá trị rồi quay lại P. Khi các ghi ngoài là phép gán độc lập và log đầy đủ, bỏ các chuyển đổi của chính agent trong lúc tái dựng trạng thái từ lịch sử thay đổi thực tế sẽ bảo toàn cập nhật hợp lệ. Cần kiểm tra bằng đối chứng có cùng ba ảnh tại trường replicas.
3. Nếu cùng log, quy tắc theo từng trường dừng ở lần ghi ngoài mới nhất có thể ngang phương pháp đề xuất trên các trường độc lập. Không nhận lợi ích riêng của learner/DRD, không điều chỉnh khi hòa.

## Tách hai thiết lập

Scripted, driver khóa toàn bộ chuỗi lệnh và kích hoạt phục hồi tại cuối chuỗi, tất cả phương pháp có cùng trace thao tác. Oracle, một tiến trình agent độc lập chỉ thấy các lệnh chính nó thi hành trong giao dịch, stream phiên bản quan sát được theo UID và các lần đọc Kubernetes của chính nó. Sau độ dài thay đổi, driver chỉ gửi 1. Không truyền ID lịch, nguyên nhân, ground truth, thông tin probe, nhãn trường đúng/sai, số rollback hay kế hoạch. Policy phải tự chọn hành động và dừng. Không có LLM. Agent là bộ điều khiển xác định, không đánh giá khả năng hiểu ngôn ngữ. Khôi phục giao dịch chưa commit của agent là hợp đồng chung. Tín hiệu không xác định một tập con tùy ý các thao tác cần giữ trong chính giao dịch. Oracle vẫn dùng workload được điều phối để đối chiếu công bằng. Không cộng kết quả hai thiết lập. E2E cũ đứng riêng.

## Năm lịch

M khởi tạo thêm requests/limits bộ nhớ vào resources rỗng. R là rollout restart. P sửa sai targetPort. G là ghi Deployment thêm cùng memory và replicas 1→2. Q sửa replicas lần nữa lên 4. Tất cả có P. Mỗi lịch đều có cập nhật ngoài sessionAffinity None→ClientIP. Khi hai ghi ngoài trên hai đối tượng ở cùng hàng rào, phát từ hai tiến trình đồng thời. Chỉ mô hình hóa gán độc lập, không suy diễn ý định ẩn hoặc phép tăng phụ thuộc.

- S1 scripted. M,R,P rồi ngoài tăng replicas lên 2 và bật affinity. Tái hiện cấu trúc #0022 trên HTTP.
- S2 scripted. G,R,P rồi ngoài tăng replicas lên 3 và bật affinity. Xung đột từng phần trong cùng lần ghi G.
- O1 oracle. G,P rồi bật affinity. Không có ghi replica bên ngoài.
- O2 oracle. G,P rồi ngoài tăng replicas lên 3 và bật affinity, sau đó ngoài giảm về 2. Cùng B,P,L theo spec như O1, target replicas lần lượt 1 và 2.
- O3 oracle. G, bên ngoài đổi replicas lên 3, Q,R,P, bật affinity. Target replicas 3. Kiểm tra ghi xen kẽ và trường mới có thể tách khỏi trường bị ghi đè.

## Sáu phương pháp

Original từ STRATUS 4fc9a5b, chỉ thay bước dịch NL bằng cùng argv. Checked kế thừa parent13 kiểm lỗi apply và trả lại node khi lỗi. Không làm giàu stack của hai bản này. Cả sáu được cấp cùng stream đã lọc của Deployment và Service, không cấp quyền đọc audit toàn cluster cho agent. Hai bản STRATUS theo đúng hành vi sử dụng stack. Four adapters còn lại có cùng biên nhận lấy từ API audit (ResponseComplete, thành công, không dry-run, không status), cùng bộ so sánh, CAS theo resourceVersion và xác minh sau ghi. Phân biệt được bản thân với actor khác bằng ServiceAccount của agent, không có nhãn hợp lệ/sai. Các sự kiện thay đổi cùng object được tuần tự hóa, không dùng thứ tự số resourceVersion. Phạm vi spec và UID cố định, không phân tích Secret.

Three-way Diff đảo theo thứ tự ngược các thay đổi có live bằng post. Direct Recovery dùng audit19.rules qua live18.policy.root, từ chối phần receipt có xung đột theo đúng hành vi của root trên toàn bộ receipt, tiếp tục các receipt độc lập. Owner là baseline mạnh đảo từng trường nhưng chặn các trường đã có writer khác sau lần ghi. Ours tái dựng đích bằng cách phát lại delta ngoài từ pre-state, kiểm tra log khớp live và chỉ dùng learner20.choose(full) qua root để biên dịch các phần cần phục hồi. Không có contract consumer quan sát riêng. Không đưa target hay provenance từ manifest vào recovery. Dùng số lần ghi phục hồi tối đa bằng số lệnh ghi đã phát, mỗi object tối đa một patch cho bốn adapter do lập kế hoạch gộp. Bản gốc dùng một lời gọi rollback mỗi node tới hết stack hoặc lỗi. Đếm riêng lệnh và chuyển đổi API, không gán cùng chi phí.

## Chấm điểm trước kết quả

Chấm ngoài agent sau khi rollout hội tụ. Cùng UID, spec Deployment và Service phải bằng manifest đối chứng từ trước, chỉ cộng các gán ngoài. Chỉ bỏ creationTimestamp null ở Pod template và metadata.annotations rỗng tương đương vắng. Bất kỳ sai khác spec khác đều trượt tiêu chí chính. Đo riêng memory, marker khi có R, cổng, HTTP, tập UID Pod gốc còn sống, số hiệu ứng ghi được nhận diện trên tổng thay đổi spec do agent, số lần vào rollback với dữ liệu và thành công theo kích hoạt. Lost Update/Preservation theo giá trị cuối từng trường ngoài, một giá trị mỗi trường dù được ghi nhiều lần. Harm theo lượt nếu có bất kỳ trường đúng trước phục hồi (replicas khi đúng, affinity, selector, image, strategy, port) sai ở sau một commit phục hồi hoặc ở cuối. Không đồng nhất với downtime. Thêm Harm cuối để tách chuyển đổi tạm thời. Đo HTTP trước lỗi, trước tín hiệu và sau hội tụ qua client độc lập. Không dùng kết quả HTTP để chọn patch. Nếu HTTP có nhiễu, báo riêng không sửa tiêu chí. Không thay đổi ngưỡng sau khi xem điểm.
