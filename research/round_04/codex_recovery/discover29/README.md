# #0029 · Autonomous Mechanism Discovery and Active Counterfactual Evidence Acquisition

Phân tích DEV trên trace Kubernetes đã mở. Không chạy thêm môi trường. Xem
[nhật ký](../../../../codex/0029_2026-12-29_discovery.md) và [phương pháp](../../METHOD.md#discover29).
Từ thư mục này, Python 3 chuẩn. Cần hai thư mục dữ liệu đã giải nén theo
[transfer26](../transfer26/README.md) và [verify24](../verify24/README.md).
Chạy trong bản sao nếu muốn tái tạo CSV chẩn đoán. Không chạy collector.

```bash
set -eo pipefail
sha256sum -c plan.sha256
sha256sum -c lock.sha256
sha256sum -c stream.lock
sha256sum --quiet -c inputs.sha256
sha256sum -c SHA256SUMS
python3 -B checks.py | diff - checks.txt
python3 -B audit.py | diff - audit.txt
python3 -B score.py predictions.csv | diff - results.txt
python3 -B score_stream.py sequential.csv | diff - stream.txt
python3 -B retrospective.py | diff - retrospective.txt
python3 -B validate.py
sha256sum --quiet -c SHA256SUMS
```

* [Protocol](protocol.md), [ghi chú](notes.md) và [ứng viên thứ hai](sequential.md) khóa riêng. Mọi số là replay thăm dò. [rights.csv](rights.csv) chỉ dùng giao diện cũ. [breakdown27](breakdown27.csv) xét thêm giả định quyền. [breakdown28](breakdown28.csv) kiểm tra cặp đích phân biệt sau khi đọc hết số đo thực có. Chẩn đoán này khác với lượt đọc do policy chọn.
* [Dự đoán A](predictions.csv) và [B](sequential.csv) ghi q theo thứ tự. Mã 0 là demand, 1 raw, 2 vector, 3 scalar. Ví dụ 20 là đọc vector rồi demand. Mỗi ký tự tính một lần kể cả khi log thiếu. Trống ở plan là từ chối hoặc thiếu dữ liệu, phân biệt bằng missing. Nhánh Direct dùng công thức biết trước, declared đưa công thức đó vào DRD. fit và support là chẩn đoán chung của ứng viên, cột cache trong B là tổng đã dùng đến thời điểm quyết định, không cộng lặp từng dòng. Tên rights=none của B chỉ việc không mua meter lịch sử, vẫn dùng các hàng factual trước đó.
* [Bảng A](results.txt), [bảng B](stream.txt), [chọn telemetry quá khứ](retrospective.txt). CPU tính riêng phần dựng support và phần policy, không tính I/O Kubernetes. fit_us của B chỉ tính chiếu support hiện tại, không bao gồm cập nhật lịch sử. 2.208 và 5.904 dòng là tổ hợp policy, quyền, ngân sách trên cùng trace, tuyệt đối không tính là episode mới.
* Core nằm ở induction.py, policies.py và phép loại tham số cục bộ trong stream.py. evidence.py chỉ là adapter. Trong replay một tiến trình có thể đọc file nguồn. Kiểm soát thông tin ở ranh giới đối số và callback, không có sandbox giữa evaluator và adapter. Dữ liệu meter #0028 nằm cùng tệp với twin, adapter chỉ trả phần GET. Tệp khóa dùng hash byte gốc, không tự sửa line ending.
