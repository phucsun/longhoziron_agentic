# #0043 · STRATUS pre-flight blockers for Paper 1

## Kết quả

- Entry point `stratus.main:run` nhận `--recovery-mode=original|ours`, mặc định `original`; ở nhánh đó STRATUS tiếp tục dùng `ActionStack` và `RollbackTool`. Nhánh `ours` được cắm trong `StratusCrew` qua cùng `NL2KubectlCustomTool` và rollback task, giữ nguyên agent/task config và prompt. Ours dùng Journal, OpenAPI list-map keying kế thừa #0023, `compile_patch`, test UID/resourceVersion và readback.
- `ITBench.getAlert()` có timeout; CLI có `--max-runtime-sec`, `--max-retries`, `--max-tokens`, `--max-usd`. LLM calls có timeout, tắt retry nội bộ của LiteLLM, và ghi JSONL từng request gồm messages, tool schema nếu có, output, usage/cost. Log được tạo owner-only. Model không có giá trong bảng cục bộ bị chặn trước khi request.
- `--mock-llm` chạy qua `StratusCrew` tool factory và rollback task trên hai fixture Service riêng: original và ours. Đây là fixture kiểm thử kiểu cấu hình, không phải episode benchmark chính thức và không gọi Crew kickoff/diagnosis. Namespaces do smoke tạo đã được xóa; cluster `stratus28evidence` còn node `Ready`, Kubernetes v1.32.2.

## Bằng chứng smoke Ours

Trace `/tmp/stratus43-final-ours/mock-ours-aiopslab_style_service_port_misconfiguration/recovery_trace.jsonl` ghi lần lượt `event_capture_armed`, `write_receipt`, `event_captured`, `recovery_plan`, `version_guarded_rollback`, `readback_verified`. Patch thực tế kiểm UID `ebe0d794-cdf6-480f-ab28-cd44a1fccab3` và resourceVersion `51468`, khôi phục `targetPort` từ `8081` về `8080`; GET sau patch đạt hậu điều kiện. Bằng chứng event của smoke đến từ `MockAuditSource`, không phải API server audit.

Original fixture cũng đã ghi write qua `NL2Kubectl`, rollback qua `ActionStack`/`RollbackTool` và readback `targetPort=8080`. JSONL mock ở `/tmp/stratus43-final-ours/llm_requests.jsonl` chứa input/output cho từng lần gọi mock; usage được ghi rõ là `source=mock`, không giả là token provider.

Kiểm tra `py_compile` cho các file STRATUS đã sửa thành công. Ledger offline với bảng giá cục bộ xác nhận request bị chặn khi vượt `max-usd` và output-token cap được rút theo ngân sách còn lại. Không gọi model/API trả phí và không chạy Qwen.

Ghi nhận preflight: lượt smoke đầu tiên đã để LiteLLM tải bảng giá công khai từ GitHub khi import (không phải model call, không tính phí). Tôi đặt `LITELLM_LOCAL_MODEL_COST_MAP=True` trước import và thêm socket-deny cho `--mock-llm`; các lần smoke cuối không còn HTTP request này.

## Blocker còn lại và verdict

**NO-GO cho pilot so sánh Original/Ours có API thật.** `stratus28evidence` hiện không có tham số `--audit-policy-file` hoặc `--audit-log-path` ở kube-apiserver; Ours yêu cầu audit JSONL có response write đầy đủ và `STRATUS_AUDIT_ACTOR`. Code từ chối khởi động Ours khi thiếu nguồn này. Tôi không đổi cấu hình control plane.

Ngoài ra, smoke chỉ xác nhận tool/recovery dispatch trên fixture; nó chưa chạy AIOpsLab/ITBench chính thức, Crew kickoff hay diagnosis bằng LLM. Audit reader hiện fail-closed với subresource writes như `/scale` và cần response object có `spec` đầy đủ.

Trước khi mua API cho pilot paired, cần:

1. Cung cấp nguồn audit `RequestResponse` đọc được từ process STRATUS và username chính xác của actor; không cần cấp quyền cluster-admin cho agent.
2. Chạy lại mock qua một task AIOpsLab hoặc ITBench chính thức trong benchmark harness để xác nhận Crew kickoff, alert/diagnosis và tool loop.
3. Kiểm tra task đã chọn chỉ dùng write shapes mà audit adapter hỗ trợ; nếu có `/scale` hoặc response thiếu spec, mở rộng audit mapping và kiểm thử CAS/readback trước khi bật Ours.

## Lệnh pilot sau khi blocker audit được xử lý

Chạy hai nhánh với cùng benchmark task, namespace, kubeconfig và prompt config; dùng hai output directory riêng. API key vẫn lấy từ cấu hình môi trường hiện tại.

```bash
export KUBECONFIG=/path/to/benchmark.kubeconfig
export STRATUS_AUDIT_LOG_PATH=/path/to/read-only/audit-response.jsonl
export STRATUS_AUDIT_ACTOR='system:serviceaccount:<namespace>:<agent>'

.venv-pc17/agent19/stratus/.venv/bin/stratus \
  --recovery-mode=original --max-runtime-sec=900 --max-retries=2 \
  --max-tokens=50000 --max-usd=10 --output-dir=./pilot/original

.venv-pc17/agent19/stratus/.venv/bin/stratus \
  --recovery-mode=ours --max-runtime-sec=900 --max-retries=2 \
  --max-tokens=50000 --max-usd=10 --output-dir=./pilot/ours
```

Không dùng lệnh trên cho Ours với cluster hiện tại: thiếu audit feed khiến agent dừng có chủ đích trước khi bắt đầu episode.
