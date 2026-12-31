# 14 · Phản biện novelty, vòng 2

**Tính chất của phản biện.** Do Claude subagent với context riêng thực hiện, sau đó Claude chính đối chiếu các điểm quyết định trên PDF. Đây **không phải** external independent review. Không có lượt Codex nào trong vòng 2, theo yêu cầu của người dùng. Các agent đồng ý với nhau không được tính là bằng chứng.

## Discovery 1 · Lịch sử lỗi — REJECT
> "Can thiệp nhân quả lên lượt lỗi đã được làm với đối chứng cùng số token, và cách sửa bằng preference đã có ở ICML 2026."

Không có phản hồi thuyết phục. Bài phủ định: 2611.35727, 2611.14654, 2602.03664.

## Discovery 2 · Phạm vi skill — REJECT
> "Đây là học precondition cho operator, có từ những năm 1990. FGSE đã làm bản LLM có probe ở biên. Loại lỗi này chỉ chiếm 1,6% lỗi quan sát được."

Probe riêng cho thấy hiện tượng dựng được trên một model nhỏ, nhưng điều đó không trả lời được câu hỏi về tần suất thực tế.

## Discovery 3 · Phân rã độ không ổn định — REJECT
> "Đẳng thức là tính trực giao của gia số martingale. Phần thiết kế là phân bổ Neyman cộng với splitting. Bài báo chỉ đổi tên các đại lượng đã biết thành 'reliability'."

Lỗi logic do phản biện chỉ ra và Claude xác nhận: p(1−p) cũng bằng 0 khi p=0. Mô phỏng của Claude cho lợi ích tối đa khoảng 1,8× với score hoàn hảo.

## Discovery 4 · Nén ngữ cảnh và phản ứng với quan sát bác bỏ — REJECT
Phản biện novelty cho mức REVISE; kill-test sau đó đưa về REJECT.

> "Theo chain rule của KL, KL toàn quỹ đạo bằng 0 đã kéo theo value loss bằng 0. Công trình trước đã nêu mục tiêu này rồi cắt ngắn vì chi phí. Bài báo phát hiện lại sai số do cắt ngắn, đặt tên khác cho AIS/PSR, và thay suffix thật bằng suffix tổng hợp như Cartridges. Slipstream cho thấy phần đuôi nhỏ."

| Phản biện | Đánh giá sau khi kiểm | Còn mở? |
|---|---|---|
| "RECAP mù với quan sát bác bỏ" là sai: Eq. 8 kéo dài tới lần nén kế tiếp | **Đúng.** Claim đã rút | Không, đã rút |
| SuffiCE Eq. 27 đã viết phần đuôi | Đúng. Cận dưới chỉ là "cho phần đó khác 0" | Có |
| Lỗi do nén lộ sớm (Slipstream) | Số liệu đúng, nhưng đo *lệch đầu tiên*, không đo lỗi quyết định outcome | **Có, nghiêm trọng** |
| Probe finite cho cận không phụ thuộc horizon | Chưa có. PSR cần giả định rank cho ma trận lịch sử × probe → hành động | **Có, nghiêm trọng** |
| Quan sát bác bỏ xác suất p cũng chỉ đóng góp cỡ p vào value | Đúng (Claude bổ sung). Tăng trọng số chúng chỉ hợp lệ khi có hiệu chỉnh importance, hoặc khi mục tiêu không phải kỳ vọng | **Có, nghiêm trọng** |
| Giữ bằng chứng truy cập được (SCH) có thể đủ | Chưa kiểm trên quỹ đạo thật | Có |
| Teacher đủ ngữ cảnh cũng có thể sửa niềm tin kém | **Đúng trong kill-test:** lịch sử đầy đủ thua summary trung bình ở 37/40 lịch sử | **Có, nghiêm trọng** |
| Một đoạn mẫu có variance cao | SuffiCE đã tự nêu trong phần Limitations, nên không phải phát hiện của ta | Không, đã rút |
| Probe bác bỏ có thật sự giúp? | **Không.** C − O = −0,101 [−0,165; −0,040] khi giả thuyết sai | **Quyết định loại** |

**Thành phần không tìm thấy bài trùng:** dùng quan sát bác bỏ do ta tạo ra làm probe, chấm bằng độ lệch policy, để chọn hoặc huấn luyện bộ nén. Phạm vi tìm: khoảng 16 truy vấn web và các PDF cục bộ. Đây không phải chứng minh novelty.

## Discovery 5 · Trạng thái bàn giao — REJECT
> "T-STAR đã làm điều này từ 2021. Trong coding, thí nghiệm ghép cặp cho thấy bất lợi biến mất khi test cũ vẫn qua."

Tiền đề nhân quả không đứng được trong miền có dữ liệu tốt nhất.
