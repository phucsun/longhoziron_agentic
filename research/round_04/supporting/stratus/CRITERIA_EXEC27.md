# EXEC-27 · Tiêu chí xác nhận: đối thủ có đích
Bản nháp cũ (16 cơ chế, giả thuyết chính là mức chứng thực) nằm ở CRITERIA_EXEC27_nhap.md, chưa từng khoá, không dùng.

**Câu hỏi.** Khi mọi chương trình sinh ra đều khớp nhật ký nhưng có thể cùng sai, buộc model tìm chương trình khớp nhật ký mà *đổi kết quả phục hồi* có chỉ ra ô sai tốt hơn việc lấy thêm mẫu độc lập hay mẫu đa dạng không?

**Điều đã nhìn khi phát triển (12 cơ chế 1300–1311, chế độ "sau").** Rủi ro ở độ phủ 75%: độc lập 12,9; đa dạng 10,7; chứng thực 8,8; bốn biến thể có đích 4,4 (TGT: điểm chứng thực theo dòng), 5,4 (TGT0: không điểm), 9,2 (TGTQ: điểm theo quyết định), 5,2 (TGTA: mọi lần gọi có đầu vào đổi, không điểm). Hiệu TGTA − độc lập −7,6 [−13,6; 1,2]; gỡ khi hỏi +3,2 [−3,4; 8,1]. Bốn biến thể đều đã được xem, chưa tách được chênh lệch thật với dao động lấy mẫu.
Chọn TGTA vì lý do cấu trúc: danh sách của ba bản kia lọc theo h0, nên bỏ sót 8/27 lần gọi h0 sai. Điều kiện nhận (số đối thủ khớp không giảm) đặt trước khi chạy TGTA.

**Dữ liệu xác nhận.** 32 cơ chế mới 1500–1531, vết 12000–12031, chế độ "sau" (chỉ có nhật ký từ lúc agent ghi). Cùng bộ sinh luật với phát triển, nên chỉ xác nhận TRONG họ này. Model claude-opus-5-5, effort low, qua CLI thuê bao.

**Nhánh.** h0 = PROG, một chương trình sửa dần tối đa 3 vòng. Độc lập = h0 + 3 mẫu PROG. Đa dạng = h0 + 3 chương trình DIV. Có đích = h0 + 3 chương trình TGTA: được cho mọi lần gọi có đầu vào đổi khi bỏ agent và ghi của h0 ở đó, buộc khớp nhật ký mà khác trạng thái cuối, một vòng sửa. "Có đích" là cả gói này; thí nghiệm không tách từng phần. Không nhánh nào thấy luật thật. Bản không khớp nhật ký, thiếu, hoặc không chạy được bị bỏ khỏi kho nhưng không loại cơ chế.

**Thống kê.** Đơn vị là cơ chế; bootstrap ghép cặp 1.000 lần (hạt 1), khoảng 95%, dùng cận chưa làm tròn. Mẫu bootstrap có mẫu số bằng 0 thì bỏ và đếm.
Rủi ro: trên các ô h0 sửa, xếp theo tỉ lệ bản trong kho đồng ý với h0; hoà lấy kỳ vọng. AURC tính theo hoi.py.
Hỏi: chọn TRƯỚC b lần gọi theo tỉ lệ đối thủ ghi khác h0, hoà thì trung bình 20 hoán vị dùng chung; rồi chạy lại một lượt, các lần gọi đó dùng ghi thật (GIẢ LẬP môi trường chạy thử một bên ghi). Không thích nghi. Gỡ = 100·(1 − tổng ô còn sai TB của b = 1, 2, 3 / tổng ô hư hại).

**Chính (cần cả hai để nói cơ chế có đích giúp phát hiện VÀ sửa).**
- H1 phát hiện: rủi ro ở độ phủ 75%, có đích − độc lập, cận trên < 0.
- H2 sửa được khi được hỏi: gỡ, có đích (3) − độc lập (3), cận dưới > 0. Số phát triển cho thấy phép này yếu lực; trượt không chứng minh là không có hiệu quả.

**Phụ, quyết định phạm vi tuyên bố.**
- H3 đích hay chỉ là đa dạng: H3a như H1, H3b như H2, thay độc lập bằng đa dạng. Trượt a thì không quy lợi ích phát hiện cho đích; trượt b thì không quy lợi ích sửa.
- H4 có thêm gì ngoài tín hiệu miễn phí: rủi ro 75%, (có đích + chứng thực) − chứng thực, cận trên < 0. Kèm báo gỡ của có đích − chứng thực, không đặt ngưỡng.
- H5 khi không hỏi được: gỡ của "chỉ sửa ô nhất trí" và "đa số" (hoà thì theo h0). Dự đoán trước: có đích KÉM độc lập. Chỉ báo.
- H6 chi phí: token vào và ra từng nhánh, gồm h0. Chỉ báo.
Đối chứng tầm thường (doichung.py): rủi ro của có đích phải tốt hơn khi hoán vị điểm nghi trong cơ chế ở ≥ 95% số hoán vị; nếu không, H1 không được đọc là "định vị đúng chỗ".
Báo thêm AURC, độ phủ 50%, bốn trường hợp h0/đối thủ, số ô không gắn được lần gọi. Không hiệu chỉnh đa so sánh cho H3–H4; gọi rõ là phụ.

**Chưa đủ dữ liệu:** trong các ô h0 SỬA, ô sai dưới 20 hoặc nằm ở dưới 8 cơ chế → không kết luận H1, H3a, H4.
**Loại cơ chế khỏi mọi nhánh, và đếm:** (a) h0 không khớp nhật ký; (b) lỗi gọi model còn sót sau khi thử lại 1 lần trong lượt chạy và thêm 1 lượt chạy lại.

**Nếu trượt, quy về:** sinh (kho không có giá trị đúng ở ô sai) / biểu diễn (bản thật viết được nhưng không khớp nhật ký) / tìm kiếm (đối thủ khác h0 ở chỗ khác ô sai) / ước lượng bất định (ô sai bị nghi nhưng xếp dưới ô đúng) / quyết định (xếp đúng nhưng hỏi một lần gọi không sửa được ô). Sửa đúng thành phần đó ở vòng sau, trên dữ liệu phát triển.
