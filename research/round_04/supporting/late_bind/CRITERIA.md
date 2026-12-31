# Ghi câu trích, gán chủ thể muộn · tiêu chí khoá TRƯỚC khi chạy (26/12/2026)
Tình huống: đọc MỘT lượt, không được mở lại tài liệu. (Nếu được mở lại, BM25 với tên đã điền đạt recall@3 = 0,87 và là đối thủ khác.)
Đơn vị: (câu, bước >= 2), 20 câu MuSiQue mới (rest.json[20:40]); mỗi bước một đoạn hỗ trợ và một đoạn nhiễu có BM25 cao nhất theo câu hỏi đã điền tên. gemma3:4b, nhiệt độ 0. Tên vàng: đo TIỀM NĂNG.
 triple: hỏi riêng bước, [X] chưa điền, xuất "X | đáp án". Chỉ dùng được nếu X khớp tên vàng.
 quote : hỏi riêng bước, [X] chưa điền, xuất câu trích <= 25 từ; khi biết tên, hỏi lại trên câu trích.
 raw   : KHÔNG LLM lúc ghi: lưu <= 25 từ của câu trùng từ (idf) nhiều nhất với câu hỏi chưa điền; khi biết tên, hỏi lại như trên.
Đúng: token F1 >= 0.5 với đáp án vàng (chặt hơn hàm sim cũ). Nhiễu: trả về đáp án khác NONE trên đoạn nhiễu.
ĐẠT khi: quote − triple >= +0.14, CI95 (bootstrap theo câu) loại 0; nhận nhiễu tăng <= 0.07; VÀ quote − raw >= +0.05.
Nếu quote − raw < 0.05: phần LLM khi ghi là thừa, BỎ ②.
8d7db66783ce98fa0a0d3e1840e9fcb774fe03e2  lb.py
