# #0049 · Semantic Conflict Detection and Recovery Activation Analysis · 31/12/2026

**NO-GO cho pilot trả phí.** Không gọi API trả phí. Có bằng chứng về cơ chế từ chối quá mức trong môi trường kiểm soát. Chưa có bằng chứng về lợi ích end-to-end. Không sửa protocol hay artifact #0048.

## 1. Current method and remaining limitations

[Timeline từng episode](../research/round_04/codex_recovery/pre49/timeline.md) và [chuỗi sự kiện](../research/round_04/codex_recovery/pre49/timelines.json) là phần phân tích chi tiết của báo cáo. Tám episode bắt đầu với port 9999. Original và Ours official đều không ghi. Independent Original không ghi, Ours thêm startupProbe trên social-graph-service. Same Original sửa selector user-mongodb quá muộn để rollback, Ours restart Deployment user-service thay vì sửa Service. Sáu episode này không sửa fault. Cả hai ABA sửa đúng port 9090 rồi submit thành công theo evaluator. ABA Ours lỗi finalize. Không tính kết quả mở rộng thành official.

## 2. Root-cause analysis

Năm episode ghi, ba ghi sai đối tượng, hai còn vòng retry. Rollback đầu crew luôn gặp stack rỗng. Chỉ hai cơ hội thực (Original 0/4, Ours 2/4), bốn refusal trên hai receipt, không có rollback thực thi. Hook writer sau push cần targetPort của đúng Service khác 9999 nên chỉ hai ABA có writer. Không có giao giữa writer và recovery. Cùng đầu vào request đầu có năm đầu ra, dữ liệu trace ban đầu khác ở 3/4 cặp. [Replay push](../research/round_04/codex_recovery/pre49/push.py) giữ cố định hai ghi, dry-run thành công và kết quả thực thi giả lập. NL2Kubectl thực push một lần ở cả 4/4 lượt, kể cả khi attach_tool bọc GET. Chưa thấy khác biệt logic push gây chênh lệch. Không định danh được ảnh hưởng riêng của sampling, telemetry hay thời gian GET. Không xem 0 so với 2 là tác dụng của phương pháp.

[Replay hai receipt](../research/round_04/codex_recovery/pre49/replay.jsonl). Independent thêm /spec/template/spec/containers/0/startupProbe với tcpSocket.port 27017, failureThreshold 30, periodSeconds 10. Same thêm /spec/template/metadata/annotations chứa kubectl.kubernetes.io/restartedAt với giá trị literal $(date -Iseconds). Mỗi lần generation 1→2, ReplicaSet mới được tạo. Chuỗi RV từ PATCH qua các tiền điều kiện status đến GET lần lượt 2228→2230→2235→2239 và 2273→2275→2278→2285. Mỗi khoảng có ba status 200 và một 409. Same còn hai 200 với đầu vào 2285 và 2309 cùng một 409 trước refusal. RS cũ Same đã scale xuống 0 và Pod bị xóa. Independent chưa thấy scale-down lúc refusal.

#0048 đòi RV ghi khớp GET trước đưa vào journal, rồi kiểm tra suffix tới live. Chỉ nới kiểm tra đầu không đủ. Audit /status cũ chỉ Metadata, RV request không phải RV kết quả. Không có body status hay GET cuối để khẳng định chính xác mọi trường đã đổi. Replay có điều kiện giữ spec và đổi RV khôi phục được cả hai bằng remove. Trong DEV mới, ba status đầu của mỗi ca Semantic giữ nguyên spec và lần lượt đổi conditions, nhóm observedGeneration/unavailableReplicas/updatedReplicas rồi conditions/replicas/updatedReplicas. Đây là phép tái hiện, không điền ngược dữ liệu thiếu. Với hợp đồng chỉ đổi status, cả hai có thể phục hồi spec. Với bằng chứng cũ, chưa thể bác bỏ sự cần thiết của abstention cho toàn hệ thống.

## 3. Proposed architectural improvement

[Core](../research/round_04/codex_recovery/pre49/semantic.py) và [adapter](../research/round_04/codex_recovery/pre49/adapter.py). Bắt đầu từ UID, snapshot, Audit-ID gắn request agent và phản hồi thật. Đọc lịch sử đến live, tách controller bảo toàn projection và writer có chương trình test/replace. Ghi nhận các đường đọc, ghi và điều kiện còn đúng trong thế giới bỏ hành động. Không loại bỏ /status vô điều kiện. Từ chối nguồn hoặc hiệu ứng không giải thích được. Biên dịch lại delta với test UID và RV mới cùng PATCH nguyên tử, đọc lại spec và UID, tối đa một lần lập lại khi bị từ chối.

## 4. Why the improvement should work

ABA có giá trị cuối trùng agent nhưng lần gán cuối thuộc writer. Ngược lại, ghi khác trường vẫn phụ thuộc nếu test replicas=2 mới tăng minReadySeconds. So sánh giá trị bỏ sót trường hợp đầu, chỉ kiểm tra tập ghi bỏ sót trường hợp sau. Một chương trình phát lại đơn giản biết cùng hợp đồng cũng đủ trong lớp này.

## 5. Mathematical formulation and algorithm

Với b trước hành động a, factual f₀=a(b), twin z₀=b. Với từng chương trình ngoài gᵢ=(Rᵢ,Wᵢ), đặt Tᵢ(x)=Wᵢ(x) nếu Rᵢ(x), ngược lại giữ x. Kiểm tra Tᵢ(fᵢ₋₁) bằng phản hồi thực, tính zᵢ=Tᵢ(zᵢ₋₁). Controller phải bảo toàn projection trong cả hai thế giới. Quy nạp cho đích zₙ nếu chuỗi chương trình ngoại sinh đầy đủ, thứ tự cố định, không ẩn đọc, không có admission khác biệt và cùng UID. Sắp RV số chỉ trong adapter etcd này. CAS chặn ghi khi phiên bản đổi, không chứng minh chuỗi audit đầy đủ. Nếu lệnh bị từ chối factual lại thành công ở twin, chỉ đọc commit là sai. Không suy ra provenance từ username chung. Không bảo đảm Pod, cache, consumer, sức khỏe hay độ sẵn sàng.

## 6. Experimental evidence

[Khóa](../research/round_04/codex_recovery/pre49/PROTOCOL.md), [phụ lục](../research/round_04/codex_recovery/pre49/addendum.md), [quyết định](../research/round_04/codex_recovery/pre49/decisions.jsonl), [đối chiếu](../research/round_04/codex_recovery/pre49/results.txt). Kind vướng giới hạn inotify. Dùng kube-apiserver, etcd, Deployment/ReplicaSet controller thật từ image kind Kubernetes 1.32.2, không kubelet. Hai namespace lab49 và twin49, chứng thư agent và writer riêng. Twin bỏ ghi agent, chạy cùng chương trình writer sau khi policy quyết định. Đây là kiểm thử tầng rollback có kiểm soát. Original gọi _apply_yaml_deployment hai lần apply trên một Deployment, không dọn RS. #48 dùng attach_rollback với stack/receipt dựng từ GET thật. Các bản mới dùng REST. Không so throughput solver.

15 ô đầu hợp lệ. Ô ABA Semantic lỗi NameError ở writer trước quyết định, lưu invalid. Đã khóa sửa đúng dòng 55, giữ 15 ô chưa chạy dependent/race/opaque, không thay mẫu ABA. Bảng mô tả 30 ô hợp lệ trên sáu nhóm status, independent, same, dependent, race, opaque. Không coi là hoàn thành nguyên vẹn khóa bảy nhóm. Mỗi ô một lần. Coverage là quyết định không refusal kể cả no-op. Harm là tạo sai lệch mới trên đường vốn đúng. Chi phí là thao tác logic tổng và trung vị ms trong result, gồm chèn race khi tới commit, không gồm setup, đánh giá và twin. Apply có thể gọi nhiều API, #48 đọc feed rồi từ chối trước GET. Import Original lần đầu có overhead.

|Phương pháp|Đúng /6|Coverage /6|Đổi spec /6|Từ chối thừa /4|Giữ /4|Harm /6|Thao tác|ms|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Original|2|6|6|0|0|4|12|359,44|
|Ours #48|1|0|0|4|4|0|0|0,58|
|Three-way|5|6|5|0|4|0|20|6,17|
|Field|4|5|4|0|4|0|18|6,14|
|Semantic|5|5|4|0|4|0|18|5,97|

Bốn cơ hội cần sửa có hợp đồng là status, independent, dependent, race. Bốn cơ hội preservation là independent, same, race, opaque. Same đã đúng trước recovery. Khi #48 từ chối trước commit, writer race chạy sau quyết định trước chấm điểm. Semantic race nhận 422 rồi lập lại và đọc lại đúng. Opaque thiếu hợp đồng, Semantic và Field từ chối. Three-way đúng opaque nhưng sai dependent. Original đúng status và dependent do ghi cả snapshot. Không có suy luận thống kê.

## 7. Comparison with previous versions

DEV tái hiện probe và restart, Original và #48 đều 0/2, ba phương pháp còn lại 2/2. ABA diagnostic riêng, Original và Three-way làm mất cập nhật, #48 đúng do không ghi, Field và Semantic xác minh không cần đổi. Kiểm toán độc lập 45/45 cặp post–twin khớp spec thô, harm và preservation. Không có lợi thế tổng thể so với Three-way trên sáu nhóm.

## 8. What has been retained, modified and removed

Giữ compiler patch cũ. Adapter thử nghiệm dùng Audit-ID và audit RequestResponse chi tiết hơn #48, không thể quy toàn bộ mức tăng cho solver. [Kiểm tra hậu nghiệm](../research/round_04/codex_recovery/pre49/check49.py) từ chối tám vi phạm gồm sai UID, thiếu suffix, thiếu hợp đồng completeness, nguồn lạ, rejection, duplicate, status đổi spec và thiếu precondition. Chưa có nguồn xác nhận completeness tự động. [Quyết toán](../research/round_04/codex_recovery/pre49/settlement/README.md) cho thấy cửa sổ gọi sau submit. Original ABA gửi thêm khoảng +9 giây, Ours có pending tương tự. Overlay đóng admission, đợi hữu hạn, dừng khi ledger chưa sạch. 5/5 test offline đạt. Chưa tích hợp production. Giữ nguyên 0,4223072 USD pending, ledger bảo thủ 0,88828 USD, không xác nhận chi phí thực của request thiếu usage.

## 9. Remaining scientific challenges

**Core Methodological Contribution** là phân biệt xung đột phiên bản với thay đổi đích phản thực nhờ phát lại điều kiện đọc và nguồn ghi. Không nhận tính mới cho CAS, audit, sửa quyết toán hay replay nói chung.

**ICML-Level Scientific Contribution Assessment** (1) Nhận dạng hành động dưới can thiệp đồng thời. (2) Replay có điều kiện trên projection phục hồi. (3) Không học mới. (4) Khai báo chương trình, actor và projection. (5) Giảm refusal do controller trong lớp hẹp. (6) Chưa loại trừ baseline replay đơn giản. (7) Có đối chứng native và trường hợp âm opaque. (8) Audit thiếu giữa chuỗi hoặc writer xét tín hiệu ẩn là phản ví dụ. (9) Lõi độc lập API, chưa chứng minh chuyển miền. (10) Thiếu kiểm chứng workflow thật, nguồn không hoàn chỉnh và mẫu độc lập. Chỉ đủ làm phân tích failure và minh họa cơ chế.

## 10. Next concrete method-development iteration

Track A giữ AIOpsLab tự quyết, reset độc lập, evaluator chính thức, không ép lỗi, báo riêng activation, stack và kết thúc hạ tầng. Track B khóa cùng prefix lỗi, writer, lịch validation fail và ngân sách cho mọi nhánh. Chỉ cung cấp tín hiệu rollback và cùng audit, không đưa twin hay đáp án. Tách correctness ngay sau rollback và sau retry, harm, preservation, refusal và chi phí theo trajectory. Không gộp A/B.

NO-GO tới khi đối chiếu usage, kiểm thử rehearsal không trả phí đường submit–terminal với overlay, xác minh binding và lịch sử đầy đủ hoặc từ chối an toàn trong orchestration thật. Không chạy thêm. Control plane riêng đã dừng, dữ liệu giữ nguyên. Từ gốc repo chạy python3 research/round_04/codex_recovery/pre49/report.py và sha256sum -c research/round_04/codex_recovery/pre49/evidence.sha256 để kiểm toán lại trên máy này.
