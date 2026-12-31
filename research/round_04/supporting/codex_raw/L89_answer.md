# Phản biện bản tích hợp 48

**Kết luận:** C1–C3 và C5 tái lập được theo cách chấm hiện tại. **C4 chưa được chứng minh.** Cơ chế chọn thời điểm bù đáng giữ, nhưng bảo đảm hình thức và đối chứng cần siết lại trước khi coi đây là đóng góp phương pháp.

## 1. Nghiêm trọng nhất — C4 chấm sai đích

**Đã kiểm mã:** `f7exec.py:92`, `exec21.py:40–48`, mục 6.1.

`pick=sorted(pick.values())` làm mất ánh xạ thành phần → thời điểm. Bộ chấm chấp nhận từng ô sửa nếu khớp **bất kỳ** thế giới đã chọn nào.

Phản ví dụ: hai thế giới `R(0)=(0,0)`, `R(3)=(1,1)`. Chọn thời điểm `(0,3)` cho hai thành phần, đích đúng là `(0,1)`. Nếu trả `(1,0)`, cả hai ô sai nhưng bộ chấm báo 0.

Ngoài ra, ô giữ nguyên dù khác đích cũng không bị tính. `-t` lại bị chấm toàn trạng thái, khiến so sánh thiếu đồng nhất.

**Sửa tối thiểu:** lưu ánh xạ từng ô → thành phần → thời điểm, chấm theo đúng phép chiếu, báo riêng lỗi ô sửa và lỗi toàn thành phần. Bỏ hằng `30` khỏi bộ chấm. JSONL hiện tại không đủ để tính lại C4 nghiêm ngặt. Hai tỷ lệ 0,4% và 0,8% chỉ là cận dưới theo phép chấm yếu.

## 2. Nghiêm trọng — M1 có phản ví dụ ngay trong `f5b`

**Đã chạy:** `f5b.py:6–16`, hàm `reach`.

Dựng các liên kết theo thứ tự trường `a→b`, `a→c`, `c→b`, `b→d`. DFS thăm `b` lần đầu ở độ sâu 2 qua `c`, đánh dấu `seen`, rồi bỏ qua đường trực tiếp `a→b`. Kết quả thực chạy thiếu `d`, dù `d` cách `a` đúng hai cạnh.

Thay đổi `d.v` có thể không làm thay đổi `rb`, dẫn đến chép sai nếu bên ghi đọc nó.

**Sửa:** BFS hoặc lưu độ sâu nhỏ nhất. Kiểm thêm trường hợp đơn vị có `k` nhưng cũng đọc khóa trong input. `sk` hiện chỉ lấy `k`. Chưa xác minh lỗi này xuất hiện trong EXEC-23.

## 3. Nghiêm trọng — M2 và bổ đề hậu tố cần thu hẹp

**Suy luận từ mã:** `f5b.py:17–102`, `unit18b.py:16–64`.

Bổ đề đúng khi thứ tự đặc trưng cố định độc lập với ngưỡng, nội dung ngoại lệ độc lập với chương trình nền và phép `fit` bao ngoài mọi nghiệm thật.

Nhưng `W5` dựng đặc trưng lịch sử bằng một `PB` cố định, trong khi truy vấn dùng từng kết quả chương trình. `unit18b.brute` cũng cố định `P.y=int(x>=2)` ở lịch sử nhưng thay đổi theo ngưỡng tại truy vấn. Nếu H cho phép ngoại lệ phụ thuộc đầu ra chương trình thật thì chính thứ tự hậu tố có thể đổi. Vét cạn đang chia sẻ giả định cần kiểm.

**Đã đối chiếu:** 1.312 bài, chứng nhận 190/274 = 69,3%, không bất đồng theo oracle hiện có. Chưa đủ kiểm nhiều ô, nhiều bước, đặc trưng phụ thuộc ngưỡng, khóa động và tương quan tham số.

**Sửa:** cố định ngữ nghĩa đặc trưng trong định nghĩa H hoặc tính lại chúng cho từng nghiệm trong oracle độc lập. Mệnh đề “chỉ cần hai hậu tố” cũng cần nói rõ hai biên phụ thuộc truy vấn. `options` thực tế dùng `q,z`, không chỉ `lo,m`.

## 4. Đối chứng và trạng thái lai

**Đã kiểm mã:** `f7exec.py:53–92`.

- Không thấy `rt` tham gia quyết định trực tiếp. Chưa xác minh toàn bộ mã được nhúng ngoài phạm vi tài liệu.
- `-gt` và `-c` dùng cùng dấu chân, cùng cách dựng nhóm. Không thấy cố tình cài yếu. Tuy nhiên `-gt` chỉ thử phản thực bỏ toàn bộ, còn `-c` thử nhiều thời điểm. Cần đối chứng hai thời điểm đầu/cuối theo thành phần và cùng ngân sách truy vấn.
- Cả hai dựng nhóm từ `s0`. Khóa phát sinh hoặc dấu chân thiếu có thể tách sai thành phần. `patch` cho phép trạng thái lai. Giao dịch nguyên tử không khắc phục bất tương thích ngữ nghĩa.
- `-c` bỏ một số thời điểm. Với cả 240 ca, ba hành động agent liên tiếp ở 30–32. Chưa chứng minh phép rút gọn tương đương mục 3 trong lịch sử tổng quát.

M3 cần can thiệp hợp lệ và bảo toàn bất biến. M4 chỉ bảo đảm bất biến phân rã, không bảo đảm đạt tới toàn cục. M5 đúng về định danh với lớp môi trường tương thích không rỗng. “Luôn có lời giải” cần nhật ký đầy đủ, phép bù hợp lệ, suy luận không vượt trần và xử lý rõ thành phần chưa chốt.

## 5. Mục 10 — không đóng nói chung

**Phản ví dụ suy luận:** cho ba thời điểm có `(A,B)` lần lượt `(0,0),(1,1),(0,0)`, với `B` chép `A`. Hai lựa chọn `(0,2)` và `(1,1)` đều nhất quán. Min từng tọa độ là `(0,1)`, tạo `(0,1)` bất hợp lệ.

Lát cắt nhân quả cổ điển đóng dưới giao. Các thế giới can thiệp ở đây không mặc nhiên là tiền tố của cùng một thực thi. Cần chứng minh quan hệ tương thích đóng dưới min hoặc giải bài toán ràng buộc tổng quát. Tính đóng riêng lẻ cũng chưa chứng minh tính nhanh.

## 6. Số liệu và novelty

**Đã chạy** `python3 -B an23.py`, tính riêng từ JSONL, kiểm hash bốn file khóa. Các số chính mục 6.1–6.2 khớp, gồm 3.026 ô lệch, 44/240, 16/240, lợi ích +6,44 và +8,10 điểm, C3 sát ngưỡng −1,98. Ba ô sai `f5b-c` thuộc `(1301,15)` và `(1310,2)`. Chưa xác minh nguyên nhân ngoài H hoặc mục 6.3–6.4 lịch sử.

Mục 8–9 cần bổ sung [rollback recovery và recovery line](https://www.cs.rice.edu/~dbj/pubs/csur-rollback.pdf) cùng [Oracle Flashback Transaction Backout](https://www.oracle.com/ocom/groups/public/%40otn/documents/webcontent/241007.htm). Đây là đối chiếu gần về lựa chọn điểm phục hồi và bù theo phụ thuộc. Chưa khảo sát đủ sagas, temporal recovery và view maintenance để kết luận novelty.

## Core Methodological Contribution

Phần đáng giữ là **chọn thời điểm can thiệp theo khả năng định danh từng thành phần khi cơ chế chuyển chưa biết**. Bằng chứng hiện ủng hộ lợi ích phục hồi trong bộ sinh đã thử. Đóng góp sâu tiếp theo là xác lập điều kiện ghép các phản thực có quan hệ đọc mà vẫn bảo toàn tính nhất quán. C4 và tính đúng của H cần được giải quyết trước khi tuyên bố bảo đảm đó.