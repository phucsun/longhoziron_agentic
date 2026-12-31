# Phản biện độc lập — Kiến trúc sau PARSER và APR

**Kết luận:** Tôi ưu tiên nghiên cứu **quyết định có cần chuyển giao việc phân giải bằng chứng hay không, dựa trên lợi ích dự kiến của việc chuyển giao**. APR là baseline đã công bố theo giả định đề bài. Chỉ trả nhiều ứng viên hoặc thêm nguồn chưa đủ làm đóng góp mới.

## 1. Hạn chế gốc có thực sự tồn tại?

### [D] Dữ kiện

Đã đối chiếu tài liệu 31, L15, L16, PARSER §2.2, §4, phụ lục E–F, mã `eval/{prompt.py,subagent_sp.py,eval.py}` và 79 dòng hoàn chỉnh đầu tiên của E2, kết thúc tại `hqa-62`. Venue PARSER và APR **chưa xác minh**.

- Prompt reader yêu cầu một JSON gồm `evidence`, `answer` hoặc `Unknown`. Một JSON vẫn chứa được nhiều thực thể. Không tồn tại giới hạn cứng một ứng viên.
- `subagent_sp.py:49–74` dùng chuỗi dừng `unknown`; khâu gom giữ tên agent nhưng không bảo đảm danh tính chủ thể của câu trích.
- PARSER cho phép hỏi lại mọi chunk. Hình 9 còn cho thấy lead giữ nhiều ứng viên và hỏi song song.
- F.2 cho thấy bằng chứng đúng đã đến lead nhưng câu trích về người khác làm lead chọn sai chồng của Elene.

| Ca E2 | Quan sát | Ý nghĩa |
|---|---|---|
| 10937 | Reader báo *Code Name: Wild Geese*; 16 lượt không xuất hiện Goldstone | Ủng hộ giả thuyết chọn sớm |
| 11401 | Babilonia xuất hiện lại ở lượt 4 | Khôi phục được |
| 5198 | Chọn nhầm phiên bản *Lost Kisses*, kết luận so sánh vẫn đúng | Sai thực thể chưa chắc sai đáp án |
| 7612 | Hết lượt dù đã có bằng chứng | Lỗi dừng |
| hqa-62 | Virginia Woolf bị chấm trượt vì vàng là Adeline Virginia Woolf | Lỗi thước đo |

Việc hai phim cùng chunk ở 10937 dựa trên tái dựng của L16. Trace xác nhận đầu ra, chưa xác nhận phản thực rằng APR sẽ cứu câu này.

### [S] Phát biểu chính xác hơn

Gọi \(D_i\) là chunk, \(q_t\) là truy vấn, \(M_i=f(D_i,q_t)\) là thông điệp, \(H_t\) là lịch sử toàn cục.

Nếu hai chunk khả dĩ sinh cùng \(M_i\), nhưng dẫn tới đáp án khác nhau khi kết hợp với cùng bằng chứng bên ngoài, thì **thông điệp hiện tại không đủ để phân biệt hai thế giới**.

Phải phân biệt ba mức mất thông tin.

1. **Không thể phục hồi từ thông điệp đã nhận.** Ứng viên bị bỏ, liên kết chủ thể–giá trị, nguồn không được mã hóa.
2. **Có thể phục hồi từ tài liệu.** Hỏi lại bằng tên đầy đủ, quan hệ khác hoặc yêu cầu trích riêng từng đối tượng.
3. **Không thể phục hồi qua giao thức đang xét.** Chỉ khi mọi chiến lược hỏi còn khả thi đều không phân biệt được hai thế giới, hoặc ngân sách đã hết, hoặc dữ liệu nguồn thực sự thiếu.

Do đó, hạn chế khả tín nhất là **reader có thể loại phương án mà lead cần, đồng thời không phát tín hiệu cho lead biết nên hỏi lại**. Hậu quả là tăng chi phí khám phá và nguy cơ đi sai nhánh trong ngân sách hữu hạn.

Chọn cục bộ vẫn hợp lý khi truy vấn đủ định danh, bằng chứng đơn trị hoặc chi phí truyền phương án phụ vượt lợi ích. Chưa có bằng chứng rằng chuyển mọi quyết định lên lead luôn tốt hơn.

## 2. Hạn chế của APR

[S]

- **Bỏ sót trước khi liệt kê.** Reader vẫn quyết định thế nào là “khớp”.
- **Thiếu thông tin để phân giải.** Hai người cùng tên cần thuộc tính phân biệt, đôi khi nằm ngoài chunk.
- **Sai liên kết.** Quote có thật chưa chứng minh quan hệ đúng. Gom theo tên có thể nhập hai người hoặc tách bí danh.
- **Chi phí tăng.** Danh sách dài tăng decode, nguy cơ cắt JSON ở 512 token và tải suy luận của lead.
- **Không định giá phương án.** Một ứng viên phụ vô ích và một ứng viên có thể đảo đáp án được xử lý tương tự.
- **Không sửa lỗi phân rã, dừng và nhãn.**

APR tối ưu độ phủ cục bộ một cách gián tiếp. Mục tiêu cuối cần tối ưu là độ chính xác toàn cục dưới ngân sách.

## 3. Ba cơ chế vượt APR cần kiểm nghiệm

### [G1] Học chuyển giao quyết định có chọn lọc

Kế thừa [Mozannar & Sontag, ICML 2020](https://proceedings.mlr.press/v119/mozannar20b), learning to defer.

**Thuật toán.** Reader trả một kết quả và cờ cạnh tranh. Bộ điều khiển dùng số tiêu đề gần khớp, chênh lệch điểm khớp, đại từ thiếu chủ thể, bất đồng giữa reader, số lượt lặp và ngân sách còn lại. Ước lượng lợi ích của ba hành động giữ kết quả, mở nguồn, yêu cầu liệt kê thêm. Chọn hành động tối đa hóa lợi ích dự kiến trừ chi phí token.

Học ngoại tuyến từ các lần chạy ghép cặp trên tập huấn luyện riêng. Khi chạy không dùng vàng.

**Sửa và đóng góp.** Cần giao thức mở rộng theo yêu cầu và bộ dự đoán lợi ích tương đối, vì độ bất định cao chưa chắc lead giải quyết tốt hơn. Đóng góp tiềm năng là học phân bổ quyền quyết định theo trạng thái QA nhiều bước.

**Hỏng:** reader tự tin sai, cờ cạnh tranh âm giả.  
**Baseline:** mở khi có hai tiêu đề gần khớp.  
**Bác bỏ rẻ:** chạy mở rộng trên mẫu nhỏ, kiểm tra tín hiệu có xếp hạng được các ca thực sự hưởng lợi hơn chọn ngẫu nhiên cùng chi phí.

### [G2] Phân giải đồng thời bằng đồ thị ràng buộc

Kế thừa [Ganea & Hofmann, EMNLP 2017](https://aclanthology.org/D17-1277/) về phân giải thực thể toàn cục.

**Thuật toán.** Mỗi finding tạo cạnh `(ID nguồn, chủ thể, quan hệ, giá trị)`. Giữ các giả thuyết đồng nhất thực thể riêng biệt. Chấm chuỗi theo khớp tên, thời gian, kiểu thực thể và tính nhất quán giữa cạnh. Khi hai chuỗi dẫn tới đáp án khác nhau, hỏi thuộc tính phân biệt chúng.

**Sửa và đóng góp.** Thay gom phẳng bằng suy luận trên liên kết có nguồn. Cần giữ cạnh để tránh ghép giá trị của người này sang người khác. Điểm mới tiềm năng là dùng xung đột giữa chuỗi để sinh truy vấn phân giải trên văn bản phân tán.

**Hỏng:** chuỗi sai nhưng nhất quán, thiếu cạnh đúng.  
**Baseline:** APR cộng tiêu đề và so khớp tên chính xác.  
**Bác bỏ rẻ:** phát lại finding có sẵn, kiểm tra đồ thị có sửa được lỗi khi cạnh đúng đã được truyền.

### [G3] Chọn tập bằng chứng theo độ phủ biên

Kế thừa [Lin & Bilmes, ACL 2011](https://aclanthology.org/P11-1052/) về tối ưu dưới môđun.

**Thuật toán.** Reader gửi ID câu và mô tả ngắn. Từ câu hỏi và lịch sử, lập tập thuộc tính cần chứng minh cùng các đối tượng cạnh tranh. Chọn tham lam finding có mức tăng độ phủ có trọng số trên mỗi token lớn nhất, giảm lợi ích của bằng chứng trùng. Chỉ mở nguyên văn các ID được chọn.

**Sửa và đóng góp.** Cần kho nguồn truy cập chính xác và lựa chọn chung giữa các chunk. Đóng góp tiềm năng là phân bổ ngân sách truyền theo khả năng phân biệt giả thuyết, thay vì độ liên quan riêng lẻ.

**Hỏng:** hai cạnh chỉ hữu ích khi đi cùng nhau, vi phạm giả định lợi ích biên giảm dần.  
**Baseline:** top-k theo độ khớp truy vấn.  
**Bác bỏ rẻ:** replay cùng kho ứng viên, so độ phủ chuỗi đúng tại nhiều mức token.

Không cơ chế nào trên đã được chứng minh mới hoàn toàn hoặc thắng APR.

## 4. So với chọn chunk

[D] Đếm `raw` đúng bằng `Unknown` sau chuẩn hóa trên 79 dòng E2 nhánh A.

| | HotpotQA | 2Wiki |
|---|---:|---:|
| Im lặng | 333/486 | 403/667 |
| Tỉ lệ | 68,5% | 60,4% |

[S] Im lặng sau khi đọc không chứng minh có thể biết trước chunk nào vô ích.

| Tiêu chí | Chọn chunk | Chuyển giao thích nghi |
|---|---|---|
| Mục tiêu chính | Giảm tính toán | Tăng độ chính xác/token |
| Rủi ro | Bỏ cả bằng chứng cầu nối | Không mở đúng ứng viên |
| Khi KV cache tốt | Lợi ích giảm | Vẫn tiết kiệm decode danh sách |
| Khi cache thiếu | Hấp dẫn hơn | Vẫn phải đọc rộng |
| Đối chứng | BM25 top-k, mọi chunk | APR, mở nguồn cố định |
| Bác bỏ | Tiết kiệm thực thấp hoặc giảm recall | Không thắng quy tắc đơn giản |

Tôi ưu tiên chọn chunk nếu mục tiêu là chi phí triển khai và đo được prefill lặp lớn. Với mục tiêu kiến trúc suy luận, ưu tiên G1.

## 5. Thiết kế thực nghiệm

[G] Dùng cùng kho ứng viên có ID nguồn để cô lập tác động truyền tin.

| | Không provenance | Có provenance |
|---|---|---|
| Một ứng viên/chunk | A | B |
| Nhiều ứng viên/chunk | C | D |

Giữ nguyên tên, quote, answer, thứ tự và cách chấm. Provenance chỉ thêm ID, tiêu đề và câu trước theo quy tắc cố định. Không để nhánh nhiều ứng viên độc quyền có tên đầy đủ. Đo hiệu ứng chính và tương tác \(D-C-B+A\).

Bổ sung PARSER gốc, sửa `Unknown`, sửa kèm bắt trả lời cuối, APR nguyên bản, top-k cố định, giữ tất cả và G1. Tách replay khỏi chạy đầu-cuối để đo cả lỗi sinh ứng viên.

- Cùng trần token toàn hệ thống, giới hạn lượt, model và cache. Tính cả tạo danh sách, hỏi lại, reader và lead. Báo đường cong chất lượng–chi phí. Giữ tất cả không giới hạn là mốc tham khảo riêng.
- Đo recall bộ ba đúng, recall chuỗi, sai liên kết, phục hồi sau bỏ sót, EM chuẩn hóa bí danh, điểm được thẩm định mù, token và latency p95.
- Dùng 200 câu mới để ước lượng bất đồng, phân tầng cạnh tranh tự nhiên và không cạnh tranh. Với McNemar ghép cặp, bất đồng 15%, phát hiện 3 điểm phần trăm cần khoảng **1.307 câu** ở mức 5%, power 80%, trước hiệu chỉnh nhiều so sánh. Tính riêng power cho tương tác. Không dùng E2 để xác nhận.

## 6. Lựa chọn và phản biện mạnh nhất

**Chọn G1 để thăm dò trước.**

Phản biện mạnh nhất là G1 cần phát hiện chính sự mơ hồ mà reader đã che giấu. Nếu phải sinh toàn bộ APR mới biết lúc nào cần APR, lợi thế chi phí biến mất. Nếu lead RL tự hỏi lại hiệu quả, lợi ích chính xác cũng biến mất.

Vì vậy, phép thử đầu tiên là đo **trần lợi ích của chuyển giao có chọn lọc** bằng phản thực ghép cặp, rồi kiểm tra khả năng dự đoán lợi ích từ tín hiệu trước mở rộng. Nếu trần thấp hoặc quy tắc hai tiêu đề đạt tương đương, tôi sẽ dừng G1. Chưa nên đầu tư huấn luyện chính sách phức tạp.