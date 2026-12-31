# #0023 · Controlled recovery on kind

Hai thí nghiệm DEV, không có model và không sử dụng điểm AIOpsLab. [Khóa chính](protocol.md) và [bổ sung định danh phần tử](structure.md). Tên K trong CSV chỉ biến thể dùng khóa OpenAPI, không có nghĩa đây là một backbone khác. Mỗi lần chạy sinh UID riêng, một dịch vụ HTTP có health probe, client độc lập và ServiceAccount giới hạn trong namespace. Không đặt câu lệnh vào prompt. NL2KubectlCustomTool chỉ bỏ bước dịch, đi tiếp qua mã STRATUS. Xem [agent](agent.py), [chính sách](effects.py), [biểu diễn bổ sung](keyed.py).

## Đường dữ liệu

1. Agent đọc inventory bằng quyền get/list. Bộ điều phối chạy ngoài agent, gửi argv mà agent thực thi, không giao các lệnh của tác nhân ngoài cho agent.
2. [Relay](run.py) lọc audit thật theo namespace, stage, verb, trạng thái và loại dry-run. Mỗi bản ghi chỉ chứa ID, UID, phiên bản, spec và bit do chính ServiceAccount này ghi. Không đưa response HTTP, giá trị mong muốn hoặc kế hoạch vào stream. Ba ảnh và nhãn lịch ở thư mục chấm riêng. Không xem process separation là sandbox chống mã độc.
3. S nhận lệnh drain. O nhận JSON 1 trên stdin, sau khi agent đã quan sát lịch sử. Trong cả hai, policy tự suy ra kế hoạch. Hợp đồng là loại hiệu ứng giao dịch chưa commit, không cấp nhãn từng lệnh. Không có bài chọn một tập con đúng/sai của cùng một giao dịch. Oracle là bộ điều khiển xác định trên môi trường điều phối, không phải LLM. Không khẳng định chỉ có một bit dữ liệu trong suốt episode.
4. Với ba ảnh và Direct, tính ngược trên các thay đổi của agent. Owner bỏ qua trường bị che bởi lần ghi ngoài về sau. Ours bỏ chuyển đổi của agent khi tính trạng thái đối chứng, áp dụng phép gán ngoài trên biểu diễn đã chọn. Khi live khác cuối log thì từ chối. Cả bốn dùng chung CAS, so sánh lại toàn bộ spec và cùng ngân sách theo số thao tác. Hai baseline STRATUS giữ chính sách nội tại, gồm chờ và dọn ReplicaSet. Chi phí đo tới khi agent trả lời gồm cả chờ này, không phải downtime. Mỗi episode gốc có 1 probe HTTP trước lỗi thành công theo điều kiện assert, sau đó chấm probe trước và sau phục hồi.
5. Trong [bộ bổ sung](structure_run.py), khóa định danh lấy từ [snapshot](list_keys.json) theo loại đối tượng và đường dẫn schema. Không có cờ riêng cho restart. Giữ thứ tự live khi chiếu ngược. Không hỗ trợ tự đoán vị trí của phần tử không còn trong danh sách. Không dùng thao tác ghi bổ sung để sửa kết quả sau khi chấm.

## Tái kiểm toán ngoại tuyến

Từ thư mục này, dùng Python 3.12 và các file nghiên cứu trong repo. Không cần cluster, API hoặc model. Giải nén vào thư mục mới, không ghi đè dữ liệu đang có.

~~~bash
sha256sum -c lock.sha256
sha256sum -c structure.sha256
python3 -B -m unittest test_effects test_keyed
dest=$(mktemp -d)
tar -xzf traces23.tar.gz -C "$dest"
python3 -B audit23.py "$dest"
python3 -B replay23.py "$dest" | diff - replay23.csv
~~~

audit23.py tính lại bảng từ audit đã lọc, xác minh checkpoint, lịch lệnh, giao thoa thời gian của cặp cập nhật ngoài tại cùng hàng rào, bit trigger và cặp O1/O2. replay23.py đối chiếu kế hoạch theo trường của Owner và Ours trên đúng trace Ours, không phải một lượt Kubernetes mới. Chỉ số exact so sánh UID của hai đối tượng và toàn bộ spec sau chuẩn hóa. Không tính danh tính Pod, metadata ngoài spec hay trạng thái dịch vụ phụ thuộc vào exact. Số outside là số giá trị trường cuối phải giữ, không phải số RPC. Hàng O3 tính replica phải phục hồi về 3 sau khi agent ghi 4. Trong O3, hỏng từ trước không tự tính Harm. Commits đếm cả lần API trả thành công nhưng không đổi spec. Recognized ở STRATUS là số phần tử stack, ở bốn adapter là số chuyển đổi spec có biên nhận của chính agent. Các biến cố này được kiểm tra một-một trong bộ lệnh ở đây. Không ngoại suy sang lệnh nhiều đối tượng hoặc ghi không đổi giá trị.

## Môi trường ban đầu

STRATUS 4fc9a5b trong .venv-pc17/official21/source, Python của .venv-pc17/agent19/stratus/.venv, cache cl100k có sẵn, kubectl 1.38.0, kindest/node:v1.32.2, busybox:1.37.0. Cụm độc lập stratus23effects. Thư mục công việc .venv-pc17/official21/effect23 trong các lệnh dưới đây ký hiệu WORK. ROOT là đường dẫn tuyệt đối thư mục chứa README này. Chỉ dùng trong môi trường mới, không khởi chạy khi đã có checkpoint hợp lệ. Admin kubeconfig, token và audit thô không nằm trong archive.

~~~bash
mkdir -p "$WORK/log"
sed "s|ROOT|$ROOT|;s|WORK|$WORK|" "$ROOT/kind.yaml.in" > "$WORK/kind.yaml"
export KUBECONFIG="$WORK/admin.kube"
kind create cluster --name stratus23effects --config "$WORK/kind.yaml" --kubeconfig "$KUBECONFIG" --retain
docker image save --platform linux/amd64 busybox:1.37.0 | docker exec -i stratus23effects-control-plane ctr -n k8s.io images import -
kubectl wait nodes --all --for=condition=Ready --timeout=150s
kubectl get --raw /openapi/v2 > "$WORK/schema.json"
python3 schema_export.py "$WORK/schema.json" | diff - list_keys.json
python3 -u run.py
python3 -u structure_run.py
~~~

Mỗi lượt chỉ scale về 0 workload của chính nó sau khi ghi checkpoint. Kiểm tra dung lượng, các điều kiện cấp quyền và trạng thái trước khi dọn. Không dùng lại workload cũ. Không cấp quyền đọc audit toàn cluster cho tác nhân. Môi trường ngoài lab cần một nguồn đáng tin cậy cho định danh writer, thứ tự và độ đầy đủ của sự kiện. Các lịch chỉ tuần tự hóa ghi cùng UID, không dùng resourceVersion như số nguyên. Mất một vòng thay đổi rồi quay lại giá trị cũ có thể không bị phát hiện. Đọc lại spec không chứng minh đã khôi phục consumer hay dữ liệu mất do restart.
