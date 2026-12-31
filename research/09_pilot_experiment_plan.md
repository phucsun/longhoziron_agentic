# 09 · Kế hoạch pilot cho D2

Chỉ là thiết kế, **chưa chạy episode nào**. Mỗi gate có điều kiện dừng riêng. Không chạy gate sau khi gate trước chưa đạt.

## Câu hỏi
Bài học từ quyết định có tác động nhân quả cao có giúp task chưa gặp nhiều hơn bài học từ điểm phân kỳ ngẫu nhiên ghép cặp không?

## Thiết lập chung
- **Môi trường:** ALFWorld. Kết quả do chương trình chấm; khôi phục trạng thái bằng cách chạy lại chuỗi hành động từ đầu.
- **Model:** một model mở 4B–9B, tắt thinking, cố định temperature và mọi tham số decoding.
- **Tách dữ liệu:** task nguồn, task dùng để chọn cấu hình, và task đích không giao nhau. Khoá danh sách trước khi chạy.
- **Generator:** cùng prompt, cùng giới hạn token cho mọi nhánh. Người hoặc script viết bài học không biết nhánh.
- **Ghi trước:** giả thuyết, ngưỡng, cách loại dữ liệu, seed.

## Gate −1 · Môi trường dùng được không
40 task × 4 lượt không có bài học = **160 episode**.

| Kiểm tra | Đạt khi |
|---|---|
| Success rate | Trong khoảng 20–80% |
| Replay trung thành | ≥ 95% chuỗi hành động chạy lại cho cùng observation |
| Có điểm phân kỳ | ≥ 50% task nguồn có ít nhất 4 điểm phân kỳ khác nhau, lấy từ nhiều cặp lượt |
| Nhiễu A/A | Hiệu giữa hai nửa số lượt có CI chứa 0 |

Hai lượt cùng prefix chỉ có một điểm phân kỳ đầu tiên. Để có 4 ứng viên phải ghép nhiều cặp lượt trên cùng task. Nếu 4 lượt không đủ, tăng lên 8 lượt cho riêng task nguồn trước khi kết luận không đạt.

## Gate 0 · Phép thử loại sớm, không cần replay
12 task nguồn. Mỗi task: một quyết định **chọn tay** có nguyên nhân rõ và dễ lặp lại, một điểm ngẫu nhiên ghép cặp. Đánh giá trên 8 task đích có tình huống tương tự mỗi nguồn.

12 nguồn × 8 đích × 2 lượt × 3 nhánh (chọn tay, ngẫu nhiên, không bài học) = **576 episode**.

**Tiếp tục khi có đủ cả ba:**
1. Chênh lệch chọn tay − ngẫu nhiên ≥ +5 điểm.
2. Bài học chọn tay không thấp hơn nhánh không bài học.
3. Kiểm tra mù: agent đổi hành vi tại tình huống liên quan ở ít nhất 30% lượt.

**Dừng khi** một trong ba không đạt. Đặc tính của điều kiện 1 theo mô phỏng (`supporting/gate0.py`):

| Hiệu ứng thật | Xác suất qua điều kiện 1 |
|---:|---:|
| 0 | 0,17 |
| +4,8 điểm | 0,49 |
| +9,5 điểm | 0,82 |
| +15,6 điểm | 0,98 |

Điều kiện 2 và 3 chưa được mô phỏng, nên xác suất qua cả ba điều kiện thấp hơn bảng trên. Gate 0 có thể bỏ sót hiệu ứng nhỏ. Không đạt nghĩa là *không đáng chi tiếp với ngân sách này*, không phải giả thuyết sai.

## Gate 1 · Replay có phân biệt được quyết định không
16 nguồn × 4 điểm × 2 nhánh hành động × 8 lượt × 2 bank = **2.048 lượt chạy tiếp**, mở rộng tối đa 24 nguồn (3.072).

- Chọn điểm δ cao trên bank A. Chỉ báo cáo hiệu trên bank B.
- **Đạt khi** cận dưới một phía 90% của δ_B(cao) − δ_B(ngẫu nhiên) lớn hơn 0.

| Độ lệch chuẩn của δ thật | Power, 16 nguồn | Power, 24 nguồn |
|---:|---:|---:|
| 0,05 | 0,14 | 0,14 |
| 0,15 | 0,46 | 0,56 |
| 0,25 | 0,80 | 0,91 |

Nếu δ thật biến thiên ít, gate này thường không đạt. Đó cũng là thông tin: replay không đủ phân giải ở ngân sách này.

Phương án rẻ hơn cần kiểm: nhãn δ có sẵn của CreditBench (2.589 bước). Chưa kiểm giấy phép, định dạng, hay khả năng chạy các môi trường đó trên máy hiện có.

## Gate 2 · Phép thử chính
24 cặp bài học × 20 task đích × 2 lượt × 3 nhánh (δ cao, ngẫu nhiên, LLM chọn) = 2.880, cộng 200 lượt không bài học và 200 lượt filler cùng độ dài = **3.280 episode**.

- **Estimand chính:** G(δ cao) − G(ngẫu nhiên).
- **Suy luận:** bootstrap hai chiều theo task nguồn và task đích. Các lần sinh bài học lồng trong task nguồn.
- **Power mô phỏng:** 0,74 với +6,3 điểm, 0,97 với +9,6 điểm. Mô phỏng chưa tính phụ thuộc do dùng chung task đích, nên power thật có thể thấp hơn.

| Kết quả | Kết luận |
|---|---|
| Cận dưới CI 90% > 0 và G(δ cao) > 0 | Ủng hộ H1 trong thiết lập này |
| Cận trên CI 90% < +5 điểm, Gate 1 đạt, agent có dùng bài học | **Bác bỏ** hiệu ứng ≥ 5 điểm trong thiết lập này |
| Trường hợp khác | Không kết luận được; không diễn giải thành "không có hiệu ứng" |

Nhánh LLM chọn và tương quan giữa δ với G là phân tích phụ.

## Tài nguyên cho PoC
| Gate | Số lượt chạy | Cộng dồn |
|---|---:|---:|
| −1 | 160 | 160 |
| 0 | 576 | 736 |
| 1 | 2.048 | 2.784 |
| 2 | 3.280 | 6.064 |

**Thời gian là ước tính thô.** Một phép đo duy nhất trên MacBook M4 Pro với qwen3.5:4b qua Ollama cho 61,5 token/s khi sinh và 422 token/s khi đọc prompt. Nếu một episode có 30 bước, 60 token mỗi bước và prefix cache hoạt động, một episode mất khoảng 45–60 giây. Khi đó Gate −1 và Gate 0 cần khoảng 9–12 giờ chạy tuần tự. Nếu prefix cache không hoạt động, thời gian có thể tăng nhiều lần. RTX 5060 Ti chưa được đo. Gate −1 phải đo lại trước khi lên lịch.

Không cần API trả phí.

## Tài nguyên cho full-scale
Chỉ xét khi Gate 2 đạt.
- 2 môi trường × 2 model, 40 cặp bài học × 40 task đích × 2 lượt × 3 nhánh = 9.600 episode mỗi ô, tổng 38.400.
- Replay ít nhất 3.072 lượt mỗi ô, tổng khoảng 12.300.
- Tổng khoảng **50.000 lượt chạy**, vượt mức hợp lý của một GPU 16GB. Cần thuê GPU; chưa có báo giá hay thời gian đo được.
- Thêm baseline CoEvolve và SkillSandbox, chưa tính vào con số trên.

## Rủi ro thiết kế
| Rủi ro | Cách giảm |
|---|---|
| Winner's curse khi chọn δ cao | Hai bank replay độc lập |
| Bài học dài hơn thì tốt hơn | Khớp độ dài, nhánh filler |
| Agent bỏ qua bài học | Kiểm tra hành vi mù ở Gate 0 |
| Chọn tay tạo thiên lệch | Ghi tiêu chí chọn trước, chọn trước khi thấy kết quả đích |
| Rò rỉ task nguồn sang đích | Khoá danh sách, kiểm trùng cấu hình phòng và đồ vật |
| Bị làm trước | Tìm lại tài liệu trước Gate 1 và trước Gate 2 |
