# #0050 · Semantic Counterfactual Recovery tích hợp STRATUS · 31/12/2026

**Kết quả #0050: prototype tích hợp và rehearsal không trả phí đạt; NO-GO cho paid pilot.** Tôi tiếp quản từ artifact trên đĩa, không chạy lại các ô đã có kết quả. Có 48 ô hợp lệ được chấm, một lượt dependent lỗi harness được giữ là invalid, một smoke case riêng và một rehearsal Service qua đường STRATUS. Kiểm toán độc lập đọc lại raw spec, audit feed, UID và state rehearsal đều đạt.

## 1. Current method and remaining limitations

STRATUS dùng `SemanticRecovery`, lớp con của `WriteHistoryRecovery`, được nạp qua runtime adapter trong [integration.py](../research/round_04/codex_recovery/pre50/integration.py). Core kế thừa phép phát lại chuyển trạng thái có điều kiện ở [semantic.py](../research/round_04/codex_recovery/pre49/semantic.py); Kubernetes adapter đọc Audit RequestResponse, nhận diện UID và resourceVersion, rồi biên dịch JSON Patch có test UID/RV. Recovery kiểm tra lại object sau khi ghi.

Từ đĩa khôi phục được protocol #0050 và addendum. `cohort/raw.jsonl` có 30 ô cho agent-only, independent, same-value, ABA và status-controller. Harness ban đầu dừng trước dependent vì điều kiện JSON Patch test nhầm replicas=3 trong khi state là 2. Giữ nguyên lần lỗi đó. [diagnostic.py](../research/round_04/codex_recovery/pre50/diagnostic.py) chạy đủ sáu ô dependent với đúng một thay đổi ở điều kiện test; [remaining/raw.jsonl](../.pilot50/remaining/raw.jsonl) có đủ race và missing, 12 ô. Tổng hợp là 48 ô hợp lệ, một lần chạy mỗi cặp case/method. Không có lần chạy chấm điểm nào bị thay thế.

Semantic đúng 7/8 twin, bao phủ 7/8 và không gây harm. Bảy nhóm có provenance đủ thì đúng 7/7; nhóm missing provenance được từ chối có chủ đích. Owner là baseline mạnh nhất theo số đúng: 7/8, bao phủ 8/8, harm 0. Owner sai dependent; trong missing thì đúng tình cờ dù không có nguồn để chứng minh quyết định. Vì vậy #0050 chưa cho thấy lợi thế tổng thể của Semantic.

Phạm vi còn hẹp: Deployment/Service spec, 8 cơ chế nhỏ, mỗi ô một lượt, lịch sử ngắn và chương trình ngoài được khai báo. Không có kubelet, pod health, workload evaluator, OOD, domain thứ hai hay bằng chứng về horizon dài. Rehearsal Service là một đường công cụ đầy đủ với backend suy luận mock, không phải production integration hay benchmark chính thức.

## 2. Root-cause analysis

Snapshot rollback không phân biệt update của agent với update ngoài. So giá trị ba chiều sửa được phần lớn ca nhưng thất bại khi điều kiện đọc của writer phụ thuộc trạng thái: ở dependent, cùng chương trình JSON Patch ghi factual nhưng test không đạt trên twin. Owner-only đảo ngược theo người ghi, do đó không tính lại điều kiện và sai ở ca này. Trong ABA, giá trị cuối trùng không cho biết phép gán cuối thuộc agent hay writer.

Semantic phát lại lịch sử RequestResponse như các chương trình chuyển trạng thái. Với dependent, nó giữ test của writer, đánh giá lại trên twin, giữ update ngoài và loại phần agent; với race, JSON Patch resourceVersion test bị API từ chối 422, đọc lại trạng thái mới rồi lập patch mới thành công 200. Với missing, cùng dữ liệu được che danh tính ở đầu vào policy và cơ chế từ chối.

Trường hợp status-controller chỉ kiểm tra việc tính lại phản ứng nội sinh: Deployment controller ghi status sau thay đổi template, còn twin tạo từ base và chờ controller cập nhật lại status. Đây không phải writer ngoài sửa spec. Các writes đó được ghi là controller status. Các phép external writer riêng nằm ở independent, same, ABA, dependent, race và missing.

## 3. Proposed architectural improvement

Không đề xuất cơ chế mới so với #0049. Công việc #0050 đưa cơ chế đó vào đường STRATUS thực:

1. Trước hành động, ghi cursor của audit feed gắn với rollback node.
2. Khi rollback, đọc các phản hồi đầy đủ sau cursor cho đúng resource, UID và namespace.
3. Tách action agent, writes ngoài và status controller; từ chối nguồn, thao tác hoặc đoạn log không hỗ trợ.
4. Phát lại chương trình writer trên trạng thái phản thực, tính lại predicate và endogenous status.
5. Biên dịch patch kiểm UID/RV, submit, đọc lại; nếu version guard bị từ chối thì lập lại tối đa một lần.
6. Chỉ pop rollback node sau khi readback khớp đích đã lập.

`service.py` đã gọi `install()` trước khi lấy `WriteHistoryRecovery` từ `stratus.crew`, rồi dùng `NL2KubectlCustomTool`, `ActionStack` và `RollbackTool` thật của STRATUS với `MockInferenceBackend`. Đây là tích hợp qua runtime overlay, chưa phải thay đổi package STRATUS được phát hành.

## 4. Why the improvement should work

Nguyên nhân gốc là lịch sử có thể phân biệt các world có cùng giá trị cuối nhưng khác chương trình tạo ra giá trị đó. Replaying điều kiện đọc và thao tác ghi giữ được khác biệt nhân quả mà snapshot, field ownership hoặc equality ba chiều bỏ mất. Twin chạy cùng writer program từ base; predicates được đánh giá lại, thay vì chép nguyên hiệu ứng factual.

Rehearsal thực tế trên Service xác nhận chuỗi: agent đặt `targetPort=19090`; writer thêm `selector.extra=keep`; recovery đưa port về 9999 và giữ selector; lần thử lại đặt port thành 9090. Cùng UID qua bốn checkpoint. Đây là bằng chứng đường tích hợp làm được trên một Service, không bảo đảm khả dụng dịch vụ hay đúng trên các resource/workflow khác.

## 5. Mathematical formulation and algorithm

Gọi (b) là state trước hành động agent (a), (f_0=a(b)) là factual state sau hành động. Mỗi chương trình ngoài (g_i=(R_i,W_i)) đọc (R_i), ghi (W_i); giữ lịch sử và exogenous input chung giữa factual/twin. Factual áp dụng (T_i(x)=W_i(x)) nếu (R_i(x)), nếu không thì giữ state. Twin bắt đầu từ (b), bỏ (a), chạy lại cùng chương trình theo thứ tự nhưng tính lại điều kiện (R_i(z_{i-1})). Phản ứng controller là transition nội sinh khác và cũng phải tính lại từ state twin.

```text
observe b, receipt w and live l
require same UID, complete ordered audit suffix and supported programs
parse agent transition and each external/controller transition
z <- b
for transition in order:
    if transition is agent: continue
    evaluate its read predicate on z
    if true: apply its write program to z
compile patch from l to z, guarded by UID and resourceVersion
submit; on one stale rejection, re-read, recompute and retry
read back; accept only if UID and spec equal the planned target
```

Đích được định danh khi feed đầy đủ, thứ tự xác định, event gắn đúng resource/UID, actor tách biệt, request semantics được hỗ trợ, không có admission/hidden write ngoài mô hình và predicate đủ để replay. JSON Patch UID/RV guard bảo đảm commit không dùng version cũ; nó không chứng minh feed đầy đủ. Rehearsal không chạy workload để xác nhận sức khỏe.

## 6. Experimental evidence

Protocol giữ nguyên tại [protocol.md](../research/round_04/codex_recovery/pre50/protocol.md); addendum giữ nguyên tại [addendum.md](../research/round_04/codex_recovery/pre50/addendum.md). Raw rows ở `.pilot50/cohort/raw.jsonl`, `.pilot50/diagnostic/raw.jsonl`, `.pilot50/remaining/raw.jsonl`. [audit50.py](../research/round_04/codex_recovery/pre50/audit50.py) độc lập đối chiếu raw spec từng twin, tính lại correctness/needed/harm/preservation, xác minh UID, thứ tự cell, audit event IDs và feed. Nó cũng xác minh trạng thái rehearsal, freeze và addendum. Kết quả: **PASS**, 48 ô hợp lệ.

|Phương pháp|Đúng /8|Coverage /8|Harm /8|Từ chối thừa|Logical calls đã ghi|Median ms đã ghi|
|---|---:|---:|---:|---:|---:|---:|
|Original|2|8|5|0|16|200,141|
|Checked|2|8|5|0|16|199,124|
|Three-way|6|8|1|0|26|7,432|
|Owner|7|8|0|0|26|7,203|
|Field|6|7|0|0|24|7,798|
|Semantic|7|7|0|0|25|243,239|

Mỗi ô chỉ có một observation nên không có kiểm định thống kê. Đếm `logical calls` theo instrument của protocol; đây không phải số HTTP transport thống nhất. Latency giữa các phương pháp không so trực tiếp vì baseline dùng đường REST khác, còn Original/Checked/Semantic đi qua `kubectl`/STRATUS.

Sáu trục tổng quát hóa: (1) mechanism đã thấy/chưa thấy: chỉ đo các family đã khóa, không có held-out family; (2) ID/OOD: cùng local Kubernetes, không có OOD; (3) can thiệp độc lập/phụ thuộc: có cả hai; (4) cấu trúc đã biết/chưa biết: chương trình writer có dạng được hỗ trợ, missing chỉ che nguồn ở policy, chưa thử writer grammar mới; (5) đủ/thiếu quan sát: missing provenance là một ca thiếu; (6) horizon ngắn/dài: chỉ một giao dịch recovery với một hoặc vài writes, chưa đo long horizon. Baseline Original/Checked, Three-way, Owner và Field đồng thời là các đối chứng/ablation theo thông tin dùng.

Trong race, audit ghi recovery PATCH 422 rồi PATCH 200; không có stale commit được chấp nhận. Rehearsal Service lưu bốn snapshot trong `.pilot50/svc4/states.jsonl` và readback trace ở `.pilot50/svc4/recovery_trace.jsonl`. Backend là `MockInferenceBackend`; không gọi model/API trả phí. `budget.log` kiểm thử tình huống reservation bằng dữ liệu mô phỏng, không quyết toán reservation thật.

Các hash cho nguồn và kết quả ở [freeze.sha256](../research/round_04/codex_recovery/pre50/freeze.sha256), [addendum.sha256](../research/round_04/codex_recovery/pre50/addendum.sha256) và [results50.sha256](../research/round_04/codex_recovery/pre50/results50.sha256). Kiểm tra #0049 bằng `python3 research/round_04/codex_recovery/pre49/report.py` và `sha256sum -c research/round_04/codex_recovery/pre49/evidence.sha256` cũng đạt.

## 7. Comparison with previous versions

#0049 cho Semantic 5/6 trên protocol có sáu nhóm hợp lệ; #0050 là protocol mới với 8 nhóm và một lần mỗi cell, nên không gộp hai điểm số. So với snapshot/Checked, #0050 cho thấy ít harm hơn. So với Three-way, Semantic sửa dependent nhưng đều 7/8 so với Owner; Owner có coverage cao hơn và đúng tình cờ ở missing, Semantic abstain theo thông tin. Không có căn cứ tuyên bố Semantic vượt baseline mạnh nhất tổng thể.

## 8. What has been retained, modified and removed

- **Kế thừa:** STRATUS `WriteHistoryRecovery`, finite transition replay và semantic logic #0049.
- **Điều chỉnh:** runtime integration dùng cursor audit, identity separation, Kubernetes projection, guarded patch và readback.
- **Đóng góp mới trong #0050:** bằng chứng prototype rằng SemanticRecovery đi được qua action stack, tool execution, external writer, rollback và retry của STRATUS trong một rehearsal Service.
- **Không có:** learner mới, thay đổi protocol, thay đổi EXEC-27, sửa Paper 2, mở domain mới, API trả phí hoặc sửa quyết toán.
- Giữ invalid dependent attempt trong `.pilot50/cohort.log`; không thay kết quả. Sáu dependent diagnostic đã chạy riêng bằng đúng dòng test đã sửa như addendum yêu cầu.

## 9. Remaining scientific challenges

Feed completeness/rotation và khoảng trống giữa events chưa được kiểm chứng khi chạy production. Binding dựa vào actor, UID, spec receipt và version; không chứng minh mọi agent action gắn duy nhất với Audit-ID khi cùng actor có nhiều writes. Merge-patch contract, admission mutations, hidden reads, resource recreation, unsupported writes và side effects ngoài spec vẫn có thể làm replay không định danh. Không có workload-level harm, availability, long-horizon accumulation hay domain transfer.

Kiểm kê Kubernetes bằng `kind`/Docker chỉ-read cho thấy `stratus50` đã tạo nhưng node thoát 255 lúc boot; log của nó ghi systemd không tạo được inotify object. `stratus48-*`, `stratus47-official-original`, `stratus28evidence`, `stratus21c/d/e` và `lhai-38480e55-0` vẫn Up tại thời điểm kiểm kê; các cluster cũ khác có trạng thái Exited. Không xóa hay sửa cluster nào. Default `kubectl` context không được đặt; context agent50 trỏ local KAS đã dừng nên không thể GET Kubernetes resources trực tiếp. `.pilot50` etcd/audit/log artifacts được giữ.

**Trạng thái tài nguyên:** không có worker/tiến trình #0050 còn chạy. `fs.inotify.max_user_instances` trước lúc khôi phục là 1024; lệnh khôi phục được thử nhưng kernel trả permission denied và `sudo -n` yêu cầu xác thực tương tác. Hiện giá trị vẫn là **1024**; cần chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi kiểm tra `sysctl fs.inotify.max_user_instances`. Không ghi cấu hình bền vững. `max_user_watches` giữ 524288.

Reservation thật được giữ nguyên. Đọc `.pilot48/batch.db` ở chế độ read-only cho thấy 1 pending = **0,4223072 USD**, 322 usage = **0,4659728 USD**, tổng sổ đã ghi **0,88828 USD**. Không gọi API, không sửa ledger, không settle hoặc release.

## 10. Next concrete method-development iteration

Giữ NO-GO paid pilot. Vòng tiếp theo trong cùng bài toán cần kiểm tra giả thuyết hẹp mà #0050 tạo ra: replay điều kiện đọc giúp hơn Owner đúng ở dependent transitions, nhưng chưa có lặp độc lập. Khóa trước một held-out family của predicates có điều kiện, cùng audit và cùng quyền cho Semantic, Owner, Field và Three-way; giữ missing provenance làm selective-risk case. Tách success ngay sau rollback với success sau retry, đo harm/preservation/coverage và chi phí. Không dùng #0050 để chỉnh thuật toán, không mở Paper 2 hay domain mới trong vòng đó.

### Tám câu tự đánh giá trước vòng

1. **Câu hỏi:** điều kiện đọc của writer có tạo lợi ích quyết định so với ownership không?
2. **Giới hạn:** Owner không mô hình hóa predicate dependence trên twin.
3. **Giả định bị thách thức:** cùng actor/field hoặc cùng giá trị không đủ cho quy kết.
4. **Cơ chế:** replay chương trình đọc/ghi trên counterfactual state.
5. **Lý do:** phụ thuộc được đánh giá lại thay vì chép factual effect.
6. **Sau khi bỏ heuristic:** core còn transition replay và selective refusal; adapter chỉ giải mã audit/API.
7. **Phép bác bỏ:** held-out predicates không cải thiện dependent correctness/coverage ở cùng harm hoặc audit thiếu làm sai commit.
8. **Tổng quát:** nguyên lý có thể qua adapter khác, nhưng hiện chưa có bằng chứng chuyển miền.

### Core Methodological Contribution

#0050 chủ yếu là kiểm chứng tích hợp, không phải thuật toán mới. Kiến thức khoa học được củng cố là cần phát lại predicate/program, thay vì chỉ so ownership hay giá trị. Hạn chế kiến trúc là state snapshot làm mất điều kiện sinh hiệu ứng. Cơ chế phát lại có trong #0049 và được nối vào STRATUS; kết quả dependent 1/1 có lợi, nhưng Owner cùng 7/8 tổng và không harm. Đây là tiến bộ kiểm chứng phương pháp, chưa đủ chứng minh ưu thế khoa học hay đóng góp ICML.

### Bảy câu hỏi tổng quát hóa theo 21.2

1. **Bỏ Kubernetes/STRATUS:** counterfactual recovery của agent dưới can thiệp ngoài vẫn tồn tại như bài toán chuyển trạng thái.
2. **Thuật toán độc lập:** replay chương trình có điều kiện, bỏ designated action, tính lại endogenous response và chọn edit khả thi; Kubernetes API nằm ở adapter.
3. **Giả định:** chương trình ngoài, thứ tự và exogenous input có thể quan sát là tổng quát; UID/RV, audit stage và JSON Patch là riêng Kubernetes.
4. **Khả năng thêm:** suy luận tác động của điều kiện đọc trên twin và từ chối khi provenance thiếu; không học động lực mới.
5. **Ý nghĩa ML/Agentic AI:** agent dài hạn phải sửa action cũ mà vẫn bảo toàn tác nhân khác trong môi trường đổi.
6. **Cùng core qua miền:** về formulation có thể, nhưng cần adapter và chưa được đo ở miền thứ hai.
7. **Quy lợi ích:** twin matched, cùng prefix, intervention program và audit cho mọi policy; 48 cells, một lần/cell, đối chứng mạnh và đánh giá raw spec.

### ICML-Level Scientific Contribution Assessment

1. **Bài toán tổng quát:** phục hồi hậu quả do agent gây ra khi có các can thiệp ngoài và quan sát từng phần.
2. **Giới hạn nguyên lý:** nếu audit thiếu/không định danh, hai lịch sử khác nhau có thể tương thích cùng quan sát nhưng đòi target khác; replay không thể chọn an toàn.
3. **Đóng góp phương pháp:** điều kiện replay chương trình ghi/đọc để xác định counterfactual edit có thể thực thi.
4. **Học vs khai báo:** không học; actor, operations, predicate contract và supported projections được khai báo/đọc từ audit.
5. **Bỏ Kubernetes:** nguyên lý vẫn còn, nhưng implementation hiện cần Kubernetes adapter.
6. **Generalization:** có 8 mechanism cases trong một environment, không có OOD hay transfer.
7. **Baseline mạnh:** Owner đạt 7/8 và zero harm; Semantic cũng 7/8 nhưng abstains ở missing. Baseline chưa bị vượt tổng thể.
8. **Engineering-only phản biện:** không thể bác bỏ hoàn toàn; replay khắc phục dependent case, song một ca lặp và mock rehearsal chưa đủ chứng minh lợi ích rộng.
9. **Phản biện chưa giải:** audit completeness/binding, hidden writes, merge/admission, unsupported state và đánh giá workload thật.
10. **Paper claims được hỗ trợ:** prototype xử lý đúng các ca có đủ audit trong thử nghiệm đã khóa, giữ update độc lập và abstain khi provenance bị che. Chưa hỗ trợ tuyên bố SOTA, generalization, long-horizon benefit hay ICML readiness.

## Verdict

**NO-GO cho paid pilot tiếp theo.** Chưa có lợi thế tổng thể so với Owner, chưa kiểm tra production settlement transport, `stratus50` chưa khởi động được, còn pending reservation chưa đối chiếu billing và điều kiện audit completeness chưa đủ. Giữ nguyên reservation và mọi cluster. Trước mọi pilot mới: xử lý quyền khôi phục inotify về 128, kiểm tra cluster riêng đã giữ, xác minh receipt/audit binding và chạy preflight offline không trả phí. Không dùng tiền cho đến khi các cổng đó đạt.
