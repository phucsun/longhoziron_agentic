## #0061–#0062 · 31/12/2026 · Kết thúc goal #0058–#0062 · chỉ offline · chưa đạt A* · chờ quyết định người dùng

[#0061](codex/0061_2026-12-31_controlled_confirmation.md) · [#0062](codex/0062_2026-12-31_consolidation_strategic_review.md).

- **Điều kiện goal:** C đạt (5 vòng). B đạt một phần (H, E; cơ số và Σ₂ còn mở). A chưa đạt.
- **Ba phương án:** (i) paper lý thuyết có giới hạn 2 vòng (đề xuất); (ii) đưa bất biến provenance vào STRATUS, cần cấp phép chạy cluster; (iii) dừng.
- **Chưa mở #0063.**

## #0060 · 31/12/2026 · Cấp hành động và chọn log · chỉ offline · chưa đạt A*

[Báo cáo](codex/0060_2026-12-31_action_level_recovery.md).

- SAT trực tiếp là thuật toán chính xác tự nhiên cho COMMON-SAFE; SCR không thắng SAT.
- MINLOG-IHS chính xác. Giới hạn quan sát thụ động là chứng chỉ theo từng instance, không mới.
- Codex 2/2 lượt. Tiếp theo #0061: xác nhận có protocol khóa trước, cộng Track C.

## #0059 · 31/12/2026 · Log thiếu: tham số chặt và phép nhúng bất đồng bộ · chỉ offline · chưa đạt A*

[Báo cáo](codex/0059_2026-12-31_tight_incomplete_log_recovery.md) · [Lý thuyết](research/round_04/codex_recovery/async59/THEORY59.md).

- S′: cận trên 2^{k_c}·poly, khớp cận dưới ETH. k_c+AC bằng 36% của k (#0058).
- XOR-only: dễ khi log đầy đủ, coNP-khó khi log thiếu, ngay trong ngữ nghĩa bất đồng bộ thật (oracle Codex, 0 sai).
- Codex: lượt 1 (#0058) chạy lại thành công, lượt 2 phản biện, lượt 3 oracle, lượt 4 kiểm lại. Phần thuật toán vẫn là cutset conditioning chuyên biệt hóa.
- Tiếp theo #0060: nhận dạng cấp hành động và chính sách quan sát khi log thiếu.

## #0058 · 31/12/2026 · Log factual thiếu · chỉ offline · chưa đạt A* · Chưa có phản biện Codex (hết hạn mức tới 30/01/2027)

[Báo cáo](codex/0058_2026-12-31_incomplete_trace_recovery.md) · [Lý thuyết](research/round_04/codex_recovery/async58/THEORY58.md).

- Dichotomy log đầy đủ: M hoặc L → P (Karr GF(2) mới cho L), ngoài ra coNP-đầy đủ; không nhận mới.
- Log thiếu: coNP-đầy đủ ngay với copy-only; thuật toán chính xác FPT theo số latch ẩn bị ràng buộc chưa xác định.
- Kiểm bằng máy 0 sai; chưa có protocol khóa trước, chưa kiểm trong ngữ nghĩa bất đồng bộ đầy đủ.
- Blocker: Codex không khả dụng cho vai oracle/phản biện bắt buộc.

## #0057 · 31/12/2026 · Suy luận phục hồi theo cấu trúc khi vị trí đọc ẩn · chỉ offline · chưa đạt A*

[Báo cáo](codex/0057_2026-12-31_structure_aware_async_recovery.md) · [Lý thuyết](research/round_04/codex_recovery/async57/THEORY57.md) · [Phương pháp](research/round_04/METHOD.md).

- **Lý thuyết:**
  - L1: khi mọi giá trị factual có trong log, thế giới phân rã thành tích các lựa chọn đọc theo write.
  - T2: coNP-đầy đủ ngay cả với δ=1, miền nhị phân, một write của agent, arity 2. Codex tìm ra độc lập.
  - T4: hàm đơn điệu thì hai lượt min/max là đủ trên mọi DAG.
- **Thuật toán:** lan truyền tập, rồi chỉ giải vùng còn bất định bằng khử biến hoặc SAT. Trùng SAT #0056 trên 32.757 quyết định; trùng bộ vét cạn của Codex trên 14.409 ca; nhanh hơn 1,4–9 lần trên bộ sinh, chậm hơn trên họ ca khó.
- **Bất lợi:** ablation cho thấy lợi thế đến từ lan truyền; lan truyền + SAT nhanh ngang. Độ khó coNP không mới (Codd tables, CQA); T4 gần Campion và cộng sự (POPL 2024). Reviewer mô phỏng: 2/6 reject.
- **Phát hiện phụ:** SAT #0056 không an toàn khi hai đối số cùng đọc một level. Không ảnh hưởng số đã khóa.

## #0056 · 31/12/2026 · Phục hồi khi controller đọc trễ · cluster thật và mô phỏng, khóa trước · chưa nối runtime

[Báo cáo](codex/0056_2026-12-31_asynchronous_recovery.md) · [Định lý](research/round_04/codex_recovery/async56/THEORY.md) · [Phương pháp](research/round_04/METHOD.md).

- **Quan sát trực tiếp:** 61/336 lần ghi dùng phiên bản cũ. Sau khi sửa nguồn và chờ lắng, 131/720 pod vẫn giữ giá trị sai trong biến môi trường.
- **Chờ lắng là đủ** khi mọi writer phía sau điều hòa liên tục; không đủ với giá trị đọc một lần rồi giữ (latch).
- **Phương pháp:** vị trí đọc là ẩn, chỉ hành động khi mọi vị trí khả dĩ cho cùng kết quả. Cluster: 0 pod sai, 0 khởi động lại thừa, cần đọc 170/720 pod. Mô phỏng: 0 sai trong 28.800 quyết định, sửa 611/901.
- **Bất lợi:** đọc mọi pod cũng đúng hoàn toàn. Trên cluster bài toán rút về luật cửa sổ đơn giản; solver chỉ mới chạy trên mô phỏng và không nhanh hơn đường quy về #0054. Trễ vượt cận khai báo thì mất bảo đảm.
- **Đóng góp:** mức phát hiện và lý thuyết; mức thuật toán chưa đạt. Paper 1 **chưa sẵn sàng nộp**.

## #0055 · 31/12/2026 · Controller thật đọc trễ · phân tích thăm dò trên log có sẵn

[Báo cáo](codex/0055_2026-12-31_native_controller_reads.md). `Deployment.status`: trạng thái ngay trước lần ghi giải thích 56,35% lần ghi; trễ tối đa hai phiên bản thì 12.622/12.622 (năm bộ đếm, một panel). Giả định "đọc trạng thái mới nhất" của #0054 sai trên log này; luật loại cả cơ chế khi có một mâu thuẫn chỉ còn dùng được 6,8% lần ghi `spec.replicas`. Hoãn định giá niềm tin. **Bước tiếp:** thêm vị trí đọc vào solver, khóa trước, offline. Phép thử "đã lắng" cần cluster và cần người dùng cho phép. Mã ở `research/round_04/codex_recovery/native55/`, dữ liệu ở `.pilot55/`. API $0, không đụng cluster, chưa commit.

## #0054 · 31/12/2026 · Phương pháp khi hợp đồng cơ chế có thể sai · chỉ mô phỏng · chưa nối runtime

[Báo cáo đầy đủ](codex/0054_2026-12-31_deep_algorithmic_research.md) · [Phương pháp](research/round_04/METHOD.md).

- **Vì sao Unified #0053 trùng quy tắc đơn giản:** 10.528/10.528 ca có đồ thị còn lại là rừng; trên rừng quy tắc cục bộ đã chính xác.
- **Lõi mới:** muốn chịu được một sai lệch hợp đồng chưa phát hiện, chỉ ghi được giá trị cũ, hoặc đầu ra đã có trong log nếu cơ chế tất định (điều kiện: biết chắc writer cuối). Thiếu bản ghi thì chạy thử cô lập một lần.
- **Số chính** (2.000 ca, một nhánh lạ): ngân sách 1 ghi 64,0% tọa độ, 0 sai; tin hợp đồng ghi 15,8%, 12 sai. Khi hợp đồng đúng, coverage giảm từ 86,7% xuống 35,3%.
- **Kết quả bất lợi:** ở `b=1`, chạy thử gần như không rẻ hơn chạy lại có ghi nhớ (529 so với 565). SAT có sẵn nhanh hơn solver của ta ở 24/36 cấu hình. P2 không đạt theo câu chữ (2/60.411).
- **Tính mới:** tiêu chí đồng thuận đã được công bố ở arXiv 2612.48887; không nhận là mới.

Còn thiếu: bằng chứng trên controller thật; cách chọn mức tin hợp đồng giữa `b=0` và `b=1`; nối runtime. Paper 1 **chưa sẵn sàng nộp**. API vòng này $0; ledger không đổi ($0,88828 gồm pending $0,4223072).

## #0053 · 31/12/2026 · Runtime + xác nhận seed mới xong · Track A GO có điều kiện (chưa được chi) · Track B GO

[Báo cáo đầy đủ](codex/0053_2026-12-31_unified_runtime_confirmation.md). Unified (phát lại có thứ tự trên twin, đặt trong quy tắc Direct24 nguyên bản) đã chạy trong runtime STRATUS với audit thật.

- **Xác nhận live, seed 5305301, 480 ca khóa, tám nhóm, một generator** (đúng/ghi sai/từ chối): Unified 465/0/15; Owner 451/29/0; Owner + Direct24 415/0/65; Semantic 399/21/60; Three-way 391/89/0; Original 159/321/0. 5.280 ô, không thiếu.
- **Giới hạn của lợi thế:** Unified hơn Owner + Direct24 chỉ ở nhóm thiếu provenance. Quy tắc hậu nghiệm `test_reading` trùng Unified trên cả tám nhóm khóa. Không claim solver mới.
- **Đính chính #0052:** Owner 66/80 (không phải 50), Checked 0/80 (không phải 20), Owner + dependency 52/80 (không phải 36). Số cũ superseded.
- **Sáu rehearsal full crew:** evaluator PASS cả sáu. Ở hai episode concurrent, Original vẫn mất cập nhật ngoài; Ours giữ được.
- **Verdict:** Track A **GO có điều kiện để đề xuất**, chưa được phép chi tiền. Track B **GO, đã hoàn thành**. Paper 1 **chưa sẵn sàng nộp**.

Còn thiếu tối thiểu: phép thử hợp đồng cơ chế sai; `test_reading` làm baseline khóa trước trên generator mới; một controller native; miền thứ hai hoặc thu hẹp claim; pilot Track A; thống nhất bản thảo. API vòng này $0; ledger không đổi ($0,88828 gồm pending $0,4223072).

## #0052 · 31/12/2026 · Final confirmation and rehearsal · NO-GO paid

Unified Counterfactual Recovery đã chạy trên confirmation seed 52053: khóa protocol, generator, runner, scorer, inputs/oracle/sensor trước chấm; 80 case × 8 method. Independent audit PASS. Unified 77/80 exact, 0 harm, coverage 77, preservation 78/80; Semantic #0051 68/80. Direct24 trùng Unified 10/10 trong endogenous slice, nên solver phức tạp hơn không cần cho slice này. Owner tốt hơn Unified ở missing provenance (8/10 vs 7/10). Kết quả hữu hạn, không có suy luận quần thể.

Rehearsal mock trên cluster mới `stratus51`: native AIOpsLab evaluator success 1/1 cho Original và 1/1 cho Unified; scripted action driver, không LLM. STRATUS orchestration, actual fault, rollback/recovery, guarded write, readback, retry, evaluator và terminal record đều chạy. Faulted traffic 10×500 từng arm; immediate traffic sau recovery 10×500; steady-state probe 3×200. Native evaluator không đo request-series recovery. Unified event source là synthetic fixture vì API audit feed chưa được bật; không xác nhận provenance production. Sau dọn rehearsal, node v1.32.2 Ready, 27/27 pod Ready, targetPort 9090, pilot52 RBAC đã xóa, Service metadata annotation về trạng thái ban đầu.

Paper 1 vẫn chưa đủ nộp IJCAI: cần kiểm chứng real audit/event bridge, runtime causal recomputation/controller case, replication trên fresh seeds, và Track A AIOpsLab autonomous LLM tách khỏi Track B controlled recovery. #0052 không gọi API trả phí, không sửa protocol cũ/EXEC-27, không mở Paper 2, không đổi kernel. Ledger `.pilot48/batch.db` giữ nguyên: pending 0,4223072 USD, usage 0,4659728 USD, tổng sổ 0,88828 USD. Inotify hiện 1024. Tái kiểm tra chỉ đọc cuối lượt: `stratus51-control-plane` Ready v1.32.2, 27 pod, targetPort 9090. **Verdict: NO-GO paid experiments.**

## #0051 · 31/12/2026 · Final scientific audit · NO-GO paid experiments

[Báo cáo đầy đủ](codex/0051_2026-12-31_final_scientific_validation.md). Kiểm toán lại #0023, #0024, #0027, #0028 và #0049–#0050. Kết luận kiến trúc: SemanticRecovery chỉ replay predicate và literal assignment; chưa giữ khả năng tính lại RHS endogenous của #0028. #0028: 40/40 vs Owner 18/40 trong dependent family, Direct24 trùng Ours. #0050: Semantic và Owner 7/8 trên tám nhóm khác, Semantic coverage 7/8 vs Owner 8/8. Không gộp điểm qua workload/interface/implementation khác nhau.

Không có tập xác nhận độc lập chưa xem cho đủ bảy method; không chạy lại panel đã biết. Direct và Owner+dependency-aware không có hàng riêng trong #0050, Original/Checked/Three-way không được chạy lại trong #0028. Official AIOpsLab task/LLM run chưa thực hiện. `stratus50` vẫn chưa bootstrap: container PID 1 chạy sau restart nhưng kubelet bị skip do thiếu config. Cluster cách ly mới `stratus51` v1.32.2 Ready/kubelet active; AIOpsLab SocialNetwork full microservice chart deployed, 27/27 pods Ready. Chưa chạy traffic/fault task/evaluator. Cluster cũ không bị sửa. No paid API.

Settlement DB được mở read-only: pending 1 (0,4223072 USD), usage 322 (0,4659728 USD; ledger 0,88828 USD). Không settle/release. Inotify `max_user_instances` hiện vẫn 1024; việc đặt 128 bị OS từ chối, `sudo -n` đòi xác thực tương tác. Cần người dùng chạy `sudo sysctl -w fs.inotify.max_user_instances=128` và xác minh. **Paid experiments NO-GO; Paper 1 chưa submission-ready.**

## #0050 · 31/12/2026 · Integration validation xong, paid pilot NO-GO

[Báo cáo](codex/0050_2026-12-31_semantic_counterfactual_recovery.md).

Mục tiêu hiện hành vẫn là Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions. SemanticRecovery được nối vào STRATUS qua runtime integration adapter; không có thay đổi protocol hoặc phương pháp học. Khôi phục từ `.pilot50` và hoàn thành audit offline: 48/48 ô hợp lệ qua 8 case × 6 method; một dependent harness error được giữ invalid; không chạy lại ô đã xong.

Kết quả: Semantic 7/8, coverage 7/8, harm 0, từ chối đúng khi provenance missing. Owner mạnh nhất cũng 7/8, coverage 8/8, harm 0; Semantic đúng dependent nơi Owner sai nhưng không có lợi thế tổng thể. Rehearsal STRATUS/Service mock inference qua recovery và retry, giữ update selector của writer. Audit raw spec, audit feed, UID, race (422 stale test → read/replan → 200) và readback PASS. Không dùng API trả phí.

Không có worker. Kind cluster `stratus50` vẫn tồn tại nhưng Exited 255 khi boot; không xóa cluster. Local KAS dừng, artifacts còn tại `.pilot50`. Inotify `max_user_instances` hiện 1024; khôi phục về 128 bị chặn do cần sudo tương tác. Cần người dùng chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi xác minh. Reservation .pilot48 không đổi: pending 0,4223072 USD, usage 322 (0,4659728 USD), sổ 0,88828 USD.

Tái kiểm: `python3 research/round_04/codex_recovery/pre50/audit50.py`; `sha256sum -c research/round_04/codex_recovery/pre50/results50.sha256`; `python3 research/round_04/codex_recovery/pre49/report.py`; `sha256sum -c research/round_04/codex_recovery/pre49/evidence.sha256`. Không mở Paper 2, không sửa EXEC-27. Next: held-out dependent predicate test cùng thông tin và baseline; chưa chạy paid pilot.

## #0049 · 31/12/2026 · NO-GO pilot trả phí

[Báo cáo](codex/0049_2026-12-31_semantic_conflict.md). Không có worker #49. Không gọi API trả phí, không mở lại #48, giữ nguyên pending 0,4223072 USD. Hai cơ hội rollback trên tám episode, không có external writer cùng recovery. Controlled Kubernetes spec 30 ô hợp lệ, Semantic và Three-way cùng 5/6, khác lỗi. ABA invalid trước quyết định, chẩn đoán riêng. Đã dừng control plane riêng, giữ .pilot49. Từ gốc repo chạy python3 research/round_04/codex_recovery/pre49/report.py để kiểm toán. Chưa tích hợp production. Cần đối chiếu billing, kiểm chứng audit đầy đủ và rehearsal miễn phí overlay settlement trước pilot.

## #0048 · 31/12/2026 · Pilot đã dừng · NO-GO full benchmark

[Báo cáo](codex/0048_2026-12-31_pilot_repair.md). 8 evaluator và terminal record, 7 kết thúc sạch. Official false cả hai. Recovery 2/8, cả hai từ chối, không rollback thực thi. ABA Ours true nhưng finalize timeout, 1 pending. Giữ nguyên .pilot48/batch.db và .pilot47. 0,2469776 USD đã biết cộng dồn, sổ tính 0,88828 USD gồm pending. Không chạy lại, không giải phóng reservation. Không có worker pilot. Đối chiếu billing trước khi cân nhắc thí nghiệm khác. Kiểm tra offline bằng python3 research/round_04/codex_recovery/pre48/check_saved.py, dùng bản runtime trong episode vì thư mục tạm đã hết hiệu lực.

## #0047 · 30/12/2026 · STOP, NO-GO full benchmark

[Báo cáo](codex/0047_2026-12-30_paid_pilot.md). 1/8 khởi chạy. Official Original sửa cổng nhưng dừng do cận byte trước submit, thiếu evaluator. Không tự chạy lại hay tiếp tục. Không có worker pilot. Giữ stratus47-official-original, .pilot47/batch.db và raw .pilot47/official-original. 32 usage, chi phí tính theo giá cache 0,0219772 USD, ledger bảo thủ 0,03799 USD trong 2 USD pilot, giữ 6 USD. Không dùng lại launcher #0046. Chỉ đọc status và audit. Bước đề xuất là kiểm tra ngoại tuyến token guard và terminal state, chưa đổi protocol.

## #0046 · 30/12/2026 · Paper 1 · GO có điều kiện, chưa được phép chi tiền

[Báo cáo](codex/0046_2026-12-30_pre_api_freeze.md) · [Lệnh](research/round_04/codex_recovery/pre46/README.md). Hai SA và kiểm tra ledger 20 USD đạt trong phạm vi đã khóa. Stub ABA có readback đúng tại rollback nhưng retry thay giá trị ngoài. Chưa chạy production, chưa tạo .pilot46. Không còn worker #0046. Raw /tmp/live46, /tmp/after46 và /tmp/guard46-rehearsal/aba-ours. Giữ nguyên tài nguyên. Không tạo batch thay thế. Chỉ khi được phép, chạy check rồi first, status, kiểm usage và mới chạy rest nếu đã duyệt. Không chạy từ 14/01/2027 UTC. Không mở vòng nghiên cứu mới.

## #0045 · 30/12/2026 · Paper 1 · NO-GO API

[Cặp mock và checkpoint](codex/0045_2026-12-30_pre_api.md) qua evaluator cả hai nhánh. Worker đã kết thúc. Giữ stratus45-a/b. Không chạy lại. Cần tách danh tính audit và xác minh budget toàn batch qua resume trước khi xin phép API.

## Trạng thái nền #0032–40 · lịch sử method cycle

[Báo cáo](codex/0040_2026-12-30_strategic.md) · [Blueprint](PAPER_BLUEPRINT.md) · [METHOD](research/round_04/METHOD.md).

- #0032–36: đủ 5/5 vòng method-development, dừng theo D. #0037–39: đã hoàn tất; không chạy lại collector hay batch.
- Research direction giữ nguyên. Strategy C được chọn làm kế hoạch paper theory-first/method-lean; learner chưa chứng minh ưu thế, theorem novelty chưa xác lập.
- #0039 bound: one targeted GET online 28/36, hindsight 32/36 (future query privilege), LIST 36/36. Học = first-unresolved PATCH từng quyết định. Live batch: learner tự hoàn tất 5/9 write; LIST cứu 4.
- Không worker/batch mới. Không đổi protocol, confirmation set, EXEC-27 hay cluster/resource; không chạy thí nghiệm mới trong #0040.
- Đã rà read-only source ở AIOpsLab commit 576c3f0 và ITBench 2f3b6cd: flagd injector cập nhật ConfigMap rồi restart; ITBench có scale-to-zero/HPA faults. Đây là code-level ingredients, chưa phải trace chứng minh các điều kiện xuất hiện cùng nhau. Cổng kế tiếp là trace/task census; chỉ khóa pilot 6–10 paired traces nếu tìm thấy workload tự nhiên có decision-relevant timed evidence. Nếu không, báo learning problem chưa được chứng minh trong benchmark hiện tại.
- API trả phí vẫn đóng. Không chạy Qwen cho diagnosis.

## #0039 · Đóng chu kỳ #0037–39

[Báo cáo tổng hợp](codex/0039_2026-12-30_adaptive.md) · [Checkpoint và lệnh kiểm chứng](research/round_04/codex_recovery/learning32/adaptive39/README.md) · [Chỉ thị](AUTONOMOUS_RESEARCH.md).

Không còn batch hoặc worker của vòng này. 27 namespace mới trong stratus28evidence được giữ nguyên, xem adaptive39/created. Không chạy lại live.py. Xác minh từ adaptive39 bằng sha256sum -c lock và sha256sum -c manifest.sha256. Test Service GET-first 36/36, thực thi 9/9. POST-first 28/36, learner tự hoàn tất 5/9, LIST cứu 4. Rule first uncached PATCH hòa từng quyết định, LIST đạt trần nếu được phép. HOLD ưu thế học và chưa chọn observation làm đóng góp trung tâm. Bước tiếp theo nếu được mở chu kỳ mới là xác định có workflow thật buộc lựa chọn giữa các preimage không ngang giá trị sau khi tính cache, LIST và GET bắt buộc hay không.

## #0038 · Quan sát trước khi mất thông tin · HOLD cho learner

[Báo cáo](codex/0038_2026-12-30_observation.md) · [Checkpoint](research/round_04/codex_recovery/learning32/obs38/README.md) · [Chỉ thị](AUTONOMOUS_RESEARCH.md).

Đã thu 8 factual, 16 twin và 4 kiểm tra timing. Không có worker đang chạy. Giữ nguyên 28 namespace mới trên stratus28evidence, tên trong obs38/created và shift.created. Không chạy lại collector. Full passive 8/12 test, đọc mode và giữ receipt quota 12/12, ngang fixed first cùng một GET. Chỉ dự đoán kế hoạch. Đóng pilot theo B trong phạm vi đã đo. Không xác nhận ưu thế học. Tiếp theo kiểm kê workflow độc lập có thứ tự ghi và tính khả dụng của phản hồi khác nhau trước khi mở rộng. Tái kiểm bằng cd research/round_04/codex_recovery/learning32/obs38 rồi sha256sum -c manifest.sha256.

## #0037 · Information bottleneck · REFINE

[Báo cáo](codex/0037_2026-12-30_information.md) · [Checkpoint và lệnh tái lập](research/round_04/codex_recovery/learning32/info37/README.md) · [Chỉ thị](AUTONOMOUS_RESEARCH.md).

Xong audit DEV, factorial và chuyển giao native. W 106/120, lịch sử 107, meter 118. Fixed 16/32, Curvature 20/32 Harm 1, trượt gate. Direct biết luật và n cùng nội dung 403 đúng 30/32, chỉ chứng nhận 27. Không coi đây là thực thi recovery. Học chưa vượt đối chứng ở cùng rủi ro. Không có worker phiên này. Giữ 12 namespace tạm info37 trên stratus28evidence, danh sách trong info37/created.log. Không chạy lại collector. Tiếp theo thiết kế log intent, retry và ghi xen kẽ có twin độc lập, kiểm khả năng quan sát trước khi thêm learner. Chưa khóa tập mới.

## Trạng thái mới nhất · #0036 · Đã dừng theo D

Đọc [chỉ thị tự chủ](AUTONOMOUS_RESEARCH.md) và [báo cáo tổng hợp](codex/0036_2026-12-30_learning.md). Đã xong 5/5 vòng #0032–36. Không có worker hoặc batch nào đang chờ của phiên này. Mục tiêu là lợi thế học chuyển giao cùng thông tin. Robust #0036 HOLD, 99/120. Fixed 106/120, Harm 0 trên chỉ số y. Độ cong đạt nhóm tệ nhất 85%. Chưa xác nhận độc lập. Đã bác bỏ lợi thế của solver và tự chép làm lời giải đầy đủ. Nút thắt là thiếu hỗ trợ x* và thiếu luật cùng lúc. Phiên sau kiểm kê dữ liệu độc lập để tách hai yếu tố trước khi thử nghiệm. Không mở lại confirmation để học.

Checkpoint mới nhất ở [learning32/r5](research/round_04/codex_recovery/learning32/r5), chỉ dùng valid5, loại results5. Xem [lệnh kiểm tra](research/round_04/codex_recovery/learning32/README.md). Từ gốc chạy `cd research/round_04/codex_recovery/learning32 && sha256sum -c manifest.sha256`. Không chạy lại batch đã lưu.

# LongHorizonAI · checkpoint phiên tự chủ 30/12/2026 ICT

Đọc [chỉ thị](AUTONOMOUS_RESEARCH.md) và [bàn giao](HANDOVER.md). Các mục theo thời gian, mục cuối là trạng thái mới nhất.

## Trước vòng 1 · Kiểm toán #0031 hoàn tất

Mục tiêu là tìm lợi thế của biểu diễn học được trên cùng thông tin. Phiên bản hiện hành B Active, đối thủ Enumeration cùng cấu trúc và quét thuần. 49/96 với b=1, 37/63 trong P. 65/96 với b=2, 50/63 trong P. Không sử dụng P hoặc 96 ca để phát triển. Bác bỏ giả thuyết sai số đếm và ưu thế của solver một bước. Nút thắt là liên kết không chắc và đích chưa được quan sát. Chưa có worker. Tiếp theo triển khai CNP trên DEV #0028. Checkpoint research/round_04/codex_recovery/learning32/audit.txt, tái kiểm bằng python3 reconcile.py từ cùng thư mục.

## #0032 · Conditional Neural Processes và kiểm toán ngân sách · REFINE

B đúng 49/96 và 37/63 ở b=1, còn 65/96 và 50/63 ở b=2. P do evaluator xác định. CNP 74/120, đổi cả tọa độ và đầu ra 75, chỉ đổi đầu ra 96 nhưng trùng nearest. B-MAP 101, affine có thêm giả định 105. Kiểm tra liệu tái tạo chính quan sát làm mất tín hiệu bằng huấn luyện chỉ trên điểm bị che. [Báo cáo](codex/0032_2026-12-30_learning.md). Checkpoint `research/round_04/codex_recovery/learning32/r1/`. Không còn worker của vòng này. Không chạy lại checkpoint.


## #0033 · Masked conditional recovery · REFORMULATE

Chỉ học trên điểm ẩn cho 54/120, sai 66, Harm 42. Trùng bảng tần suất có điều kiện ở 120 ca, kém 96/120 của nearest. Đổi kích thước context kiểm thử về một không cứu được. Chuyển sang học trọng số của các cơ chế có tham số cục bộ, giữ nhiều giả thuyết cùng giải thích một cửa sổ. [Báo cáo](codex/0033_2026-12-30_learning.md). Checkpoint `research/round_04/codex_recovery/learning32/r2/`. Không còn worker của vòng này. Không chạy lại checkpoint.


## #0034 · Mixture over response functions · REFORMULATE

EM không xác định ở 12/120 ca. Với phân phối đều khi mất hỗ trợ, đúng 85, Harm 21. Đều từ đầu đúng 101. Hai phân bổ cùng likelihood cho 85 và 83. Học trọng số dùng chung qua hình dạng đường đáp ứng với loss dự đoán điểm ẩn. [Báo cáo](codex/0034_2026-12-30_learning.md). Checkpoint `research/round_04/codex_recovery/learning32/r3/`. Không còn worker của vòng này. Không chạy lại checkpoint.


## #0035 · Shared shape prior · REFINE

Học hai hệ số đúng 91/120, chỉ học độ cong đúng 103, cố định đúng 106. Hệ số phạt biến thiên đảo dấu khi loại nhóm hằng. Đánh giá quyết định chọn lọc dưới bất định về phân bố và các hàm trùng quan sát. [Báo cáo](codex/0035_2026-12-30_learning.md). Checkpoint `research/round_04/codex_recovery/learning32/r4/`. Không còn worker của vòng này. Không chạy lại checkpoint.


## #0036 · Robust action probabilities and synthesis · HOLD

Bảo thủ theo lớp quan sát và tập prior đúng 99/120, Harm 9. Cùng 90 quyết định có 4 lỗi như B-MAP và trọng số cố định. Dừng D đủ 5 vòng. Chưa xác nhận ưu thế học máy. Phiên sau kiểm tra tính đa dạng và khả năng bao phủ của lịch sử trước khi huấn luyện. [Báo cáo](codex/0036_2026-12-30_learning.md). Checkpoint `research/round_04/codex_recovery/learning32/r5/`. Không còn worker của vòng này. Không chạy lại checkpoint.

