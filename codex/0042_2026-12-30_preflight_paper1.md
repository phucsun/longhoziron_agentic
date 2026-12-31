# #0042 · Pre-flight Bài 1 — STRATUS + Write-History–Aware Recovery

30/12/2026 ICT · Audit source, log và trạng thái cluster; không gọi API model, không chạy Qwen, không sửa code, EXEC-27 hay Paper 2.

## 1. Current method and remaining limitations

**NO-GO.** Write-history recovery chưa nằm trong entrypoint STRATUS dùng cho AIOpsLab/ITBench. Entry point gọi `StratusAgent_AIOpsLab` hoặc `StratusAgent_ITBench` ([main.py](../research/round_04/supporting/stratus/src/src/stratus/main.py#L58)); `crew.py` vẫn đưa `NL2KubectlCustomTool` và `RollbackTool(ActionStack)` vào luồng chuẩn ([crew.py](../research/round_04/supporting/stratus/src/src/stratus/crew.py#L245)). Không thấy `Journal`, `Keyed` hoặc `compile_patch` được gọi từ các module này.

## 2. Root-cause analysis

Nhánh #0023 nằm ở runner riêng: relay lọc Kubernetes Audit Log trong `effect23/run.py`; `effect23/agent.py` nhận sự kiện/trigger qua stdin, dựng plan, thêm UID/resourceVersion JSON Patch test, ghi rồi GET kiểm hậu điều kiện. OpenAPI list-map keying ở `keyed.py` và `structure_agent.py`, không phải cùng đường chạy với `agent.py` mặc định. Xem [protocol #0023](../research/round_04/codex_recovery/effect23/protocol.md) và [README #0023](../research/round_04/codex_recovery/effect23/README.md).

## 3. Proposed architectural improvement

Không đề xuất hay cài kiến trúc mới trong lượt này. Cần nối implementation hiện có vào dispatch recovery của STRATUS, giữ nhánh Original và Ours trong cùng runner.

## 4. Why the improvement should work

Chỉ một integration test chung mới kiểm tra được rằng cùng prompt, diagnosis, action tools và quyền Kubernetes dẫn đến khác biệt do recovery. #0023 không gọi LLM: argv được cấp bằng script và hàm dịch NL bị stub. Nó chứng minh component path, không chứng minh fairness end-to-end.

## 5. Mathematical formulation and algorithm

Không đổi formulation. Static code xác nhận nhánh standalone có history journal, schema-keying ở biến thể phụ, UID/RV guard và readback. Không có bằng chứng các bước này được thực thi trong STRATUS `main`.

## 6. Experimental evidence

- `kind get clusters` read-only liệt kê cụm; `stratus28evidence-control-plane` báo `Ready`, Kubernetes v1.32.2 khi dùng kubeconfig tạm. Kubeconfig mặc định không có current context; kubeconfig tạm đã xóa sau lần GET chỉ đọc.
- **Smoke mới không chạy.** Chưa có mock LLM route trong entrypoint đang kiểm; Ours không tích hợp vào đó. Runner #0023 yêu cầu context/cluster `stratus23effects`, không phải cluster hiện có. Không chạy `test_agent.sh`: nhánh setup mặc định gọi `kind delete cluster --name kind` ([script](../research/round_04/supporting/stratus/src/test_agent.sh#L58)). Vì vậy không có kết quả mới về parsing, namespace, RBAC hay timeout cho AIOpsLab/ITBench.
- Log cũ đã ghi HTTP 400 và lỗi chờ semaphore ở Original pilot; #0021 cũng cảnh báo CrewAI 0.95 có thể vượt `max_iter` khi parser lỗi. Đây là lỗi lịch sử, không phải smoke mới.
- #0022 là tiền lệ E2E local-model, không phải cặp fair: Original và Ours chạy trên các episode được chọn theo thứ tự khác; ba task 2/3/5 cùng thất bại. Không khẳng định recovery policy gây ra task outcome. [Báo cáo #0022](0022_2026-12-29_scripted.md).

## 7. Comparison with previous versions

#0023 đã kiểm component-level Audit relay, history, CAS và readback trên kind; #0022 có official Original pilot nhưng chưa có Ours cùng điều kiện end-to-end. Bước pre-flight hiện xác nhận khoảng trống integration, không phủ nhận component results.

## 8. What has been retained, modified and removed

Không sửa artifact, code, config, cluster resource, EXEC-27 hay Paper 2. Chỉ ghi báo cáo này và thêm mục vào nhật ký Codex.

## 9. Remaining scientific challenges

Guardrail hiện có: AIOpsLab gọi orchestrator với `max_steps=30`; Crew agents có `max_iter=20`/`25`; outer validation retry mặc định tối đa 10. Đây không phải global token/spend limit. ITBench `getAlert()` có `while True` polling không có deadline; không có timeout tối đa cho episode. Log cuối ghi usage aggregate, không lưu đầy đủ input/output và token cho từng request. Chưa có hard cap tổng chi phí.

Reprice các token counts đã lưu của 10 episode Qwen cũ tại đơn giá tham chiếu [GPT-4o](https://developers.openai.com/api/docs/models/gpt-4o?site_locale=en) **$2.50/M input, $10/M output**: khoảng $0.67–$4.25/episode, trung bình $3.25. Trang model đánh dấu GPT-4o deprecated. Đây chỉ là proxy token-for-token; không phải dự báo chắc chắn cho GPT-4o. Pilot 2–3 episode/arm (4–6 tổng): khoảng **$2.68–$25.52** theo min/max lịch sử, **$13.01–$19.52** theo trung bình. Nếu chạy 13 AIOpsLab + 18 task ITBench được bài STRATUS báo cáo, một lượt mỗi task × 2 nhánh = 62 episode: khoảng **$41.53–$263.72**, trung bình **$201.72**. Danh sách 18 task ITBench chưa được xác minh tại checkpoint #0021; số này là giả định. Không mức nào là trần vì runner chưa có spend cap.

## 10. Next concrete method-development iteration

Ba việc bắt buộc trước khi mua API:

1. Nối recovery Ours vào entrypoint STRATUS và tạo switch Original/Ours dùng cùng prompt, diagnosis, tools, cluster permissions và workload.
2. Có mock LLM/deterministic smoke path; chạy 1–2 scenario trên cluster isolated với namespace riêng và kiểm đủ event → plan → UID/RV guarded write → readback. Không chạy script có thể xóa cluster mặc định.
3. Đặt hard cap cấp episode cho wall-time/tool steps/retries/tokens/USD, chặn `getAlert()` vô hạn và ghi per-request input/output/token/cost để audit.

## Core Methodological Contribution

Không có đóng góp thuật toán mới ở vòng này. Phát hiện readiness là khoảng cách integration và thiếu spend guardrail, thuộc engineering bắt buộc trước khi đánh giá khoa học.

## ICML-Level Scientific Contribution Assessment

1. Không thêm kết luận khoa học mới.
2. Hạn chế được kiểm chứng: core recovery chưa được gọi từ STRATUS entrypoint.
3. Không phát triển mechanism mới.
4. Không có phân biệt novelty với prior work trong pre-flight.
5. Việc cần làm là integration/safety engineering, không phải contribution paper.
6. Tính độc lập miền chưa được kiểm tra thêm.
7. Chưa có matched end-to-end experiment.
8. Không có kết quả âm/dương mới từ benchmark.
9. Chưa có evidence generalization ngoài component-level Kubernetes tests.
10. Chưa đủ điều kiện mua API; cần hoàn tất ba mục ở phần 10 rồi chạy smoke không tốn API.
