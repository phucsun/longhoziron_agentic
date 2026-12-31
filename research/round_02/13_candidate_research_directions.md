# 13 · Các hướng đã xét

| # | Hướng | Core insight dự kiến | Quyết định | Điều quyết định |
|---|---|---|---|---|
| 1 | Lịch sử lỗi nhiễm ngữ cảnh | Lỗi hại qua *bản ghi*, không chỉ qua trạng thái | REJECT | Trùng |
| 2 | Phạm vi áp dụng skill | Tương phản trong một task không xác định được phạm vi | REJECT | Trùng, và hiếm trong lỗi thật |
| 3 | Phân rã độ không ổn định | Gán Pass@1−Pass^2 cho từng bước | REJECT | Công cụ đã có, lợi ích nhỏ |
| 4 | Nén giữ khả năng đổi ý | Kiểm summary bằng quan sát bác bỏ | REJECT | Kill-test ngược dấu; phần mới mỏng |
| 5 | Trạng thái bàn giao | Học skill theo giá trị trạng thái cuối | REJECT | Tiền đề nhân quả bị bác bỏ |

Ý tưởng phụ cũng bị loại: tín hiệu belief entropy (MMPO 2605.30159), hazard hằng hay tăng (2611.32415), teacher đủ ngữ cảnh (P5).

## Sáu câu hỏi cho hướng mạnh nhất (Discovery 4)
1. **Vì sao cách hiện tại thất bại?** Dự kiến: mục tiêu trên đoạn ngắn không thấy lỗi chỉ lộ khi có quan sát trái chiều.
2. **Ở đâu trong kiến trúc?** Reward của compactor.
3. **Đổi giả định nào?** Từ "khớp hành vi trên tương lai đã xảy ra" sang "khớp phản ứng trên các tương lai có thể xảy ra".
4. **Insight mới?** Chỉ còn việc dùng quan sát bác bỏ làm probe.
5. **Vì sao hoạt động?** **Thí nghiệm không ủng hộ.** Chọn theo probe bác bỏ cho summary kém hơn khi giả thuyết sai.
6. **Tổng quát hoá?** Chưa kiểm.

## Research question và giả thuyết đã kiểm
- **RQ:** với cùng độ dài và số chuỗi, probe bác bỏ có chọn được summary tốt hơn probe thường không?
- **H1:** có, nhất là khi giả thuyết dẫn đầu sai. **Kết quả: ngược dấu ở nhóm đó.**
