## Kết luận — SỬA

Giữ nguyên pilot 60 câu và tiêu chí đã đăng ký. Tuy nhiên, tôi tìm được **một baseline không ghép cạnh gần như xoá sạch lợi thế lưu trữ ở B=180**. Đây là vấn đề nghiêm trọng hơn bốn câu reader trả lời sai.

### 1. Baseline hiện tại chưa đủ mạnh

`cbe.py:27,33,40–61` tính ngân sách trên chuỗi chứa tên quan hệ đầy đủ, lặp lại nhiều lần dù schema đã biết trước.

Tôi chạy lại mô phỏng chỉ đọc, giữ nguyên thuật toán xoá chuỗi, chỉ thay mỗi nhãn bằng chữ cái đầu `b`, `m`, `f`. Ba mã này phân biệt hoàn toàn ba quan hệ.

| Linkable, seed 5000–5199 | B=120 | B=180 |
|---|---:|---:|
| Nocontract gốc | 49% | 79% |
| Contract gốc | 80% | 100% |
| Nocontract mã ngắn | 55% | 99,5% |
| Contract mã ngắn | 100% | 100% |

Tái hiện bằng vòng lặp `oracle.py:17–27`, thay `gold(c)` bằng `[(a,r[0],b) for a,r,b in gold(c)]`. Nocontract mã ngắn chỉ thất bại tại seed 5098 ở B=180. Với fact trích thực tế của 16 câu, baseline này giữ được đường suy luận 16/16 ở cả hai thứ tự.

**Sửa tối thiểu:** thêm baseline mã ngắn, áp dụng cùng bộ mã cho cả hai nhánh, giải mã trước reader. Báo cáo riêng thí nghiệm bổ sung. Đây là kết quả về khả năng suy ra đáp án, chưa phải accuracy LLM.

### 2. Bốn lỗi reader có bằng chứng nghiêng về nhiễu ứng viên

`interim16.jsonl`, linkable B=180:

| Seed | Đúng | Contract trả lời |
|---|---|---|
| 0 | Rome | Hanoi |
| 1 | Oslo | Prague |
| 2 | Seoul | Prague |
| 14 | Cairo | Delhi |

Cả bốn đều có cạnh ghép đúng trực tiếp từ công ty đến thành phố. Reader chọn thành phố của công ty khác. Đáng chú ý, **cả bốn đều trả lời đúng ở B=120 với cùng cạnh ghép đích**, khi chỉ còn một thành phố.

Trong cả 16 câu, contract B=180 giữ ba thành phố, nocontract giữ một. Nocontract thậm chí có thể trả lời bằng cách chép thành phố duy nhất, không cần suy luận.

Tái hiện bằng cách đếm `born in` trong memory và đối chiếu hai ngân sách. Sửa tối thiểu là thử reader chỉ nhận thành phần liên thông chứa công ty được hỏi, áp dụng cho cả hai nhánh. Chưa thể tách hoàn toàn ảnh hưởng của nhãn ghép và số ứng viên.

### 3. Hai sai lệch đo lường cần sửa

- `an.py:3` dùng kiểm tra chuỗi con thay vì exact match như `CRITERIA.md:9`. Seed 4, unlinkable B=180, contract trả `Warsaw.` vẫn được tính đúng. Chấm lại bằng so sánh toàn chuỗi sau chuẩn hoá được công bố. Lỗi này chưa làm đổi chênh lệch chính linkable B=180.
- `an.py:5` chỉ kiểm tra thành phố xuất hiện. `oracle.py:9–15` bỏ qua nhãn và chiều cạnh. Cả hai có thể công nhận đường suy luận sai. Kiểm tra đúng chuỗi quan hệ có hướng sau khi khai triển nhãn ghép. Tôi chưa thấy sai lệch này giải thích bốn lỗi trên.

Hash hai file mã khớp `CRITERIA.md:35–36`.

### 4. Phản ví dụ mạnh nhất với cơ chế

Đọc `A→X→B`, ghép thành `A→B`, sau đó mới nhận `Q→X`, với câu hỏi cần đi từ Q đến B. Contract đã huỷ khoá nối X dù lúc ghép X có bậc hai (`cbe.py:44–55`). Nocontract giữ hai cạnh ban đầu có thể thắng. Dữ liệu `cbe.py:13–19` gồm các chuỗi tách biệt nên loại trừ rủi ro này.

Nên bổ sung thử nghiệm có cạnh đến muộn nối vào nút đã ghép.

### 5. Đóng góp và phép thử quyết định

JOIN cũ vẫn có thể tạo đóng góp ở **chính sách ghép có điều kiện trước khi xoá trong memory trực tuyến**. Tôi chưa xác minh tính mới với ba bài được nêu vì chúng nằm ngoài tài liệu được giao.

Phép thử rẻ nhất là mô phỏng mã ngắn hai nhánh như trên, rồi chạy reader lọc thành phần trên 16 mẫu. Nếu tiêu chí (a) thất bại sau 60 câu, loại phiên bản hiện tại đúng cam kết. Kết quả B=120 đáng mở thí nghiệm mới, không dùng để cứu tiêu chí chính.