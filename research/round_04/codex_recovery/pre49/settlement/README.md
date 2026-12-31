# Kiểm toán quyết toán #0049

Đối chiếu cục bộ tám episode #0048 theo mốc end_time trong evaluator.json. Ước lượng thời điểm bắt đầu từ timestamp trừ elapsed_sec trong out/llm_requests.jsonl. Chỉ hai episode ABA có dấu hiệu gửi tiếp sau khi evaluator kết thúc.

* Original ABA, request 25 bắt đầu khoảng +9,005 s, quyết toán +12,964 s. 12.673 token vào gồm 11.904 cached, 294 ra. 0,0019684 USD đã được tính.
* Ours ABA, request đã quyết toán cuối ở −75,198 s. Mốc sửa tệp pending khoảng +9,006 s, trùng ID giữ chỗ SQLite 0,4223072 USD. Dấu thời gian log finalize khoảng +13,077 s, terminal khoảng +18,095 s, mã thoát 1 dù evaluator trả true. Thời gian tệp chỉ là ước lượng. Không có bằng chứng nhà cung cấp nhận request hoặc ghi nhận usage. Giữ nguyên toàn bộ khoản dự phòng.

Trong stratus/agent/aiopslab.py, communicator chờ semaphore khi generator.send chưa trả về. Cờ dừng đặt muộn, worker daemon còn có thể yêu cầu completion sau submit của MitigationSubmissionTool. Finalize chỉ chờ worker 5 s trong pilot, ngắn hơn timeout HTTP 120 s. Đối chứng Original và tái hiện bằng transport giả hỗ trợ cơ chế race này, chưa xác định được trạng thái phía provider.

## Kiểm thử miễn phí từ gốc repo

```sh
D=research/round_04/codex_recovery/pre49/settlement
.venv-pc17/agent19/stratus/.venv/bin/python -B "$D/test_guard49.py"
(cd research/round_04/codex_recovery/pre48 && patch --dry-run -p1 < ../pre49/settlement/production.patch)
```

5/5 đạt. Dùng SQLite tạm, PilotBatch thật, ba phương thức agent trích từ .runtime48, chặn socket, giả transport và điều phối. Kiểm tra cửa sổ pending của bản cũ, chặn sau submit, chờ quyết toán đang chạy, giữ chỗ nếu quá hạn và từ chối mở lại khi còn pending.

## Điều kiện tích hợp

Chỉ áp production.patch vào bản sao production.py của protocol mới, đặt guard49.py cùng thư mục import được và khóa lại checksum trước khi chạy. Một episode mitigation mỗi tiến trình, batch tuần tự. Đóng cổng chat ngay khi get_action trả lệnh submit chuẩn của #0048, giữ nguyên lệnh chuyển evaluator. Đóng cả khi finalize hay thoát run, chờ tối đa 12 s cho yêu cầu đã nhận, kiểm tra ledger trước và sau. Không thay đổi usage, timeout HTTP, evaluator hay giải phóng reservation. Nếu có pending, uncertain, SIGKILL hoặc lỗi mạng chưa xác minh usage thì dừng batch. Chưa chạy rehearsal đầy đủ với overlay. Cần xác minh import, submit, terminal và bộ giám sát timeout trong rehearsal trước khi cân nhắc pilot mới. Không sửa #0048.
