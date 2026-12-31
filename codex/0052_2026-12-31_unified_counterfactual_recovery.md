# #0052 · Unified Counterfactual Recovery Architecture and Final Experiment Preparation

> **SUPERSEDED một phần (31/12/2026, #0053).** Ba hàng `Checked`, `Owner`, `Owner + dependency-aware` trong bảng dưới đây không còn dùng được. Bộ chấm tính từ chối là đúng, và arm Owner cài sai định nghĩa. Giá trị đúng/harm sau đính chính: Checked **0**/0 (cũ 20/0), Owner **66**/0 (cũ 50/16), Owner + dependency-aware **52**/25 (cũ 36/41). Khoảng cách Unified–Owner là **+11, không phải +27**. Các hàng còn lại không đổi. Ước tính chi phí $0,45 cũng bị thay bằng khoảng $0,106 mỗi cặp. Số cũ được giữ nguyên bên dưới để đối chiếu. Xem [#0053](0053_2026-12-31_unified_runtime_confirmation.md), mục 2.1.

**Kết luận:** xác nhận offline độc lập hoàn tất; paired mock rehearsal hoàn tất; **NO-GO cho paid experiments, Paper 1 chưa submission-ready**.

Unified đạt 77/80 exact, 0 harm trên panel mới khóa seed 52053, hơn Semantic #0051 (68/80). Direct24 trùng Unified 10/10 ở endogenous single-output stratum. Vì vậy phần functional solver phức tạp không tạo lợi thế ở slice đó. Missing provenance vẫn là điểm yếu: Unified 7/10, Owner 8/10. Cluster `stratus51` và app còn Ready sau rehearsal; không đổi kernel hay cluster cũ. Không gọi API trả phí, không thay đổi ledger/reservation, protocol cũ, EXEC-27 hoặc Paper 2.

## 1. Current method and remaining limitations

### Trạng thái kiến trúc

Đặc tả khoa học cuối #0052 là **Unified Counterfactual Recovery**:

1. Phát lại event theo thứ tự trên một twin đã loại ghi của agent.
2. Giữ cùng ngoại sinh giữa factual và counterfactual, lọc các mechanism còn phù hợp bằng contract công khai.
3. Tính lại endogenous RHS trên trạng thái twin. Với controller có bảo đảm reconcile sau patch, chỉ cần consensus trên action projection; với hậu quả bền vững phải tính lại hoặc abstain.
4. Chỉ truy vấn sensor nếu ít nhất một kết quả có thể làm action projection thành singleton; nếu không thì abstain.
5. Adapter thi hành sparse patch với test UID/resourceVersion, retry replan tối đa một lần sau stale rejection, rồi readback xác minh trước khi bỏ receipt.

Phần lõi được tái sử dụng là ordered replay ở `pre49/semantic.py`, compatible-world/one-read rule Direct24 ở `causal24/core.py`, effect/counterfactual code #0023 và guard/readback ở `pre50`. Không cần Exact DRD để xử lý finite single-response slice; Direct24 đủ.

### Khoảng cách cài đặt còn lại

`unified52_final/run.py` hiện cài thuật toán Unified cho controlled panel. STRATUS live adapter được dùng trong rehearsal vẫn là `pre50/integration.py`/`WriteHistoryRecovery`: nó xử lý event order, assignment/predicate, version guard và readback cho write literal; nó **chưa gọi Direct24 compatible-world reconstruction để tính lại RHS endogenous**. Do TargetPort rehearsal không có endogenous output, rehearsal không kiểm chứng phần bridge này. Do đó năng lực nhân quả #0028 đã hợp nhất trong thuật toán/panel, nhưng **chưa tích hợp đầy đủ vào runtime STRATUS**.

Các giả định hiện còn hẹp: finite mechanism contract đúng, deterministic transitions, đủ event order/provenance, ngoại sinh chung đo được và controller behavior được khai báo đúng. Không có claim an toàn production khi audit feed thật chưa được xác nhận.

## 2. Root-cause analysis

### Vì sao #0028: 40/40 so với Owner 18/40?

Trong #0028, “dependent” nghĩa là một writer ngoài tạo output bằng hàm trạng thái như `y=min(4,a*x+u)`. Recovery bỏ action agent khỏi input root, giữ cùng `u`, rồi tính lại hàm trên root counterfactual. Owner chỉ phục hồi trường root và giữ output factual. Vì thế output phụ thuộc bị sai ở 22/40 ca Owner. Direct24 thực hiện đúng phép lọc mechanism finite này và trùng Ours trên toàn bộ 120 lịch; kết quả hỗ trợ recomputation hơn Owner trong family đã khai báo, không hỗ trợ solver mới hơn Direct24.

### Vì sao #0050: Semantic và Owner cùng 7/8?

Đó là workload và capability khác. Dependent case #0050 là JSON Patch `test replicas=2` rồi gán literal `minReadySeconds=13`. Semantic replay lại predicate trên twin nhưng dùng literal RHS trong request factual; nó không cần và cũng không tính lại `f(x,u)`. #0028 kiểm tra functional endogenous response. #0050 kiểm tra conditional literal replay, conflict, race và adapter runtime. #0050 có tám nhóm Kubernetes, một ô/method/nhóm; #0028 có finite numerical worlds và lịch writer. Kết quả 7/8 bằng nhau không phủ định cũng không tái xác nhận 40/40 của #0028.

Trong #0050 Semantic đạt 7/8 với coverage 7/8, Owner 7/8 với coverage 8/8. Ở nhóm missing provenance, Semantic abstain còn Owner tình cờ đạt target. Tổng điểm không phản ánh cùng cơ chế với #0028.

### Tám câu tự đánh giá phương pháp

1. **Câu hỏi khoa học:** khi ngoại sinh và mechanism chưa biết hoàn toàn, có thể xác định một recovery action chung mà vẫn giữ external effects không?
2. **Giới hạn nghiên cứu:** Semantic replay literal/predicate không tái tính endogenous RHS.
3. **Giả định bị thách thức:** snapshot hoặc ownership đủ để khôi phục hậu quả phụ thuộc.
4. **Cơ chế đổi:** ordered same-exogenous counterfactual replay và agreement trên action projection.
5. **Vì sao tốt hơn:** chỉ ghi trường root không sửa hậu quả nội sinh; cùng mechanism chạy trên twin dự đoán hậu quả phù hợp.
6. **Còn lại sau khi bỏ engineering:** finite compatible-world filtering, counterfactual recomputation, decision-aware abstention. Không có lợi thế mới của Exact DRD.
7. **Thí nghiệm quy lợi ích:** fresh seed 52053, cùng inputs/rights và tám baseline; tuy vậy chưa có ablation hoàn chỉnh hoặc runtime mechanism integration.
8. **Khả năng tổng quát:** formulation không phụ thuộc Kubernetes, nhưng transfer ngoài family/domain chưa chứng minh.

## 3. Proposed architectural improvement

Không mở hướng mới và không thêm module nghiên cứu. Tích hợp cần giữ lại đúng các phần sau:

| Thành phần | Tái sử dụng | Cần bảo đảm |
|---|---|---|
| Event identity/order | #0049 parser | Không mất event, duplicate, gap, UID replacement hoặc ambiguity về writer |
| Functional response | Direct24 #0028 (`compatible`, `learn`, `decide`) | Hợp đồng cơ chế giống nhau cho Ours và mọi baseline; không đưa slope/shock thật |
| Full event replay | #0049 ordered replay | Replay literal/predicate và chạy lại endogenous transition trên twin |
| Controller | C16 action projection | Chỉ bỏ output khỏi consensus nếu reconciliation guarantee được khai báo; persistent effects không được giả sử tự hội tụ |
| Execution | #0050 UID/RV checks, stale retry, readback | Mọi method cùng write rights; sau refusal giữ receipt |
| Missing evidence | Safe abstention | Không biến thiếu provenance/mechanism thành “không có update” |

Mechanism uncertainty được biểu diễn bằng tập cơ chế còn phù hợp với histories. Nếu worlds cho action projection khác nhau, một sensor read chỉ được dùng khi có thể phân tách chúng. `unknown_semantics` và controller contract phải công khai cho mọi method, không phải metadata đặc quyền của Ours.

## 4. Why the improvement should work

Với deterministic transition `g_j^w` và cùng ngoại sinh `u_j`, sau khi bỏ agent action, twin cần chạy `s'_{j+1}=g_j^w(s'_j,u_j)`. Giữ nguyên factual RHS chỉ đúng nếu writer là literal assignment. Khi output nội sinh phụ thuộc state đã đổi, nó có thể tạo target sai. Tính lại RHS sửa đúng nguyên nhân biểu diễn bị thiếu, còn ordered replay bảo vệ ABA và same-field updates.

Consensus ở action projection giảm yêu cầu không cần thiết khi controller chắc chắn tính lại một coordinate sau patch. Nó không làm mất an toàn với persistent effect: nếu target khác nhau giữa worlds, method vẫn phải hỏi hoặc từ chối.

Đây là lập luận có điều kiện theo contract, không phải bảo đảm khi audit không đầy đủ hoặc mechanism family sai. Kết quả final cho thấy Direct24 đủ cho isolated response function; phần phức tạp chỉ cần ở lớp composition và event semantics.

## 5. Mathematical formulation and algorithm

Factual: `s_{j+1}=g_j^w(s_j,u_j)`. Counterfactual sau khi xóa intervention agent `a_t`: `s'_{j+1}=g_j^w(s'_j,u_j)` với cùng `u_j`. Tập `W(D)` gồm worlds tương thích evidence `D`. Với mỗi recovery action `r`, `F_w(r)` là trạng thái sau patch/controller schedule trong world `w`.

Một action đủ an toàn khi cùng action projection đạt tiêu chí mục tiêu ở mọi world đang được chứng nhận. Nếu không có common action hoặc contract không xác định, abstain. Nếu được phép query `q`, chỉ đọc khi tồn tại một answer branch có thể làm tập action thành singleton.

```text
Parse and order committed events by identity, principal contract, and version
Construct finite mechanism worlds consistent with public histories
For every world, replay the history after removing the agent write
    reuse the same exogenous input
    recompute endogenous RHS on the counterfactual state
Project out only outputs guaranteed to reconcile after the common action
If action projections disagree:
    query once only if an answer can certify a singleton projection
If provenance/mechanism remains ambiguous: abstain and retain receipt
Compile a sparse UID/RV-guarded patch
On a stale rejection: reread and replan once
Commit, read back, verify identity and target, then release receipt
```

The locked panel used a common finite family `y=min(4,a*x+u)`, `a∈{0,1,2}`, `u∈{0,…,4}`. Histories, not hidden ground truth, constrain candidates. All eight methods had identical visible state, contract, optional sensor, rights and version-guard cost.

## 6. Experimental evidence

### Locked controlled confirmation

Seed 52053; 80 cases, 10 per stratum, 8 methods, total 640 decisions. Protocol/generator/runner/auditor/inputs/oracle/sensor were locked before scoring. Policy runner did not read oracle; independent scorer replayed actions. No iid or population-level inference is claimed.

| Method | Exact / 80 | Harm | Coverage | Abstain | Preservation | Reads | Guarded fields | Modeled ops | Median CPU µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| STRATUS Original | 26 | 51 | 80 | 0 | 26/80 | 0 | 135 | 367 | 0.649 |
| STRATUS Checked | 20 | 0 | 0 | 80 | 64/80 | 0 | 0 | 0 | 0.184 |
| Three-way Diff | 56 | 10 | 80 | 0 | 56/80 | 0 | 70 | 290 | 0.945 |
| Owner | 50 | 16 | 80 | 0 | 50/80 | 0 | 76 | 308 | 0.223 |
| Owner + dependency-aware | 36 | 41 | 80 | 0 | 36/80 | 0 | 125 | 357 | 0.621 |
| Direct24 | 42 | 16 | 68 | 12 | 52/80 | 15 | 66 | 262 | 0.958 |
| Semantic #0051 | 68 | 0 | 70 | 10 | 76/80 | 0 | 60 | 230 | 1.009 |
| Unified | **77** | **0** | **77** | 3 | **78/80** | 18 | 69 | 260 | 21.574 |

Chi tiết theo stratum:

- Independent: Unified, Owner và Three-way đều 10/10; không có lợi thế ở case này.
- Same-field: Unified 10/10, Semantic 10/10, Three-way 10/10; snapshot/Owner/Direct24 mỗi bên 4/10.
- ABA: Unified và Semantic 10/10; Original, Three-way, Owner, Owner+dependency, Direct24 mỗi bên 0/10, harm 10 ở nhóm này. Checked an toàn bằng cách từ chối.
- Predicate và controller-reconcile: phần lớn baseline đạt 10/10; Unified không thắng.
- Endogenous: Unified 10/10, Direct24 10/10, Semantic 9/10, Owner 9/10. Đây là kết quả âm cho claim lợi thế trước Direct24.
- Controller-persistent: Unified và Direct24 10/10, Semantic/Owner 9/10.
- Missing provenance: Unified 7/10, Owner 8/10; Unified đọc 10 lần trong strata và abstain 3/10, harm 0.

Unified +9 exact so với Semantic #0051 và +27 so với Owner trên đúng panel này. Tuy nhiên chưa có ablation đủ để chia phần +9 thành effect của từng thành phần. CPU đo policy core local, không gồm cluster. Median Unified 21.574 µs lớn hơn Direct24 0.958 µs và Semantic 1.009 µs; runtime overhead phải được kiểm tra riêng trước khi claim hiệu quả.

### STRATUS/AIOpsLab mock rehearsal

`stratus51-control-plane` v1.32.2 Ready, `socialnetwork` 27 pod Ready, service baseline targetPort 9090. Original và Unified dùng cùng namespace, task, permissions, fault, script và app workload. Native AIOpsLab `K8STargetPortMisconfigMitigation.eval()` được gọi; cả hai arm success true. Agent driver scripted, inference backend mock/no-network.

Mỗi arm: inject fault 9090→9999; gửi 10 compose-post request, 10×HTTP 500; agent write 19090; recovery trả 9999; retry 9090; native evaluator success true. 10 post request gửi ngay sau retry còn trả HTTP 500; probe steady-state sau đó 3/3 HTTP 200. Do đó evaluator success không chứng minh traffic ngay sau patch đã trở lại. `TTM` là 1.144 s Original và 1.554 s Unified trong một rehearsal cặp, không có giá trị thống kê.

Unified recovery trace có `write_receipt`, `recovery_plan`, UID/RV `test`, `version_guarded_rollback`, `readback_verified`, retry và terminal record. Tuy nhiên audit event là synthetic `ResponseComplete` được dựng từ actual action request/readback. Cluster API audit policy không được bật; manifest hiện tại khớp SHA-256 bản gốc. Đây không phải production audit-feed validation. RBAC/service accounts pilot52 đã được xóa; service port metadata trở về như trước rehearsal; không xóa app/cluster. Tái kiểm tra chỉ đọc cuối lượt xác nhận `stratus51-control-plane` Ready, v1.32.2, 27 pod trong `socialnetwork`, targetPort 9090.

### Ghi nhận chi phí

Chi phí API vòng #0052: **$0.00**. Controlled panel và mock rehearsal không gọi model trả phí. Historical estimate cho 16 official episodes (8 cặp Original/Unified) theo #0048: `$0.2250004 / 8 × 16 ≈ $0.4500` usage. Đây chỉ là ước lượng dựa task đã chạy, không gồm biến thiên token/timeout, không phải cap hay authorization. Ledger #0048 cũ vẫn có pending `$0.4223072`; usage `$0.4659728`; tổng ghi sổ `$0.88828`. Không resume/settle/release. Hiện không có paid command hợp lệ.

## 7. Comparison with previous versions

| Kết quả | Khác biệt thực chất | Kết luận giữ lại |
|---|---|---|
| #0023 | Ordered write histories; owner tracking và replay hoạt động trên lịch test | Hỗ trợ provenance/ordered replay, không khẳng định learned advantage |
| #0024/#0028 | Endogenous numerical writer, same-exogenous twin replay | 40/40 vs Owner 18/40 trong dependent family; Direct24 trùng Ours 120/120 |
| #0027 | Native ResourceQuota decision, Simple/Direct 16/16 | Luật đơn đủ; không cần solver phức tạp |
| C16 Robust | 872/960 so với early-stop EC² 851/960; region solver cùng 872 nhưng ít observation hơn | Method family evidence, không phải kết quả của Semantic/Unified runtime |
| #0049 | Semantic/Three-way 5/6 trong controlled Kubernetes set | Chưa cho thấy overall superiority |
| #0050 | Semantic/Owner 7/8, coverage 7/8 vs 8/8 | Runtime/conditional literal, không phải numerical endogenous recomputation |
| #0051 | Chỉ ra khoảng cách RHS endogenous giữa #0028 và Semantic runtime | Dẫn đến câu hỏi #0052; không được chữa bằng đổi claim hồi tố |
| #0052 | Fresh locked panel; Unified 77/80, Direct24 tie trong endogenous slice | Tăng evidence cho finite method composition; không chứng minh solver advantage/generalization |

Workload, observation interface, implementation và algorithmic capability ở #0028 và #0050 khác nhau. `40/40 vs 18/40` là target correctness trong dependent function family; `7/8 vs 7/8` là tám K8s JSON-patch nhóm, Semantic chỉ replay literal/predicate và coverage khác Owner. Chúng không mâu thuẫn.

## 8. What has been retained, modified and removed

- **Retained:** STRATUS parent rollback/orchestration; ordered event semantics; UID/RV guard; retry once; readback; abstention khi thiếu căn cứ.
- **Reused:** Direct24 compatible worlds/one-read decision; #0049 semantic event parser; #0023 counterfactual effect machinery; C16 action projection; #0050 K8s adapter.
- **Modified:** unified algorithm composes ordered transitions with same-exogenous functional replay and controller action projection.
- **Removed from core claim:** Exact DRD/solver novelty. Direct24 is sufficient on isolated functional slice.
- **Not claimed:** full production endogenous bridge, broad OOD transfer, AIOpsLab autonomous LLM superiority, paid pilot readiness, or universal safety.

## 9. Remaining scientific challenges

1. Tích hợp Direct24/mechanism replay vào runtime `SemanticRecovery` và chạy event-driven endogenous/controller tests trên implementation thật.
2. Bật/đọc được kube-apiserver audit feed có provenance/transaction binding, kiểm tính completeness và abstention dưới log gap.
3. Giải thích traffic immediate 500 sau patch trong rehearsal; native evaluator hiện chỉ kiểm targetPort/pod readiness. Đo TTM tới steady-state traffic recovery trong protocol tương lai.
4. Unified thua Owner 1/10 ở missing provenance; cần giữ negative result và không tuyên bố dominates.
5. Chênh CPU policy 20× so với Direct24/Semantic trong simulator; cần tách runtime overhead khỏi estimator và giữ output tương đương.
6. Chưa có repeated fresh-seed controlled confirmation có power/interval khóa trước.
7. Chưa có Track A AIOpsLab autonomous LLM result. Track A phải báo task success/non-regression/overhead riêng khỏi Track B controlled recovery.
8. Không có domain thứ hai hay OOD external validation; current claims stay finite-family.
9. Ledger có reservation chưa xác minh; settlement guard chưa được rehearsed end-to-end trong #0052.
10. `PAPER_DRAFT.md` còn phần C16 cũ; cần chỉnh manuscript sau khi evidence gates đạt, không gộp denominators.

## 10. Next concrete method-development iteration

Không mở method-development direction mới. Việc kế tiếp là validation/experiment completion:

1. Đóng băng runtime implementation có Direct24 bridge, dùng cùng public mechanism contract và cùng rights cho baseline; không cho ground-truth slope/shock.
2. Viết protocol mới (giữ nguyên #0028, C16, #0049–#0052) cho fresh-seed paired controlled recovery, đủ tám strata và tám method; lock score criteria, power/interval và runtime costs trước khi chạy.
3. Chạy controlled track B offline miễn phí trên implementation runtime cuối; báo exact/preservation/harm/coverage/abstention/query/overhead theo strata.
4. Chỉ sau khi runtime audit, evaluator/terminal, settlement guard và billing đều kiểm chứng: chạy Track A Official AIOpsLab Original/Ours với LLM tự quyết định, báo evaluator task success và non-regression riêng. #0052 chưa đạt gate đó.
5. Không mở paid calls đến khi reservation cũ được reconcile theo protocol; không dùng lại/giải phóng reservation không rõ.

## Core Methodological Contribution

Kiến thức khoa học: khi external output là phản ứng nội sinh, ownership replay không đủ; bỏ hành động agent cần chạy lại cơ chế trên counterfactual state với cùng ngoại sinh. Unified cho 77/80 trên một held-out finite panel và hơn Semantic #0051 9 case; nhưng Direct24 hòa Unified trong endogenous slice, và missing-provenance còn kém Owner. Vì vậy đóng góp hiện có là **composition hữu hạn đã kiểm chứng trong controlled panel**, không phải solver mới hay general-purpose causal learner. Hạn chế kiến trúc là bridge từ audit request semantics sang endogenous transition function chưa được triển khai trong runtime. Đây là tiến bộ phương pháp có điều kiện trong simulator và engineering rehearsal riêng; chưa phải kết luận production.

## Bảy câu hỏi tổng quát hóa theo mục 21.2

1. **Bỏ Kubernetes/STRATUS, bài toán còn không?** Có: loại bỏ hành động agent và chọn recovery action sau external interventions trong ordered transition system.
2. **Core API-independent?** Có trong formulation `W(D)`, same-exogenous replay, action projection và abstention; runtime plugin chưa được kiểm chứng ngoài adapter hiện tại.
3. **Giả định tổng quát/Kubernetes?** Finite mechanism, same exogenous, observability và deterministic replay là giả định cốt lõi; Kubernetes audit fields, UID/RV, RBAC và Service/Deployment reconcile là adapter contract.
4. **Suy luận hơn baseline?** Panel: Unified 77/80 vs Semantic68, Owner50. Nhưng Direct24 ngang trên endogenous slice và Owner hơn ở missing provenance; không claim uniformly stronger.
5. **Ý nghĩa ML/Agentic AI?** Agent dài hạn có thể undo action mà giữ concurrent changes và recompute downstream effects thay vì revert snapshot.
6. **Transfer với adapter khác?** Formulation cho phép nếu domain cung cấp ordered events, mechanism hypotheses và legal actions; chưa có miền thứ hai.
7. **Thí nghiệm tách method khỏi benchmark?** Locked seed, common information/rights và eight baselines quy phần khác biệt trong panel; runtime mock và one seed chưa đủ tách causality/benchmark-wide effect.

## ICML-Level Scientific Contribution Assessment

1. **Bài toán tổng quát:** counterfactual recovery của agent dưới concurrent interventions, partial evidence và endogenous dynamics.
2. **Giới hạn nguyên lý:** nếu observationally compatible worlds yêu cầu action projection khác nhau và không có query tách được, recovery action không thể được xác nhận; implementation hiện còn giới hạn hơn vì audit/contract có thể thiếu.
3. **Đóng góp chính:** same-exogenous causal recomputation kết hợp ordered event replay và controller-aware action projection; bằng chứng hẹp là 77/80 trong finite panel.
4. **Học hay khai báo:** #0052 không học mechanism parameter từ oracle; candidate worlds lọc bằng finite public contract và histories. Mechanism support, actor contract và reconciliation guarantee là khai báo. Sensor có thể thu một quan sát, không là ground truth.
5. **Bỏ Kubernetes còn gì?** Algorithmic twin replay và common-action rule còn; live RBAC/audit/readback evidence không còn.
6. **Bằng chứng generalization:** chuyển giữa numerical families #0024/#0028 và K8s literal/controller subsets trong lịch sử, nhưng đây là khác workload/interface; chưa có end-to-end transfer proof.
7. **Simple baseline có thay được?** Direct24 thay được functional solver trên endogenous stratum 10/10. Nó không thay cả ordered event/provenance/controller composition theo evidence hiện có.
8. **Bằng chứng không chỉ engineering?** Controlled fresh locked panel cho thấy hơn Semantic và Owner overall, nhưng một seed, không ablation và runtime chưa gọi Direct24. Engineering-only objection chưa bị bác bỏ đầy đủ.
9. **Phản biện mạnh chưa giải:** finite-family overfit, synthetic oracle/interface, incomplete audit, no runtime endogenous bridge, missing-provenance deficit, high policy CPU, immediate HTTP 500, no autonomous LLM, no domain transfer.
10. **Claim được hỗ trợ:** trong seed 52053/panel/contract cụ thể, Unified đạt 77/80 exact, zero harm và 77 coverage; nó hơn Semantic #0051 overall trong panel, Direct24 tie trong endogenous slice. Không hỗ trợ superiority phổ quát, production safety, population success hoặc IJCAI readiness.

## Lệnh tái kiểm tra miễn phí

Từ repo root:

```bash
p="$PWD/.venv-pc17/agent19/stratus/.venv/bin/python"
(cd research/round_04/codex_recovery/unified52_final && \
  sha256sum -c lock.sha256 && \
  "$p" audit.py && \
  sha256sum -c lock.sha256)
"$p" research/round_04/codex_recovery/unified52_final/rehearsal/audit_rehearsal.py
```

These commands audit the saved locked decisions and rehearsal records. They do
not rerun the cohort or mutate the cluster. A new paid or official LLM run is
not authorized by this report.

Rehearsal chạy thật trên `stratus51` (không API):

```bash
cd /home/tasdus_117/projects/longhoziron_agentic
KUBECONFIG="$PWD/.pilot51/kubeconfig" \
  .venv-pc17/agent19/stratus/.venv/bin/python \
  research/round_04/codex_recovery/unified52_final/rehearsal/run_mock_task.py
```

Không có paid command hợp lệ trong #0052; lệnh production cũ sẽ đụng reservation pending nên không được chạy.
