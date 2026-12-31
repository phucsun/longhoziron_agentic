# Nhãn của Claude (viết trước khi xem nhãn Codex) · 15 câu A sai, G đúng, 100 câu đầu
Vị trí quan sát được, chưa phải nguyên nhân gốc. Mức: Q truy vấn, T trích, L lọc, C chuyển/mất chủ thể, H hiểu sai, G gom, D dừng, S chấm/nhãn.
- hqa-19, 25, 62, 75: S. Trả lời đúng người, nhãn dùng tên đầy đủ hoặc khác cách viết.
- 2wiki-8702: S (nhãn là chương trình truyền hình, câu hỏi hỏi bài hát) + D.
- hqa-54: S hoặc H, chưa phân định (trả lời rộng hơn nhãn).
- 2wiki-2184: T (chunk 2 có đoạn Duke Alexander, truy vấn gọi đúng tên mà vẫn Unknown) + Q (nhồi nhiều quan hệ) + D.
- 2wiki-10937: T (chọn nhầm phim) + Q (rơi chữ "Film").
- 2wiki-4543: T (trích thiếu phần nơi sinh/nơi mất) + D.
- 2wiki-7206: T + D.
- 2wiki-1269: C (câu "She was the daughter of Jacob" mất chủ thể Margaret) → H → Q sai tiếp.
- 2wiki-12374: C + D + S (đoạn vàng chỉ ghi nơi SINH là Tehran, không ghi nơi mất).
- hqa-63: L (câu trích cầu nối bị xoá) + Q (không hỏi mắt xích hai) + H (nhận Billy Boy).
- hqa-70: H (bằng chứng đã tới lead).
- 2wiki-7612: D.

# Đối chiếu sau khi xem nhãn Codex
Trùng/Claude/Codex: S 5/7/5, D 6/6/7, H 3/4/5, Q 3/4/6, C 2/2/3, T 4/4/13, L 1/1/12. Lệch lớn ở T và L vì Codex ghi mọi lỗi cục bộ, kể cả lỗi đã được khôi phục; Claude chỉ ghi lỗi có vẻ liên quan kết quả.
Claude nhận từ Codex: 4543 và 7206 có nhãn mà đoạn vàng không xác nhận (đã kiểm bằng văn bản), giống 12374.
Còn lại 6/100 câu là lỗi hệ thống có nhãn được xác nhận: 2184 (T), 10937 (T), hqa-63 (L→H), 1269 (C→H), hqa-70 (H), 7612 (D).
Khác: 4 câu đúng nhưng chấm sai; 4 câu nhãn không được đoạn vàng xác nhận hoặc sai loại (8702, 4543, 7206, 12374); hqa-54 chưa phân định.
