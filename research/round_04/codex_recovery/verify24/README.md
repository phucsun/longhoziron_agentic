# Kiểm chứng bổ sung #0024 · DEV · 29/12/2026

[Protocol](protocol.md) khóa trước thu mới, SHA-256 của lock.sha256 là
`e2f26333483f35e2491ef45f3bb8f8d01471372241dd82febb1f736d3cfee1a5`.
Lần chạy 15h42 UTC trên kind v1.32.2, Python 3.14.4. Cluster tạm đã dọn.
Lệnh thu `python3 -B collect.py PRIVATE_DIR` chỉ dành cho cụm mới có tên
stratus24verify kèm số, tên lưu trong name và kubeconfig riêng ở admin.kube.
Không lưu credential trong archive. Không resume hay ghi đè raw.

Tái lập offline tại đây, Python 3, không cần Docker. Nếu thiếu raw, giải nén
traces.tar.gz vào thư mục hiện tại. SHA256SUMS bao gồm cả phân tích hậu nghiệm.
Không tạo lại manifest khi có hash khác do chuyển đổi dòng.

```bash
set -eo pipefail
sha256sum -c lock.sha256
sha256sum -c SHA256SUMS
test -d raw || tar xzf traces.tar.gz
python3 -B test_decision.py
python3 -B score.py | diff - results.txt
python3 -B limits.py | diff - limits.txt
sha256sum -c SHA256SUMS
```

[metrics.csv](metrics.csv) ghép ca theo i. GET của arm gồm đọc của writer, kiểm kê,
cảm biến và xác minh, không tính twin, train. cpu_us đo CPU riêng của tiến trình suy
luận. decision_ms tính cả IPC và GET tùy chọn. elapsed_ms thêm ghi và đọc lại.
Không tính setup. Mỗi event lưu verb, payload, UID, resourceVersion, data và mã HTTP.
Một GET chung ở meter tương ứng một lượt hỏi, lưu trong tệp twin, tách khỏi nhãn.
Tên tệp, nhãn, UID và twin không được truyền qua pipe. Không có cô lập quyền ở cấp OS.
Kết quả [limits.txt](limits.txt) chỉ là phân tích sau chạy, không cộng vào bảng live.
