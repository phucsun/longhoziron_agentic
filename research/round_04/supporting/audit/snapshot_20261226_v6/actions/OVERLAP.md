# Câu hỏi nào đã dùng ở đâu (kiểm bằng ID và nội dung câu hỏi)
| Nhóm | Phép | Số câu | Trạng thái |
|---|---|---:|---|
| A | E2, B1, ST-1, AX-1 | 256 | đã xem, đã dùng để phát triển và chọn ngưỡng |
| B | P8 14K câu 0–140, recov Wiki | 140 | nằm trọn trong A |
| C | P8 14K câu 140–256 ("xác nhận") | 116 | nằm trọn trong A |
| D | P7, P8 112K | 24 | ngoài A |
| E | sensitivity, X1 | 24 | nằm trong A |
| F | P9, recov NoLiMa | 58 mẫu / 24 câu | bộ khác |
| **G** | **dành cho ST-2: MuSiQue 16K test** | **397** | chưa chạy, chưa chọn ngưỡng trên đó |

**Nhóm C không phải "chưa từng thấy".** Tiêu chí P8 khoá trước khi có kết quả R5/RA trên C, nên so sánh nhánh vẫn hợp lệ với tiêu chí đó. Nhưng quỹ đạo PARSER của C đã được mở ra phân tích. Từ nay gọi C là "kiểm lại có tiêu chí khoá", không gọi là xác nhận độc lập.

| Mức | Nhóm đạt |
|---|---|
| người làm chưa xem kết quả | D (trước P7), G |
| chưa dùng để phát triển phương pháp | D, G |
| chưa dùng để chọn ngưỡng | D, G |
| đủ điều kiện xác nhận độc lập | chỉ G |

G loại 3 câu: 2 câu có trong dữ liệu MuSiQue vòng trước, 1 câu bị in ra màn hình khi kiểm định dạng. Danh sách và mã băm: `reserve.json`. Không mở nội dung G trước khi khoá ST-2.
