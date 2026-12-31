# ST-1 · Dừng toàn cục: phát lại điểm dừng trên quỹ đạo E2 (khoá 26/12/2026, trước mọi lời gọi model)
**Hỏi gì:** tại mỗi vòng, nếu dừng ngay và trả lời từ những gì lead đã nhận thì có đúng không; luật dừng nào cho đường đúng–chi phí tốt nhất.
**Vì sao hợp lệ trên log:** dừng toàn cục chỉ cắt cụt quỹ đạo; mọi trạng thái trước lúc cắt đúng như thật. Phép này KHÔNG nói gì về dừng cục bộ (bỏ đọc chunk nhưng vẫn chạy tiếp), vì khi đó lead thấy thứ khác.
**Không mới:** khung này đã có ở 2608.13237 (Search-R1). Đây là phép đo để chọn cơ chế, không phải đóng góp.
**Dữ liệu:** 256 câu E2, đều đã mở → PHÁT TRIỂN. Không kết quả nào ở đây là xác nhận. Trần 6 được chọn sau khi xem log.

**Ba lượt:** E (trả lời từ mảnh trích), J (LLM tự xét đủ chưa), P (như E, mở nguyên đoạn nguồn của mảnh). Cùng model, cấu hình như E2.
| | Quyết định |
|---|---|
| V | đủ mọi trạng thái ở E, J, P; đáp án vòng cuối của E trùng nhánh F của E2 ≥95%; J không đọc được ≤5%; mỗi nhánh bị cắt vì hết độ dài ≤5%. Không thì không phân tích |
| K0 | trần 6 + ép trả lời − PARSER, đúng (strict): cận dưới > −3 → thành mốc bắt buộc (gồm ép trả lời); cận trên < −3 → không; còn lại chưa kết luận |
| K1 | luật học giá trị (SB) so với CẢ BỐN mốc S0–S3, đúng ở cùng chi phí: ≥ +2 điểm và cận dưới > 0 ở cả bốn → đi tiếp; cận trên < +2 ở một mốc bất kỳ → bỏ luật học với đặc trưng này; còn lại chưa kết luận |
| K2 | SB − SA (cùng đặc trưng, chỉ khác đích): khoảng nằm trong ±2 → hai cách phát biểu tương đương ở đây; cận dưới > 0 → B hơn |
| K3 | P − E ở vòng cuối: ≥ +3 và cận dưới > 0 → phát triển "mở đoạn"; cận trên < +3 → bỏ về mặt độ đúng; còn lại chưa kết luận |
S2 (đáp án lặp lại) và S3 (LLM xét đủ) là mốc phải vượt, không phải phương pháp. S2 không có biên logit nên không phải TASR; S3 là prompt của ta, không phải bản chạy lại của Stop-RAG hay S2G-RAG.
**Độ nhạy thống kê:** với 256 câu, nửa khoảng tin cậy khoảng 3–5 điểm. K1 rất có thể ra "chưa kết luận"; điều đó không chứng minh luật học vô ích.
**Xác nhận sau này:** câu HotpotQA/2Wiki/MuSiQue chưa từng dùng, tiêu chí khoá lại, chỉ chạy một lần.

**Sửa sau Codex lượt 47, trước khi chạy:** chi phí tính theo từng luật (lượt hỏi phụ chỉ tính khi luật cần, lượt E cuối tính đúng một lần, token đọc theo cỡ kho thật, cộng token lead mới); so bằng bao lồi trên, ngân sách là tỉ lệ cố định của chi phí đủ; ngưỡng của SA lấy từ lưới cố định; K2 xét "tương đương" trước; PARSER chấm không có quy tắc cứu bằng vàng; CI có điều kiện trên mô hình đã khớp. Mã cũ được thử với model giả trên đủ 998 vòng.
