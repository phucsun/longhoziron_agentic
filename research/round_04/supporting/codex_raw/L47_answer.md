**Kết luận phản biện: nên sửa trước khi chạy ST-1.** Thiết kế phát lại hợp lý, nhưng phần phân tích có thể đổi phán quyết K1–K3. Chưa đủ căn cứ đóng hướng dừng bằng đặc trưng rẻ.

### 1. Lỗi quan trọng nhất

- **`an_st.py` tính sai chi phí tương đối.** S0/S1 miễn phí cả lượt E cuối, S2 bị tính thêm J, S3 bị tính E mọi vòng. Bỏ chi phí lead, đồng nhất mọi chunk với 4096 token. Sửa bằng bảng chi phí từng hành động, tính E cuối đúng một lần, phân biệt token thực và proxy.
- **Nội suy và bootstrap có thể đổi K1/K2.** `acc_at` nối hai điểm kề kể cả luật bị trội, xử lý điểm đồng chi phí bất đối xứng. Bootstrap giữ nguyên mô hình, mỗi mẫu có thể lấy trung bình trên tập ngân sách khác. Sửa bằng đường bao trên của các luật trộn được, lưới ngân sách cố định, bootstrap theo câu có học lại hoặc báo rõ CI có điều kiện.
- **SB chưa chứng minh tối ưu.** Truy hồi trừ chi phí vòng kế đúng, nhưng tám lần lặp hồi quy không bảo đảm hội tụ. SA lấy phân vị từ toàn bộ dự đoán ngoài mẫu, gồm trạng thái tương lai của tập kiểm. Chọn ngưỡng trong fold huấn luyện, báo hội tụ. Không thấy rò vàng trực tiếp trong `x`, `loc`, `exh_flags`.
- **Tiêu chí chưa khớp mã.** K1 không buộc vượt S2/S3, K2 ưu tiên thắng dù CI nằm trong ±2. Thiếu toàn bộ J hoặc P vẫn có thể phân tích. Khóa thứ tự quyết định, kiểm đủ ba nhánh, tỷ lệ J không parse được và trả lời bị cắt.
- **K0 dùng nền có cứu bằng vàng.** `e2.final` chọn đáp án in đậm dựa vào gold. Tính lại bằng `answer(trace)` giảm một câu đúng. Chấm đồng nhất. Prompt E, `fnd`, cấu hình sinh và `scores` khớp E2. Lưu ý một lượt lead có thể sinh nhiều truy vấn.
- **`queue_st.sh` chưa bảo đảm độc quyền.** Có chờ `queue_x.sh`, nhưng `pgrep` lỗi cũng được hiểu là rảnh, `p9.log` tồn tại chưa chứng minh hoàn tất. Dùng dấu hoàn thành cuối X1 và khóa chung. Sandbox chặn `ps`, yêu cầu cấp quyền thất bại nên chưa xác minh tiến trình thực.

### 2. Tính lại độc lập

| Đại lượng | Kết quả |
|---|---:|
| Hết lượt | 363/998 = 36,37% |
| Trần 6 | 272/998 = 27,25% |
| Mất bằng chứng | 9/256 = 3,52% |
| Hụt đúng một vòng | 66/87 và 9/49 |
| Hỏi lại / lấy được / chọn trúng | 59/13/52 |

**`lossy.py` nối evidence với answer thiếu khoảng trắng.** Sửa thì 13 thành **17**. 59 vòng chỉ thuộc 19 câu. Áp thêm W và trần 6 trên log cố định chỉ còn **18** lượt mở trúng mới. Khi thực sự còn thiếu vàng, tỷ lệ phục hồi là 66/70 và 9/15.

### 3. Những kết luận quá mạnh

- “Chỉ còn 3 điểm” lấy hiệu hai luật khác mức hại. Oracle 30% cũng không phải cận trên. So tại cùng độ đúng sau ST-1.
- H1 chưa loại được thiếu mẫu, H2/H3 chưa phân biệt, H4/H5 mới gợi ý, H8 chưa kiểm dịch chuyển thật. H6 đúng với biến đổi tăng nghiêm ngặt, H7/H9/H10 hợp lý ở mức mô tả. Nên tạm giảm ưu tiên thay vì đóng hướng.
- Mục 6, [Search-R1](https://arxiv.org/abs/2608.13237) đúng số. Các ô “không” nên đổi thành “không mô hình hóa tường minh” khi chưa xác minh. [Stop-RAG](https://arxiv.org/abs/2510.14337) và [BeliefRAG](https://arxiv.org/abs/2609.39139) đủ để giữ cảnh báo về tính mới.

### 4. Lý thuyết và cơ chế

Công thức đúng với một dữ kiện, phát hiện độc lập có điều kiện, d và c cố định, thưởng đơn vị, hụt là thông tin duy nhất. Hai dữ kiện bắt buộc có thể khiến lượt đầu lợi ích tức thời bằng 0 nhưng đọc hai lượt vẫn đáng. Đổi truy vấn làm d tăng cũng phá tính đơn điệu. Bỏ chữ “chỉ” trong hệ quả.

**Phản ví dụ mạnh nhất mục 7:** đoạn cầu nối dưới ngưỡng BM25, đoạn cũ điểm cao gây nhiễu. RA còn đường đọc vét khi rỗng, luật mới có thể ép trả lời sai. RA đã có phần lớn cơ chế mở. Thử rẻ nhất là đếm trên E2 số lần dữ kiện vàng mới chỉ đến từ chunk bị loại, rồi so RA có/bỏ đọc vét cùng trần. K3 mở toàn sổ cuối kỳ không kiểm trực tiếp cơ chế này.

Không sửa file, không gọi model/GPU hay tác nhân khác.