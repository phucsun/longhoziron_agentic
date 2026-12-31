# #0051 · Final Scientific Validation and Experiment Readiness · 31/12/2026

## Kết luận điều hành

**NO-GO cho paid experiments và chưa đủ điều kiện nộp IJCAI 2027.** Kết quả #0028 có giá trị trong lớp hàm phụ thuộc đã khai báo, nhưng năng lực tính lại phản ứng nội sinh đó không được giữ đầy đủ trong `SemanticRecovery` đang nối vào STRATUS. #0050 kiểm tra phát lại điều kiện của JSON Patch và đường tích hợp; nó không kiểm tra lại hàm phản ứng nội sinh của #0028. Không có tập xác nhận độc lập chưa xem để khóa và chạy mà không tạo claim quá mức. Không chạy thêm ô chấm điểm.

Không có benchmark score mới. Chỉ có infrastructure smoke và workload readiness trên cluster mới. Không gọi API trả phí; không settle hoặc release reservation; không sửa protocol, EXEC-27 hay cluster cũ. Lần khởi động lại container `stratus50` chỉ đưa systemd lên; node chưa được kubeadm khởi tạo và kubelet không chạy. `stratus51` mới đã bootstrap, kubelet active và AIOpsLab SocialNetwork 27/27 pod Ready; chưa có traffic/fault/agent/evaluator. Việc đặt `fs.inotify.max_user_instances` về 128 bị hệ điều hành từ chối vì thiếu quyền quản trị.

## 1. Current method and remaining limitations

Paper draft hiện vẫn trình bày phương pháp recovery bảo thủ C16 và kết quả mô phỏng ở các vòng #003x–#0040. `SemanticRecovery` là runtime overlay mới hơn, kế thừa `WriteHistoryRecovery` trong STRATUS và kết nối audit, ActionStack, patch có UID/resourceVersion guard, retry một lần và readback.

Hai thứ này chưa được chứng minh là một phương pháp cuối thống nhất. Lõi #0024/#0028 tính lại phản ứng số phụ thuộc trạng thái theo cùng ngoại sinh, ví dụ `y=min(4,a*x+u)`. Lõi `pre49/semantic.py` chỉ phát lại gán literal cùng predicate đọc được trong request. Nó tính lại việc điều kiện `test` có đạt trong twin hay không, nhưng giữ nguyên giá trị ghi trong request factual. Nó không khôi phục hàm sinh giá trị `f(x,u)` để tính lại RHS khi x đổi. Controller được để tự hội tụ trong rehearsal; target computation không mô hình hóa và tính lại toàn bộ phản ứng controller.

Vì vậy, kiến trúc hiện nay **giữ một phần khả năng phụ thuộc nhân quả**: replay thứ tự, nguồn ghi, predicate và phép gán có điều kiện; nhưng **không giữ đầy đủ causal-effect recovery của #0028** cho writer có đầu ra nội sinh tính lại. #0050 chỉ chứng minh prototype tích hợp, không chứng minh hợp nhất phương pháp.

## 2. Root-cause analysis

Ở #0028, agent thay trạng thái đầu vào của writer. Đích được tính bằng cách bỏ action agent rồi chạy lại cùng `u` qua hàm writer trên trạng thái phản thực. Owner chỉ hoàn tác trường agent sở hữu và giữ output ngoài factual; nếu output phụ thuộc x, nó sai ở 22/40 ca phụ thuộc.

Ở #0050, “dependent” là một JSON Patch gồm `test replicas=2` rồi ghi `minReadySeconds=13`. Semantic đánh giá lại predicate trên twin: nếu guard không đạt thì gán literal không chạy. Đây là phép tính lại điều kiện thực thi, không phải tính lại giá trị output từ một hàm phụ thuộc trạng thái. Workload, quan sát, độ dài horizon và implementation khác nhau nên 40/40 so với 18/40 không mâu thuẫn với 7/8 so với 7/8.

Trong #0050, Owner sai một ô dependent; Semantic đúng ô đó. Ở ô thiếu provenance, Semantic từ chối an toàn nên không được tính đúng; Owner đạt đích tình cờ. Mỗi ô chỉ chạy một lần. Tổng bằng nhau không chứng minh tương đương hoặc không có khác biệt ở mọi cơ chế.

## 3. Proposed architectural improvement

Không đề xuất thêm module hoặc đổi hướng trong #0051. Hạn chế cần xử lý là **ranh giới semantics giữa audit request và chương trình chuyển trạng thái**. RequestResponse đầy đủ cho biết phép gán đã thực hiện trong thế giới factual; nó không tự cung cấp hàm cấu trúc để chạy lại output phụ thuộc trên thế giới phản thực.

Trước khi gọi kiến trúc tích hợp là phương pháp cuối, phải kiểm chứng trên một panel mới được khóa rằng adapter chuyển được semantics đủ để tái tính cả predicate lẫn RHS; đồng thời so sánh cùng input và action budget với Owner, Direct và baseline owner-plus-dependency. Nếu workload chỉ xác định literal assignment, claim phải giới hạn đúng vào lớp đó.

## 4. Why the improvement should work

Khi mỗi ngoại sinh chung được giữ cố định và transition `g_t` được biết đủ, fold tuần tự `x'_{t+1}=g_t(x'_t,u_t)` cho phép tính lại hậu quả sau khi bỏ action agent. Chỉ lưu `(before, after)` factual hoặc JSON patch đã gửi không đủ khi `g_t` phụ thuộc vào state đã đổi.

Đây là điều kiện khả năng định danh, không phải bảo đảm thực nghiệm hiện có. #0028 kiểm tra điều kiện ấy trên họ hàm số hữu hạn, còn #0050 kiểm tra subset transition literal/guarded. Chưa có thí nghiệm chứng minh bridge tổng quát giữa hai miền semantics.

## 5. Mathematical formulation and algorithm

Trong #0028, factual writer thực hiện `x_{t+1}=g_t(x_t,u_t)`; twin counterfactual phải thực hiện `x'_{t+1}=g_t(x'_t,u_t)` với cùng `u_t`, sau khi loại bỏ write agent. Với ví dụ đã khóa, `g(x,u)=min(4,a x+u)`.

Trong Semantic hiện tại, transition được rút thành một predicate `p_t(x)` và một assignment literal `c_t`. Replay đặt `x'_{t+1}=c_t` nếu `p_t(x'_t)` đúng, nếu sai thì giữ state. `c_t` là giá trị factual từ request, không phải `g_t(x'_t,u_t)`. Khi RHS phụ thuộc vào `x'`, thuật toán hiện hành không có thông tin/biểu diễn để tính RHS mới.

Runtime guard, UID/RV atomic test và readback là điều kiện thực thi trong Kubernetes adapter. Chúng không thay thế semantics phản thực và không chứng minh feed audit đầy đủ.

## 6. Experimental evidence

Các số liệu sau thuộc workload và protocol khác nhau; không cộng gộp thành một score.

| Phương pháp/implementation | #0023 scripted / oracle | #0028 dependent / tổng 120 | #0049 tổng 6 | #0050 tổng 8 |
|---|---:|---:|---:|
| STRATUS Original | 0/4 · 0/6 | không chạy | không chạy | 2/8 |
| STRATUS Checked | 0/4 · 0/6 | không chạy | không chạy | 2/8 |
| Three-way Diff | 4/4 · 4/6 | không chạy trong protocol #0024 | không chạy | 6/8 |
| Owner | 4/4 · 6/6 | 18/40 · 92/120 | không có row chung | 7/8, coverage 8/8 |
| Owner + dependency-aware recovery | không có implementation riêng | chưa có row riêng được báo cáo | chưa chạy | chưa chạy |
| Direct / Direct24 | 2/4 · 2/6 | 40/40 · 95/120 | không chạy | chưa có row riêng |
| Ours (#0023/#0024 family) | 4/4 · 6/6 | 40/40 · 95/120 | không chạy | không chạy |
| SemanticRecovery (#0049–0050) | không chạy | không chạy | 5/6 | 7/8, coverage 7/8 |

Trong #0028, Direct24 trùng Ours về kế hoạch, số lượt đọc và kết quả trên toàn bộ 120 lịch. Do đó, bằng chứng 40/40 hỗ trợ lợi thế so với Owner trong dependent family đã khai báo, nhưng không hỗ trợ lợi thế so với Direct24. Ngoài lớp, Owner đạt drift 20/20, Ours/Direct24 4/20; trên OOD, Owner 14/20, Ours/Direct24 11/20. Ours có 6 harm trên 120, Owner 0.

Trong #0050, Semantic 7/8 trên tám nhóm Kubernetes, đúng 7/7 nhóm có provenance đầy đủ và từ chối nhóm missing; Owner 7/8 với coverage 8/8. Đây là prototype/rehearsal một ô mỗi method/case, không có interval thống kê. Rehearsal Service dùng mock inference: targetPort 19090 → rollback 9999 trong khi giữ selector ngoài → retry 9090. Nó xác nhận đường ActionStack/patch/readback, không xác nhận workload health hoặc official evaluator.

Các case #0050 có agent-only, external independent, same-value, ABA, conditional-dependent, controller status, race và missing provenance. Race có stale UID/RV test 422 rồi đọc lại và patch 200. Controller case xác nhận status reconciliation của Deployment trong local API/controller process; nó không kiểm tra kubelet hay app health. #0028 không có concurrent transport race; nó xen kẽ writer theo lịch đã định.

### So sánh công bằng và tập xác nhận

Các baseline không có đủ hàng trong cùng protocol. #0050 không chạy Direct hay Owner+dependency riêng. #0028 không chạy Original/Checked/Three-way; Direct24 là baseline trực tiếp cùng kết quả với Ours. Vì vậy chưa có ma trận bảy phương pháp cùng thông tin, quyền và điều kiện. Không tồn tại một tập độc lập, chưa xem, bao phủ đủ bảy phương pháp và causal endogenous effects; không chạy lại data đã biết dưới nhãn “confirmation”.

### Production infrastructure và settlement

- Log node `stratus50-control-plane` ghi systemd không tạo được inotify object (`Too many open files`), không cấp được manager, PID 1 thoát 255; OOM=false. Log không phân biệt được chạm per-user inotify instance ceiling hay per-process FD exhaustion; sysctl hiện đọc được là 1024. `docker start` sau đó làm systemd chạy nhưng node rỗng: thiếu `/etc/kubernetes/admin.conf`, manifest rỗng, kubelet bị skip do thiếu `/var/lib/kubelet/config.yaml`. Không xóa node/cluster.
- Cluster cũ `stratus48-r48-official-original` được kiểm tra chỉ đọc: node Ready, nhưng chỉ còn workload hệ thống và hai Job `wrk2` Completed. `stratus48-r48-official-ours` lặp lỗi CRI `unknown service runtime.v1.RuntimeService`. Không cluster cũ nào bị sửa.
- Cluster mới `stratus51` dùng kubeconfig riêng `.pilot51/kubeconfig`, Kubernetes v1.32.2, node Ready/kubelet active. Helm release SocialNetwork từ AIOpsLab snapshot cục bộ deployed; 27/27 pod Ready. Đây là workload/app readiness rehearsal miễn phí, chưa chạy load generator, fault task, LLM hay evaluator.
- Source AIOpsLab trong `.pilot48` còn trên đĩa; full SocialNetwork app stack đã được triển khai trên `stratus51`. Không có LLM local `ollama`/`vllm` executable trên PATH; kiểm tra socket bị môi trường chặn. Không có official Track A, traffic generator, fault task hoặc evaluator mới chạy trong #0051.
- Settlement ledger `.pilot48/batch.db`, đọc bằng SQLite `mode=ro`: pending 1 = 422,307,200 nano-USD; usage 322 = 465,972,800 nano-USD; tổng ghi sổ 0.88828 USD. Không settlement/release. Guard #0049 đã có 5/5 offline test theo artifact, nhưng production overlay chưa được tích hợp/rehearsed end-to-end.
- `fs.inotify.max_user_instances` vẫn 1024. `sysctl -w ...=128` bị permission denied; `sudo -n` cần xác thực tương tác. `max_user_watches` vẫn 524288.

## 7. Comparison with previous versions

#0023 cho thấy Owner đủ khi các writer ngoài độc lập và log đầy đủ; Ours không hơn Owner trong các số được báo cáo. #0024/#0028 cho thấy cần tính lại phản ứng nội sinh trong một lớp khai báo, nhưng Direct24 đã trùng hoàn toàn Ours. #0027 cho thấy simple path/Direct/Plan đều đạt 16/16 với ResourceQuota native; lợi ích đến từ thông tin đồng bộ/quy tắc trực tiếp, không chứng minh lợi thế solver. #0049/#0050 đưa conditional replay vào Kubernetes adapter và STRATUS runtime; integration hoạt động nhưng chưa chứng minh ưu thế overall, tính tổng quát hay full causal capability.

## 8. What has been retained, modified and removed

- **Đã kiểm chứng:** ownership đủ ở một số lớp độc lập; recalculation quan trọng trước writer phụ thuộc; UID/RV guard, retry một lần và readback có mặt trong prototype.
- **Được khai báo:** các họ hàm/transition, ngoại sinh chung, completeness và provenance trong harness.
- **Kế thừa:** STRATUS rollback/retry, WriteHistoryRecovery, Exact DRD/Direct24 machinery ở nhánh #0024.
- **Điều chỉnh:** #0049/#0050 trích audit events và replay literal conditional assignments.
- **Đóng góp mới được chứng minh:** integration/rehearsal của SemanticRecovery trên một Service scenario; chưa có algorithmic win overall.
- **Chưa có:** model hợp nhất giữ được numerical endogenous recalculation của #0028 trong runtime hiện tại; bridge đánh giá cùng bảy baseline; AIOpsLab full LLM run.

## 9. Remaining scientific challenges

1. Audit/request record có đủ semantics để phân biệt literal update với output được tính từ state không; hệ thống phải từ chối an toàn khi không định danh được.
2. Baseline Owner+dependency-aware chưa được triển khai/đo như một method riêng; Direct24 đã thay thế Ours trong các case #0028.
3. Không có independent holdout family; #0050 thiếu replication và khác workload #0028.
4. Chưa chứng minh sáu trục generalization: cơ chế đã thấy/chưa thấy, ID/OOD, độc lập/phụ thuộc, cấu trúc đã biết/chưa biết, quan sát đủ/thiếu, horizon ngắn/dài.
5. Chưa tách định lượng task success và non-regression của official AIOpsLab khỏi controlled recovery.
6. Audit completeness, actor-action binding và settlement production guard còn mở; một pending reservation chưa được xác minh.

## 10. Next concrete method-development iteration

Không mở vòng phát triển phương pháp mới. Trước paid experiment hoặc submission, cần tối thiểu: (i) đóng băng implementation cuối và một panel fresh-seed mới từ workload generator hiện có, hash protocol/data schedule trước khi chạy; (ii) so sánh đủ bảy policies dưới cùng evidence/action rights, có Owner+dependency-aware thật sự và tách score sau rollback khỏi sau reconciliation; (iii) thêm tình huống có RHS phụ thuộc để kiểm tra liệu runtime hiện tại thật sự giữ #0028 hay không; (iv) chạy Official AIOpsLab autonomous ở môi trường có kubelet và workload đầy đủ, dùng LLM không tính phí, báo task success/non-regression tách khỏi controlled track; (v) hoàn tất free settlement-guard rehearsal và đối chiếu reservation trước bất kỳ paid call nào.

## Core Methodological Contribution

Kiến thức khoa học mạnh nhất hiện có: replay ownership là đủ với external assignments độc lập, nhưng khi writer output phụ thuộc trạng thái bị can thiệp, cần tái tính phản ứng dưới ngoại sinh chung. #0028 chứng minh điều đó so với Owner trong lớp số đã khai báo; Direct24 đạt cùng kết quả, nên chưa có ưu thế thuật toán trước baseline trực tiếp. Semantic runtime #0050 chỉ hiện thực phát lại predicate và literal assignment; nó chưa duy trì đầy đủ cơ chế #0028. #0050 chủ yếu là engineering integration và rehearsal, chưa xác lập đóng góp phương pháp mới.

## Bảy câu hỏi tổng quát hóa theo 21.2

1. **Bài toán không cần Kubernetes/STRATUS:** phục hồi dưới can thiệp ngoài đồng thời, dependency và quan sát thiếu vẫn có ý nghĩa độc lập với hệ thống.
2. **Thuật toán độc lập API:** #0028 có formulation hữu hạn trên state transition; #0050 có core dict replay nhưng adapter/current transitions chỉ xử lý một phần.
3. **Giả định:** cùng ngoại sinh và transition deterministic là giả định khoa học; UID/RV, audit stage và JSON Patch là Kubernetes-specific; audit completeness hiện là hợp đồng, chưa được chứng minh tự động.
4. **So với baseline:** #0028 recalculates dependent outputs hơn Owner, nhưng không hơn Direct24; #0050 chưa hơn Owner overall.
5. **Ý nghĩa ML/Agentic AI:** agent cần rollback hành động mà vẫn giữ cập nhật ngoài và sửa hậu quả phụ thuộc trong môi trường động; hiện bằng chứng còn hẹp.
6. **Chuyển miền:** chưa được kiểm tra; bỏ Kubernetes adapter vẫn giữ ý tưởng #0028 nhưng runtime Semantic hiện không có transition model tổng quát cho endogenous RHS.
7. **Thí nghiệm quy lợi ích:** cần cùng workload, same audit, same rights, fresh-seed lock, tách direct rollback/reconciliation và ablation provenance/guard/function replay; chưa có phép thử đó.

## ICML-Level Scientific Contribution Assessment

1. **Bài toán tổng quát:** chọn hành động phục hồi an toàn sau sai lầm agent dưới can thiệp ngoài và động lực chưa biết.
2. **Giới hạn nguyên lý:** nếu các causal models phù hợp cho ra target/action khác nhau, observation hiện tại không định danh common recovery; implementation hiện còn giới hạn hơn vì chỉ replay một số request semantics.
3. **Đóng góp chính:** #0028 thực nghiệm xác nhận recomputation cần thiết hơn ownership trong lớp dependent đã khai báo; chưa có novelty/advantage trước Direct24.
4. **Học và khai báo:** không có thành phần mới được học trong #0050; các vai actor, transition contracts, support và predicate semantics chủ yếu được khai báo/ghi từ audit.
5. **Bỏ Kubernetes:** causal replay ở #0028 còn ý nghĩa, còn runtime integration #0050 mất phần lớn adapter-specific evidence.
6. **Generalization:** có chuyển từ #0024 sang #0028 trong cùng numerical mechanism family; #0027 là một domain mechanism khác nhưng không xác nhận semantic runtime; chưa có end-to-end cross-domain transfer.
7. **Baseline đơn giản:** Direct24 thay thế hoàn toàn Ours trên #0028; Owner mạnh hơn ở drift/OOD; #0050 Owner bằng tổng score và có coverage cao hơn.
8. **Phản biện “chỉ engineering”:** #0028 có paired counterfactual design, nhưng không có algorithmic gap trước Direct24. #0050 hiện là integration evidence; chưa bác được phản biện.
9. **Phản biện chưa giải:** có tái tính RHS hay chỉ predicate? audit có đầy đủ? baseline parity? OOD? controller effects? independent seeds? task success? settlement uncertainty?
10. **Claim an toàn:** có thể claim finite-family result #0028 (40/40 dependent vs Owner 18/40, under declared assumptions), #0027 exact finite native quota outcomes, và #0050 prototype integration. Không claim current Semantic vượt Owner/Direct, không claim full causal capability, AIOpsLab end-to-end benefit, broad generalization hoặc readiness nộp.

## Verdict

**Paid experiments: NO-GO. Paper 1: chưa submission-ready.** Không dùng reservation chưa xác minh. Chỉ chuyển sang GO sau khi bridge causal capability được xác nhận, independent set được khóa trước, baseline parity đạt, AIOpsLab track A chạy được bằng LLM không tính phí, và settlement guard được rehearsal end-to-end. Không sửa protocol cũ hoặc EXEC-27.
