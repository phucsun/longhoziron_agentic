## 1. P8 — chốt chưa kín

**Đã chạy Python CPU chỉ đọc**, thực thi `an()` trong bộ nhớ với nguồn giả. Không sửa file, không gọi mô hình, GPU, mạng hay tác nhân khác.

| Nguồn | Kết quả |
|---|---|
| 256 ID duy nhất | Qua |
| 255 ID | Chặn |
| 256, trùng trong 116 câu cuối | Chặn |
| 256, trùng giữa hai tập | Qua |
| 255, bật tối ưu `-O` | Qua |

- **Cao — `arch_pilot/p8_closed.py:62`**. `assert` biến mất khi tối ưu, đồng thời không kiểm tra giao hai tập. Thay bằng `if ...: raise ValueError`, kiểm đúng 256 ID duy nhất toàn nguồn.
- **Vừa — dòng 59–70**. ID kết quả trùng bị ghi đè, thiếu mẫu vẫn in thống kê và p-value. Từ chối ID trùng, khóa phán quyết khi thiếu cặp.

Nguồn thật hiện đủ 256 ID duy nhất, 140 câu đầu khớp E2.

## 2. Sensitivity — nên sửa trước chạy

Đã đọc mã và CRITERIA trước thử nghiệm. Cấu hình, seed, lấy mẫu và ghép cặp đúng mô tả. Xác nhận 386 cặp × 8 = 3.088 lượt. Cache dòng 16 phân biệt T, penalty, seed, giới hạn và prompt. Lead seed 0 dùng chung có chủ đích. Nên bổ sung fingerprint mô hình và tham số mặc định.

**Đã chạy `an()` giả**, giả lập BM25/cache. Kết quả đúng kỳ vọng ở c2 gồm phủ 50%, hợp seed 100%, im lặng 50%, S2 +50 điểm, S5 +33,3 điểm.

- **Cao — `sens.py:51,65–68,84`**. JSON có trích dẫn và `answer=Unknown` được tính phủ nhưng B loại bỏ. Mẫu giả tái hiện phủ 50% dù lead nhận 0%. Báo riêng phủ thô và phủ sau lọc.
- **Cao — dòng 88–98**. Một câu vẫn sinh CI và S1–S5. Khóa kết luận tới đủ 24 cặp, kiểm trùng khóa B.
- **Vừa — dòng 86–90**. Trích lặp chỉ lấy seed đầu, tính cả evidence rỗng. `part` không yêu cầu evidence. Lọc trích thật, tính từng seed rồi lấy trung bình. Im lặng hiện là trung bình theo câu, không phải toàn lượt.
- **Vừa — `CRITERIA.md:6–11`**. S1 dễ thiếu lực với 24 câu. S2 hợp seed mặc nhiên không giảm. S3 hợp lý để hạ mức tin cậy. Không đạt S1 chưa chứng minh cấu hình tương đương.

## 3. Quyết định B1→P8

**Tiếp tục hàng đợi cấu hình cũ**, giữ so sánh nội bộ. Theo tham số bạn cung cấp, penalty có thể cản sao chép nguyên văn, khiến phủ reader thấp giả, phóng đại khoảng cách 88–95%. Chiều lệch im lặng và độ đúng chưa xác định. T0/cache khiến kết luận đọc lặp vô ích khó khái quát sang T0,7.

B1/RA chịu tác động cả reader và lead, R5 chỉ lead. Vì vậy cần đối chứng cả hai nhánh ở c2 trước kết luận reader không cần thiết. Chỉ đọc mã cấu hình, chưa xác minh runtime.