## Kết luận phản biện

Có **ba điểm cần sửa trước khi khoá EXEC-27**.

1. Chưa đủ căn cứ quy phần lớn khoảng cách 57% → 99% cho vòng phản hồi.
2. Bảng B đúng số liệu, nhưng diễn giải nguyên nhân chưa đúng. Nhiều chương trình khớp mà sai ngay cả ở những ô đã xác định được trong họ luật oracle.
3. v5b đang tìm đối thủ khác tại lời gọi trung gian. Cần tìm đối thủ làm thay đổi **quyết định phục hồi cuối cùng**. Hai mục tiêu này khác nhau.

### 1. Current method and remaining limitations

**Đã kiểm chứng từ JSONL**, bảng A đúng các số chính.

| Phương pháp | Ô sai còn lại / 1.246 | Phá | Đúng trọn | Token ra |
|---|---:|---:|---:|---:|
| Sửa dần | 5 | 1 | 117 | 38.940 |
| MBR | 213 | 1 | 88 | 166.935 |
| Nhất trí | 229 | 0 | 82 | 166.935 |

Trên 96 ca ghép thành công, số ô sai tương ứng đúng là 0, 12, 28. Các tỷ lệ gỡ đúng. Chưa tính lại bootstrap.

Mục 2 cần sửa hai mẫu số/phạm vi.

- 90% phiếu và 88,2% trùng LLM thuộc **153 nhóm chưa nhất trí, không có ⊤**, không phải toàn bộ nhóm.
- 97,2% thuộc riêng EXEC-26 họ rộng, 240 ca. EXEC-15 và EXEC-23 lần lượt 92,3% và 90,0%. Không nên ghép 97,2% với mẫu số 720.

Các số 9/10, 1 chiều ngược, 1.531/1.561, 87 và 88 khớp báo cáo `arch`. Tôi chưa tái tạo chúng từ dữ liệu thô EXEC-26. Bảng D cộng lại đúng 2.822/3.200 và 16/378.

### 2. Root-cause analysis

`exec26p.py:sinh()` gọi `X.prog(w,3)` trên lịch sử seed s. `exec8.py:prog()` thực sự có vòng phản hồi sai khác, tối đa tám sự kiện mỗi lần. `exec26p.py:run()` mới đưa 20 vết đánh giá vào máy suy luận, không gọi lại LLM.

Vậy tuyên bố đúng nếu giới hạn ở **vết đánh giá EXEC-26**. Không nên viết rằng LLM hoàn toàn thiếu phản hồi.

57% → 99% còn đổi họ sinh luật (`exec26p` sang `exec15`), seed, ngân sách và khả năng tích luỹ mã qua 20 vết. `doithu.txt` cho bằng chứng mạnh hơn trong cùng tập phát triển, 59,5% → 88,1% → 99,7%, nhưng bản cuối đã thấy các vết được chấm. Tôi chưa chạy lại được `doithu.py` vì sandbox cấm tạo thư mục tạm.

### 3. Proposed architectural improvement

Đề xuất tìm **chương trình ngắn nhất đảo quyết định phục hồi**, thay cho giới hạn \(L(h_0)+c\).

Dùng DSL có mã tiền tố cố định trước thí nghiệm, tính cả chi phí hằng số, điều kiện và ngoại lệ. Tìm riêng chương trình ngắn nhất cho từng giá trị phục hồi khả thi.

### 4. Why the improvement should work

Không phụ thuộc độ dài tình cờ của mã LLM. Ngoại lệ ghi nhớ từng đầu vào phải trả chi phí mô tả. Chênh lệch độ dài phản ánh mức hỗ trợ tương đối theo giả định MDL, chưa phải chứng nhận an toàn.

### 5. Mathematical formulation and algorithm

\[
C_k(a)=\min_{h\models D,\ R_h(0)_k=a}L(h).
\]

Dùng liệt kê theo chi phí hoặc SMT tối ưu, chia sẻ tham số xuyên sự kiện, replay toàn vết. Tìm phản ví dụ bằng ràng buộc \(R_h(0)_k\ne R_{h_0}(0)_k\).

Xếp hạng theo khoảng cách giữa hai chi phí tốt nhất, đánh giá đường rủi ro–độ phủ. Chỉ tuyên bố xác định khi đã chứng minh vô nghiệm trong H. Hết ngân sách là chưa biết.

### 6. Experimental evidence

Bảng B tái tính đúng 15/36 và 24/35 chương trình khớp mà sai. Gỡ lần lượt \(1-42/453\) và \(1-112/453\). Ca 1301 chế độ sau có một bản không khớp, đóng góp một ô sai.

Tôi kiểm replay luật thật từ `s1` trên đủ 12 ca, tất cả tái tạo đúng `rt`. Không thấy lỗi định nghĩa đích. `s1` là ngay **trước** lần agent ghi đầu tiên.

**Kết quả mới**, chạy oracle `thu_may.CODE` trên đúng các vết B, tăng giới hạn thế giới trong bộ nhớ để xử lý 1310.

| Chế độ | Ô sai của bản khớp | Giá trị sai bị mọi nghiệm oracle loại | Giá trị sai vẫn khả thi |
|---|---:|---:|---:|
| Cả vết | 42 | 36 | 6 |
| Sau | 111 | 78 | 33 |

Đếm theo chương trình–ô. Đây là phân rã có điều kiện theo họ oracle. Chưa chứng minh thiên lệch LLM là nguyên nhân duy nhất.

### 7. Comparison with previous versions

1307 là phản ví dụ rất mạnh. Cả ba bản cùng sai ở cả hai chế độ dù oracle chỉ có một trạng thái phục hồi. Ngược lại, 1306 và 1310 ở chế độ cả vết có đáp án sai chung vẫn khả thi. Đồng thuận che giấu hai loại lỗi khác nhau.

### 8. What has been retained, modified and removed

Giữ phản hồi khi không khớp, replay và đối thủ chủ đích. Bỏ \(c\) tuỳ ý. Chuyển mục tiêu từ bất đồng cục bộ sang bất đồng kết quả cuối.

### 9. Remaining scientific challenges

Phản ví dụ mạnh nhất cho MDL là luật thật có ngoại lệ hiếm chưa lộ, còn luật sai đơn giản hơn và khớp toàn bộ D. MDL sẽ ưu tiên sai. Không thể giải quyết bằng tìm kiếm thuần tuý nếu thiếu quan sát phân biệt.

### 10. Next concrete method-development iteration

EXEC-27 nên thêm hai đối chứng cùng ngân sách.

- Sửa độc lập từng vết so với tích luỹ xuyên vết, cùng mã khởi đầu.
- Tìm đối thủ bất đồng trung gian so với bất đồng phục hồi cuối.

Khoá thêm phân tầng oracle xác định, mơ hồ và tràn. Đo riêng khả năng phát hiện lỗi đồng thuận sai trên ô oracle xác định.

## Core Methodological Contribution

Công trình gần chắc chắn tồn tại là [Jha et al., Oracle-Guided Component-Based Program Synthesis, ICSE 2010](https://people.eecs.berkeley.edu/~sseshia/pubdir/icse10-TR.pdf), đã dùng đầu vào phân biệt các chương trình khớp.

Đóng góp tiềm năng ở đây là tìm truy vấn phân biệt **theo hậu quả phục hồi dài hạn**, dưới ràng buộc quan sát và cơ chế dùng chung. Chưa có bằng chứng thực nghiệm xác nhận đóng góp này. Kết quả mới đủ căn cứ để sửa giả thuyết v5b và tiếp tục hướng hiện tại.