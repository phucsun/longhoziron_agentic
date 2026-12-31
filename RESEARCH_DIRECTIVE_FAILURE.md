# Chỉ dẫn thường trực: hiểu thất bại trước khi loại ý tưởng
Người dùng giao ngày 26/12/2026. Bổ sung cho `RESEARCH_DIRECTIVE.md`, áp dụng cho mọi hướng sau này. Bản tóm tắt để làm việc, không thay nguyên văn.

1. **Kết quả âm hoặc trung tính là quan sát cần giải thích.** Trước khi REJECT phải trả lời: phần nào chạy đúng, phần nào không, vì sao, giả định nào vỡ, sửa nhỏ nhất là gì, dự đoán kết quả ra sao, phép thử rẻ nhất.
2. **Định vị cấp thất bại:** (1) mã, (2) tham số, (3) biểu diễn, (4) cơ chế, (5) giả định, (6) phạm vi áp dụng, (7) phép đo, (8) giả thuyết gốc. Chỉ kết luận cấp 8 khi đã phân biệt với các cấp hợp lý khác. Không cần thử mọi khả năng vô căn cứ.
3. **Phân tích cả thắng và thua** so với baseline (G1 cùng đúng, G2 cứu được, G3 làm hỏng, G4 cùng sai). Không kết luận chỉ bằng số trung bình. Mẫu hình tìm thấy phải kiểm trên dữ liệu độc lập.
4. **Phân rã thành phần:** hoạt động / một phần / có điều kiện / vô hiệu / có hại / chưa kiểm. Giữ phần đã chứng minh có giá trị.
5. **Dùng oracle để chẩn đoán**, không bao giờ trong phương pháp thật. Oracle phù hợp mà vẫn không lợi → bằng chứng mạnh để bỏ trong phạm vi đó.
6. **Mỗi lần sửa ghi:** hỏng gì, vì sao, bằng chứng, đổi gì, dự đoán, cách bác bỏ, lỗi mới có thể sinh ra. Đổi ít nhất có thể; không tuning vô hướng.
7. **Claude và Codex phân tích độc lập**, một bên phản biện, một bên sửa phương pháp, rồi phản biện chéo.
8. **Quyết định:** KEEP, REPAIR, REFINE, CONDITIONAL USE, REFORMULATE, HOLD, REJECT. REJECT phải ghi: bác đúng cái gì, giả định nào đã kiểm, bằng chứng, phần còn dùng được, giải thích khác đã xét, điều gì cho phép mở lại.
9. **Không cứu bằng mọi giá.** Chỉ sửa tiếp khi có giải thích hợp lý, bằng chứng đúng một phần, thay đổi kiểm được, lợi ích dự đoán đáng kể, chi phí hợp lý. Tách thăm dò với xác nhận; không dùng một tập giữ lại cho cả hai; lưu mọi kết quả âm; không đổi metric hay ngưỡng để ra số dương.
10. **Báo cáo ngắn A–I** cho mỗi phương pháp quan trọng có kết quả âm/trung tính: giả thuyết gốc, kết quả, cái gì chạy, cái gì không, nguyên nhân khả dĩ, chẩn đoán thành phần, cách sửa, phép bác bỏ, quyết định.

## Bổ sung 26/12/2026 (người dùng)
- Giữ thành phần đã có ích; không mặc định đổi hướng khi một bộ ước lượng hỏng.
- Tách ba niềm tin: bằng chứng ở đâu / đã đủ chưa / đọc thêm có đáng không. Tách dừng cục bộ và dừng toàn cục. Bớt chunk trong một truy vấn không suy ra bớt chi phí toàn trình.
- Không quy nguyên nhân cho "mẫu nhỏ" khi chưa tách H1–H10 (mẫu, thông tin, biểu diễn, mô hình, đích, hiệu chuẩn, ngưỡng, lệch phân phối, độ phức tạp, lệch với kết quả cuối).
- "Hỏi LLM đã đủ chưa" là mốc phải vượt, không phải đóng góp.
- Trước khi diễn giải kết quả belief vị trí ở 112K: báo dư địa, phân bố hạng, số quyết định khó, nhu cầu lặp lại, tỉ lệ bước mà lịch sử có thể giúp.
- Mỗi vòng nghiên cứu phải ra một phiên bản cải tiến cụ thể, hoặc một kết luận có bằng chứng về lý do ngừng.
- Codex kiểm lại mọi chỉnh sửa cuối trước khi dùng cho quyết định quan trọng.
