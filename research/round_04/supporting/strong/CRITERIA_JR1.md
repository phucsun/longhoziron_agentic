# JR-1 · Nối có vá so với truy xuất tuần tự trên văn bản thật (khoá 26/12/2026 trước khi chạy)
MuSiQue diag 16K (tập phát triển; KHÔNG đụng 397 câu), 16 câu đầu của thứ tự UR-1 (3-4 chặng), Claude opus-5-5 effort low, cô lập. **Thăm dò, n nhỏ.**
Mọi nhánh trừ FULL dùng cùng kế hoạch VÀNG (cô lập khâu đọc và nối); không nhánh nào thấy đáp án trung gian. Lời nhắc trả lời một chặng (P1) giống nhau giữa SEQ, FWD, TWO.
- FULL: cả 16K + câu hỏi gốc, một lượt.
- SEQ (đối chứng D): mỗi chặng BM25 top 5 đoạn theo câu con đã điền giá trị vừa tìm, một lượt P1.
- OPEN (đối chứng G): bảng để ngỏ từ 4 worker (cache UR-1) + nối tất định.
- OPENL (đối chứng F): cùng bảng đó + model đọc bảng trả lời.
- FWD: nối; chặng nào đứt thì đọc lại đúng như SEQ ở chặng đó rồi nối tiếp.
- TWO (cơ chế đề xuất): như FWD, thêm danh sách ứng viên suy từ nửa phải của đường nối.
Đo: đúng (khớp chuẩn hoá, đáp án dài hơn vàng quá 3 từ thì sai), số lượt nối tiếp (độ sâu), token vào/ra, đứt mấy chặng, tập phải có chứa vàng không.
**Dự đoán:** TWO ≥ FWD + 2 câu; TWO ≥ SEQ; độ sâu TWO < SEQ.
**Bác bỏ tín hiệu hai phía:** TWO ≤ FWD (chênh 0 hoặc âm), hoặc số chỗ đứt mà tập phải chứa vàng < 1/3.
**Bác bỏ ưu thế độ đúng của trích để ngỏ:** cả FWD và TWO ≤ SEQ. Khi đó chỉ còn lợi ích độ sâu, phải đổi lại bằng tổng token.

## Phụ lục sau phản biện L65 (26/12/2026, trước khi chạy lại)
Sửa lỗi cài đặt: (1) chặng đầu phải khớp hằng trong câu hỏi; (2) bỏ bộ có giá trị bắt đầu bằng NONE / not …; (3) giữ mọi đường, chọn theo số khớp chính xác rồi theo số đường cùng đáp án, hoà thì theo thứ tự chữ cái (không phụ thuộc thứ tự hàng); (4) nhiều tham chiếu: chủ thể khớp một tham chiếu, các tham chiếu còn lại phải khớp giá trị hoặc báo không diễn đạt được. Kết quả cũ giữ nguyên ở jr1_claude.*. Tiêu chí so sánh TWO, FWD, SEQ không đổi, chấm theo cột khoá; thêm cột "bỏ định dạng, phần trong ngoặc, và mệnh đề sau dấu phẩy/chấm phẩy" áp cho mọi nhánh.
MASK-1b: yêu cầu trả đúng một mã, đưa đủ ánh xạ hằng, chấm theo ô được chọn; PLAN-ô: cùng bảng tên thật nhưng cũng phải chọn mã ô (mã | tên). Hiệu PLAN-ô − CODE mới là phần do nghĩa của tên. Giữ ngưỡng cũ.
Công theo worker: R = đáp án nối đúng (0/1) theo cùng bộ nối; D_i = R(T) − R(T bỏ đoạn i).
