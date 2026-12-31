# #0020 · Lịch sử thực thi và phạm vi hành động

[Phương pháp](../../METHOD.md#unified20) · [Báo cáo](../../../../codex/0020_2026-12-29_unified.md) · [Bàn giao](../../../../HANDOVER.md)

## Kiểm tra ngoại tuyến

Từ thư mục này trên PC, không kết nối cluster hay model. Dùng Python 3.12 trong .venv. Chạy trên dữ liệu đã có. Các lệnh diff thành công sẽ không in gì.

~~~bash
set -eo pipefail
p="$PWD/../../../../.venv/bin/python"
for f in restart.lock checkpoint.sha vector.lock footprint.lock agent.lock bounded.lock SHA256SUMS; do
    sha256sum --quiet -c "$f"
done
"$p" -B test20.py
"$p" -B audit20.py | diff - audit.txt
"$p" -B analyze20.py | diff - results.txt
"$p" -B score_more.py | diff - more.txt
"$p" -B scenarios20.py | diff - scenarios.json
~~~

Lệnh cuối cần hai checkout cục bộ lab và itbench của #0019. Các nguồn cũ có thể ở CRLF. checkpoint.sha phản ánh byte thực lúc tiếp quản, gồm cả hai module lịch sử ở CRLF. Không sửa manifest nếu chuyển máy. So sánh checksum LF riêng với Git hoặc snapshot #0017 trước khi lý giải sai khác.

## Đọc các đợt chạy

|Đợt|Raw|Trạng thái|
|---|---|---|
|Khởi động hỏng|[import_failure](import_failure/)|5 control, 20 lỗi choose, 18 lỗi train trước JSON trong log máy, còn dấu vết worker dở|
|Primary sau sửa import|[primary](primary/), [tail](tail/)|67 + 18. Giữ thiếu 68–72 theo thứ tự 1-based, seed 200|
|Đổi thời điểm nạp|[shift](shift/)|44, Online chỉ học từ truy vấn của chính nó|
|Hai trường bị ghi|[vector](vector/)|39, 3 lịch × 13 nhánh kể cả control|
|Một trường bị ghi, một trường độc lập|[footprint](footprint/)|18 DEV, chấm tổn hại riêng từng trường|
|Pilot ba task|[agent](agent/), [bounded](bounded/)|4 vượt trần và 4 lượt riêng chặn lệnh gọi thứ năm|

[primary.lock](primary.lock) ghi tên recovery.py cũ. Nội dung đó trùng learner20.py, còn run.failed là bản run.py trước khi sửa import. [restart.lock](restart.lock) được dùng cho loạt đã nối. [checkpoint.sha](checkpoint.sha) được tạo sau gián đoạn, trước khi nối 18 lượt. [protocol](protocol.md) có trước dữ liệu, [chi tiết thăm dò](exploration.md) bổ sung trước thử vector và pilot local. [Thiết kế DEV](footprint.md) có sau vector, trước footprint. Các lần sau không thay thế kết quả lần trước.

Các tệp log console của worker ghi nhãn nội bộ direct cho các nhánh đi qua runtime chung. Đọc trường arm và evidence trong JSON sau khi wrapper ghi xong. Cặp chấm theo case/block/role. Bảng results.txt có tổng từng nhánh và từng cặp riêng với Full. Không so tổng khi mẫu số khác nhau. Commands đếm lời gọi kubectl từ decision tới verify, không phải request HTTP, không gồm khởi tạo, đánh giá, watch hay scale sau đo. Cột fence cộng riêng thao tác kiểm kê trước ghi. Cột regret là 0,10 × probe + 0,5 × reload dư + restart dư. Cột noReady cộng giây-consumer đo từ watch. Các binding có thể chia sẻ một lần đọc và một lần restart. Trong more.txt, refusal sau khi nguồn đã được sửa khác với từ chối trước ghi. Một consumer sai cả vector từ đầu vẫn có thể bị hại ở một trường cụ thể.

## Tái lập bằng dữ liệu mới

Các entry point live đã được dùng trong thư mục này. Không khởi chạy lại ở đây. Bản #0018 dựng mã tạm từ retention.patch, access.patch và snapshot LF, cần đúng cấu hình riêng của #0017. Mỗi namespace được tạo riêng và deployment mới của lượt đó được scale về 0 sau thu thập. Không xóa namespace. Các bước lịch sử là run.py primary (đã chạy trước tiếp quản), resume20.py (chỉ 18 lượt), run.py shift, vector20.py vector và footprint20.py footprint. Không dùng release.py để tiếp tục. Để làm nghiên cứu mới cần output riêng, mã block mới, cặp control mới và khóa trước. Giữ kết quả cũ bất biến.

Crew20 dùng bản cài tại .venv-pc17/agent19/stratus, backend [#0019](../audit19/README.md) trên Windows loopback 11459 qua bridge WSL 11460 với digest Qwen đã kiểm. Không gọi model bên ngoài. Chỉ cho phép snapshot đúng đối tượng hoặc adapter cố định. Tool kubectl của agent chỉ đọc trạng thái định sẵn, traces/log/submission không có generator. Số lần gọi tool gồm cả lúc stack rỗng. Không so tổng lệnh trong runtime của pilot vì phase ghi log của apply và readback khác nhau giữa nhánh. Phiên đầu cấu hình max_iter=4 nhưng không cưỡng chế. bounded20.py và bounded.sh là kiểm tra riêng chỉ áp dụng khi bản ghi tương ứng vượt 12 phản hồi, giữ nguyên mọi phần còn lại. Các pilot không phải điểm AIOpsLab hoặc ITBench.
