# CP-1 · Ràng buộc từ hai phía có cứu được mắt xích văn bản không nói thẳng? (khoá 26/12/2026 trước khi chạy)
Ca: mọi chỗ đứt trong UR-1 (câu chuỗi thẳng, không phải chặng cuối) mà cả bảng để ngỏ lẫn câu hỏi gắn biến chặt đều hụt. Văn bản: đúng đoạn ~4K token chứa bằng chứng vàng.
- STRICT: câu hỏi gắn biến, phải nói thẳng (đã chạy, = 0 theo định nghĩa chọn mẫu).
- LOOSE: như trên nhưng được suy luận từ văn bản, luôn trả lời tốt nhất kèm mức chắc. **Đối chứng heuristic phải thắng.**
- TWO: đưa tập ứng viên lấy từ phía phải của phép nối, chọn một hoặc NONE.
- TWO−: như TWO nhưng bỏ giá trị vàng khỏi tập. Đúng = NONE. Đo ghép nhầm.
**Giữ cơ chế** nếu TWO − LOOSE ≥ 15 điểm trên ca có giá trị vàng trong tập, và TWO− trả NONE ≥ 70%. **Bỏ** nếu TWO ≤ LOOSE. n < 15 ca: chỉ báo ca, không kết luận.
Chọn mẫu theo lỗi của STRICT nên không so được STRICT với các nhánh khác. Báo thêm nguy cơ "suy luận đứt đoạn": đáp án có thể lấy từ phía phải mà bỏ qua chặng đầu.
