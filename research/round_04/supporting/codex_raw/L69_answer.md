**Phán quyết: MAJOR REVISION.** Chọn A như một thử nghiệm chẩn đoán có giới hạn là hợp lý. Chưa đủ bằng chứng để loại B, ưu tiên A hơn C hoặc giải thích định lượng khoảng cách 2/16 → 12/16.

### CRITICAL

1. **Can thiệp vàng làm yếu nghiêm trọng kết luận về phép nối.** `gap_oracle.py:6–16` thêm trực tiếp cặp vàng, kể cả đáp án cuối câu 4, 5, 13. RN ghi đè Zaragoza thành Aragon ở câu 11 và điền đáp án cuối câu 12. Câu 7 còn đồng nhất loại đội bóng với tên trò chơi NFL (`cases.json`). Không phải cả 16 câu đều được nhét đáp án, nhưng 16/16 chủ yếu chứng minh khả năng đi theo đường đã dựng. **Sửa:** tách đổi tên, đổi cấu trúc, bổ sung giá trị và bổ sung đáp án cuối. Bỏ kết luận “phép nối không hỏng”.

2. **Không có thước đo thống nhất cho khoảng cách.** `../jr1b_claude.json` có tổng `OPENL.ok` **11**, `R` **2**, còn §6 báo **14 và 3**. `gap_oracle.py:7–10` chấp nhận chuỗi con hai chiều, khiến Germany đúng với East Germany, 2012 đúng với cả câu chứa tháng 4. `cite.txt` tính câu 16 đúng, 12 sai, bản thảo đảo hai nhãn. **Sửa:** chấm lại mọi phương pháp bằng cùng quy tắc, công bố từng câu và tách điểm gốc khỏi điểm duyệt tay. Chưa phân bổ 3–4 và 7–8 câu cho nguyên nhân.

### MAJOR

3. **“0 cạnh bỏ sót” chưa được xác lập.** `oracle.txt` khớp 25 S, 14 A, 12 I, 1 W, nhưng `gap_oracle.py:4` gán nhãn thủ công. Câu 11 có Aragon trong nguồn nhưng bảng chỉ có Zaragoza. Thiếu chú giải độc lập để xác minh 47/52. Báo “0 nhãn M theo chú giải hiện có”, tách lỗi trích, kế hoạch, biểu diễn và ghép.

4. **Đồng xuất hiện chỉ là giả thuyết.** `bindctl.py` và `cooc.py` nhận cả trường hợp từ đầu đáp án xuất hiện trong lời giải thích. `bindctl.txt` còn có “West Norlandy”. 13/16 khớp log nhưng quan hệ không gán nhãn chưa chắc sai. `rename.json` tính đúng cả lời từ chối. Chấm lại đáp án riêng, thêm địa danh cạnh tranh và báo RENAME theo tiêu chí khóa.

5. **Phép quyết định thiên vị nối.** §12 chủ động làm bảng vượt cửa sổ model. Cho model chia bảng, truy xuất, ghi nguồn và từ chối với ngân sách tương đương. Khóa trước cách xử lý hòa, kết quả trung gian và độ bất định. Giữ E cho công bố.

### MINOR

6. **§10:** tổng token và số vòng khớp JSON. 8,4K và 9,7K là ước lượng chia đều. Số liệu hư cấu chưa kiểm được. §9 khớp mô phỏng, nhưng chưa chứng minh tham số “gần thực tế”. `test_regress.py` không tái hiện kiểm 14 bảng thật hoặc 41/20.000 bất đồng. Gắn nhãn chưa xác minh.