## 1. Kiểm toán phép đo

**Nút thắt hiện tại là trích quan hệ khi chưa biết thực thể đầu vào.** Chưa có bằng chứng đủ mạnh rằng cải tiến luật nén sẽ giúp hệ thống trọn gói.

Tôi tính lại trên 47 dòng đầu của `interim_x47.jsonl` (file thực tế có 53 dòng).

| Chỉ số | Kết quả |
|---|---:|
| Bước đúng theo `score` | 50/164 = 30,5% |
| Thay `sim` bằng bằng nhau sau chuẩn hoá | 29/164 = 17,7% |
| Nhãn «có thực thể đúng, sai bước/vai» | 46/164 |
| Trong 46 ca, khớp chính xác sau chuẩn hoá | 32 |
| Trong 46 ca, chỉ khớp ở trường tên đầu | 20 |

Bốn artifact đáng chú ý:

- `sim` chấp nhận tập từ bên này chứa bên kia. `Georgia Department of Corrections` khớp `Georgia`. Ngược lại, `MLB` không khớp `Major League Baseball`. Mức 17,7% là kiểm tra độ nhạy, chưa phải độ chính xác thật.
- Nhãn sai bước/vai chỉ kiểm tra sự xuất hiện của chuỗi từ. Không thể kết luận 28% bước cứu được bằng đổi vai.
- `score` miễn kiểm tra tên đầu ở bước 1. Bước sau phải đúng cả hai đầu. Chênh lệch theo vị trí bị khuếch đại.
- `bound.py` thay đồng thời số câu hỏi, định dạng đầu ra, yêu cầu điền tên và giới hạn sinh. Mức 0,42→0,63 chưa cô lập tác dụng hỏi riêng. Lợi ích điền tên chỉ tương ứng **2/19** bước. Không có dữ liệu từng cặp trong tài liệu giao để kiểm định lại.

Ví dụ thật:

- *Herman Wouk Is Still Alive*: đoạn ghi rõ tác giả Stephen King, model xuất `1|-|Stephen King` thay vì bước 2. Đây là lỗi phân bước thật.
- *Tucson*: cần `Arizona→Tucson`, model sinh `Tucson→Arizona` và `Tucson→Phoenix`. Có đảo vai lẫn chọn sai quan hệ.
- *Washington State Prison*: hỏi bang, model trả Davisboro. Georgia xuất hiện trong trường khác. Đây còn là lỗi chọn cấp địa lý.

Phần A cũng dùng `sim` để nối và kiểm tra đích. `derivable` không xác minh từng cạnh vàng. Ngân sách tính bằng ký tự. Chênh lệch 3 thắng, 2 thua chưa đáng theo đuổi.

## 2. Ba cải tiến cơ chế

Quy ước \(T\) là tổng token văn bản đọc một lượt. Chi phí dưới đây là ước lượng thiết kế, chưa benchmark.

### ① Trích hai chiều rồi chọn hướng theo quan hệ

```text
Trước: E = extract(P, tất_cả_bước)
Sau:   C = extract_pairs(P)
       với (a,b) trong C:
           chọn argmax verify(P, k, hướng)
           trên {a→b, b→a, NONE} × các bước
       ghi cạnh thắng
```

Tách phát hiện cặp khỏi phân bước, xử lý trực tiếp Tucson và Stephen King. Khác InfMem ở phép tối ưu đồng thời hướng cạnh và bước trước khi ghi. Baseline nguy hiểm nhất là hỏi riêng từng bước với đầu ra hai trường. Chi phí khoảng 1,5–3T nếu kiểm tra gộp trên câu bằng chứng. Hỏng khi thiếu cặp hoặc quan hệ cần suy diễn ngoài câu.

### ② Ghi đáp án trước, trì hoãn xác định chủ thể

```text
Trước: ghi (k,x,y), thiếu x thì bỏ
Sau:   ghi (k,y,câu_trích_ngắn)
       khi x xuất hiện:
           xác minh câu_trích có trả lời qk(x) không
           nếu có thì tạo cạnh
```

Giữ được Stephen King dù chưa xác định đúng `[X]`. Khác callback của ReMemR1 ở phép hoàn tất cạnh khuyết bằng kiểm tra mệnh đề đã lưu. Baseline mạnh là lưu câu nguyên văn theo BM25 rồi hỏi lại khi biết tên. Chi phí 1–1,5T nếu giới hạn tổng trích dẫn đem kiểm tra ở 0,5T. Hỏng khi câu thiếu ngữ cảnh hoặc trích dẫn chiếm hết memory.

### ③ Phân bổ lượt hỏi riêng theo xung đột giữa các bước

```text
Trước: E = extract(P,Q)
Sau:   E = extract(P,Q)
       tìm tên vừa là đầu vừa là đuôi ở bước bất thường,
           hoặc nhiều bước dùng cùng chủ thể
       hỏi riêng tối đa một bước xung đột trên P
       thay cạnh nếu có bằng chứng
```

Nhắm vào hiện tượng model lấy chủ đề đoạn làm đầu mọi quan hệ. Khác PGM ở tín hiệu chọn cặp đoạn–bước bằng cấu trúc cạnh vừa sinh, khác PARSER ở phạm vi tính lại. Baseline là chọn ngẫu nhiên cùng số lượt hỏi riêng. Chi phí 1–1,3T nếu giới hạn 30% đoạn. Hỏng khi model sai nhất quán hoặc bỏ trắng.

## 3. Chọn ② và phép thử bác bỏ

Dùng **12 câu `dev.json`, 29 bước từ bước 2**, đã kiểm tra không trùng ID test. Đây là pilot trên dev đã dùng, không phải xác nhận độc lập.

- Mỗi bước lấy đoạn hỗ trợ và một đoạn nhiễu có BM25 cao nhất.
- Gemma3:4b, nhiệt độ 0. So sánh hỏi riêng xuất `(x,y)` với hỏi riêng xuất `(y,câu trích ≤25 từ)` rồi xác minh bằng tên vàng. Cùng giới hạn ký tự lưu.
- Tối đa 174 lượt ngắn. Đặt timeout toàn thử nghiệm 25 phút. Không chạy Ollama trong phiên này.
- Chấm đáp án exact chuẩn hoá, kiểm tra thủ công alias; báo riêng tỷ lệ chấp nhận đoạn nhiễu.

**Bác bỏ** nếu không tăng ít nhất 4/29 bước đúng hoặc tăng quá 2/29 chấp nhận nhiễu. Nếu vượt, mới thử tên do model sinh và toàn bộ 20 đoạn. Tên vàng chỉ đo tiềm năng cơ chế.

**Novelty:** Tôi chưa xác minh toàn văn các bài gần nhất. So sánh trên dựa vào mô tả bạn cung cấp. Từ kiến thức huấn luyện, trì hoãn gán biến và xác minh quan hệ đều là kỹ thuật đã có. Tôi chọn ② vì dễ bác bỏ và sát lỗi quan sát nhất, chưa đủ căn cứ tuyên bố cơ chế mới ở mức paper.