# P9 · viết trước khi chạy (26/12/2026)
**Câu hỏi:** ở nơi khớp từ thất bại, reader có cho thứ mà tra cứu có mở rộng từ khoá không cho được không? Dữ liệu: NoLiMa (ICML 2025), Adobe Research License, chỉ dùng nghiên cứu phi thương mại. Kim đơn, tổng hợp; bootstrap theo khuôn kim. Kết quả là sàng lọc, không phải bằng chứng hiệu quả.
**Sửa trước khi chạy (Codex lượt 31).** Kim chèn sao cho đoạn vẫn đúng 100 từ (bản đầu làm lộ đoạn vàng theo độ dài). Chấm bằng trường answer, khớp nguyên từ. Gộp khuôn thuận/nghịch thành 5 cặp. So cùng đầu ra: "tra" = BM25 với câu hỏi + từ mở rộng, top-20 (RRF chỉ báo phụ: test cho thấy nó mất 31% kim ngay cả khi mở rộng hoàn hảo) rồi MỘT lượt reader trên 20 đoạn đó; "đọc" = reader trên chunk có kim (lợi thế cho đọc: được cho biết vị trí; đọc thật phải trả ~25 lượt và chịu báo nhầm, xem `nhieu`). Xét theo thứ tự:
1. đọc < 50% → reader 4B không làm được; không dùng tập này với model này.
2. tra − 0,8·đọc > 0, dấu ổn định khi bỏ từng cặp khuôn → tra có mở rộng vẫn đủ; hạ ưu tiên C/D (chưa REJECT chỉ từ phép này).
3. đọc ≥ 70%, tra ≤ 50%, dấu âm ổn định → có vùng lượt đọc cho thứ tra không cho; phát triển thuật toán chọn hành động.
4. Còn lại → chưa kết luận.
