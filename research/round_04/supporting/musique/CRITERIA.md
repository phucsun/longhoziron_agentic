# MuSiQue · tiêu chí khoá TRƯỚC khi có số trên 100 câu test (26/12/2026)
Dữ liệu: 100/273 câu 3–4 bước chuỗi thẳng có hai bằng chứng nối được đến trước bằng chứng đầu chuỗi; 20 đoạn, thứ tự gốc. Dev: 12 câu khác.
Phần A (cơ chế): fact vàng tại đoạn hỗ trợ, nhiễu do gemma3:4b trích từ 16–17 đoạn còn lại. Phần B (trọn gói): mọi fact do gemma trích.
Thay đổi so với file 27: tách A/B, vì trên dev gemma3:4b và 12b không trích đủ chuỗi nào (0/5 mỗi model). Plan lấy từ nhãn MuSiQue. Ngân sách 45% tính theo ký tự, không phải token.
Nhánh: ghép / giữ (nối chuỗi không mất thông tin), mỗi loại hai luật xoá: short (xoá fact lẻ trước), long (xoá chuỗi dài trước); llm (viết lại, 4 lượt); đủ (100%); đọc thẳng (20 đoạn).
Chọn trên dev (7 câu): ghép-short là cấu hình chính.
CHÍNH, phần A: EM(ghép-short) − max(EM giữ-short, giữ-long) >= +0.10, CI95 loại 0 -> TIẾP TỤC. Không đạt -> BỎ hướng ghép.
Phụ: cùng so sánh trên "còn đường suy luận". Phần B báo cáo, không dùng để cứu A.
Dự đoán của Claude, ghi trước: KHÔNG đạt, vì trên dev giữ-short ngang ghép-short.
Cổng: A "đủ" phải còn đường suy luận >= 0.95.
058fc19956c3494936c8a0bb3944b618d8b4f2d2  arms.py
02a40d312e560ce1820b47315b69478e9f91090e  main.py
0950fcca85cbcca68645612b8217ca12cf66a5a8  run.py
695519b686a51f9feb439eec80a15a39af8671ad  an.py
c54eaab44770dc4889087af2b5c77b9226e1dc8c  ext2.py

Trước tập chính: tách "đọc thẳng" thành lượt riêng (chỉ đổi thứ tự chạy, không đổi nhánh hay chỉ số).
5c6afa8e9e6d55d459726bdd94c5660b169067a6  run.py
