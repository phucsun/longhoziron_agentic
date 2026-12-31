# #0044 · Audit feed và benchmark harness smoke check

## Phạm vi

- Không gọi API trả phí, không chạy Qwen, không xóa cluster `stratus28evidence`, không sửa EXEC-27 và không sửa hướng Paper 2.
- Tạo cluster kind mới `stratus44-paper1-audit`; cluster `stratus28evidence` không bị thay đổi.
- Chạy đúng task ID chính thức AIOpsLab `k8s_target_port-misconfig-mitigation-1` qua STRATUS `--mock-llm`. Một lần thử trước đó dừng ở vòng mock `submit`; mock được chỉnh để trả `Final Answer` sau bước sửa, rồi chạy lại cùng task ID. Không mở task benchmark thứ hai.

## 1. Audit feed

- Cấu hình cluster mới: `/tmp/lhai-stratus44/kind.yaml` và `/tmp/lhai-stratus44/audit-policy.yaml`.
- Audit JSONL STRATUS đọc: `/tmp/lhai-stratus44/audit/audit-readable.log`; actor: `kubernetes-admin`.
- Audit event của write Service trong task: `ResponseComplete`, `RequestResponse`, HTTP 200, có cả `requestObject` và `responseObject`, `Service/user-service`, UID `e4732d5e-7eae-4ae4-94e7-d1751425e6ea`, resourceVersion `8349`, `targetPort=9090`.
- Không thấy write subresource `/scale` trong cửa sổ thực thi task. Có các update/patch `/status` từ controller; chúng không phải write từ agent và policy ghi ở mức metadata.
- STRATUS chạy được với file audit và ghi receipt sau khi đọc lại resource từ API server.

## 2. Task harness

- AIOpsLab session: `6ff577f8-bef1-45f7-aeb3-479ebd5848b9`.
- Kết quả evaluator chính thức: `success=true`, `steps=2`, `TTM=3.2817s`.
- Crew kickoff đã chạy rollback task, diagnosis lấy trace, rồi mitigation gọi `NL2Kubectl Tool`; patch Service được audit và evaluator chấp nhận.
- Log request mock có 6 dòng, model `mock/no-network`, usage bằng 0. Không có request mạng/model trả phí.
- Artifact chính: `/tmp/lhai-stratus44/output-confirmed/agent_output_0.json`, `llm_requests.jsonl`, `recovery_trace.jsonl`, `run_logs.txt`; harness result ở `/tmp/lhai-stratus44/aiopslab-run/aiopslab/data/results/6ff577f8-bef1-45f7-aeb3-479ebd5848b9_1798596147.1208062.json`.

## 3. Giới hạn quan sát được

- Task hoàn tất với exit code 0, nhưng `second-run.log` có traceback trong thread phụ `print_output` của AIOpsLab `trace_api.py:77`: `self.port_forward_process` là `None` khi gọi `.poll()`. Traces vẫn được trả về và task evaluator vẫn ghi thành công; đây vẫn là lỗi runtime cần xử lý để đáp ứng yêu cầu “không crash”.
- `recovery_trace.jsonl` chỉ ghi `journal_ready`, `event_capture_armed`, `write_receipt`. Không ghi `event_captured`, `recovery_plan`, `version_guarded_rollback` hoặc `readback_verified`: rollback task chạy trước mitigation khi ActionStack chưa có hành động. Vì vậy task smoke xác nhận audit integration và đường sửa workload, nhưng chưa xác nhận end-to-end guarded rollback của Ours.
- Task dùng Service patch thông thường, không dùng `/scale`; do đó không kiểm tra được mapping cho write `/scale`.

## Verdict

**NO-GO để mua API cho pilot paired.** Audit feed hoạt động và task chính thức đạt evaluator success, nhưng còn traceback ở thread observer và nhánh version-guarded rollback/readback của Ours chưa được kích hoạt. Chưa in lệnh pilot vì hai điều kiện đó chưa đạt.

Việc tiếp theo trước khi đổi verdict:

1. Sửa race trong AIOpsLab observer quanh `port_forward_process` khi thread đọc output kết thúc.
2. Dùng một trajectory của task chính thức có retry/recovery tự nhiên để xác nhận Ours ghi đủ `recovery_plan → version_guarded_rollback → readback_verified`, đồng thời giữ nguyên diagnosis/prompt/tools trong so sánh.

## Thay đổi trong lượt này

- Chỉnh mock response trong `research/round_04/supporting/stratus/src/src/stratus/llm_backends/init_backend.py` để sau một lần patch thành công Crew trả lời hoàn tất; STRATUS/AIOpsLab wrapper gửi submit một lần. Không thay prompt hoặc logic production recovery.
- Không sửa Paper 2 hoặc protocol đã khóa.
