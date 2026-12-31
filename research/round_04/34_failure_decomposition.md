# 34 · Im lặng của agent đọc và phân rã lỗi

26/12/2026. E2 ở 100–111/256 câu, thăm dò. Vị trí hỏng là **quan sát**, chưa phải nguyên nhân gốc.

## 1. Lead thấy gì khi agent im lặng (110 câu, 1.656 phản hồi)
| Trạng thái thật trong phản hồi | Số | Lead nhận |
|---|---|---|
| Có câu trả lời | 481 | câu trích + trả lời |
| Có câu trích, answer "Unknown" | 131 (90 trích từ đoạn vàng) | **không gì cả** |
| Unknown thuần, chunk không có đoạn vàng | 784 | không gì |
| Unknown thuần, chunk có đoạn vàng khác | 228 | không gì |
| Unknown thuần, truy vấn gọi đúng tên đoạn vàng trong chunk | 32 | không gì |

50/89 lần lead thấy "No agents found relevant information" thực ra có agent gửi câu trích.

- **Có phải nút thắt thông tin?** Có mất thông tin thật. Có gây sai hay không thì B1 trả lời.
- **Lead phân biệt được không?** Không; mọi trường hợp cho cùng một chuỗi.
- **Cần hành động khác nhau không?** Hợp lý về lý thuyết, chưa có số.
- **Agent tự nhận ra được không?** Trạng thái "có một phần": có, nó đã tự báo 131 lần. Thực thể mơ hồ, thiếu mắt xích, truy vấn thiếu cụ thể: trace không cho biết.
- **Đóng góp?** Nếu B1 lấy hết lợi ích thì đây là sửa lỗi, không phải đóng góp.

## 2. 15/100 câu PARSER sai, đoạn vàng đúng (hai bên gán nhãn độc lập)
| Nhóm | Câu |
|---|---|
| Trả lời đúng, chấm sai (4) | hqa-19, 25, 62, 75 |
| Nhãn sai loại hoặc đoạn vàng không xác nhận (4) | 2wiki-8702, 4543, 7206, 12374 |
| Chưa phân định (1) | hqa-54 |
| **Lỗi hệ thống, nhãn được xác nhận (6)** | bảng dưới |

| Câu | Vị trí chính | Bằng chứng | Can thiệp phân biệt |
|---|---|---|---|
| 2184 | trích | truy vấn 3 gọi tên Duke Alexander, chunk 2 có tên mẹ mà vẫn Unknown | truy vấn một quan hệ × prompt liệt kê |
| 10937 | trích, chọn nhầm phim | chunk 1 có cả hai phim | như trên |
| hqa-63 | lọc → hiểu sai | câu trích cầu nối bị xoá, lead nhận "Billy Boy" | khôi phục đúng câu bị xoá (B1) |
| 1269 | mất chủ thể → hiểu sai | "She was the daughter of Jacob" nói về Margaret | gắn tên nguồn |
| hqa-70 | hiểu sai | bằng chứng đã tới lead, lead tìm nhân vật thay vì series | nói rõ kiểu đáp án |
| 7612 | không chốt | đủ hai năm sinh từ truy vấn 3, vẫn lặp tới 15 | bắt trả lời |

## 3. Ý nghĩa
- Bốn trong sáu câu liên quan cách bằng chứng được trích hoặc chuyển. Với dư địa khoảng 4–6 điểm, một phương pháp phải chữa gần hết mới tăng rõ, và 256 câu khó đủ sức phát hiện.
- Bốn câu "đúng nhưng chấm sai" trên 100 câu cho thấy thước đo ảnh hưởng ngang với cơ chế. Mọi phương pháp chịu chung, nên vẫn báo điểm chính thức; đánh giá đã kiểm nhãn báo riêng, kiểm mù trên MỌI câu.
