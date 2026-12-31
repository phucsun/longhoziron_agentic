# X2 · ma trận hành động phục hồi · viết trước khi chạy (26/12/2026)
**Câu hỏi:** hành động phục hồi tốt nhất có đổi theo truy vấn, đổi đó có đoán trước được không, và có hơn một dây chuyền cố định rẻ ở CÙNG ngân sách bằng chứng không? Đoạn vàng chỉ dùng để chấm.
**Dữ liệu:** (1) NoLiMa của P9 (tra cứu theo từ hụt vì cần liên hệ ngầm); (2) các cặp (truy vấn của lead, câu) trong trace E2 trên HotpotQA/2Wiki, chỉ 140 câu đầu (không chạm 116 câu xác nhận của P8). Hai tập khác bản chất, luôn báo riêng. NoLiMa là kim tổng hợp: nó đại diện cho một câu hỏi khoa học hẹp, "đoạn cần tìm không chia sẻ từ với truy vấn và chỉ nối được bằng tri thức ngầm"; không đại diện cho QA thực tế.
**Đơn vị thành công:** đoạn vàng nằm trong 20 đoạn trả về (và 5 đoạn, báo phụ). MỌI hành động trả đúng cùng số đoạn. Ở (2), thành công = tìm được ít nhất một đoạn vàng của câu mà các truy vấn TRƯỚC đó (BM25 top-5) chưa đưa; chỉ xét truy vấn còn thiếu đoạn vàng.
**Hành động:** B = BM25; X = BM25(câu hỏi + từ mở rộng, 1 lượt gọi LLM ngắn; NoLiMa dùng lại từ mở rộng của P9, prompt đó nói rõ đoạn không dùng từ của câu hỏi nên CÓ LỢI cho mở rộng; Wiki dùng prompt trung tính); D = dense (qwen3-embedding:0.6b); H = RRF(B, D); XD = RRF(X, D); CAS = xen kẽ B, X, D cho tới đủ số đoạn (dây chuyền cố định, không chọn gì).
**Kiểm triển khai trước khi tin D:** trên câu hỏi gốc HotpotQA/2Wiki, D top-20 phải chứa ≥1 đoạn vàng ở ≥80% câu; dưới mức đó coi là lỗi cài đặt và dừng. Truy vấn thêm chỉ dẫn theo mẫu của model; đoạn văn không thêm.
**Chi phí báo kèm:** giây lập chỉ mục, giây mỗi truy vấn, token LLM.
**Phán quyết** (bootstrap theo khuôn kim ở (1), theo câu ở (2)):
1. Dư địa = oracle từng truy vấn − hành động cố định tốt nhất (chọn ngoài mẫu bằng chia 5 phần theo khuôn/câu). Tra cứu tất định nên oracle không phồng do lấy mẫu, nhưng vẫn là TRẦN.
2. Dư địa ≤ 5 điểm ở cả hai tập → không cần chính sách chọn hành động tra cứu; hướng "chẩn đoán để chọn cách tra" dừng.
3. Dư địa ≥ 10 điểm ở ít nhất một tập → thử chính sách trực tiếp ngoài mẫu (hồi quy logistic mỗi hành động trên tín hiệu quan sát được). Chỉ đi tiếp nếu thu được ≥ 1/3 dư địa và cận dưới CI của phần hơn > 0. Tập nào chỉ có 5 cặp khuôn thì kết quả chỉ là sàng lọc.
4. Chẩn đoán tường minh chỉ được xét nếu mục 3 đạt, và phải hơn chính sách trực tiếp cùng tín hiệu. Không hơn → bỏ lớp chẩn đoán.
5. LLM đọc: trên NoLiMa, đưa 20 đoạn của D, H, CAS cho MỘT lượt reader rồi so với `doc` của P9 (được cho biết đúng chunk). Nếu tốt nhất trong {D, H, CAS} − 0,8·doc > 0 và dấu ổn định khi bỏ từng cặp khuôn → tra cứu tốt hơn đã đủ; KHÔNG được nói cần LLM đọc chỉ vì BM25 thất bại.
6. Còn lại → chưa kết luận.
P9 đã khoá, giữ nguyên; X2 không sửa phán quyết của P9 nhưng giới hạn cách diễn giải nó (mục 5).

## Sửa trước khi chạy (Codex lượt 35) — thay cho mục 1–6 ở trên khi khác nhau
- Phân tích CHÍNH ở (2) là mọi truy vấn còn thiếu đoạn vàng. Mẫu "BM25 top-5 hụt" chỉ là phụ: muốn nhận ra nó phải biết đáp án.
- **Đã biết trước khi chạy (Codex tính, Claude tính lại):** trên mẫu chính Wiki, BM25 top-20 đã đạt ~97%, nên dư địa tối đa chỉ ~3 điểm. Kết quả Wiki vì vậy gần như định trước; thông tin mới nằm ở NoLiMa.
- Dư địa = oracle − hành động cố định tốt nhất trên chính mẫu, bootstrap theo nhóm có chọn lại. Báo kèm hành động cố định chọn ngoài mẫu.
- "Dư địa nhỏ" cần điểm ≤5 VÀ cận trên ≤10. Dưới 30 nhóm độc lập → chỉ sàng lọc (NoLiMa có 5 cặp khuôn). Dừng hướng chỉ khi cả hai tập đều dư địa nhỏ.
- Logistic thất bại chỉ nói về logistic với các tín hiệu này, không chứng minh chẩn đoán vô ích.
- Hoà điểm theo thứ tự giả ngẫu nhiên cố định. Đoạn BM25 điểm 0 không góp vào phép lai. Vì vậy tỉ lệ B/X ở đây khác P9 chút ít (P9 tính hoà bất lợi).
- Tra rồi đọc: so sánh chính là H, chọn trước. Kết luận tối đa: "tra cứu lai rồi đọc một lượt đạt/không đạt ngưỡng so với reader được cho biết đúng chunk", không phải "không cần LLM đọc".
- Chỉ nói "cùng số đoạn". Chi phí (embedding, BM25, lượt mở rộng, token) báo riêng; chính sách cần chạy sẵn B và D để có tín hiệu.

## Sửa lần hai trước khi chạy (Codex lượt 36)
- Vì Wiki dư tối đa 3,3 điểm và NoLiMa chỉ có 5 nhóm, X2 **không thể** cho phép phát triển phương pháp. Kết quả tốt nhất có thể: "NoLiMa có dư địa và chính sách khai thác được" → chỉ cho phép đo tiếp trên tập lớn, nhiều khuôn hơn.
- Tỉ lệ 1/3 tính trên cùng một baseline (hành động cố định chọn ngoài mẫu) ở cả tử và mẫu.
- Lưu thứ tự đầy đủ của B, X, D và chỉ số đoạn vàng để phát lại thuật toán ở tài liệu 37 mục 5.

## Sửa trước khi chạy (Codex lượt 38)
- Nhóm ít cũng phải có cận trên ≤10 mới gọi "dư địa nhỏ". Hoà điểm RRF dùng khoá giả ngẫu nhiên. Kiểm đủ đúng tập mẫu, không trùng, trước khi phán quyết.
