# 16 · Đánh giá mức sẵn sàng cho main track

**Kết luận: không có MAIN-TRACK CANDIDATE.** Discovery 4 đi xa nhất và cũng bị loại.

## 1. Kill-test của Discovery 4
**Thiết kế.** Chẩn đoán sự cố với 4 nguyên nhân, posterior tính chính xác được. 40 lịch sử, mỗi lịch sử 9 kiểm tra; một nửa có giả thuyết dẫn đầu sai. Mỗi lịch sử có 8 summary do qwen3.5:4b viết. Chọn 1 summary theo từng điểm số, rồi đo xác suất đặt vào đáp án đúng sau 8 quan sát mới. Khoảng tin cậy 95% bootstrap theo lịch sử.

| Chọn theo | Toàn bộ (40) | Giả thuyết đúng (20) | Giả thuyết sai (20) |
|---|---:|---:|---:|
| Trung bình, không chọn | 0,662 | 0,737 | 0,588 |
| Đoạn thật ngắn (R) | 0,618 | 0,688 | 0,548 |
| Probe thường (O) | 0,670 | 0,736 | 0,603 |
| **Probe bác bỏ (C)** | **0,638** | **0,774** | **0,502** |
| Summary tốt nhất (oracle) | 0,789 | 0,830 | 0,748 |
| *Lịch sử đầy đủ* | *0,565* | *0,608* | *0,522* |
| *Bayes* | *0,829* | *0,960* | *0,699* |

| So sánh | Toàn bộ | Giả thuyết đúng | Giả thuyết sai |
|---|---|---|---|
| C − O | −0,031 [−0,073; +0,007] | +0,038 [+0,016; +0,063] | **−0,101 [−0,165; −0,040]** |

**Đọc kết quả.** Probe bác bỏ thất bại ở đúng nhóm mà nó được thiết kế để giúp. Ở nhóm này dấu không đổi khi bỏ kiểu "chỉ nêu kết luận" (−0,068) hoặc kiểu "giữ bằng chứng" (−0,090).

**Một điểm có lợi cho H1:** trong hồi quy trong cùng lịch sử, điểm C vẫn góp thêm thông tin về mức *giống lịch sử đầy đủ* (hệ số 0,153 [0,052; 0,253]), ngang O và R. Nhưng giống lịch sử đầy đủ hơn không đồng nghĩa với đúng hơn.

**Quan sát phụ, không ghi trước.** Summary trung bình tốt hơn lịch sử đầy đủ ở 37/40 lịch sử (+0,097 [+0,073; +0,123]). Chọn summary giống lịch sử đầy đủ nhất, trên chính chuỗi đánh giá, làm giảm P(đúng) −0,061 [−0,085; −0,037]. Một phần liên hệ này là tất yếu số học khi teacher kém hơn summary. Trong thiết lập này, "khớp teacher đủ ngữ cảnh" là mục tiêu sai.

**Giới hạn.** Một model 4B, một game tổng hợp, chọn best-of-8 chứ không huấn luyện. Đo xác suất đặt vào đáp án đúng, không phải accuracy. Kết quả đủ để dừng theo tiêu chí đã ghi, **không** chứng minh ý tưởng sai với model lớn hoặc task thật.

## 2. Đối chiếu tiêu chí

| Tiêu chí | D1 | D2 | D3 | D4 | D5 |
|---|---|---|---|---|---|
| Vấn đề quan trọng | có | có | có | có | có |
| Motivation được xác minh | có | **không**, 1,6% | một phần | **không**, Slipstream | **không**, SWE-Maintain |
| Insight khác biệt bản chất | không | không | không | mỏng | không |
| Đóng góp kỹ thuật không tầm thường | không | không | không | chưa có định lý | không |
| Khác rõ closest prior | không | không | không | một phần | không |
| Có thể bác bỏ | có | có | có | có, **đã bác bỏ** | có, **đã bác bỏ** |
| Pilot khả thi | có | có | có | có | có |
| Hết phản biện nghiêm trọng | không | không | không | không | không |

## 3. Trở ngại lặp lại
1. **Mật độ công trình.** Phần lớn bài phủ định ra trong 08–12/2026.
2. **Motivation dựng được trong lab nhưng không khớp số liệu thật.** Xảy ra ở D2, D4, D5.
3. **Công cụ lý thuyết đã có sẵn.** PSR/AIS, splitting và skill chaining trả lời phần toán trước khi ta bắt đầu.

## 4. Độ tin cậy của đánh giá
Phản biện do Claude subagent thực hiện, không phải external review, và không có Codex. Venue của hầu hết preprint chưa kiểm. Khả năng loại nhầm cao nhất ở D4 vì thí nghiệm nhỏ, và ở D5 ngoài miền coding.
