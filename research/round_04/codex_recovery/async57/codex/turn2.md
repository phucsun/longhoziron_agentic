## Kết luận theo mức ảnh hưởng

**1. L1 cần sửa cách biểu diễn level; phân rã theo cơ chế chỉ đúng sau khi đưa đủ ràng buộc factual vào.**

- `Θ*_m` phải bao gồm ràng buộc từ **init của level**, không chỉ các write: SPEC nói `init = f(θ, initial sources)` cũng lọc θ. Nếu bỏ điều này, có thể giữ lại θ không giải thích được level ban đầu, tạo thế giới giả.
- Lựa chọn `q` của một lần đọc level **phụ thuộc** vị trí latch đọc `p`: với `Lam=1, δ=1`, `p=5` cho `q∈[3,5]`, còn `p=6` cho `q∈[4,6]`. Vì vậy biểu thức tích của L1 không đúng theo nghĩa tích Descartes độc lập nếu `Q(θ)` tách khỏi lớp chứa `p`. Gộp `(p,q)` vào lựa chọn cục bộ của lần đọc sẽ sửa được điều này.
- Theo SPEC, các `q` độc lập giữa những lần đọc **có điều kiện trên p và θ**. Chúng không độc lập với `p`, cũng không độc lập vô điều kiện qua θ. Đây là ngữ nghĩa robust được đặc tả; nó không mô phỏng một lịch controller toàn cục duy nhất.

**2. T4 đúng dưới giả định đã nêu; phản ví dụ XOR của tài liệu sai.**

Với θ cố định, hàm không giảm theo từng đối số và lựa chọn lớp của mỗi write độc lập, chứng minh cực đại đồng thời đúng: chọn lớp đạt `hi_j` theo thứ tự topo, rồi quy nạp. Level vẫn phù hợp nếu lựa chọn `(p,q)` được xem là lựa chọn cục bộ của write đó.

Khi θ chưa biết, không thể lấy cực đại riêng từng nút rồi giả định chúng cùng đạt được. Hai thế giới admissible có thể cho cặp đầu ra `(0,1)` và `(1,0)` do cùng θ; từng nút có max 1 nhưng không thế giới nào đạt cả hai. Cách sửa là tính cực trị **có điều kiện trên một gán θ toàn cục**, rồi gộp kết quả qua các gán admissible.

Phản ví dụ `XOR(q,q)` không bác được thuật toán: hai lần đọc sau khi `q` đã ghi thấy cùng một giá trị, nên XOR luôn 0. Phản ví dụ đúng là `XOR(q₁,q₂)` với hai latch độc lập, mỗi latch có tập `{0,1}`: hai đầu mút đồng thời `(0,0)` và `(1,1)` đều cho 0, nhưng thế giới `(0,1)` cho 1. Điều kiện unate có dấu nhất quán là đủ sau phép đảo thứ tự `D−1−x` trên các nút mang dấu âm, với điều kiện dấu được gán nhất quán trên mọi cạnh.

**3. T2 nhìn chung đứng vững; gadget không lộ lựa chọn cổng ngoài ý muốn.**

Đọc mã `gadget_codex.py`: cấu hình `max(0,0,0)` làm OR trên bit, `match(0,1,1)` làm XOR khi `s2=1`; tổ hợp trong mã tạo NOT, AND và OR của clause. Các cổng cách nhau 3 slot trong khi `δ=1`, nên cả cửa sổ đọc nằm sau write của cha. Riêng `z_i` đọc một cặp thời điểm có factual `s0=1` và ngoại sinh `s1` lần lượt 0/1; phản thực `s0=0`, nên nhận đúng lựa chọn bit 0/1. **Không thấy lỗ hổng cổng** trong phép quy này.

Đây là kiểm tra mã và lập luận, không phải chạy lại 2.234/714 ca. Chứng cứ membership có kích thước đa thức nếu bảng hàm, danh sách θ và log được mã hóa tường minh. Cần nói rõ quy ước khi không có thế giới factual: nếu không, `VERIFY` có thể đúng một cách rỗng.

**4. T3 đúng cho tập đầu ra được chiếu, nhưng phát biểu “giữ nguyên tập nghiệm” quá mạnh.**

Thay nút có tập đầu ra singleton bằng hằng vẫn giữ tập các gán **đầu ra phản thực** khả thi, kể cả khi nút chia sẻ θ, miễn singleton được tính qua mọi θ admissible và mọi đầu vào khả thi. Nó có thể xóa các witness khác nhau về vị trí đọc; do đó không giữ nguyên tập thế giới/witness đầy đủ. Factor của latch đọc level phải chứa θ của cơ chế level liên quan và gộp lựa chọn `(p,q)`.

Cận T3 cần làm rõ chi phí: hạng lan truyền đang nhân tích kích thước mọi `Θ*_m`, có thể mũ theo số cơ chế. Cận bucket elimination cũng cần tính số factor và chi phí dựng bảng cục bộ; nên ghi theo θ trong scope từng factor cùng kích thước bảng, thay vì ngụ ý chỉ phụ thuộc `|U|d^(w*+1)`.

## Các mệnh đề còn lại và bảng độ phức tạp

- **T5:** đúng theo ngữ nghĩa khi θ biết, không có latch cha và các lựa chọn cục bộ được liệt kê đủ; level cần xử lý bằng cặp `(p,q)`. Số 36.399 ca chưa được tôi chạy lại.
- **T6:** bao hàm giữa mô hình θ riêng từng write và θ dùng chung là hợp lý; khử CSP có thể chặt hơn lan truyền tập. Các tần suất thực nghiệm trong tài liệu chưa được kiểm chứng độc lập.
- **T8:** với tích thế giới theo latch, không ràng buộc ngân sách chung và chi phí cộng được, chi phí worst-case tách thành tổng các chi phí cục bộ. Nhưng “tối ưu kỳ vọng” chưa xác định nếu không nêu prior/phân phối thế giới. T8 cũng chỉ giữ tính tách khi θ đã biết như giả định.
- **Bảng độ phức tạp:** các lớp NP/coNP cho POSSIBLE, VERIFY và IDENTIFY có vẻ đúng dưới mã hóa tường minh và reduction đã nêu. `OPT` cộng được nên ghi là **thuộc** `FP^NP`, không phải bằng lớp đó nếu chưa chứng minh hardness. Với vị từ an toàn tổng quát, membership `Σ₂P` là cho phiên bản quyết định theo ngưỡng; bài toán hàm tối ưu thuộc dạng `FP^Σ₂P`. Tính `Σ₂P`-đầy đủ chưa được chứng minh trong tài liệu. Hai lần gọi SAT đủ cho câu hỏi “có duy nhất không”, nhưng không đủ liệt kê toàn bộ tập giá trị nếu T7 thật sự tuyên bố trả cả tập.

## Tính mới

T2 chia sẻ cấu trúc “possible worlds rồi hỏi câu trả lời có thể/chắc chắn” với incomplete databases; bài Codd-table đã có kết quả certain-fact coNP-complete, và CQA dưới repair cũng có các lớp coNP-complete ([Abiteboul et al.](https://www.sciencedirect.com/science/article/pii/0304397551900072), [Koutris–Suciu](https://pages.cs.wisc.edu/~paris/papers/repairs.pdf)). Vì vậy **độ phức tạp coNP tự nó không mới**; khả năng mới còn lại là realization rất chặt bằng cửa sổ trễ 1, một can thiệp và các gadget cụ thể. Chưa kiểm tra chứng minh nào prior work bao trùm đúng các hạn chế đó.

T3 dùng trực tiếp bucket elimination; phần có thể đặc thù là cách dựng CSP từ reads-from, lịch và θ, không phải phép khử ([Dechter 1999](https://www.sciencedirect.com/science/article/pii/S0004370299000594)). T4 gần với kết quả complete abstract interpretation cho chương trình đơn điệu và miền kiểu interval ([Campion et al., POPL 2024](https://experts.arizona.edu/en/publications/monotonicity-and-the-precision-of-program-analysis/)); chưa xác minh kết quả đó bao trùm chính xác ngữ nghĩa lựa chọn lớp/level ở đây. T8 là tính tách của tối ưu trên tích với chi phí cộng được, chưa thấy phần mới độc lập.

**Core Methodological Contribution:** THEORY57 đưa ra mô hình hóa và giảm bài toán phản thực hữu ích, nhưng kết quả mới nổi bật nhất hiện là một hardness gadget hẹp; khử CSP và cực trị đơn điệu chủ yếu kế thừa nguyên lý đã biết. Chưa có đóng góp học được từ dữ liệu.

**ICML-Level Scientific Contribution Assessment:** Bài toán tổng quát là recovery dưới lịch đọc ẩn và can thiệp đồng thời; giới hạn nguyên lý còn cần kiểm là tương quan toàn cục của θ và lịch level. Không có thành phần học; lõi CSP có thể tách khỏi Kubernetes. Chưa có bằng chứng generalization, ablation hay đối chứng thực nghiệm mới trong lượt này. Baseline lý thuyết tự nhiên là brute force/variable elimination. Bằng chứng hiện tại hỗ trợ một số mệnh đề dưới đặc tả, sau khi sửa L1 và phản ví dụ T4; chưa hỗ trợ tuyên bố novelty rộng hoặc lợi ích thực nghiệm.

Tôi chỉ đọc các tệp và tài liệu được dẫn để đối chiếu; không chạy mã, không mở `.env` hay `api-key.md`, không sửa file và không ghi nhật ký theo yêu cầu chỉ đọc.
rc 0
