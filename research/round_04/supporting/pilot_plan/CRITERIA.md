# v2 · Plan-adjacent contract-before-evict · tiêu chí ghi TRƯỚC khi có số LLM (26/12/2026)
v1 (60 câu, ../pilot_contract) được báo cáo riêng, không gộp, không cứu.
Thay đổi so với v1: (1) chỉ ghép hai nhãn kề nhau trong kế hoạch câu hỏi; (2) mã quan hệ 1 ký tự cho MỌI nhánh code;
(3) reader nhận câu thường, cùng một bộ diễn đạt cho mọi nhánh; (4) chấm exact match sau khi bỏ dấu chấm và chữ hoa;
(5) ngân sách theo tỉ lệ độ dài toàn bộ fact.
Nhánh: plan (ghép theo kế hoạch), blind (ghép mù), none (không ghép); cả plan và none đều lọc fact ngoài kế hoạch;
llm (gemma viết lại memory từ cùng fact, được dặn ghép, cùng tỉ lệ ngân sách tính theo nhãn đầy đủ).
Tình huống: reverse, random (thứ tự fact ngẫu nhiên), late (câu hỏi nối vào nút giữa chuỗi, đến sau cùng). Seed 100–139.
ĐẠT khi đủ:
 (a) reverse, 45%: plan − none >= +0.15, CI95 loại 0;
 (b) random, 45%: plan − none > 0, CI95 loại 0 (thứ tự tự nhiên hơn);
 (c) late, 45%: plan − none >= −0.05; và plan − blind >= +0.15, CI95 loại 0;
 (d) reverse, 45%: plan − llm >= +0.05.
LOẠI nếu (a) hoặc (b) sai. Cổng: none ở ngân sách 100% (reverse) >= 0.80, nếu không thì không kết luận.
GIỚI HẠN biết trước: kế hoạch câu hỏi cho sẵn; dữ liệu tổng hợp; một model.

# Khoá trước tập chính (sau 1 câu dò seed 990)
4f6dff22140ba1e452e263c2dbf52fdd8e403370  p2.py
1db173c93f9d95bf0ce21fa91e08c8c6b56af640  cbe.py
749ab3c03e30d4308bbb592b467af5c2c593d6f6  cbe2.py
f67e36f9076eed570c0fca44db12ccc5ff7d5b33  an2.py

# Ghi khi v2 mới chạy 6–8/40 câu
- Đã xem số tạm 6 câu. Không đổi code, seed, ngưỡng hay số câu.
- HẬU KIỂM (mô phỏng, sim4.py): baseline "none + dead" xoá trước ứng viên đã neo vào đầu chuỗi khác câu hỏi. Random L=3, 45%: 0,97 so với 0,95 của plan. Vì vậy dù (b) đạt, nó chỉ chứng minh hơn baseline chưa có luật dead; không được coi là hơn baseline mạnh nhất.
