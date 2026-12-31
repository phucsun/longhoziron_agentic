# X1 · tương tác giữa phương pháp và cấu hình · viết trước khi chạy (26/12/2026)
**Vì sao:** phép thử độ nhạy (đã khoá, giữ nguyên) đo reader ở 2×2 {temperature 0; 0,7} × {penalty 0; 1,5}, nhưng (a) không có R5 trong vòng khép kín nên không tách được tương tác phương pháp × cấu hình; (b) ô c2 vẫn mang `top_k=20, top_p=0,95` của Modelfile, trong khi bài gốc nhiều khả năng không cắt; (c) không có phép lặp cùng cấu hình để đo nhiễu nền.
**Mẫu:** đúng 24 câu của phép thử độ nhạy (ghép cặp theo câu); không chạm 116 câu xác nhận của P8.
**Chạy thêm:** A: cP = reader T0,7, penalty 0, top_p 1, top_k 0, 3 seed; c0r, c1r = gọi lại y hệt c0, c1 trên 12 câu (nhiễu nền). B khép kín: R5 với lead penalty 1,5 và 0, mỗi ô 2 lần; PARSER gốc c0, c1 thêm 1 lần (cộng 1 lần của phép độ nhạy = 2). Temperature chỉ áp cho reader nên không tác động R5.
**Đo:** phủ đoạn vàng; đúng (tỉ lệ câu trích chạm đoạn vàng); đủ (mọi đoạn vàng của câu); nguyên văn (mảnh trích khớp từng ký tự sau khi gộp khoảng trắng); im lặng; lợi ích đọc lặp (gộp 3 seed − một seed); Sub_EM từ thẻ answer, không cứu bằng đáp án.
**Ước lượng** (bootstrap theo câu, 95%): hiệu ứng chính temperature = ½[(c3−c0)+(c2−c1)]; penalty = ½[(c0−c1)+(c3−c2)]; tương tác = (c3−c0)−(c2−c1).
**Đọc kết quả, khoá trước:**
1. Một hiệu ứng chỉ được gọi là có thật nếu CI không chứa 0 VÀ |hiệu| lớn hơn |chênh trung bình giữa hai lần gọi y hệt| (nhiễu nền).
2. Đảo hạng ở mức bằng chứng (BM25 − reader): "xác nhận" chỉ khi một ô có cận dưới > 0 và ô khác có cận trên < 0; đổi dấu điểm ước lượng thì ghi "có thể".
3. Phương pháp × penalty khép kín = (PARSER−R5 ở pp0) − (PARSER−R5 ở pp1,5). Vẫn chỉ 24 đơn vị độc lập; báo CI và số câu bất đồng, không thấy KHÔNG có nghĩa là không có.
4. |cP−c2| ≥ 3 điểm phủ và CI không chứa 0 → c2 không đại diện cấu hình bài gốc; S1–S3 phải đọc lại bằng cP.
5. Mục 1–3 có tín hiệu → mới mở rộng: chạy B1 và R5 ở cP trên 116 câu xác nhận. Không có tín hiệu → chỉ ghi giới hạn, không mở rộng.
Thiếu mẫu → không phán quyết.

## Sửa trước khi chạy (Codex lượt 35)
- Một tương phản CHÍNH duy nhất: phủ đoạn vàng c1 − c0 (bỏ penalty ở temperature 0). "Có hiệu ứng" khi CI không chứa 0 và |chênh trung bình| > chênh trung bình lớn nhất của hai cặp gọi lại y hệt. Mọi tương phản khác là thăm dò và không tự kích hoạt mở rộng, trừ đảo hạng "xác nhận" (mục 2).
- Nhiễu nền chỉ có ở temperature 0; ở 0,7 dao động giữa seed nằm trong CI, không gọi là "vượt nhiễu nền".
- Báo thêm `phuloc`: phủ sau bộ lọc Unknown gốc, là thứ lead của PARSER thật sự nhận.
- cP chỉ cho biết kết quả có nhạy với top_k/top_p trên backend này không; không phải là đã phục dựng cấu hình bài gốc.
- Hai lần lặp khép kín không độc lập hoàn toàn: lần 1 của PARSER đến từ phép độ nhạy; cùng một lần lặp thì prompt trùng dùng chung phản hồi giữa PARSER và R5 (ghép cặp có chủ ý).
- Đảo hạng quyết định bằng `phu` (khớp S3 của phép độ nhạy); `phuloc` báo kèm. Hai chỉ số cho dấu khác nhau thì ghi rõ, không phán quyết đảo hạng.

## Sửa trước khi chạy (Codex lượt 38)
- Phán quyết đảo hạng do hàm in ra, `phu` và `phuloc` bất đồng về "xác nhận" thì không phán quyết. Phần A và phần B phán quyết riêng: thiếu B không chặn A, và ngược lại.
