# FUT-1 · Trạng thái nén có đủ cho tương lai có can thiệp? (khoá 27/12/2026 trước khi chạy; thăm dò, đo dư địa)
**Câu hỏi:** bộ nhớ ghi đè kiểu MemAgent được giữ theo câu hỏi. Khi một báo cáo đã đọc bị rút, trạng thái đó có còn đủ để suy lại không? Nếu không, lời nhắc hoặc nhật ký thô có lấp được không?
**Dữ liệu:** thế giới hư cấu, 28 báo cáo, 8 đoạn; chuỗi 3 chặng; thứ bậc audit > inspection > memo; đáp án do mã tính. Tương lai: none, rev1/rev3 (rút báo cáo chặng 1/3, đáp án đổi), pres2 (rút chặng 2 nhưng còn chống đỡ độc lập, đáp án giữ), irr (rút báo cáo không liên quan). Cùng một bộ nhớ cho mọi tương lai.
**Nhánh:** GOAL120 (lời nhắc kiểu MemAgent, ≤120 từ), CARE120/CARE60 (thêm lời nhắc giữ lại những gì cần để suy lại), LOG (GOAL120 + BM25 12 báo cáo từ nhật ký thô), RAW (đọc lại toàn văn, trần). Quá số từ thì cắt.
Đây là mô phỏng cơ chế ghi đè bằng lời nhắc, KHÔNG phải MemAgent đã huấn luyện; không dùng để nói về điểm của MemAgent.
**Điều kiện hợp lệ:** RAW ≥90 ở cả hai nhóm và GOAL120 ≥80 ở `none`; nếu không thì phép thử không đọc được.
**Quyết định (nhóm "đổi", 16 thế giới, bootstrap theo thế giới):**
- CARE120 ≥ RAW−10 → lời nhắc là đủ → BỎ đề xuất đổi mục tiêu huấn luyện ở dung lượng này; xem CARE60: nếu RAW−CARE60 ≥20 và cận dưới >0 → chỉ còn chế độ dung lượng chặt.
- LOG ≥ RAW−10 → nhật ký thô + tra lại là đủ → chỉ còn ý nghĩa khi không giữ được nhật ký hoặc tra đắt.
- Cả CARE120 và LOG đều kém RAW ≥20, cận dưới >0 → có dư địa cho cơ chế mới.
- Khác → chưa kết luận.

## Sửa trước khi chạy (27/12/2026, sau Codex 73; bản cũ `fut1_v1_chua_chay.py` chưa từng chạy)
- Bộ ghi GOAL không còn được nhắc về việc rút báo cáo. Ngân sách thêm trần ký tự 7×số từ. Chặng có chống đỡ độc lập xoay theo thế giới; tương lai đổi tên: none, chgA, chgB (đổi), pres (giữ), irr.
- LOG thay bằng SEQLOG: tra nhật ký thô tuần tự 3 chặng × 4 báo cáo, không dùng bộ nhớ. 24 thế giới.
- **"Đủ"** nay cần cận trên của RAW−đối chứng ≤10 ở CẢ hai nhóm; "có dư địa" cần cả CARE120 và SEQLOG kém RAW ≥20 ở nhóm đổi, cận dưới >0; "chế độ dung lượng chặt" dùng CARE60 với cùng ngưỡng. Khác → chưa kết luận.
- Đo thêm tỉ lệ báo cáo thuộc nhánh thay thế còn trong bộ nhớ (có cả hai tên).
