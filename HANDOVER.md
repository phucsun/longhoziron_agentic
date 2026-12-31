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

**Bàn giao**
- `research/round_04/codex_recovery/async57/`: `ve57.py`, `gen57.py`, `exp57.py`, `check57.py`, `theory57.py`, `THEORY57.md`, `PROTOCOL57.md`, tệp khóa `lock57.sha256` và `lock57b.sha256` (sau sửa đổi 1). Kết quả xác nhận ở `conf/`, hậu nghiệm ở `post/` và `posthoc_*.py`, `CHECKPOINT.md`, `codex/turn1–4.md`. Manifest `evidence.sha256` (chạy từ gốc repo).
- Seed `c57-*`, `k57-*`, `y57-*` đã dùng.
- Không đụng cluster, kernel, ledger, EXEC-27, runtime. API $0. Chưa commit. Không còn worker.
- **Bước tiếp:** dichotomy theo họ hàm khi θ đã biết, hoặc log thiếu giá trị factual (mục cuối báo cáo).

## #0056 · 31/12/2026 · Phục hồi khi controller đọc trễ · cluster thật và mô phỏng, khóa trước · chưa nối runtime

[Báo cáo](codex/0056_2026-12-31_asynchronous_recovery.md) · [Định lý](research/round_04/codex_recovery/async56/THEORY.md) · [Phương pháp](research/round_04/METHOD.md).

- **Quan sát trực tiếp:** 61/336 lần ghi dùng phiên bản cũ. Sau khi sửa nguồn và chờ lắng, 131/720 pod vẫn giữ giá trị sai trong biến môi trường.
- **Chờ lắng là đủ** khi mọi writer phía sau điều hòa liên tục; không đủ với giá trị đọc một lần rồi giữ (latch).
- **Phương pháp:** vị trí đọc là ẩn, chỉ hành động khi mọi vị trí khả dĩ cho cùng kết quả. Cluster: 0 pod sai, 0 khởi động lại thừa, cần đọc 170/720 pod. Mô phỏng: 0 sai trong 28.800 quyết định, sửa 611/901.
- **Bất lợi:** đọc mọi pod cũng đúng hoàn toàn. Trên cluster bài toán rút về luật cửa sổ đơn giản; solver chỉ mới chạy trên mô phỏng và không nhanh hơn đường quy về #0054. Trễ vượt cận khai báo thì mất bảo đảm.
- **Đóng góp:** mức phát hiện và lý thuyết; mức thuật toán chưa đạt. Paper 1 **chưa sẵn sàng nộp**.

**Bàn giao**
- `research/round_04/codex_recovery/async56/`: `solve56.py` (solver), `asim.py`, `oracle_codex.py`, `theory56.py`, `live56.py`; tệp khóa `lock_live.sha256`, `lock_sim.sha256` (không sửa tệp trong khóa); `posthoc56.py` là hậu nghiệm. Thô ở `.pilot56/`, manifest `evidence.sha256` (chạy từ gốc repo).
- Seed `c56-*`, `s56-*`, `t56-*`, `h0–h3` đã dùng.
- Namespace `async56` đã xóa; phép dùng cluster của người dùng chỉ gồm namespace đó. Không đổi audit, RBAC, ledger. Audit trên `stratus51` vẫn bật từ #0053. API $0. Chưa commit. Không còn worker.
- **Bước tiếp:** tìm latch thật mà đọc lại không đủ để biết giá trị đúng (T10); chỉ cần đọc mã và tài liệu, không cần cluster.

## #0055 · 31/12/2026 · Controller thật đọc trễ · phân tích thăm dò trên log có sẵn

[Báo cáo](codex/0055_2026-12-31_native_controller_reads.md). `Deployment.status`: trạng thái ngay trước lần ghi giải thích 56,35% lần ghi; trễ tối đa hai phiên bản thì 12.622/12.622 (năm bộ đếm, một panel). Giả định "đọc trạng thái mới nhất" của #0054 sai trên log này; luật loại cả cơ chế khi có một mâu thuẫn chỉ còn dùng được 6,8% lần ghi `spec.replicas`. Hoãn định giá niềm tin. **Bước tiếp:** thêm vị trí đọc vào solver, khóa trước, offline. Phép thử "đã lắng" cần cluster và cần người dùng cho phép. Mã ở `research/round_04/codex_recovery/native55/`, dữ liệu ở `.pilot55/`. API $0, không đụng cluster, chưa commit.

## #0054 · 31/12/2026 · Phương pháp khi hợp đồng cơ chế có thể sai · chỉ mô phỏng · chưa nối runtime

[Báo cáo đầy đủ](codex/0054_2026-12-31_deep_algorithmic_research.md) · [Phương pháp](research/round_04/METHOD.md).

- **Vì sao Unified #0053 trùng quy tắc đơn giản:** 10.528/10.528 ca có đồ thị còn lại là rừng; trên rừng quy tắc cục bộ đã chính xác.
- **Lõi mới:** muốn chịu được một sai lệch hợp đồng chưa phát hiện, chỉ ghi được giá trị cũ, hoặc đầu ra đã có trong log nếu cơ chế tất định (điều kiện: biết chắc writer cuối). Thiếu bản ghi thì chạy thử cô lập một lần.
- **Số chính** (2.000 ca, một nhánh lạ): ngân sách 1 ghi 64,0% tọa độ, 0 sai; tin hợp đồng ghi 15,8%, 12 sai. Khi hợp đồng đúng, coverage giảm từ 86,7% xuống 35,3%.
- **Kết quả bất lợi:** ở `b=1`, chạy thử gần như không rẻ hơn chạy lại có ghi nhớ (529 so với 565). SAT có sẵn nhanh hơn solver của ta ở 24/36 cấu hình. P2 không đạt theo câu chữ (2/60.411).
- **Tính mới:** tiêu chí đồng thuận đã được công bố ở arXiv 2612.48887; không nhận là mới.

**Bàn giao**
- `research/round_04/codex_recovery/graph54/`: `solve.py` (solver), `active54.py` (chạy thử), `PROTOCOL.md`, `PROTOCOL_ACTIVE.md`, hai tệp khóa `lock.sha256` và `lock_active.sha256` (không sửa tệp trong khóa), `post/` (chẩn đoán hậu nghiệm), `codex/turn1–4.md`. Thô ở `.pilot54/`, manifest `evidence.sha256` (chạy từ gốc repo).
- Seed `c54-*`, `c54r-*`, `c54p-*` đã dùng; không dùng lại làm xác nhận.
- Không còn worker. Không đụng cluster, ledger, kernel, EXEC-27, protocol #0053. API $0. Chưa commit.
- Trạng thái cluster `stratus51` và audit còn bật: như ghi ở #0053.
- **Bước tiếp:** định giá niềm tin vào hợp đồng theo số bản ghi có thể bác bỏ nó; đo tần suất lặp đầu vào trên audit log Kubernetes sẵn có. Cả hai không tốn API.

## #0053 · 31/12/2026 · Runtime + xác nhận seed mới xong · Track A GO có điều kiện (chưa được chi) · Track B GO

[Báo cáo đầy đủ](codex/0053_2026-12-31_unified_runtime_confirmation.md). Unified (phát lại có thứ tự trên twin, đặt trong quy tắc Direct24 nguyên bản) đã chạy trong runtime STRATUS với audit thật.

- **Xác nhận live, seed 5305301, 480 ca khóa, tám nhóm, một generator** (đúng/ghi sai/từ chối): Unified 465/0/15; Owner 451/29/0; Owner + Direct24 415/0/65; Semantic 399/21/60; Three-way 391/89/0; Original 159/321/0. 5.280 ô, không thiếu.
- **Giới hạn của lợi thế:** Unified hơn Owner + Direct24 chỉ ở nhóm thiếu provenance. Quy tắc hậu nghiệm `test_reading` trùng Unified trên cả tám nhóm khóa. Không claim solver mới.
- **Đính chính #0052:** Owner 66/80 (không phải 50), Checked 0/80 (không phải 20), Owner + dependency 52/80 (không phải 36). Số cũ superseded.
- **Sáu rehearsal full crew:** evaluator PASS cả sáu. Ở hai episode concurrent, Original vẫn mất cập nhật ngoài; Ours giữ được.
- **Verdict:** Track A **GO có điều kiện để đề xuất**, chưa được phép chi tiền. Track B **GO, đã hoàn thành**. Paper 1 **chưa sẵn sàng nộp**.

**Bàn giao**
- Thư mục `research/round_04/codex_recovery/runtime53/`: `bridge.py` (lõi), `runtime.py` (adapter), `PROTOCOL.md`, `lock.sha256` (không sửa tệp trong khóa), `confirm_score.json`, `rescore52.py`, `posthoc.py`, `rehearsal/`, `codex/turn1–4.md`. Thô ở `.pilot53/` (đã gitignore). Kiểm: `sha256sum -c lock.sha256 confirm_cases.sha256` trong thư mục đó, và `evidence.sha256` từ gốc repo.
- Đã đổi ngoài thư mục trên: tài liệu trạng thái, `METHOD.md`, `PAPER_DRAFT.md`, ghi chú superseded trong #0052, `.gitignore` (thêm `.pilot51`, `.pilot53`). Chưa commit.
- Không còn worker. `stratus51` Ready, 27/27 pod, targetPort 9090. **Audit còn bật**; trả lại bằng `runtime53/audit/restore_apiserver.sh`. Namespace lab53/twin53 đã xóa; chạy lại panel thì gọi `setup_panel.sh` trước.
- Không settle/release reservation. `.pilot48/batch.db` giữ sha `0dd236b5…4845`. Không đụng kernel (inotify 1024), EXEC-27, Paper 2, cluster cũ.
- **Blocker:** pilot trả phí cần người dùng cho phép; nhánh `paid` của `rehearsal/episode.sh` mới chỉ thử phần từ chối.
- **Bước tiếp:** hợp đồng sai + `test_reading` khóa trước (không tốn API), rồi pilot 5 cặp khoảng $0,53 nếu được phép. Lệnh ở mục 10.2 của báo cáo.

## #0052 · 31/12/2026 · Unified confirmation xong · NO-GO paid experiments

[Báo cáo đầy đủ](codex/0052_2026-12-31_unified_counterfactual_recovery.md). Khóa seed 52053 trước chấm: 80 case × 8 method, 640 quyết định, cùng input/contract/query/patch rights. Unified 77/80 exact, harm 0, coverage 77/80, preservation 78/80; Semantic #0051 68/80; Three-way 56/80; Owner 50/80. Direct24 hòa Unified 10/10 ở endogenous stratum; không claim solver mới. Missing provenance: Unified 7/10, Owner 8/10. C16 cũ và #0028 không gộp điểm.

Paired mock rehearsal trên `stratus51`: AIOpsLab native evaluator trả success cho Original và Unified; scripted driver, không LLM. Cả hai arm chạy fault, recovery/rollback, retry, evaluator và terminal. Faulted traffic 10/10 HTTP 500; immediate post-recovery 10/10 vẫn 500; steady-state probe sau đó 3/3 HTTP 200. Evaluator chỉ kiểm targetPort/pod health. Unified event fixture synthetic, không phải API audit feed. UID/RV guard và readback chạy; cluster audit feed thật chưa bật. Manifest kube-apiserver hiện khớp bản gốc; node Ready v1.32.2, 27 pod còn Ready; pilot52 RBAC đã thu dọn, service targetPort 9090 và annotation khôi phục về baseline.

`METHOD.md` và đầu `PAPER_DRAFT.md` cập nhật theo #0052, nhưng Paper 1 chưa submission-ready: cần runtime audit bridge thật, endogenous/controller runtime test, independent multi-seed/replication, và AIOpsLab autonomous LLM track riêng. **Paid experiments: NO-GO.** API spend vòng này $0; `.pilot48/batch.db` không đổi (pending 0,4223072 USD; usage 0,4659728 USD; ledger 0,88828 USD). Inotify giữ 1024 vì #0052 cấm đổi kernel. Tái kiểm tra chỉ đọc cuối lượt: `stratus51-control-plane` Ready v1.32.2, 27 pod, targetPort 9090. Không sửa protocol cũ, EXEC-27 hoặc Paper 2.

## #0051 · 31/12/2026 · Final scientific audit · NO-GO paid experiments

[Báo cáo](codex/0051_2026-12-31_final_scientific_validation.md). SemanticRecovery hiện không giữ đầy đủ causal-response capability của #0028: nó replay literal JSON Patch và tính lại predicate `test`, nhưng không tính lại RHS phụ thuộc state. #0028 đạt 40/40 vs Owner 18/40 trên family số đã khai báo; Direct24 trùng Ours hoàn toàn. #0050 dùng tám nhóm Kubernetes JSON Patch, một ô mỗi nhóm; Semantic và Owner cùng 7/8, với coverage 7/8 vs 8/8. Đây là workload, interface, implementation và capability khác nhau.

Không có panel độc lập chưa xem bao phủ đủ bảy policy, không chạy lại dữ liệu đã biết. `PAPER_DRAFT.md` còn mô tả C16 #003x–#0040, chưa nối bằng chứng với Semantic runtime. No paid API; không sửa protocol, EXEC-27 hoặc cluster cũ. Settlement `.pilot48/batch.db` đọc mode ro: một pending 0,4223072 USD; 322 usage 0,4659728 USD; không quyết toán/thả reservation.

`stratus50` log exit 255 do systemd không tạo được inotify object, OOM=false. Container hiện chạy PID 1 nhưng chưa được kubeadm khởi tạo: không có admin.conf/manifests, kubelet bị skip do thiếu config. Đã tạo cluster cách ly mới `stratus51` v1.32.2 với kubeconfig `.pilot51/kubeconfig`; node Ready/kubelet active, AIOpsLab SocialNetwork chart deployed, 27/27 pods Ready. Chưa chạy traffic/fault/LLM/evaluator. `stratus48-r48-official-original` cũ Ready nhưng không có app đang chạy; `official-ours` lỗi CRI unknown RuntimeService. Không sửa các cluster cũ. Inotify đang 1024; trả 128 bị `sysctl` permission denied và sudo cần xác thực tương tác. Người dùng cần chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi kiểm tra `sysctl fs.inotify.max_user_instances`.

**Verdict: NO-GO paid experiments; Paper 1 chưa submission-ready.** Cần bridge test cho endogenous RHS, baseline parity + locked fresh-seed set, Official AIOpsLab autonomous task success/non-regression không dùng API tính phí, và rehearsal settlement guard end-to-end. Hạ tầng node và full SocialNetwork app stack đã khôi phục trên cluster mới; official task vẫn chưa chạy.

## #0050 · 31/12/2026 · Semantic STRATUS rehearsal PASS · paid pilot NO-GO

[Báo cáo](codex/0050_2026-12-31_semantic_counterfactual_recovery.md). Khôi phục trạng thái từ `.pilot50`: 48 ô hợp lệ (30 cohort + 6 dependent diagnostic + 12 race/missing), một dependent harness error giữ invalid, không chạy lại. [Audit độc lập](research/round_04/codex_recovery/pre50/audit50.py) PASS: đối chiếu raw spec/twin, feed, UID, race retry và rehearsal Service. Semantic 7/8, Owner 7/8; Semantic đúng 7/7 nguồn đủ, abstain missing, chưa có lợi thế tổng thể. Rehearsal STRATUS/Service dùng MockInferenceBackend: port 19090 → rollback 9999, giữ selector ngoài, retry 9090. Không API trả phí.

Không còn worker hay process #0050. `stratus50` không xóa, hiện Exited 255 lúc boot vì inotify; local KAS thử nghiệm đã dừng, dữ liệu `.pilot50` giữ nguyên. Default `kubectl` context unset và agent50 API đã dừng nên không thể GET resource status. `stratus48-*`, `stratus47-official-original`, `stratus28evidence`, `stratus21c/d/e`, `lhai-38480e55-0` vẫn Up trong Docker inventory; các cluster khác không chạm. Inotify instance limit lúc kết thúc vẫn 1024: ghi 128 thất bại do kernel permission denied; `sudo -n` đòi xác thực tương tác. Người dùng cần chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi `sysctl fs.inotify.max_user_instances`. `max_user_watches` vẫn 524288.

Giữ reservation `.pilot48/batch.db`: 1 pending = 0,4223072 USD; usage 322 = 0,4659728 USD; ledger 0,88828 USD. Đã đọc DB chỉ-read, không settle/release. Tái kiểm #50: `python3 research/round_04/codex_recovery/pre50/audit50.py` và `sha256sum -c research/round_04/codex_recovery/pre50/results50.sha256`. **NO-GO paid pilot** cho đến khi billing, audit/receipt binding và preflight hệ thống được giải quyết.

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

## Trạng thái hiện hành · #0040 · 30/12/2026

[Báo cáo chiến lược](codex/0040_2026-12-30_strategic.md) · [Blueprint](PAPER_BLUEPRINT.md) · [Chỉ thị tự chủ](AUTONOMOUS_RESEARCH.md).

#0032–36 đã hoàn thành 5/5 vòng phương pháp và dừng theo D. #0037–39 đã đóng; không còn worker/batch cần chạy lại. Giữ nguyên confirmation/protocol, EXEC-27 và toàn bộ namespace/artifact. #0039: GET-first 36/36; POST-first 28/36, learner tự hoàn tất 5/9; first-unresolved PATCH hòa learner; LIST đạt 36/36. #0040 chọn Strategy C theory-first/method-lean nhưng chưa xác nhận theorem novelty hay learning advantage. Không chạy thêm episode hoặc mở vòng method thứ sáu.

**Việc ưu tiên tiếp theo:** hoàn thành read-only trace/task census trên AIOpsLab/ITBench/controller đã ghim. Source scan ban đầu thấy AIOpsLab flagd cập nhật ConfigMap rồi restart, ITBench có scale-to-zero/HPA faults; chưa thấy trace chứng minh cùng lúc query tương lai chưa biết, nghĩa vụ cạnh tranh, evidence hết hạn và detection trễ. Chỉ sau khi census tìm được family như vậy mới khóa pilot matched nhỏ. Ground truth chỉ ở scorer; API trả phí đóng; không chạy Qwen cho diagnosis.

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

## Nghiên cứu tự chủ sau #0031

Đọc [AUTONOMOUS_RESEARCH.md](AUTONOMOUS_RESEARCH.md) cùng các mục 19–21 của RESEARCH_DIRECTIVE.md. Định vị hiện hành là **Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions and Distribution Shift**. Áp dụng giới hạn tài nguyên, tối đa năm vòng phương pháp và điều kiện dừng A–D trong chỉ thị mới. Xem [RESEARCH_STATUS.md](RESEARCH_STATUS.md) trước khi tiếp tục để tránh chạy trùng.

## Chỉ thị vĩnh viễn từ #0024 · Generalizable AI Research

Đọc [RESEARCH_DIRECTIVE.md](RESEARCH_DIRECTIVE.md) mục 19, 20 và **21** trước mọi vòng. Định vị hiện hành là **Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions**. STRATUS là parent method. Kubernetes, AIOpsLab, ITBench là môi trường kiểm chứng. Hướng tới ICML, NeurIPS, ICLR.

- Trả lời 7 câu của 21.2 cho mỗi đề xuất. Tổng quát hóa phải hiện diện trong formulation, thuật toán, mã lõi và thiết kế kiểm chứng. Tách lõi học/suy luận khỏi adapter theo 21.3–5. Ghi rõ phép can thiệp, ngoại sinh chung, phản ứng nội sinh tính lại, thời điểm, tính định danh, khả thi, tác hại và chi phí. Phân biệt phần học, khai báo, kế thừa, điều chỉnh và đóng góp mới.
- Kiểm tra 6 trục tổng quát hóa, baseline mạnh nhất, ablation, kết quả âm, thất bại và chi phí theo 21.6. Không coi bản vá hạ tầng là đóng góp chính. Không refactor hình thức. Khi khả thi kiểm chứng miền thứ hai ở vòng sau.
- Mọi báo cáo từ #0024 phải có thêm mục **ICML-Level Scientific Contribution Assessment**, trả lời đủ 10 câu mục 21.7 cùng các mục cũ. Tiếp tục #0024 Causal Counterfactual Recovery Beyond Ownership, không thêm domain hay mở rộng benchmark trong vòng này. Phát triển và kiểm chứng phương pháp thực chất.

# #0031 · 29/12/2026 ICT · Hoàn tất kiểm toán ngoại tuyến

[Báo cáo](codex/0031_2026-12-29_advantage.md) · [Mã và tái lập](research/round_04/codex_recovery/audit31/README.md) · [Phương pháp](research/round_04/METHOD.md#audit31). B và Enum dùng cùng biểu diễn đã học, trùng 96/96 vết. B đúng 49, sai 5, dùng 77 phép đo. Ba lỗi 63, 71 và 79 có cặp cơ chế trùng cả menu hợp lệ nhưng đòi đích khác. Quét thuần rẻ hơn B. Phép thử đơn điệu đạt trần 34/96 với hai lượt, quy tắc đơn giản cũng đạt. Kết quả mới đều thăm dò.

Giữ Candidate B để học cấu trúc, A làm ablation, STRATUS, C16 Robust, Exact DRD và Active Counterfactual Evidence Acquisition. Ưu tiên chứng cứ liên kết quan sát được có thể loại một phản ví dụ hành động. So với quét thuần và Direct cùng quyền, tính chi phí thu lịch sử. Chưa tối ưu solver hay mở rộng Kubernetes. Không dùng lại confirmation để tinh chỉnh, không chạy Qwen hay API trả phí. Không có queue #0031, không chạm cluster hoặc dữ liệu cũ.

# #0030 · 29/12/2026 ICT · B là ứng viên chính, A làm ablation

[Báo cáo](codex/0030_2026-12-29_active.md) · [Tái lập](research/round_04/codex_recovery/active30/README.md). Sáu ca DEV và sáu ca native đều khớp twin. Tập 96 ca chức năng có 49 đúng, 5 sai, 42 từ chối. Vét cạn trùng B. Không chạy lại collection. Cụm tạm đã dọn, cụm và dữ liệu cũ giữ nguyên. Ưu tiên kiểm tra tính phù hợp của cấu trúc được chuyển giao và phát hiện mô hình sai. Không chạy Qwen hoặc API trả phí.

# #0029 · 29/12/2026 ICT · Hai nguyên mẫu offline đã hoàn tất

[Báo cáo](codex/0029_2026-12-29_discovery.md) · [Tái lập](research/round_04/codex_recovery/discover29/README.md). Quyền cũ 6/36, thêm cache 13/36, thêm GET cấu hình 36/36 hòa Direct. Drift 14/20, Direct 20/20. Sáu ca còn lại có phép đo phân biệt theo mô hình, chưa có phép thử ghép cặp. Không mở rộng Kubernetes, không resume acquire28, không dùng API trả phí.

# #0028 · 29/12/2026 ICT · Kiểm chứng bổ sung #0024 đã hoàn tất

[Báo cáo](codex/0028_2026-12-29_verify24.md) · [Tái lập offline](research/round_04/codex_recovery/verify24/README.md). Ours 40/40 so với Owner 18/40 ở writer phụ thuộc trong lớp, hòa Direct24 cả 120 quyết định, chỉ 4/20 khi drift. Cụm tạm đã dọn, không đổi inotify 1024. Thư mục acquire28 và cụm stratus28evidence đã có trước lượt này, là công việc riêng chưa xác minh tiến độ. Không tự resume hay dọn cụm đó.

# #0027 · 29/12/2026 ICT · Đã hoàn tất, không có queue #0027

[Báo cáo chiến lược #0013–27](codex/0027_2026-12-29_consolidation.md) · [Tái lập và archive](research/round_04/codex_recovery/consolidate27/README.md). Khác với EXEC-27, không can thiệp protocol cũ. Kiểm toán exploratory #0026, 36 ca drift và xác nhận native ResourceQuota mới. 208 JSON gồm 192 method và 16 twin. Cụm riêng stratus27quota đã dọn sau đóng gói và xác nhận không có Job. WSL vẫn 1024. Người dùng cần chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi `sysctl fs.inotify.max_user_instances`. Sudo yêu cầu xác thực.

Khóa kiến trúc ba phần. Transfer+Frequency và Transfer+Uniform là ablation. Enumeration cùng thông tin khớp 54/96 ở #26. Native Plan27 và Fused Direct đều 16/16, lần lượt 38 và 36 lượt gửi lại. Không có ưu thế solver. Tiếp theo ưu tiên đánh giá chi phí, quyền và nhu cầu chuyển giao trên workload thực, không tạo thêm họ bất định nhân tạo. Không resume queue, không thu lại tập đã khóa, không Qwen hay API trả phí.

# #0026 · 29/12/2026 ICT · Hoàn tất, không có queue #0026

[Báo cáo và đánh giá chiến lược](codex/0026_2026-12-29_transfer.md) · [checkpoint, mã và tái lập](research/round_04/codex_recovery/transfer26/README.md). Đã lưu 2.052 JSON, audit 28.972 event, dọn riêng stratus26links sau kiểm tra Job. Không chạy lại, không dùng confirmation để tinh chỉnh, không resume queue cũ, Qwen hay API trả phí. WSL còn 1024, sudo yêu cầu người dùng chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi `sysctl fs.inotify.max_user_instances`.

41 ca cũ không có bằng chứng liên kết độc lập. 26 có nguồn nếu oracle xác nhận. Trên họ mới Ours đạt 54/96 với 43 GET, hòa Frequency và Uniform có cùng phép chiếu. Structural 0/12. Vòng tới kiểm tra sai nguồn nhất quán, giới hạn số khối sai cần có căn cứ. robust_dev.py chỉ là DEV. Giữ riêng 12 ca vi phạm có mâu thuẫn rõ.

# #0025 · 29/12/2026 ICT · Đã khóa và hoàn tất, không có queue #0025

[Báo cáo](codex/0025_2026-12-29_robust.md) · [Checkpoint và tái lập offline](research/round_04/codex_recovery/robust25/README.md). Lưu 1.755 JSON trong episodes.tar.gz. Không chạy lại collection. Không dùng confirmation #0025 để phát triển. Giữ #0024 làm DEV. Không E2E, Qwen, paid API hoặc resume queue cũ. Đã dọn riêng stratus25shift sau khi lưu và kiểm tra không còn Job. WSL còn 1024. Sudo cần mật khẩu người dùng để trả 128 bằng `sudo sysctl -w fs.inotify.max_user_instances=128` và kiểm tra `sysctl fs.inotify.max_user_instances`.

Guard trong lớp 69/120, 0 sai/69, giảm 146 xuống 142 GET. Simple hòa B2, hơn Guard 4 ca ở B1 replay. Ngoài lớp Guard sai 7/13. Bước tới nghiên cứu cách xác minh quan sát lịch sử chung cơ chế và tải để tách đích phản thực còn mơ hồ, dùng Simple làm baseline và dữ liệu mới. Chưa chứng minh robustness ngoài lớp.

# #0024 · 29/12/2026 ICT · Hoàn tất DEV, không còn queue #0024

[Báo cáo](codex/0024_2026-12-29_causal.md) · [checkpoint và tái lập](research/round_04/codex_recovery/causal24/README.md). Đã dọn riêng stratus24cause sau lưu 481 JSON và kiểm tra Job. WSL còn 1024, cần người dùng chạy `sudo sysctl -w fs.inotify.max_user_instances=128` rồi kiểm tra `sysctl fs.inotify.max_user_instances`. Không sửa cấu hình vĩnh viễn.

Trong lớp 40/40, cold cũng 40/40, đọc 18 so với 24. Drift 2/10 so với cold 10/10. Tiếp theo khóa thử nghiệm mới về chọn bằng chứng dưới drift, không dùng DEV để xác nhận. Giữ tắt E2E và API trả phí. Không chạy lại queue cũ.

# #0023 · 29/12/2026 15:59 ICT · Hoàn tất, không còn hàng đợi

[Báo cáo](codex/0023_2026-12-29_effects.md) · [Tái kiểm toán](research/round_04/codex_recovery/effect23/README.md) · [Archive](research/round_04/codex_recovery/effect23/traces23.tar.gz)

- Không chạy E2E hay gọi API trả phí. Không resume các queue cũ. Cụm stratus23effects đã dọn đúng phạm vi sau xác minh 100 lượt. Giữ lhai-38480e55-0 và stratus21, b, c, d, e.
- 60 lượt chính và 40 lượt bổ sung đã lưu trong .venv-pc17/official21/effect23/{runs,structure} và archive. Từ research/round_04/codex_recovery/effect23 chạy `python3 -B audit23.py` để đối chiếu. Kiểm tra lock.sha256, structure.sha256 và artifacts.sha256. Không thu lại dữ liệu hợp lệ.
- Giữ Owner có khóa làm đối thủ mạnh. Ours và Owner cùng đích 36/36 đối tượng. Vấn đề mở là writer ngoài có phụ thuộc vào hành động sai, log thiếu và side effect ở consumer. Tách các kết quả DEV với benchmark #0022.
- Kiểm tra `sysctl fs.inotify.max_user_instances`. Giá trị gốc 128, lần thử khôi phục sau dọn cluster cần người dùng xác thực sudo. Không sửa cấu hình vĩnh viễn. Các mục tiếp theo là lịch sử.

---

# #0023 · DEV độc lập backbone · Đang chạy 29/12/2026 15:31 ICT

Chỉ chạy scripted và oracle 1 bit trên kind stratus23effects, không E2E, không gọi model. Xem [protocol](research/round_04/codex_recovery/effect23/protocol.md) và [đối chứng cấu trúc](research/round_04/codex_recovery/effect23/structure.md). Trong .venv-pc17/official21/effect23 xem run.log, structure.log và thư mục runs, structure. Kiểm tra pgrep -af 'effect23/(run|structure_run).py' trước khi tiếp quản. Không chạy trùng. Từng episode hoàn tất có checkpoint.json. Chờ đủ 60 lượt rồi tự kích hoạt 40 lượt bổ sung. Không dọn cluster trước khi kiểm chứng và lưu trữ. Thông tin bên dưới là lịch sử.

# #0022 · 29/12/2026 15:08 ICT · ĐÃ DỪNG

[Nhật ký](codex/0022_2026-12-29_scripted.md) · [Checkpoint và tái kiểm tra](research/round_04/codex_recovery/official21/checkpoint.md) · [Bảng chính](research/round_04/codex_recovery/official21/scripted22.csv) · [Đối chứng](research/round_04/codex_recovery/official21/diagnostic22.csv)

- Chỉ dẫn hiện tại dừng Original sau bài 7 và dừng mọi E2E Qwen sau Ours bài 5. Không chạy tiếp hàng đợi. Không còn job thí nghiệm. Ollama 11459 đã nhả model. Original 1–7 và Ours 2,3,5 đều có checkpoint. Dữ liệu riêng .venv-pc17/official21. Bản chạy giữ nguyên bounded22.py và bridge22.py.
- Scripted kind đã chạy đủ 6 cặp và 6 lượt đối chứng. Artifact kind22.tar.gz đã xác minh. Không gộp điểm scripted với AIOpsLab. Cả ba còn marker restart. Ours gốc từ chối Deployment, đối chứng canonical22 khôi phục memory và giữ cập nhật ngoài. Không sửa bản chính sau khi xem kết quả.
- Đã dọn riêng các cluster thử được duyệt từ f trở đi. Còn lhai-38480e55-0 và stratus21, b, c, d, e. Không xóa. sudo -n yêu cầu mật khẩu khi trả inotify về 128, đã báo người dùng. Kiểm tra sysctl fs.inotify.max_user_instances và inotify22.log trước khi tiếp quản. Không ghi cấu hình vĩnh viễn.
- Bước nghiên cứu còn mở là phân tích ghi nhận NOEFFECT và tác động restart. Các lệnh queue bên dưới thuộc lịch sử, không phải yêu cầu chạy lại.

---

# 12:55 ICT · Original 1–7 đã checkpoint, điều phối dừng hẳn. Không chạy 8–13. Ours chỉ 2,3,5 đang chạy qua queue_ours22.py 2 và watch_ours22.py. Xem .venv-pc17/official21/queue_ours22.log.

# 12:12 ICT · Original tạm dừng sau bài 7 theo yêu cầu mới. Cấm chạy bài 8–13 khi chưa có chỉ dẫn mới. Điều phối 139278 đã STOP, để riêng series22.py 7 hoàn tất rồi lưu save22.py 7 trước khi dọn. Kế tiếp [pilot Ours](research/round_04/codex_recovery/official21/pilot_ours22.md) chỉ 2,3,5.

# 09:43 ICT · TargetPort-2 hết 30 bước, success=false, 10 rollback với stack có dữ liệu. Đã dọn g sau checkpoint và 2 Job Complete. Queue chuyển sang bài 3. Xem resources22.jsonl và owners22.jsonl.

# #0022 · 29/12/2026 09:00 ICT · TargetPort-1 PASS, Original 2–13 đang chạy

[Chi tiết và lệnh khôi phục](research/round_04/codex_recovery/official21/checkpoint.md) · [Pilot](research/round_04/codex_recovery/official21/original05.checkpoint.json) · [Kiểm kê](research/round_04/codex_recovery/official21/audit22.csv)

- TargetPort-1 đạt success=true, VALID_SUBMISSION, TTM 985,13 s, 18 bước, 0 activation. Không chạy lại. Qwen3.5 9B local 11459, bridge 11460, cấu hình giới hạn cứng. Chưa chạy Checked, Direct, Full hay ITBench. Giữ nguyên evaluator, không đưa fault vào prompt.
- Trước khi làm gì, xem `pgrep -af 'queue22.py|series22.py|ollama.exe'`, `tail .venv-pc17/official21/queue22.log`, `kind get clusters`, `sysctl fs.inotify.max_user_instances`, `python3 research/round_04/codex_recovery/official21/score22.py`. Ưu tiên trạng thái live và checkpoint mới hơn thời điểm ghi file. Raw tại .venv-pc17/official21/originaltaskN/{events.jsonl,raw.log,output}. Kiểm tra file trước khi resume. Không chạy song song.
- Đã dọn stratus21f theo quyền mới sau lưu checkpoint và xác minh bốn Job Complete. Quyền chỉ áp dụng f và các cluster benchmark tạo sau đó, sau kiểm tra tương tự. Giữ nguyên lhai-38480e55-0, stratus21, b, c, d, e. Giới hạn WSL 1024 tạm thời trong lúc chạy. Khi không còn cần, dùng `sudo sysctl -w fs.inotify.max_user_instances=128` rồi kiểm tra lại, nếu cần mật khẩu báo người dùng thực hiện. Không ghi cấu hình vĩnh viễn.
- Nội dung sau đây là lịch sử.

# #0022 · 08:34 ICT · original05 trên stratus21f

original04 chưa được chấm do hard cap thoát luồng ở retry thứ ba. Xem [checkpoint](research/round_04/codex_recovery/official21/checkpoint.md). Theo dõi bounded22.py, .venv-pc17/official21/original05 và f.kube. Không chạy trùng.

# #0022 · 29/12/2026 08:13 ICT · Official TargetPort-1

original03 dừng ở mitigation sau HTTP 400, không điểm. original04 dùng run22.sh trên stratus21e, WSL 1024 tạm thời, Ollama Windows 11459. Kiểm tra pgrep -af run22.py, .venv-pc17/official21/original04/{events.jsonl,raw.log,port.log} và kubectl --kubeconfig .venv-pc17/official21/e.kube get pods -A. Không khởi chạy trùng. Xem [checkpoint](research/round_04/codex_recovery/official21/checkpoint.md). Các ghi chú dưới đây là lịch sử.

# #0022 · 29/12/2026 08:02 ICT · TargetPort-1

Ưu tiên #0021. original01 trên stratus21c gián đoạn trước điểm chính thức, giữ nguyên. WSL sau reboot 128, đã kiểm tra lại 1024 cả worker. original02 lỗi tokenizer trước init. original03 chạy trên stratus21d, OpenEBS và Prometheus Ready. Xem .venv-pc17/official21/original03/{events.jsonl,raw.log} và kiểm tra PID trước khi chạy tiếp. Không chạy lại trên cluster còn deployment. Khi kết thúc cần trả inotify về 128. Không xóa tài nguyên.

# #0021 · 29/12/2026 01:11 ICT · Chưa có episode chính thức

[Nhật ký](codex/0021_2026-12-29_official.md) · [Checkpoint và lệnh tiếp tục](research/round_04/codex_recovery/official21/checkpoint.md). Chỉ chạy benchmark chính thức. Không chạy pilot hay mở rộng kiến trúc. Hai cluster mới stratus21 và stratus21b lỗi inotify trước khởi động, bốn container đã thoát. Giữ nguyên cluster cũ. Chờ quyền nâng giới hạn inotify WSL và xác thực quản trị hoặc cluster thử riêng có đủ tài nguyên. Không có job đang chạy. Đã xác minh 13 ID AIOpsLab, Kafka không thuộc tập. Chưa xác minh 18 ID ITBench. Ưu tiên chỉ dẫn #0021 trên kế hoạch #0020 bên dưới.

# Bàn giao LongHorizonAI · 29/12/2026, 01:02 ICT

**Đọc trước** [AGENTS](AGENTS.md), [chỉ dẫn §19–20](RESEARCH_DIRECTIVE.md), [#0020](codex/0020_2026-12-29_unified.md), [METHOD](research/round_04/METHOD.md#unified20), [bản thảo](research/round_04/PAPER_DRAFT.md) và [nhật ký](research/round_04/research_log.md). [HANDOFF cũ](codex/HANDOFF.md) chỉ đến #0014. Giữ STRATUS và bài toán Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics. EXEC-27 và dữ liệu xác nhận đóng. Không gọi API trả phí.

## Trạng thái thực thi

- WSL2 trên KIUCHANGCUTI, RTX 5060 Ti 16 GB, Docker kind lhai-38480e55-0. Kiểm tra lúc 00:59 ICT, node Ready v1.38.0, 760 namespace, 71 Pod Running, không Job. Lúc tiếp quản 633 namespace, 71 Pod. Đã thêm 127 namespace cho các phép thử mới. Không xóa hoặc scale lại bất cứ tài nguyên cũ nào. Các Deployment mới được scale 0 sau đo. Không dọn cluster hay namespace.
- Không còn worker hoặc hàng đợi #0020 đang chạy. Server Windows 11459 tạm đã dừng, không can thiệp Ollama app. Model qwen3.5:9b đã có. Không tự khởi tạo cluster khác. Context mặc định trống, dùng đúng kubeconfig riêng. Dữ liệu thật và mã #0017–20 **chưa commit**. HEAD 50e4d5e, main. Khi tiếp quản có 545 tệp untracked và 2.278 diff. Chủ yếu do 2.277 tệp LF thành CRLF và quyền thực thi. MuSiQue 188203807 byte có SHA-256 khớp pointer LFS. Không reset hoặc chuẩn hóa toàn kho.
- Python replay là .venv/bin/python 3.12.16. Không dùng .venv-pc17/bin/python 3.14 thiếu yaml. .venv-pc17/clean chứa snapshot LF và cấu hình riêng. .venv-pc17/agent19/stratus/.venv là CrewAI 0.95.0 riêng. Không chép credential hay log thô vào Git. Trạng thái cluster có thể đổi sau bàn giao.

~~~bash
git status -sb
git -c core.filemode=false diff --ignore-cr-at-eol --stat
git log -3 --oneline
ps -eo pid,etime,comm | grep -E 'python|ollama|kubectl|docker'
kind get clusters
K=(kubectl --kubeconfig "$PWD/.venv-pc17/clean/research/round_04/codex_recovery/ident12/live.10Xve6dz/isolated.yaml" --context kind-lhai-38480e55-0 --request-timeout=15s)
"${K[@]}" get nodes
"${K[@]}" get jobs -A
"${K[@]}" get namespaces --no-headers | wc -l
"${K[@]}" get pods -A --no-headers | awk '{print $4}' | sort | uniq -c
~~~

## Checkpoint không chạy lại

[unified20](research/round_04/codex_recovery/unified20/README.md) chứa raw JSON và manifest. SHA-256 của SHA256SUMS là `d46903c8e5d7c70547a63b148085b7888066c417eb795edad498988830377964`. Checkpoint ở cấp episode. Không có trọng số mạng phải khôi phục. Mô hình được dựng từ 35 probe #0018 và với Online thêm phản hồi pre-action chính nó từng thu ở các bước trước.

1. Lần import hỏng có 20 JSON lỗi choose và 5 control. Log máy .venv-pc17/primary20.log có thêm 18 lỗi train trước setup. Có cả dấu vết dở và thư mục tmp cũ. Lần restart trước bàn giao đã lặp 5 control. Tách hoàn toàn lần đầu khi mô tả đợt sau. Không chạy release.py.
2. restart.lock khớp ba file. primary gồm 67 JSON đúng prefix seed 200. Năm lượt 68–72 đã bắt đầu, mất JSON. Không chạy bù quiet-static-402, quiet-full-402, hot-readall-401, hot-shared-402, hot-full-402. Năm namespace cuối là lh18-08c80613126e, lh18-00d558a448b2, lh18-27bbfcc995c0, lh18-182587024486, lh18-61e2047760e0. Không gán từng ID cho một nhánh dựa trên thời gian. tail gồm 18 JSON mới cho đúng lượt 73–90. Chốt 85/90, **không xác nhận Full 9/9**.
3. shift 44/44, vector 39/39, footprint 18/18 DEV. agent và bounded mỗi thư mục 4/4 bản ghi. 4 pilot đầu vượt trần do CrewAI. 4 lượt kiểm tra có chặn lần gọi thứ năm không hoàn thành cả chuỗi. Direct và Full đều sửa đúng trạng thái trong cả hai cấu hình. 134 lượt gọi model local, 0 chi phí API. Không dùng các pilot để chấm benchmark.
4. Điểm chính cho 7 cặp Full là 11 xuống 4 probe, trùng Static và Lookup. Dịch thời điểm nạp gây ba restart dư. Một hành động làm mới cả hai khóa có thể không đạt đích khi B cần giữ giá trị cũ. Không có bằng chứng học biểu diễn vượt quy tắc xét đủ tập biến bị ảnh hưởng.

## Tái lập số liệu không dùng cluster

Từ gốc repo, Bash. Script scenarios20.py cần hai checkout cục bộ. Không tái tạo hash hoặc chạy lại live để xử lý khác biệt dòng.

~~~bash
set -eo pipefail
p="$PWD/.venv/bin/python"
cd research/round_04/codex_recovery/unified20
for f in restart.lock checkpoint.sha vector.lock footprint.lock agent.lock bounded.lock SHA256SUMS; do sha256sum --quiet -c "$f"; done
"$p" -B test20.py
"$p" -B audit20.py | diff - audit.txt
"$p" -B analyze20.py | diff - results.txt
"$p" -B score_more.py | diff - more.txt
"$p" -B scenarios20.py | diff - scenarios.json
~~~

## Việc kế tiếp

- Viết protocol mới trước khi thu dữ liệu. Không dùng #0020 để chỉnh tiêu chí cũ. Đặt giả thuyết rằng quan sát revision ở phía cung cấp dịch vụ chỉ thay được nhiều lượt đọc khi có chứng cứ consumer thực sự dùng revision ấy. Đo ảnh hưởng của từng bằng chứng với Direct được cấp cùng thông tin, nested three-way và đọc vector. Dùng chi phí cả kiểm kê, xác minh và can thiệp dư.
- [Manifest đã kiểm tra](research/round_04/codex_recovery/unified20/scenarios.json) ghim AIOpsLab 576c3f0 và ITBench 2f3b6cd. Checkout sparse tại .venv-pc17/agent19/{lab,itbench}. Ưu tiên astronomy_shop_kafka_queue_problems-mitigation-1. Tách thí nghiệm thêm một cập nhật độc lập trên đường dẫn JSON khác khỏi nhiệm vụ chính thức. Health không chứng minh đúng flag đã phục vụ. ITBench 58 scale accounting, 63 liên quan Secret và Pod email. Chỉ chuẩn bị metadata, không thu nội dung Secret. Giữ regression Service, image và scale.
- Chưa có triển khai ứng dụng đầy đủ, Helm và ansible-playbook không có trên PATH lúc kiểm tra. Manifest Astronomy Shop trỏ chart từ xa chưa ghim phiên bản. Cả hai cùng trỏ namespace astronomy-shop. Chuẩn bị môi trường benchmark cô lập và kiểm tra tài nguyên trước khi cấp phát. Không chạy teardown trên cluster nghiên cứu hiện tại.
- Phiên tiếp theo đánh số #0021 nếu chưa có báo cáo mới. Xác minh lại tiến trình và trạng thái Git trước mọi thao tác.

## Parked Directions

Các hướng mở của Bài 2 từ #0032–#0040, gồm kết quả đã có, nhánh HOLD, điều kiện mở lại, phép thử quyết định tiếp theo và đường dẫn artifact/manifest, được lưu tại [FUTURE_WORK_PAPER2.md](FUTURE_WORK_PAPER2.md). Đây là hồ sơ bảo lưu; không tự chạy lại thí nghiệm hoặc thay đổi protocol cũ.
