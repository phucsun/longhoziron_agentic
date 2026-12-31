# SIM-R · Có cần tối ưu "giữ gì, tính lại gì" không? (khoá 27/12/2026 trước khi chạy; CPU, không LLM)
**Mô hình:** đồ thị dẫn xuất AND/OR không chu trình. Lá = nguồn (chi phí đọc lại). Nút trong có 1–2 cách dẫn xuất (theo thứ hạng), mỗi cách cần vài nút con và chi phí tính. Mỗi nút có kích thước lưu. Tương lai: rút một nguồn bất kỳ của lời giải hiện tại (đều nhau). Giá trị lưu còn hợp lệ khi lời giải theo thứ hạng của nó không đổi sau khi rút. Phục hồi = tính lại đáp án đúng theo thứ hạng, chi phí = nút phải tính/đọc mới.
**Chính sách cùng ngân sách:** OPT (vét cạn); TOP2 (hai cách dẫn xuất đầu của mỗi khoá trên lời giải hiện tại, lưu theo thứ tự gần đáp án, + thu hồi kiểu Tether + tính lười); COST (đắt nhất trên kích thước); GREEDY (tham lam lợi ích biên, thuật toán chọn khung nhìn kinh điển); RAND.
**Quyết định:** khoảng cách = (chi phí chính sách − OPT)/OPT, trung bình đồ thị.
- Tốt nhất trong {TOP2, COST} ≤10% ở chế độ có chia sẻ + chi phí lệch → BỎ: luật rẻ là đủ.
- Tốt nhất trong {TOP2, COST} ≥20%, cận dưới >0, nhưng GREEDY ≤5% → bài toán đáng, nhưng thuật toán là chọn khung nhìn có sẵn; đóng góp thuật toán KHÔNG đứng riêng.
- GREEDY cũng ≥20% → còn chỗ cho thuật toán mới.
