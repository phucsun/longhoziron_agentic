# Đếm lỗi "chưa từng ghi" trên model mạnh · khoá trước khi chạy (26/12/2026)
- Người dùng duyệt tối đa 20 phiên Claude con: 5 câu x 4 lượt. Script chặn cứng ở 20 lần gọi, kể cả lần lỗi.
- Câu: musique/rest.json [48,49,50,52,53]. Bỏ 51 vì trùng hai bước cuối với 49. Claude chính đã thấy đáp án vàng, phiên con thì không.
- Mỗi phiên mới, không công cụ, không CLAUDE.md, chỉ nhận câu hỏi + memory + 5 đoạn hiện tại. Không cho các bước giải. Memory <= 400 ký tự, vượt thì cắt. Lượt 4 trả thêm câu trả lời.
- Mỗi bằng chứng vàng (16 cái) chấm: CHƯA GHI (không có trong memory ngay sau lượt đọc nó), MẤT (đã ghi, không còn ở m4), CÒN. Phải có đúng quan hệ, không chỉ có tên đáp án.
- "Đến sớm" = đoạn nằm ở lượt trước lượt của ít nhất một bước đứng trước nó trong chuỗi: 10 cái.
- **Chỉ số chính: số CHƯA GHI trong 10 bằng chứng đến sớm.** <= 1: bỏ hướng C. >= 3: theo tiếp. 2: chưa kết luận.
- Báo thêm: MẤT, số câu đúng, độ dài memory. Claude và Codex chấm độc lập rồi đối chiếu.
- Giới hạn: n = 5; phiên con có thể biết sẵn sự kiện từ huấn luyện.
