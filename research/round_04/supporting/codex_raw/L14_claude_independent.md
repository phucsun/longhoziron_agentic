# Phân tích độc lập của Claude (viết trước khi đọc L14_answer.md, 26/12/2026)
Giả định mọi lỗi code đã sửa. [D] dữ kiện, [S] suy luận, [G] giả thuyết.

## Hạn chế căn bản
1. **Quyết định đặt sai chỗ.** [D] Agent đọc quyết "có/không, là ai" chỉ từ một chunk; không điểm, không so sánh giữa chunk (§2.2, F.2). [S] "Đúng thực thể" là phán đoán so sánh, nên không agent cục bộ nào đủ thông tin để quyết. Sửa prompt không chữa được.
2. **Cam kết tham lam.** [D] Truy vấn lượt k+1 dựa trên finding lượt k; chỉ có một quỹ đạo. [S] Một biến gán sai ở bước 1 làm hỏng mọi bước sau; bằng chứng ngược về sau không có đường quay lại.
3. **Giả định bằng chứng thưa.** [D] §2.1, §2.2 "only a small number of subagents return findings". [S] Khi câu hỏi cần đếm/so sánh trên nhiều chunk, finding về agent chính tăng O(T): nút cổ chai fan-in. RULER chỉ thử FWE với lượng thông tin cố định.
4. **Kênh một chiều, dung lượng 1.** [D] Truy vấn là thứ duy nhất đi xuống; mỗi agent trả một {evidence, answer}. [S] Chunk có hai bằng chứng cần thiết mất một.
5. **"Không thấy" không mang thông tin.** [S] Không phân biệt hỏi sai tên với tài liệu không có. 28% lượt trả về rỗng (32 câu đầu E2).
6. **Phát tán đều.** 67-74% lượt gọi là Unknown. [S] Có KV cache thì mỗi Unknown gần như miễn phí, nên đây KHÔNG phải mục tiêu tốt.

## Ứng viên
- **C1 · Tập gán + lan truyền ràng buộc.** Câu hỏi → đồ thị biến–quan hệ. Mỗi biến giữ TẬP ứng viên kèm nguồn; loại ứng viên bằng ràng buộc, không bằng lựa chọn của agent chính. Nguyên lý: CSP, arc consistency. Gần: HyCE-RAG, CoR (KG), PRISM.
- **C2 · Gom so sánh.** Khi có ≥2 ứng viên, hỏi lại đúng các chunk giữ chúng bằng câu phân biệt. Nguyên lý: phán đoán tương đối thay tuyệt đối. Gần: LongAgent.
- **C3 · Gom theo toán tử (mergeable summaries).** Agent chính chọn toán tử (hợp, đếm, argmax, so sánh), agent đọc trả bản ghi có kiểu, gom tất định, fan-in chặn. Gần: LLM×MapReduce, RLM, SPD-RAG.
- **C4 · Trạng thái đẩy xuống, agent đọc chủ động báo mắt xích.** Gần: XpandA, DeLM.
- **C5 · Quét một lần, nối sau (semi-join).** Hỏi mọi quan hệ trong lượt 1, nối tất định, rồi chỉ hỏi lại phần chưa nối. Giảm số lượt phụ thuộc.
**Chọn sơ bộ:** C1, với C2 là baseline đơn giản nhất. **Lo nhất:** hai tập gốc còn rất ít lỗi thật (2 trong 5 câu sai đầu là lỗi chấm).
