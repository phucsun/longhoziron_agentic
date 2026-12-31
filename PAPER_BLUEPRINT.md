# Paper Blueprint · Counterfactual Recovery under Timed Partial Observability

**Trạng thái:** bản thiết kế chiến lược sau #0040, chưa phải bản nộp. Kết quả được phân biệt giữa xác nhận trong phạm vi protocol, thăm dò và còn thiếu. Không ghi kết quả dự kiến như đã đạt.

## 1. Proposed title

**When Can an Agent Recover? Counterfactual Action Identifiability under Concurrent Interventions and Expiring Evidence**

Tên ứng viên. “Expiring evidence” nói về lúc kênh quan sát không còn phân biệt được thế giới, không nhất thiết dữ liệu bị xóa.

## 2. Abstract draft

Long-horizon agents act in environments where independent operators and endogenous controllers continue to change state. When an agent must undo a faulty action, restoring a snapshot can erase legitimate updates, while attributing a field to its last writer can miss downstream effects caused by the agent. We study when recovery is identifiable from partial execution histories and observations that may cease to distinguish alternative mechanisms before a recovery decision is required. Our formulation separates counterfactual target-state identification from recovery-action identification: a state may remain ambiguous even when a common feasible and safe action exists, and a known target may still be unreachable under the available permissions. At a decision time, candidate worlds that induce the same available transcript admit a guaranteed one-shot recovery action exactly when their feasible recovery-plan sets intersect. We combine this condition with timed observation availability and STRATUS-style transactional execution. Existing results establish conditional impossibility examples and small, locked Kubernetes findings, including a one-read online ceiling of 28/36 versus a hindsight ceiling of 32/36 in a two-object protocol. In the same protocol, a learned observation selector tied a first-unresolved-write rule, while LIST achieved 36/36 when permitted. These results support the formulation and an evidence-retention mechanism, but do not establish a learning advantage, broad generalization, or end-to-end benchmark improvement. A decisive next step is to establish whether natural workloads contain the joint conditions under which adaptive evidence acquisition changes the feasible recovery frontier.

## 3. Central research question

Khi agent phải đảo tác động của hành động sai trong khi writer ngoài và phản ứng nội sinh vẫn diễn ra, điều kiện nào khiến một kế hoạch phục hồi có thể nhận dạng và thực thi an toàn từ lịch sử quan sát một phần, nhất là khi bằng chứng có thể mất khả năng phân biệt trước khi trigger đến?

## 4. Motivation

Rollback snapshot giả định trạng thái trước đó còn là mục tiêu phù hợp. Three-way diff giả định so sánh trạng thái đủ nhận biết cập nhật hợp lệ. Ownership giả định nguồn ghi cuối trùng với trách nhiệm nhân quả. #0022–24 đưa phản ví dụ thực trên kind cho các giả định này. Ngược lại, #0023 cho thấy Owner rất mạnh khi ghi ngoài độc lập; #0019 và #0028 cho thấy Direct trùng quyết định phức tạp hơn trong các panel tương ứng. Động cơ không phải “thêm world model”, mà là xác định có đủ bằng chứng cho một hành động phục hồi khả thi hay không.

## 5. Main scientific hypothesis

**Giả thuyết có thể bác bỏ:** giá trị của lịch sử và phép đo chủ động không tỷ lệ với mức độ nhận dạng toàn bộ world model. Chúng chỉ có giá trị khi làm thay đổi tập kế hoạch phục hồi khả thi chung bên trong lớp các thế giới còn quan sát tương đương tại deadline. Learning chỉ hữu ích nếu từ cùng tiền tố quan sát, policy chọn được phép đo trước khi thông tin phân biệt hết hạn và vượt baseline rule/active mạnh nhất ở cùng quyền, ngân sách, coverage và selective risk trên workload tự nhiên.

## 6. Three or four defensible contributions

1. **Tách ba câu hỏi:** quy kết nhân quả, nhận dạng trạng thái phản thực và nhận dạng hành động phục hồi khả thi. Chúng không tương đương; ownership không đủ, còn một hành động tương đối có thể dùng qua nhiều trạng thái đích.
2. **Formulation theo lớp tương đương quan sát có thời hạn:** tại từng thời điểm gom cơ chế còn phù hợp và không thể phân biệt bằng kênh đang mở; kiểm tra giao của tập kế hoạch khả thi/an toàn thay vì nhận dạng mọi tham số.
3. **Recovery-aware evidence policy gắn với deadline:** chọn giữa đọc, chờ, phục hồi, reload/recreate hoặc từ chối theo việc phép đo có đổi tập hành động được chứng nhận hay không, không dựa riêng vào entropy. Đây là hướng cần kiểm chứng; #0037–39 chưa chứng minh learner thắng baseline đơn giản.
4. **Kiểm chứng hệ thống có ranh giới rõ:** tích hợp điều kiện hành động với version-guarded execution và readback trong STRATUS/Kubernetes; tách replay, scripted live test và benchmark agent end-to-end. Hiện chưa chứng minh đóng góp kiến trúc vượt STRATUS.

Mục 1–2 có cơ sở phân tích hiện tại. Mục 3 là đóng góp tiềm năng chưa xác nhận. Mục 4 phần lớn là tích hợp/engineering, chỉ thành đóng góp hệ thống nếu có đánh giá workload tự nhiên và end-to-end.

## 7. Formal problem definition

Gọi \(w=(M,U,E,\xi)\) là thế giới gồm cơ chế chuyển \(M\), trạng thái/exogenous disturbance \(U\), cam kết ngoài \(E\), và lịch/phản hồi môi trường \(\xi\). Factual history \(h_t\) gồm hành động agent, thay đổi có provenance, observation và phép đo đã mua. Can thiệp \(\iota\) thay tập hành động agent bị đánh dấu bằng no-op/compensation. Trong replay phản thực giữ chung trạng thái đầu, ngoại sinh chung và cam kết độc lập của writer ngoài; tính lại phản ứng nội sinh/controller và policy phản ứng với chúng.

Tại \(t\), tập thế giới phù hợp là \(W_t(h_t)\). Kênh \(q\) có chi phí \(c_q\), cửa sổ khả dụng \([r_q,d_q]\), phản hồi \(\mathcal O_q\), và có thể phụ thuộc trạng thái. Với thế giới \(w\), trigger \(z\), thời điểm \(t\), \(A(w,z,t)\) là tập recovery plan khả thi: đạt projection phản thực được bảo vệ, không phá legitimate update, nằm trong quyền và deadline, và thỏa UID/resource-version preconditions. Một kế hoạch có thể chọn thu thêm bằng chứng, chờ hội tụ, restore/patch, reload, recreate, compensation hoặc abstain; mỗi lựa chọn có cost và điều kiện khả thi riêng.

Hai thế giới tương đương tại \(t\) dưới policy \(\pi\), \(w\sim_{\pi,t}w'\), nếu policy thấy cùng transcript và các phép đo còn mua được trước deadline không phân biệt chúng. Quyết định chắc chắn trên lớp \(C\) chỉ tồn tại khi

\[
\bigcap_{w\in C} A(w,z,t)\ne\varnothing.
\]

Định danh trạng thái \(Y(w)\) là đòi hỏi mạnh hơn: \(Y(w)\) singleton. Nếu các trạng thái đích khác nhau nhưng action-feasible sets có giao, trạng thái chưa định danh mà recovery vẫn làm được. Nếu đích biết rõ nhưng \(A(w,z,t)=\varnothing\), đó là giới hạn khả thi, không phải thiếu quan sát.

Objective candidate (chưa đánh giá đầy đủ) là tối ưu policy quan sát–phục hồi dưới budget:

\[
\max_\pi \mathbb E[\lambda_c C_{ok}-\lambda_h H-\lambda_p P_{loss}-\lambda_d D-\lambda_l L-\lambda_o O]
\]

trong đó \(C_{ok}\) là phục hồi đúng; \(H\) harmful intervention; \(P_{loss}\) mất cập nhật hợp lệ; \(D\) gián đoạn; \(L\) trễ; \(O\) chi phí quan sát. Không thay trade-off này bằng số phép đo hoặc số intervention đơn lẻ.

## 8. Proposed architecture

1. **Evidence ledger:** giữ sự kiện theo UID/field/version, provenance, timestamp, trạng thái còn/không còn phân biệt được, quyền và nguồn quan sát. Adapter Kubernetes tạo ledger từ audit/watch/API; lõi không phụ thuộc API.
2. **Counterfactual support:** tạo tập cơ chế/exogenous context tương thích từ lịch sử; khi support rỗng hoặc drift không giải thích được thì mở tập tham chiếu hoặc abstain. Chưa có detector misspecification đáng tin.
3. **Action-feasibility propagation:** giữ ngoại sinh chung giữa factual và intervention, tính lại response nội sinh; xây tập \(A(w,z,t)\), tách target identification khỏi action identification.
4. **Timed sensing and recovery policy:** chỉ mua phép đo nếu nó có thể phân chia lớp thành nhánh có feasibility tốt hơn trước expiration/deadline; dùng Direct khi factor hóa, Exact DRD khi vùng quyết định chồng lấn hoặc cây thực sự có giá trị.
5. **Guarded execution:** xác minh quyền, UID/resourceVersion và hậu điều kiện; nếu support/feasibility/atomicity không còn đúng thì từ chối hoặc replan.

Không buộc learned representation, Exact DRD hay adaptive module chạy mọi episode. Chúng là nhánh cần ablation.

## 9. Main algorithm

    INPUT: history h, intervention iota, trigger z, channels Q with [release, expiry], budget B
    W <- worlds consistent with h under reference mechanisms
    if W is empty: flag model misspecification; abstain
    while before deadline and budget remains:
        partition W by outcomes of each currently available q
        for each q, evaluate each branch's intersection of feasible plans A(w,z,t)
        score q by decision value of information, including cost and plan loss
        if no q can change the feasible recovery frontier: stop sensing
        acquire best admissible q; update W only with its observed response
    if intersection over W of A(w,z,t) is empty:
        abstain or separately report a partial plan under explicit risk
    else:
        choose the least-cost common feasible plan with resource/version guards
        execute, read back protected state, replan if guards or checks fail

For finite support and \(Q\) channels, full contingent policy optimization can be exponential in sensing depth \(b\), up to \(O((Q|\mathcal O|)^b|W|)\) before merging states. One-step exact comparison is \(O(Q|W|)\). If actions factor over independent coordinates, direct linear filtering can replace DRD. No asymptotic advantage for Candidate B/DRD has been demonstrated.

## 10. Theoretical results

**Already established, conditionally:** (i) snapshot-only indistinguishability (#0023); (ii) soundness of unanimous per-coordinate edits given true-world support and independent writable coordinates (#0024); (iii) robust support invariant and coverage rigidity under the #0025 uniform reference; (iv) transfer soundness only under externally justified links (#0026); (v) finite-table information bounds (#0037); (vi) observation-interface lower bounds (#0038–39).

**Candidate unifying proposition, not a novelty claim:** if the true world is in \(W_t\), observations are faithful, \(\iota\) is correct, endogenous responses are recomputed under common exogenous context, and plan feasibility remains valid through execution, any \(a\in\bigcap_{w\in C}A(w,z,t)\) is sound for all worlds in observation class \(C\). If the intersection is empty, no deterministic one-shot action guarantees recovery for every \(w\in C\). If evidence expiration coarsens the observation partition while \(W\) and \(A\) remain fixed, the number of classes admitting a common plan cannot increase.

This statement is close to a definition and overlaps decision-region determination/robust planning. It is not yet a novel theorem. A paper needs a sharper result, such as a useful lower bound joining timed sensing, action-feasibility regions and irreversible loss of evidence, and proof it cannot be reduced to existing active sensing/POMDP results.

## 11. Existing experimental evidence

- **Simulator:** #0013 representation raised correct certification 122→231/300 in the stable panel; hiding pre-action values lowered it to 147/300. #0014 joint constraints helped a recurrent family but produced 46 false certificates under interleaving. Finite declared-family results only.
- **Live Kubernetes, component level:** #0017–20 show rollback hazards, consumer-specific load history and Direct/Static/Lookup often matching Full. #0019 replayed 237 episodes: DRD activated 44 times and changed 0 decisions; Full, Direct and Read-all had identical plans in 9/9 integrated comparisons. #0022 showed snapshot loss and method refusal in its locked scripted panel.
- **Causal attribution:** #0023 Ours and Owner reached the same object target in 36/36. #0024/#0028 showed dependent writers can make ownership wrong (40/40 Ours vs 18/40 Owner in one in-class panel), but Direct24 exactly matched Ours on 120 decisions. Drift/misspecification remained difficult (4/20 in #0028).
- **Learning/transfer:** #0029–31 showed Candidate B learned some program structure and solved 6/6 selected ambiguous measurements, but exact enumeration gave the same decisions; a frozen set yielded 49 correct, 5 wrong, 42 abstentions, versus 73/0/23 for privileged structure oracle. #0032–36 did not beat fixed priors or nearest/frequency-style baselines.
- **Observation selection:** #0037’s meter raised 106/120→118/120 only in that finite dataset; #0038 learned selection tied fixed-first; #0039 read-first achieved 36/36, write-first learner achieved 28/36 and tied first-unresolved PATCH, while LIST reached 36/36. Learner completed 5/9 write batches unaided; LIST rescued 4.
- **Agent end-to-end:** #0021 never started official episodes. #0022’s local AIOpsLab pilot was tiny and diagnosis/mitigation confounded. No STRATUS end-to-end benchmark arm establishes a recovery contribution.

## 12. Missing experiments

1. Read-only census showing an existing natural AIOpsLab/ITBench/controller workflow jointly has unknown future execution, competing obligations, heterogeneous observation cost, expiring evidence, delayed failure detection, nonuniform outcome risk, and interacting mechanisms. Presence in code is not prevalence.
2. If a natural family exists, preregister paired trace replay before new live work: same observation API, permission, budget, trace and executor for Cold/Direct, fixed-first, LIST/cache, EC²/greedy IG, decision-directed acquisition and full policy. Report recovery success, harm, preservation, coverage, observation/intervention cost, downtime, latency and cost-to-equal-risk.
3. Test nonstationarity, missing events, same-value writes, post-read race, action infeasibility and support misspecification. Safe abstention needs support coverage or explicit OOD detection.
4. Ablate history, uncertainty, transfer representation, acquisition, action-feasibility check and guarded execution. Split by unseen mechanism/workload, not seed alone.
5. Only after matched replay shows an algorithmic difference, run isolated Kubernetes execution, then STRATUS end-to-end with fixed backbone/prompt/diagnosis/mitigation. Separate official benchmark scenarios from added scenarios.

## 13. Closest related work

- [STRATUS (NeurIPS 2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/47a6e9e2c3019f13ad94a0f259fe4970-Abstract-Conference.html) provides transactional rollback/retry and TNR. Its strict resource isolation constrains overlapping writes and consistent reads rather than identifying arbitrary concurrent causal responsibility.
- [RETRO (OSDI 2010)](https://www.usenix.org/conference/osdi10/intrusion-recovery-using-selective-re-execution) records an action-history dependency graph, selectively re-executes semantically affected work, and uses compensating actions. It is the closest recovery-system precedent; it has richer execution logs and a different threat model.
- [Decision Region Determination (AISTATS 2014)](https://proceedings.mlr.press/v33/javdani14.html) separates acceptable-decision identification from exact-hypothesis identification and handles overlapping regions. Exact DRD is inherited, not our solver contribution.
- [EC² (NeurIPS 2010)](https://proceedings.neurips.cc/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html) has cost-sensitive adaptive tests and guarantees under adaptive submodularity/Bayesian assumptions. #0039’s complementary-value example violates diminishing returns, so its guarantees cannot be transferred without proof.
- [Inverse Active Sensing (ICML 2020)](https://proceedings.mlr.press/v119/jarrett20a.html) studies accuracy, speed and information cost under endogenous context-dependent time pressure. This is a close prior for deadlines; novelty must be in the recovery-specific feasible-action objective and expiring causal evidence, if distinct.
- [Partial Counterfactual Identification (ICML 2022)](https://proceedings.mlr.press/v162/zhang22ab.html) bounds counterfactuals over compatible SCMs; [Counterfactual Transportability (ICML 2022)](https://proceedings.mlr.press/v162/correa22a.html) gives necessary/sufficient graphical conditions and a sound/complete transport algorithm. The instance-level feasible-action question must be sharply distinguished.
- [POMDP planning (Kaelbling, Littman & Cassandra, 1998)](https://www.sciencedirect.com/science/article/abs/pii/S000437029800023X) plans over belief states with specified transition/observation/reward models. Set-valued robust feasibility and timed expiration are not automatically a new alternative to POMDPs.
- [Decision-focused learning (ICML 2022)](https://proceedings.mlr.press/v162/mandi22a.html) optimizes downstream decision quality rather than prediction loss. The current learner did not beat fixed policies, so this is a comparator/direction, not an achieved contribution.
- [Causal representation learning under interventions (CLeaR 2024)](https://proceedings.mlr.press/v236/bing24a.html) proves identifiability under intervention coverage/diversity assumptions. We do not infer latent causal representation and should not claim it.
- [AIOpsLab (MLSys 2025)](https://proceedings.mlsys.org/paper_files/paper/2025/file/d1f9e4a9f109b6e8b75ed362736f22ec-Paper-Conference.pdf) and [ITBench (ICML 2025)](https://proceedings.mlr.press/v267/jha25a.html) provide operations task environments; their existence does not establish the exact natural evidence-expiration workload.

## 14. Reviewer objections and responses

|Reviewer objection|Current response/evidence|What would change the assessment|
|---|---|---|
|“This is DRD/robust planning with a new name.”|Agree that decision regions/common safe actions are inherited. No solver novelty claim.|Prove and benchmark a nontrivial timed-recoverability result not reducible to DRD/POMDP formulation.|
|“Your world model is hand-specified and can omit the truth.”|Correct. #0025/#0028 show out-of-support harm and missed mechanisms.|Show calibrated support coverage or a validated misspecification detector; otherwise limit claims and report abstention coverage.|
|“Simple rules or LIST do the same thing.”|Correct in #0019/#0023/#0028/#0039 under tested panels. #0039 learner tied first-PATCH; LIST was better.|Find a natural matched workload where fixed rules, Direct, LIST/cache and EC² do not dominate at equal cost/risk.|
|“The test is tiny and artificial.”|Correct. #0039 has two objects, nine configurations, uniform query grid, one GET, no Pod/downstream effect.|Use natural traces/tasks and report prevalence; keep added scenarios separate from official benchmark.|
|“Ground truth or future information leaks into policy.”|#0039 separates scorer; learner does not receive the evaluator query. Hindsight oracle is explicitly privileged.|Independent code audit and sealed test with decision inputs logged before ground truth is opened.|
|“The theory is conditional and obvious.”|Correct. Current statements are conditional lemmas, not one novel general theorem.|Develop a nontrivial lower bound/characterization and compare reductions against active sensing/POMDP/causal identification.|
|“Kubernetes implementation is engineering.”|Correct: UID/RV guards are adapter safeguards.|Show the same core policy in another domain or let a natural workload study support a general principle.|

## 15. Main paper versus appendix allocation

**Main paper:** problem/motivation; intervention semantics and action-identifiability definition; one unified theorem and limits; simplest method implementing it; matched baselines; natural workload census and decisive system evaluation; outcomes by risk, coverage, cost, preservation and latency.

**Appendix:** proofs and assumptions; historical #0013–39 panels; representation/solver ablations; Kubernetes adapter; locks/checksums; scenario provenance; blocked official runs; complexity and sensitivity derivations; negative results and independent review memos.

Do not include a module in the main method only because it exists in code. Keep the smallest policy that preserves the measured benefit.
