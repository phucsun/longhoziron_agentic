# EXEC-10 · Bất đồng giữa các chương trình khớp lịch sử có báo trước phục hồi sai không? (khoá 27/12/2026 trước khi chạy)
**Tự đánh giá (mục 19.6).** Câu hỏi: dữ liệu quá khứ xác định mốc phản thực tới đâu? Hạn chế: STRATUS coi mốc là đã biết. Giả định thách thức: A2. Cơ chế: tập chương trình khớp lịch sử thay cho một mốc duy nhất; chỉ chứng nhận khi chúng thống nhất. Vì sao có thể tốt hơn: nhiều chương trình cùng khớp nhưng khác phản thực chính là phần chưa nhận dạng được. Bỏ heuristic còn lại: biểu diễn + luật chứng nhận. Tổng quát: không phụ thuộc cửa hàng.
**Môi trường:** EXEC-8 với luật nền có tham số ngẫu nhiên theo hạt giống và điều kiện hiếm gặp (ngưỡng chiết khấu, ngưỡng xả hàng, đơn lớn phải duyệt, trần nhập hàng); 60 sự kiện. Agent làm lệch miền dữ liệu, nên phản thực có thể rơi vào vùng lịch sử chưa từng thấy. Hạt giống 900–909.
**Nhánh (Opus 5.5):** PROG low, 4 mẫu độc lập mỗi hạt; DIRECT_H, 3 mẫu mỗi hạt.
**Chứng nhận:** thống nhất = mọi mẫu khớp hết lịch sử (PROG) cho cùng trạng thái phục hồi, cần ≥ 2 mẫu. DIRECT_H: 3 mẫu giống nhau.
**Quyết định:**
- G (chứng nhận có giá trị): trong các hạt PROG thống nhất, ≥ 90% đúng; VÀ trong các hạt bất đồng, tỉ lệ mẫu đúng thấp hơn rõ (≤ 60%).
- Nếu ≥ 2 hạt thống nhất nhưng sai → chứng nhận không đáng tin: mọi mẫu cùng thiếu một luật chưa từng quan sát. Khi đó cần tín hiệu độ phủ, không chỉ bất đồng.
- So với DIRECT_H: báo số ca đúng và độ tin của "3 mẫu giống nhau". Không hơn → nói rõ.
- Không có hạt nào sai hay bất đồng → phép thử không phân định.
**Phân loại lỗi (chẩn đoán, có dùng oracle):** với mỗi hạt sai, luật cần cho phản thực đã từng xuất hiện trong lịch sử chưa. 10 hạt là sàng lọc.
