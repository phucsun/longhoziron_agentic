# Bài 2 — hướng mở và điều kiện tiếp tục (#0032–#0040)

**Trạng thái:** hồ sơ bảo lưu hướng nghiên cứu, không phải kết quả mới hay thay đổi protocol. Giữ bài toán Counterfactual Recovery for Long-Horizon AI Agents, STRATUS là parent method, và các kết quả đã khóa. Phần phát triển #0032–#0040 cho thấy giá trị khoa học hiện tại nằm ở phân tích tính đủ của bằng chứng, thời điểm thông tin mất đi và giới hạn nhận dạng hành động; chưa chứng minh được lợi thế ổn định của học biểu diễn hoặc policy chọn quan sát so với quy tắc đơn giản.

**Định hướng giấy tờ #0040:** Strategy C — theory-first, method-lean. Chỉ nâng learning thành đóng góp trung tâm nếu có workload tự nhiên và phép so sánh matched chứng minh lợi ích ở cùng dữ liệu, quyền quan sát, budget, risk và chi phí. Đây là lựa chọn chiến lược, không phải tuyên bố đã có đóng góp mới đủ chuẩn ICML.

## Kết quả chính từ #0032–#0040

| Vòng | Câu hỏi / kết quả đã ghi nhận | Diễn giải và giới hạn |
|---|---|---|
| #0032 | CNP đạt 74/120; biến thể chỉ dịch tọa độ đạt 96/120 và trùng nearest-neighbor từng ca; B-MAP 101/120; affine được cấp đúng họ 105/120. | Không có lợi thế dự báo của CNP. Affine là đối chứng có tri thức họ hàm đặc quyền, không phải bằng chứng learner thắng baseline công bằng. Xem [báo cáo #0032](codex/0032_2026-12-30_learning.md). |
| #0033 | Masked conditional recovery đạt 54/120, có 42 Harm; trùng conditional-frequency ở 120/120 và thấp hơn nearest 96/120. | Masking không tạo thông tin chuyển giao mới trong panel; không được diễn giải là lợi ích học. [#0033](codex/0033_2026-12-30_learning.md). |
| #0034 | EM không xác định ở 12/120 context; fallback đều đạt 85/120, Harm 21; uniform từ đầu đạt 101/120. Có nghiệm cùng likelihood nhưng quyết định khác. | Phân phối mixture chưa được nhận dạng bởi dữ liệu đó. Fallback không sửa được thiếu nhận dạng. [#0034](codex/0034_2026-12-30_learning.md). |
| #0035 | Học hai hệ số đạt 91/120; chỉ học curvature đạt 103/120; fixed shape đạt 106/120. | Học prior không thắng prior cố định. Thiếu đa dạng history và một số quyết định sai tập trung ở fold giữ lại luật hằng. Chưa tách được hoàn toàn thiếu coverage khỏi sai lệch shape. [#0035](codex/0035_2026-12-30_learning.md). |
| #0036 | Robust posterior action-mass đạt 99/120, Harm 9; fixed đạt 106/120, Harm 0. Ở 90 quyết định, robust, fixed và B-MAP đều có 4 lỗi; đã dừng theo điều kiện D sau năm vòng. | Bất định và selective risk được đo rõ hơn nhưng chưa cho learner ưu thế. Các cận phụ thuộc support/prior giả định; không phải bảo đảm distribution-free. `valid5` là bảng đã hiệu chỉnh; `results5` giữ làm provenance vì phép đếm Harm/error ban đầu sai. [#0036](codex/0036_2026-12-30_learning.md). |
| #0037 | Trên panel 120, window đạt trần thực nghiệm 106, lịch sử 107, meter 118; oracle 120. Trong native quota, fixed 16/32, curvature 20/32 nhưng Harm 1. Bổ sung n và admission evidence tăng khả năng nhận dạng; GET `used` đồng bộ đạt 32/32 trong interface được cấp. | Lợi ích chủ yếu đến từ thông tin quan sát được và interface, chưa phải learned representation. Kết quả quota là số yêu cầu cần bù, không phải khôi phục danh tính object hoặc benchmark agent. Một số cặp vẫn không phân biệt được bằng meter. [#0037](codex/0037_2026-12-30_information.md). |
| #0038 | Pilot native: lưu GET trước write cùng receipt bảo toàn bằng chứng đủ cho 12/12; chỉ passive/full log sau đó đạt 8/12. Fixed-first và learned selector đều 12/12 trong test một GET. | Bằng chứng có thể mất trước khi phát hiện lỗi là vấn đề thực; chọn quan sát bằng học chưa hơn quy tắc cố định. Trường hợp nhỏ, thứ tự/workflow đã biết, và chưa đo Harm sau thực thi hay tần suất tự nhiên. [#0038](codex/0038_2026-12-30_observation.md). |
| #0039 | Với GET trước truy vấn, kế hoạch đúng 36/36 và batch thực thi 9/9. Khi write trước và chỉ một GET, learner 28/36, bằng quy tắc first-unresolved; LIST đạt 36/36. Ở kiểm tra write thật, learner tự xử lý 5/9 batch; LIST cứu 4 batch còn lại. | **28/36 online và 32/36 hindsight không mâu thuẫn:** hindsight biết truy vấn tương lai khi chọn GET, nên được cấp thông tin đặc quyền. LIST đạt 36/36 vì thay đổi interface/ngân sách quan sát. Bộ lưới hai object, chín cấu hình, query đều, một GET không chứng minh prevalence hoặc learner superiority. [#0039](codex/0039_2026-12-30_adaptive.md). |
| #0040 | Đánh giá chiến lược chọn Strategy C theory-first/method-lean. Source check chỉ cho thấy trong pinned AIOpsLab (`576c3f0`) và ITBench (`2f3b6cd`) có một số thành phần liên quan như ConfigMap, restart, HPA/scale; chưa có trace chứng minh đồng thời các điều kiện cần. | Có mặt trong source không chứng minh tần suất tự nhiên. Chưa chạy census trace, benchmark E2E hay thí nghiệm mới. [#0040](codex/0040_2026-12-30_strategic.md), [PAPER_BLUEPRINT.md](PAPER_BLUEPRINT.md). |

### Kết luận có thể giữ

- Snapshot/ownership không đủ trong một số thiết lập có phụ thuộc nhân quả và cập nhật ngoài; kết luận luôn gắn với interface và giả định event/history của panel tương ứng.
- Nhận dạng đúng toàn bộ world model không cần thiết nếu mọi world còn khả dĩ đồng ý về một kế hoạch phục hồi khả thi. Ngược lại, nếu các world tương đương quan sát đưa ra recovery obligations xung đột, cần thêm bằng chứng, chờ/đổi hành động hoặc abstain.
- Thời điểm quan sát quan trọng khi preimage có thể bị ghi đè. Tuy vậy, #0038–39 cho thấy quy tắc cố định, GET bắt buộc hoặc LIST có thể thay thế learner trong các workflow đã thử.
- Kết quả âm về CNP, masking, mixture, curvature, robust weighting và active selection là một phần của hồ sơ, không được xóa hoặc đổi protocol để tạo narrative tích cực.

## Các nhánh đang HOLD

| Nhánh | Lý do HOLD hiện tại | Điều kiện cụ thể để mở lại |
|---|---|---|
| **Học representation / CNP, mixture, curvature, robust prior** | #0032–36 chưa thắng nearest, frequency, uniform/fixed prior hay B-MAP một cách ổn định; dữ liệu ít cửa sổ/cấu trúc và fold có tính phụ thuộc. | Có lịch sử thực đủ đa dạng, đơn vị huấn luyện độc lập và định danh rõ cơ chế chuyển giao; khóa trước split theo workload/cơ chế chưa thấy; learner cải thiện correctness hoặc chi phí tại cùng selective risk/Harm so với fixed, Direct và B-MAP. Phải báo cả điều kiện learner có hại và calibration. |
| **Candidate B / structural mechanism transfer / program induction** | Candidate B Active và exhaustive enumeration tương đương từng quyết định khi cùng grammar, history, evidence, action space và objective (#0031); Direct ở một số panel được cấp họ hàm biết trước. | Audit chứng minh có workload mà grammar không chứa sẵn cấu trúc đích, history là cùng quyền, và transfer giảm số query/compute hoặc tăng generalization so với optimized enumeration và Direct tự nhận dạng; không chỉ hơn privileged/unfair baseline hoặc đổi accuracy tổng hợp. |
| **Active counterfactual evidence acquisition** | #0030 phân biệt được sáu ca DEV bằng probe được chọn, nhưng B+active không hơn enumeration+active; #0038 fixed-first hòa learner; #0039 learner hòa rule và thua LIST. | Census trace tự nhiên tìm thấy nhánh quyết định tương lai chưa biết, các phép đo có chi phí/quyền khác nhau, evidence sắp hết hạn và có recovery action bất đồng; trong paired protocol đã khóa, decision-directed acquisition giảm chi phí tại cùng accuracy/risk hoặc tăng accuracy tại cùng budget so với Direct, fixed-first, LIST/cache, greedy IG/EC² và QBC. |
| **Exact DRD / solver expansion** | Exact DRD là solver kế thừa. #0019 ghi 44 lần gọi nhưng 0 quyết định đổi; nhiều panel có cấu trúc factorized nên Direct đủ. Không có cơ sở tối ưu solver lúc này. | Trace log cho thấy vùng quyết định chồng lấn hoặc phép đo tuần tự thực sự đổi hành động/kế hoạch; ablation cùng thông tin chứng minh DRD giảm chi phí, tăng coverage hoặc làm được recovery mà Direct/factorized enumeration không làm được. Nếu không, giữ Direct ở trường hợp cấu trúc cho phép. |
| **Một unified learned architecture** | “Ghép” module không tự tạo đóng góp. Hiện chưa có learner advantage và chưa chứng minh workload tự nhiên đòi hỏi sensing thích nghi. | Trước hết có natural-workload evidence; tiếp theo một theorem không rút gọn thành DRD/POMDP/robust planning đã có; sau cùng một method nhỏ nhất vượt baseline mạnh trong phép thử matched. Nếu học không cần thiết, paper vẫn có thể là theory-and-analysis/method-lean theo Strategy C, hoặc Strategy B nếu theorem đủ mạnh. |
| **Kubernetes live mở rộng / STRATUS E2E / miền thứ hai** | #0037–39 là pilot hẹp, chưa đại diện workload dài; benchmark chính thức chưa chứng minh có failure mode phù hợp. Source presence chưa phải trace. | Chỉ mở rộng sau census và offline paired replay có delta thuật toán phi tầm thường. Chọn workload/adapter thật, kiểm tra quyền và tài nguyên; tách benchmark chính thức khỏi scenario mở rộng; giữ backbone, prompt, diagnosis, mitigation cố định khi so STRATUS. Domain thứ hai chỉ dùng khi có core API-independent rõ ràng và một câu hỏi khoa học cần xác nhận. |

**Không mở lại chỉ vì** đổi seed trong cùng grammar, thêm episode cùng cơ chế, tăng số module, hoặc thấy một phương pháp được chọn có accuracy tốt hơn trên tập đã dùng để chọn. Mọi kết quả mới phải giữ nguyên kết quả và protocol cũ, đăng ký trước tiêu chí, và báo rõ exploratory/confirmatory.

## Next decisive experiment

Phép thử có giá trị thông tin cao nhất hiện nay là **read-only natural-workload census**, chưa phải chạy thêm benchmark. Tập trung source và trace đã ghim của AIOpsLab/ITBench cùng workflow/controller liên quan; ghi nguồn, commit và phạm vi mỗi quan sát. Với từng workflow/trace candidate, đánh dấu riêng:

1. Future execution/incident query có thật sự chưa biết tại thời điểm phải chọn observation hay không.
2. Có bao nhiêu recovery obligations cạnh tranh; chúng dùng chung hay khác evidence/action/resource.
3. Preimage nào bị overwrite, lúc nào, và có thể khôi phục từ cache, mandatory GET, LIST, audit log, snapshot hay receipt không.
4. Quyền, request/byte/latency cost và expiration/deadline của từng observation.
5. Failure detection delay; external write và endogenous controller/consumer response; cùng field hay disjoint field; consumer fan-out và load time.
6. Feasibility/irreversibility của từng recovery action; legitimate update có thể bị ghi đè không.

Phải tách ba nhãn: **được cài trong source**, **xuất hiện trong trace**, và **tần suất/prevalence**. #0040 mới đạt mức source check cho vài ingredients, chưa có trace census. Ghi rõ các trường không thể xác minh, không suy ra prevalence từ code.

**Gate sau census:**

- Nếu không thấy một family tự nhiên có evidence-expiration và competing recovery decisions mà fixed policy/mandatory reads không giải quyết, dừng nhánh learner trong thiết lập hiện tại. Giữ kết quả âm, hoàn thiện theorem/analysis và viết rõ learning workload chưa được chứng minh.
- Nếu tìm thấy family, khóa một pilot nhỏ trước khi chạy: 6–10 paired traces/episodes (hoặc toàn bộ trace độc lập ít hơn), phân tầng positive và unfavorable cases. Không tạo scenario nhằm làm baseline thất bại. Cùng trace/history, API, quyền, action executor, observation/time budget cho Direct, fixed-first/first-unresolved, LIST/cache khi hợp lệ, greedy IG/EC², QBC nếu phù hợp, decision-directed, Candidate B, và full method. Tách ablation module-không-kích-hoạt khỏi module-kích-hoạt-nhưng-không-đóng-góp.
- Ground truth chỉ vào scorer sau khi quyết định đã được log; không dùng twin labels, simulator state hay tương lai trong pipeline. Khóa hash, split và protocol; giữ benchmark official và added scenarios thành hai báo cáo.
- Chỉ sau offline replay có lợi ích matched thì mới chạy isolated Kubernetes scripted pilot; chỉ sau đó mới cân nhắc STRATUS E2E. Báo recovery correctness, harmful intervention, legitimate-update preservation, coverage/selective risk, downtime, evidence cost, intervention cost, latency và cost-to-equal-risk/accuracy.

Đây là **đề xuất tiếp theo**, chưa chạy trong vòng này. Không gọi API trả phí, không dùng Qwen cho diagnosis, không chạy batch cũ, không đụng EXEC-27.

## Bản đồ artifact và manifest

Các artifact dưới đây là nguồn để audit/reproduce; link manifest không có nghĩa hash đã được kiểm tra lại trong lượt lưu trữ này. Đọc README/protocol/lock trước mọi thao tác. Các hướng dẫn tái lập cũ không phải chỉ thị chạy lại thí nghiệm.

| Nhóm | Báo cáo / nguồn | Artifact, protocol và manifest |
|---|---|---|
| #0032–36: học biểu diễn, ablation, confirmation | [#0032](codex/0032_2026-12-30_learning.md), [#0033](codex/0033_2026-12-30_learning.md), [#0034](codex/0034_2026-12-30_learning.md), [#0035](codex/0035_2026-12-30_learning.md), [#0036](codex/0036_2026-12-30_learning.md) | [README](research/round_04/codex_recovery/learning32/README.md); [manifest](research/round_04/codex_recovery/learning32/manifest.sha256); protocols: [protocol.md](research/round_04/codex_recovery/learning32/protocol.md), [protocol2.md](research/round_04/codex_recovery/learning32/protocol2.md), [protocol3.md](research/round_04/codex_recovery/learning32/protocol3.md), [protocol4.md](research/round_04/codex_recovery/learning32/protocol4.md), [protocol5.md](research/round_04/codex_recovery/learning32/protocol5.md); checkpoint locks: `research/round_04/codex_recovery/learning32/lock1` through `lock5`. Use [valid5](research/round_04/codex_recovery/learning32/valid5) for corrected risk/coverage and [results3valid](research/round_04/codex_recovery/learning32/results3valid) for the defined EM fallback. `results3` and `results5` remain provenance for invalid/incomplete scoring and are not primary results. |
| #0037: information bottleneck, native quota | [#0037](codex/0037_2026-12-30_information.md) | [info37 README](research/round_04/codex_recovery/learning32/info37/README.md); [protocol](research/round_04/codex_recovery/learning32/info37/protocol.md); [manifest](research/round_04/codex_recovery/learning32/info37/manifest.sha256); [lock](research/round_04/codex_recovery/learning32/info37/lock); corrected fold lock `research/round_04/codex_recovery/learning32/info37/fold2.lock`; key files `info37/native.txt`, `info37/model.json`, `info37/cells`, `info37/raw/`, `info37/evidence*`, `info37/followup`. |
| #0038: observation timing / information preservation | [#0038](codex/0038_2026-12-30_observation.md) | [obs38 README](research/round_04/codex_recovery/learning32/obs38/README.md); [protocol](research/round_04/codex_recovery/learning32/obs38/protocol.md); [manifest](research/round_04/codex_recovery/learning32/obs38/manifest.sha256); [primary lock](research/round_04/codex_recovery/learning32/obs38/lock); [shift lock](research/round_04/codex_recovery/learning32/obs38/shift.lock); key files `obs38/results`, `obs38/contrast.txt`, `obs38/baseline.txt`, `obs38/original.txt`, `obs38/raw/`, `obs38/created`, `obs38/shift.md`. Không chạy lại live collector. |
| #0039: adaptive recovery-aware observation | [#0039](codex/0039_2026-12-30_adaptive.md) | [adaptive39 README](research/round_04/codex_recovery/learning32/adaptive39/README.md); [protocol](research/round_04/codex_recovery/learning32/adaptive39/protocol.md); [manifest](research/round_04/codex_recovery/learning32/adaptive39/manifest.sha256); [lock](research/round_04/codex_recovery/learning32/adaptive39/lock); key files `adaptive39/results`, `adaptive39/dev.txt`, `adaptive39/levels.txt`, `adaptive39/model.json`, `adaptive39/training/`, `adaptive39/read/`, `adaptive39/write/`, `adaptive39/replay.txt`, `adaptive39/created`. Do not repeat live collection. |
| #0040: strategic consolidation | [#0040](codex/0040_2026-12-30_strategic.md) | [PAPER_BLUEPRINT.md](PAPER_BLUEPRINT.md); [METHOD.md](research/round_04/METHOD.md); [research log](research/round_04/research_log.md); [RESEARCH_STATUS.md](RESEARCH_STATUS.md); [HANDOVER.md](HANDOVER.md). Pinned source manifest discussed in #0040: [unified20/scenarios.json](research/round_04/codex_recovery/unified20/scenarios.json); AIOpsLab/ITBench commits `576c3f0`/`2f3b6cd` recorded there. |

### Giữ nguyên các giới hạn tái lập

- Không ghi đè output cũ. `r3`/`results3` là output không xác định/không đầy đủ; `r3valid`/`results3valid` là nhánh dùng fallback đã ghi rõ. `results5` sai ở phép đếm threshold/Harm; `valid5` là bảng đã hiệu chỉnh, không đổi prediction.
- #0037 `fold2.lock` là lock cần đọc cho bản sửa import; không sửa lock/protocol đã khóa.
- #0038–39 có dữ liệu thực từ các namespace cô lập. Không chạy lại collector, không cleanup và không thay đổi cluster để tái lập.
- Chỉ thực hiện phép xác minh read-only theo README khi thật sự cần và được chỉ thị; lưu hồ sơ này không yêu cầu xác minh lại checksum hay chạy script.

## Vị trí Paper 2 tại thời điểm lưu hồ sơ

Giữ trong candidate main paper: bài toán recoverability dưới partial observation và concurrent intervention; phân biệt causal responsibility với ownership/provenance; điều kiện nhận dạng state/action/plan; vai trò của evidence timing/expiration; abstention và harm/preservation/cost. Các mệnh đề hiện có đều conditional và cần audit novelty trước khi gọi là theorem mới.

Giữ làm baseline/ablation hoặc appendix: C16, Exact DRD, Candidate A/B, CNP/mixture/curvature/robust posterior, Direct, enumeration, frequency, fixed-first, greedy IG/EC², LIST/cache, Owner, Three-way Diff. Không mặc định module nào phải chạy trên mọi episode.

**Chưa đủ bằng chứng:** learner advantage; prevalence của natural workload; theorem mới khác biệt đủ rõ với DRD/POMDP/active sensing/causal identification; tổng quát hóa cơ chế/workload; benchmark STRATUS agent end-to-end. Đây là các gate mở, không phải kết quả đã đạt.

