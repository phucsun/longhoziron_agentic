# #0030 · Active Mechanism Discovery · 29/12/2026 ICT

[Báo cáo](../../../../codex/0030_2026-12-29_active.md) · [Phương pháp](../../METHOD.md#active30)

* [Kiểm toán #0029](cases.csv) và [ablation chuyển giao](transfer.csv). Dùng đúng các tệp gốc của discover29 và verify24. Direct_fair là đồng thuận trực tiếp đã đối chiếu B từng ca, Direct_known là công thức từ verify24. Một trường meter trống nghĩa là không có GET. Cột one_test kiểm tra phân tách sau mọi GET có trong log, không dùng làm đầu vào khi chọn phép thử.
* [Sáu ca DEV](dev.md) chạy lại dưới các ràng buộc của writer cũ, mới cấp phép đo trên bản sao. Chỉ B thực thi. Đối chứng dùng [các lần đo độc lập](matched.csv) để replay, không nội suy. Log chứa method, payload, UID, phiên bản, data và HTTP status. Chi phí một phép đo bản sao là năm yêu cầu Kubernetes.
* [Tập mới](protocol.md) có 96 ca chức năng, 14 dòng phương pháp mỗi ca. Không phải 1.344 episode Kubernetes. [Số liệu](results.txt) và [từng quyết định](metrics.csv). File confirmation.jsonl chứa cả thông tin của evaluator để kiểm toán. Mỗi policy thường chỉ được xem các hàng factual, lịch sử liên kết, r, quyền và câu trả lời đã hỏi. Kênh 7 là demand. Cột q trống là không đọc. guard.csv là phân tích hậu nghiệm sau khi cố định truy vấn.
* [Pilot native](native.md). Trong các JSON, mỗi sự kiện gồm namespace, verb, path, request, status, response, ns trôi qua. Kênh 7 của adapter này là GET LimitRange. Chỉ B ghi phục hồi. Thời gian latency chỉ tính quyết định và phép đo, không gồm thiết lập hoặc thực thi. Hai thư mục matched và native cũng có trong live.tar.gz. Không có kubeconfig hay địa chỉ quản trị trong archive.
* Các file khóa chứa SHA-256 của mã và protocol, tạo trước từng lần chạy tương ứng. Không chỉnh lại hash khi đổi dòng. Không dùng seed để tinh chỉnh. Các lần chạy kiểm toán không gọi API, không khởi tạo cụm. Không chạy lại các collector trên cụm khác để ghi đè.

Từ thư mục này với Python 3.14, giải nén live.tar.gz nếu thiếu log và xác minh trong bản sao để không ghi lại các bảng.

```bash
set -eo pipefail
for f in dev.lock confirmation.lock native.lock SHA256SUMS; do sha256sum --quiet -c "$f"; done
python3 -B dev.py | diff - dev.txt
python3 -B ablate.py | diff - transfer.txt
python3 -B dev_compare.py | diff - matched.txt
python3 -B score.py | diff - results.txt
python3 -B independent.py | diff - audit.txt
python3 -B verify.py | diff - verify.txt
sha256sum --quiet -c SHA256SUMS
```

independent.py tự tạo cây biểu thức, kiểm tra tập đích, điểm phép đo với phân số và kết quả native, không import mã fit hay fixture. verify.py tái tạo seed và từ chối mọi truy cập ngoài đúng phản hồi được chọn. Cách ly logic này không tương đương cách ly hệ điều hành hoặc audit của nhóm nghiên cứu khác. Shared grammar, lịch sử và dữ liệu đã đo thuộc phạm vi kiểm chứng. Thời gian chạy không đưa vào so khớp khi tái chạy.
