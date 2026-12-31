# Contract-before-evict · tiêu chí ghi TRƯỚC khi chạy
Memory = danh sách cạnh `đầu|nhãn|đuôi`, ngân sách B ký tự (áp như nhau cho mọi nhánh).
Khi vượt B: cách thường xoá cạnh cũ nhất. Phương pháp: trước khi xoá, ghép cặp cạnh tại nút trung gian bậc 2
không có trong câu hỏi (A|r1|X + X|r2|B -> A|r1>r2|B), cũ trước, tới khi vừa B; vẫn tràn mới xoá cạnh cũ nhất.
Nhánh: contract; nocontract (y hệt, bỏ bước ghép); rewrite (kiểu MemAgent); mergeprompt (rewrite được dặn ghép fact
và bỏ trung gian); mhm (2 head, mỗi head B/2, LRU, bản rút gọn của 2607.01523).
Dữ liệu: 4 chuỗi công ty->người lập->vợ/chồng->thành phố, 20 thành phố, tên đủ họ, 2 câu nhiễu mỗi chunk.
Hai thứ tự CÙNG fact: linkable (sinh, cưới, lập) và unlinkable (sinh, lập, cưới; hai chunk đầu không có nút chung).
Chỉ số: greedy exact match, 40 câu, bootstrap ghép cặp CI95.
ĐẠT khi đủ: (a) linkable, B=180: contract-nocontract >= +0.10, CI loại 0;
(b) lợi ích co lại ở unlinkable B=180: hiệu của hiệu >= +0.10, CI loại 0;
(c) linkable B=180: contract >= mergeprompt + 0.05 (nếu không thì chỉ cần prompt);
(d) B=260: |contract-nocontract| <= 0.05 (không hại khi dư chỗ).
LOẠI nếu (a) sai. Không đổi chỉ số, B hay seed sau khi xem kết quả. Khâu dò kỹ thuật dùng seed 900+.

## Sửa sau khâu dò kỹ thuật (3 câu seed 900–902), TRƯỚC tập chính (seed 0–39)
1. Một lượt gọi rút kiểu quan hệ từ câu hỏi (schema), đưa cho MỌI nhánh; cạnh ngoài schema khó lọt vào.
2. Ghép không phụ thuộc chiều cạnh (nhãn ngược ghi ~r).
3. Khi buộc phải xoá: cạnh không chứa thực thể của câu hỏi bị xoá trước, cũ trước (cả hai nhánh code).
4. Reader được suy luận ngắn rồi ghi `Answer:`; dùng chung cho mọi nhánh.
5. B=260 không phải mức dư chỗ (ba chunk cần khoảng 360 ký tự). Điều kiện (d) dời sang B=400. B chính vẫn 180; 120 và 260 chỉ báo cáo.

## Sửa lần hai (sau dò seed 903–905, vẫn trước tập chính)
6. gemma3:4b tự rút schema chỉ được một hop, nên cho sẵn schema đúng (3 quan hệ) cho MỌI nhánh. GIỚI HẠN: pilot không chứng minh phương pháp tự tìm được schema.
7. Bỏ B=120 để giảm thời gian. B chính vẫn 180.
8. Cổng kỹ thuật: ở B=400 nocontract phải đạt >= 0.70, nếu không thì pilot không kết luận được gì.

## Sửa lần ba (sau mô phỏng trích hoàn hảo seed 5000+, vẫn trước tập chính)
9. Xoá "cũ trước" là baseline rơm: luôn xoá nơi sinh. Cả contract lẫn nocontract nay xoá TRỌN một chuỗi ứng viên không dính câu hỏi (cũ trước). So sánh chính dùng nhánh này. Bản cũ trước giữ lại làm nocontract_fifo, chỉ báo cáo.
10. Trích từng câu, dùng chung cho các nhánh code.
11. Trần theo mô phỏng: linkable +0.31 (B=120), +0.21 (B=180), 0 (B=400); unlinkable 0 ở mọi B. B chính vẫn 180. Lưới B: 120, 180, 400. Tăng lên 60 câu (seed 0–59) vì trần +0.21 thấp hơn dự kiến ban đầu.
Các điều kiện (a)–(d) và ngưỡng giữ nguyên.
12. (trước tập chính) rewrite, mergeprompt, mhm cũng nhận fact đã trích, không phải câu thô, để mọi nhánh có cùng đầu vào.
Sau dòng này không sửa cbe.py nữa.
1db173c93f9d95bf0ce21fa91e08c8c6b56af640  cbe.py
4733f72598ad5e97185afe3feda376cafee6785e  an.py
