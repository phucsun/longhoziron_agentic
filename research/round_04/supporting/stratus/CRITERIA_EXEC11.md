# EXEC-11 · Chứng chỉ biên điều kiện và khả năng tái dùng (khoá 27/12/2026, TRƯỚC khi có kết quả EXEC-10; lúc khoá mới thấy 5 mẫu EXEC-10, đều đúng)
Chạy hoàn toàn bằng mã trên các chương trình đã sinh ở EXEC-8/9/10. Không gọi model.

## Phần A. Chứng chỉ biên điều kiện (guard certificate)
**Vấn đề:** chương trình khớp lịch sử vẫn có thể sai ở phản thực vì ngưỡng nằm giữa hai giá trị đã thấy.
**Cơ chế:** với mỗi phép so sánh thứ tự (và min/max hai đối số) trong chương trình, ghi hiệu d = trái − phải khi chạy lại lịch sử. Vùng mơ hồ = khoảng giữa giá trị lớn nhất thấy ở phía thấp và nhỏ nhất thấy ở phía cao. Chạy phản thực: có d nào rơi vào vùng mơ hồ thì KHÔNG chứng nhận.
**Mệnh đề:** xét lớp chương trình cùng cấu trúc, khác nhau ở hằng số dịch ngưỡng của từng phép so sánh. Nếu mọi d của lần chạy phản thực nằm ngoài vùng mơ hồ thì mọi thành viên của lớp khớp lịch sử cho cùng kết quả phản thực. (Quy nạp theo sự kiện: trạng thái bằng nhau → d bằng nhau → cùng nhánh → ghi bằng nhau.)
**Quyết định trên EXEC-10 (chương trình khớp lịch sử):**
- Chứng chỉ có ích nếu trong các mẫu SAI, ≥ 80% bị gắn cờ, và trong các mẫu ĐÚNG, ≤ 50% bị gắn cờ.
- Mẫu sai mà không bị gắn cờ: đọc từng ca; nếu do cấu trúc thiếu luật → giới hạn của lớp giả thuyết, phải nêu.
- Ít hơn 5 mẫu sai → không phân định về độ nhạy.
So với đối chứng: bất đồng giữa các mẫu cùng hạt.

## Phần B. Tái dùng chương trình
Chương trình khớp lịch sử của EXEC-8/9 (nhánh PROG, PROG_H, CODE):
- B1: phản thực khác trên cùng vết: 6 tập con thực sự khác rỗng của 3 lệnh agent; và bỏ từng sự kiện trong 10 sự kiện user/shop chọn ngẫu nhiên.
- B2: 20 vết mới, cùng cơ chế, 60 sự kiện: đúng phản thực.
**Quyết định:** tái dùng được nếu ≥ 90% ở B1 và ≥ 90% ở B2. Chi phí khấu hao chỉ được TÍNH cho nhánh chương trình; chi phí DIRECT cho nhiều quyết định là ngoại suy, phải ghi rõ.
