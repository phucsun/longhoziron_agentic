## Kết luận phản biện

**HOLD với B, REVISE với P-1 và thiết kế đo dư địa. Chưa đủ căn cứ xếp C trên A hoặc D.** Sai sót quan trọng nhất là dùng chênh lệch G − F để suy ra giới hạn của việc thu thập bằng chứng.

### 1. Tái tính mục 1–3

Tôi dùng Python riêng, chỉ đọc 100 dòng đầu `e2.jsonl`, giữ đúng các mốc mẫu của bản thảo.

| Phép kiểm | Kết quả tái tính |
|---|---|
| Đoạn vàng, 95 câu | 114 ngay lần đầu, 66 lần sau, 20 không trích |
| Im lặng, 96 câu | 77/386, 41 phản hồi không thuần Unknown, 26/41 và 10/19 |
| A, 83 câu | 9 câu báo, 1 sai, 23/1.304 lượt báo |
| B, 95 câu | 20 câu bế tắc, 9 sai |
| C, 98 câu | 23 câu, 4 sai, truy vấn nhắc chủ thể 36/56 |
| Sub_EM, 95 câu | A/F/G/GF = 73/77/79/74 |
| Strict, 95 câu | 69/63/66/62 |

Các số khớp. Tuy nhiên, chỉ **177/200** đoạn vàng có trích dẫn qua bộ lọc tới lead. `comp.py` tính cả phản hồi bị loại. `silence.py` cũng chưa chứng minh cả 41 trường hợp đều do lỗi Unknown.

Oracle giả lập theo phân phối Beta cho 0,813–0,998. Tái mô phỏng `headroom_power.py` với cùng seed cho ba khoảng 90% lần lượt [−0,875; 5,375], [−0,208; 5,313], [0,781; 4,854]. Đây là phân vị mô phỏng, chưa phải CI thực nghiệm cho H.

### 2. Kết luận nói quá nhất

Dòng 8 và 118 **không đứng vững**. Trong 95 câu, G cứu 7 câu F sai nhưng làm hỏng 5 câu F đúng. Chênh lệch ròng 2 che mất 7/95 cơ hội quan sát được. GF còn thấp hơn F.

`e2.py:57–65` cho G suy luận tối đa ba câu, 400 token, một lượt. Đoạn vàng có thể chứa nhiễu, thiếu liên kết hoặc khó dùng hơn bằng chứng được tổ chức tốt. F cũng chưa phải B1f.

Phản chứng quyết định là thay riêng bằng chứng, giữ nguyên bộ suy luận, ngân sách và seed, rồi thấy cải thiện ghép cặp đáng kể, kể cả trên nhóm G sai.

### 3. P-1

Dòng 99–106 có lỗi phạm vi `f` khi F rỗng hoặc nhiều phần tử. Trigger vì thế có thể bỏ chính chunk im lặng. `R ≠ ∅` cũng khác điều kiện hai chủ thể trong sơ đồ. Chưa định nghĩa nguồn khớp nhiều đoạn, chống trùng, giá trị mới và ngân sách dự phòng.

Không thấy rò nhãn trực tiếp trong trigger. Có rò nhãn ở `e2.py:36–38` khi chọn đáp án. Cần khóa cách trích đáp án trước đánh giá.

Đóng góp hiện tại chủ yếu là DER-RAG + APR + dừng. Muốn mạnh hơn, duy trì các giả thuyết **chủ thể–quan hệ–giá trị có nguồn**, chọn truy vấn phân biệt hai giả thuyết còn cạnh tranh, đo lợi ích vượt từng thành phần và tổ hợp cố định.

### 4. Hai cận của H

Dòng 41 thiếu điều kiện. Với mốc cố định thật đã biết, hai cận đúng **về kỳ vọng** khi seed đánh giá độc lập.

`headroom_power.py` chọn cả mốc cố định trên nửa seed. Mốc này có thể chọn sai, khiến hiệu chéo vượt H. Oracle ngây thơ trừ cực đại thực nghiệm cũng không bảo đảm cận trên vì cả hai số hạng đều lệch lên.

Ví dụ hai câu có xác suất (0,6; 0) và (0; 0,6). H = 0,3. Một seed độc lập cho hiệu oracle ngây thơ kỳ vọng 0,18.

Nên dựng khoảng đồng thời cho từng xác suất rồi truyền qua công thức H. Dòng 60 không thể dùng CI của bộ chọn chéo để bác bỏ H.

### 5. Chọn tập và công bằng

Dòng 120 chọn trước vẫn thiên về tập thuận lợi cho G, loại các tập mà tổ chức bằng chứng có thể giúp nhất. Giữ tập kiểm tra độc lập, báo toàn bộ tập và phân tầng theo khoảng cách G − B1f.

P6 và P5a (`CRITERIA.md`) đều loại cơ hội G sai. P6 còn bỏ lợi ích dừng và sửa liên kết ngoài trigger. Ngưỡng 3% chỉ nên dùng ưu tiên chi phí.

Thứ tự lọc dòng 55–60 thiên về A/C, thiếu D và hành động tiếp tục thông thường. Giữ P4/P5 đã đăng ký, bổ sung đối chứng đổi chỉ dẫn, retry, dừng và đọc tiếp cùng ngân sách. Đánh giá cả tiếng báo sai lẫn lợi ích ròng trên câu mới.

**Quyết định cuối:** chưa bác bỏ giả thuyết thích nghi. Ưu tiên sửa phép đo và kiểm tra bổ trợ trước khi đầu tư bộ chọn.