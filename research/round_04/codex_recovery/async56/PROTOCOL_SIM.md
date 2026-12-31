# Protocol mô phỏng #0056 (khóa trước khi chạy seed xác nhận)

Mã: asim.py, solve56.py, reduce54.py, oracle_codex.py, exp56.py, test56.py, show56.py. Seed đã dùng khi phát triển: dev*, d*, e*. Seed xác nhận: s56-0 … s56-7 (decide, 40 ca mỗi điều kiện mỗi seed); t56-0..3 (test56, 45 giây mỗi chế độ); scale s56-0, s56-1 (3 ca mỗi cỡ).
Không loại seed. Lỗi chạy thì báo và chạy lại nguyên seed, ghi lại lý do.

Dự đoán có thể bác bỏ
- S1. `ours` (robust) sai 0 ở 9 điều kiện trong giả định: known, unknown, nodelay, delay1, delay6, delay12, quiet_sources, no_levels, more_levels.
- S2. `ours_fixed_schedule` có ít nhất một quyết định sai trên tổng các điều kiện có controller level (trong giả định), và 0 ở no_levels. Tức là coi lịch phản thực bằng lịch factual là một giả định không an toàn.
- S3. Ở `unknown`, `window_local` (mỗi write tự có cơ chế riêng) sai 0 nhưng sửa đúng ít hơn `ours`. Ở `known` hai phương pháp ra cùng quyết định.
- S4. `wait_only` để lại sai mọi latch cần đổi.
- S5. Ngoài giả định: `bound_broken` và `triggered` làm `ours` mất bảo đảm (được phép sai). `ours_trigger` sai 0 ở `triggered`, và trùng `ours` ở chín điều kiện trong giả định.
- S6. test56: solver khớp oracle của Codex và khớp phép quy về #0054 ở mọi ca; gộp lớp không đổi kết quả.
- S7. scale: gộp lớp giảm số mệnh đề so với không gộp ở mọi cỡ window ≥ 16.

Không tuyên bố: solver nhanh hơn đường quy về #0054 (dev cho thấy chậm hơn ở ca không có level); tỷ lệ commit là đặc trưng của bộ sinh, không phải của Kubernetes.
`triggered` được thêm ngữ nghĩa sau khi thấy lỗi ở dev; seed xác nhận chưa từng dùng cho nó.
