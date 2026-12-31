**Phán quyết: tái lập được lợi ích trên thước mới, nhưng chưa đủ căn cứ đảo kết luận mạnh như mục 1. ST-1 còn lỗi nên sửa trước khi chạy.**

### 1. Phản ví dụ quan trọng nhất

Tôi tự viết logit, chỉ đọc hai JSON, học chéo hai nửa, L2 = 2, lấy cả nhóm đồng điểm. Kết quả là số chunk/vòng trung bình trên đường giữ 90–99%, trong ngoặc là mức 95%.

| Mô hình | 0–140 | 140–256 |
|---|---:|---:|
| Chỉ loc | 1,429 (1,477) | 1,598 (1,553) |
| Ba tín hiệu | 1,215 (1,185) | 1,221 (1,101) |
| Oracle miss | 1,092 (1,136) | 1,201 (1,186) |

**Khớp `strict_check.txt`.** Ba tín hiệu đạt −15,0%/−23,6%. Con số −15,5%/−21,6% thuộc G đầy đủ sáu đặc trưng. Sửa mục 1 để phân biệt.

Nhưng 288/477 chunk trúng đến ngay vòng đầu. Nếu yêu cầu giữ 90–99% **chunk trúng từ vòng hai trở đi**, vẫn tính toàn bộ chi phí và dùng một ngưỡng chung, ba tín hiệu thành **+17,8%/−5,6%**. Lợi ích mất ổn định trở lại. Nếu chỉ tính chi phí các vòng sau thì đạt −4,8%/−23,2%. Nên báo cả hai để tách hiệu quả phân bổ ngân sách giữa vòng khỏi khả năng xếp hạng trong các vòng sau.

### 2. Thước đo và diễn giải

- Không thấy đếm lặp cùng đoạn sau khi trúng. Kiểm trực tiếp có 494/494 cặp câu–đoạn trúng lần đầu khác nhau. Tuy nhiên `det` dùng phản hồi thô, có thể chưa tới lead.
- Thước thứ ba tôi tính là tỷ lệ câu giữ **mọi chunk trúng ban đầu**, trong số câu có trúng. Kết quả −19,0%/−22,6%, củng cố kết luận. Hai JSON thiếu ánh xạ đoạn–chunk để tính chính xác độ phủ cuối có phục hồi.
- `loc` dùng sổ từ đọc hết. Cảnh báo quỹ đạo cố định trong tài liệu đúng. Cần ST-2 để xác nhận.
- H1–H5 chưa loại trừ các nguyên nhân cạnh tranh. Oracle miss không phải cận trên. H6–H10 hợp lý ở mức mô tả. +0,1% đúng bảng nhưng chỉ kiểm hai biến lịch sử; bỏ suy luận rằng lợi ích hoàn toàn do tiến độ. Mục 7 sửa dấu của `loc` thành **tăng**, và coi lợi ích đồng nhất là giả định. Có rủi ro chọn thước hậu nghiệm, chưa thấy bằng chứng cố tình chọn kết quả thuận lợi.

### 3. ST-1 sau lượt 47

**Còn hai lỗi ưu tiên.**

- `queue_st.sh` chấp nhận log X1 vừa bắt đầu hoặc chạy hỏng. Khóa chỉ riêng ST-1. Dùng dấu hoàn tất thành công và khóa chung.
- `an_st.py` thêm điểm chạy hết miễn E/J trung gian riêng cho SB, khiến so sánh K2 bất đối xứng. Thêm cùng điểm cho mọi họ. Bootstrap `df` chỉ kiểm số mức chung, cần kiểm đúng tập mức.

Ngoài ra, `build.py` ước chi phí lead theo thẻ, chưa bảo đảm khớp lượt sinh nhiều truy vấn. SB báo bước cập nhật đã giảm tốc, chưa chứng minh hội tụ. Bổ sung kiểm sai số trước giảm tốc.

Không thấy lỗi cũ ở tính E/J từng luật, bao lồi, ngưỡng SA, kiểm đủ E/J/P, K0 bỏ cứu vàng và ưu tiên tương đương K2. `test_st.py` có đối chứng hợp lý nhưng thiếu kiểm các lỗi trên. Tôi chỉ rà tĩnh phần ST-1, không chạy test ghi file.