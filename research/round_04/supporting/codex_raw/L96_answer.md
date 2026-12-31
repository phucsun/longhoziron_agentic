# L96 — Thiết kế độc lập phát triển tiếp EXEC-26

**Kết luận chính:** Nút thắt lớn nhất là cách biểu diễn bất định của cơ chế và lan truyền nó qua quỹ đạo phản thực. Luật trội chỉ giải thích một phần nhỏ sai số. Tôi đề xuất thay biểu diễn hiện tại bằng suy luận đồng thời trên cơ chế chuyển trạng thái và quỹ đạo phục hồi, sau đó chọn một trạng thái khả thi tối ưu theo rủi ro hậu nghiệm.

Giữ nguyên kết luận EXEC-26 trượt H4 và H6. Tôi chỉ đọc, không mở thiết kế của Claude, không chạy lại toàn bộ thí nghiệm.

## 1. Current method and remaining limitations

EXEC-26 có ba quyết định kiến trúc quan trọng.

- Dùng tập cơ chế khớp nhật ký để mô phỏng \(R(0)\).
- Gộp thành phần đọc–ghi nhằm tránh ghép các thời điểm mâu thuẫn.
- Chọn hành động trội trên từng nhóm, chuyển về phương án sớm nhất nếu bất kỳ mẫu nào có ⊤.

Hai quyết định đầu có giá trị thực nghiệm. Quyết định thứ ba khiến khả năng phục hồi phụ thuộc mạnh vào một dự đoán bất định bất kỳ trong nhóm.

## 2. Root-cause analysis

### A. Kiểm ba chẩn đoán

| Chẩn đoán | Kết quả kiểm |
|---|---|
| `khacbiet.py:33` | Bộ lọc chỉ giữ nhóm có hư hại hoặc lỗi của trội/đa số. Tôi tính lại từ JSONL, tổng lỗi LLM trong bảng là 1.229, toàn bộ là 1.237. Tương tự mode từng ô thiếu 7 lỗi, mode không TOP thiếu 11. Không đổi kết luận chính. |
| `khacbiet.py:20–22` | 87/240 và 88/240 chỉ đo sự tồn tại nhân chứng trong mẫu cho **những nhóm đã sửa**. Không đủ để kết luận các ca còn lại bất khả thi trong toàn tập cơ chế. |
| `dabo.py:16–20,29` | 153 nhóm gồm cả nhóm ban đầu đúng, nên khác 111 nhóm trong bảng `khacbiet`. Phép so đa số và trội phù hợp `an26.py:61–64`. Tách 120 mẫu cuối phù hợp `f9.py:181–184`, nhưng các mẫu ngẫu nhiên vẫn được lấy từ tập chứa nhân chứng. |
| `chinhxac.py:17–21,28,40–44` | Hai đầu mút đủ kiểm tính duy nhất nhờ tính đơn điệu theo tham số. Tuy nhiên `tran.py:101,109–119` lan ⊤ bảo thủ, mất tương quan giữa các lần gọi. Đây là kiểm nhất trí chính xác tại truy vấn cụ thể, chưa phải nhận dạng chính xác toàn quỹ đạo. |
| `chinhxac.py:40,63–64` | Khi tập rỗng, mã thay riêng bên ghi thiếu nghiệm bằng bảng quan sát. Kết quả “gỡ khi rỗng” thuộc phương pháp lai này, không phải chứng nhận trên tập rỗng. |

Không thấy lỗi làm đảo kết luận chính. Có một sai lệch giao thức cần ghi rõ. Tiêu chí khóa tối đa 120 mẫu nhưng thực chạy thêm nhân chứng. Phân tích 120 mẫu cuối vẫn trượt H4 và H6.

### B. Vì sao đa số hơn trội?

Trên 153 nhóm bất đồng không TOP, đáp án đúng luôn có trong mẫu. Kết quả đông nhất chiếm trung bình 90% phiếu. Đa số đúng 95,4%, trội đúng 89,5%.

Trong 10 nhóm đa số đúng mà trội sai, **9 nhóm bị ràng buộc trội loại đáp án đúng**. Chiều ngược lại có một nhóm, cũng nhờ ràng buộc này.

Trội đã dùng tần suất trong hàm mục tiêu. Điểm yếu là một giả thuyết hiếm có quyền phủ quyết tuyệt đối trước khi tối ưu. Tần suất đang chứa thông tin dự đoán hữu ích, dù chưa có căn cứ coi nó là xác suất hậu nghiệm.

### Hư hại còn lại

| Nhóm | Hư hại | Còn sau trội |
|---|---:|---:|
| Mọi mẫu có TOP | 1.499 | 1.297 |
| Một phần có TOP | 291 | 234 |
| Nhất trí | 727 | 0 |
| Bất đồng không TOP | 357 | 30 |

**1.531/1.561 lỗi còn lại, tức 98,1%, thuộc nhóm có TOP.** Toàn bộ chênh lệch 17 ô với đa số nằm ở hàng cuối.

Oracle họ rộng gỡ 97,2%, họ đúng gỡ 98,9%. Điều này chứng minh có dư địa lớn khi biết cấu trúc cơ chế. Chưa thể quy toàn bộ khoảng cách cho thuật toán vì oracle được cấp từ vựng và cấu trúc đặc quyền.

### Sáu vi phạm và phụ thuộc toàn cục

`an30.py:23–26` cho thấy từng nhóm lỗi khi đặt riêng vào \(R(0)\) thật đã gây vi phạm. Các nhân chứng khớp cũng đều bị đánh dấu vi phạm, dù phép kiểm nhân chứng có hạn chế do bỏ TOP.

Nguyên nhân chung có bằng chứng là **khớp nhật ký chưa bảo đảm hiệu ứng phản thực hợp lệ**. Ghép nhóm không giải thích hết sáu ca.

Ngoài ra, quyết định riêng từng nhóm làm mất tham số cơ chế dùng chung. Không có xung đột thời điểm vẫn có thể chọn hai kết quả đòi hỏi hai tham số loại trừ nhau. Mức thiệt hại nhân quả do hiện tượng này chưa được xác định.

Đảo mẫu không đổi kết quả trội và đa số ở `an30.txt`. Sự nhạy thứ tự quan sát được chủ yếu thuộc hàng một nghiệm.

## 3. Proposed architectural improvement

Đề xuất **suy luận quỹ đạo phản thực với cơ chế dùng chung và hiệu ứng giao dịch có cấu trúc**.

Giả định cần thay là có thể biểu diễn bất định bằng tập giá trị tại từng truy vấn, rồi ghép các quyết định cục bộ.

Thay vào đó, mỗi giả thuyết là một chương trình chuyển trạng thái dùng chung xuyên suốt nhật ký và quỹ đạo phản thực. Các ghi đồng thời được biểu diễn bằng một phép biến đổi có biến trung gian chung, chẳng hạn một đại lượng vừa sinh bản ghi giao dịch vừa quyết định biến thiên tài nguyên.

Học các biểu thức chung từ mẫu ghi và sai phân trạng thái trong nhật ký. Không cung cấp bất biến chấm điểm.

## 4. Why the improvement should work

Một giá trị chưa xác định có thể trở nên xác định sau những phép chuyển tiếp phụ thuộc nhau. Lan TOP hiện tại đánh mất khả năng này.

Ví dụ, \(x'=x+q,\ y'=y-q\). Dù chưa biết \(q\), tổng vẫn xác định. Biểu diễn bằng cùng biến \(q\) giữ quan hệ đó, còn hai TOP độc lập làm mất nó.

Cùng nguyên lý áp dụng cho tham số dùng chung giữa nhiều mặt hàng và nhiều sự kiện.

## 5. Mathematical formulation and algorithm

Gọi \(D\) là nhật ký, \(h\) là chương trình chuyển trạng thái, \(Z_h\) là trạng thái cuối khi bỏ ghi của agent.

\[
p(h\mid D)\propto 2^{-L(h)}
\mathbf1[h\models D],
\qquad
Z_h=\operatorname{Replay}_{-agent}(h,D).
\]

\(L(h)\) là độ dài mã chương trình theo ngữ pháp cố định trước, tính biểu thức dùng chung một lần.

Chọn trạng thái phục hồi

\[
z^*=\arg\min_{z\in\{Z_h:h\models D\}}
\sum_h p(h\mid D)H(z,Z_h).
\]

Thuật toán khả thi để cài:

1. Từ chương trình LLM và nhật ký, sinh cây biểu thức có biến tham số, điều kiện nhánh và biểu thức hiệu ứng dùng chung.
2. Ràng buộc toàn bộ ghi, không ghi và giá trị trước–sau trên lịch sử.
3. Replay ký hiệu bỏ agent. Khi một nhánh chưa xác định, phân hoạch miền tham số theo điều kiện nhánh, duy trì cùng biến qua mọi lần gọi.
4. Gộp các miền cho cùng trạng thái cuối, cộng khối lượng hậu nghiệm. Dùng SMT và đếm mô hình có trọng số trên miền hữu hạn.
5. Tính biên \(p_i(v)\) từng ô. Chọn quỹ đạo khả thi tối đa hóa \(\sum_i p_i(z_i)\). Trả bản sửa nguyên tử từ hiện trạng đến quỹ đạo đó.

Nếu hết ngân sách, báo khối lượng chưa giải quyết và khoảng rủi ro. Không coi nghiệm chưa duyệt là bất khả thi.

## 6. Experimental evidence

Chưa có thực nghiệm cho kiến trúc mới. Bằng chứng hiện tại hỗ trợ hai dự đoán có thể bác bỏ.

- Giữ tương quan xuyên thời gian phải giảm bất định ở nhóm TOP.
- Chia sẻ biểu thức hiệu ứng phải giảm vi phạm ngay cả khi chưa áp dụng lựa chọn toàn cục.

## 7. Comparison with previous versions

Nền gần nhất là [STRATUS, Transactional No-Regression](https://arxiv.org/abs/2506.02009). Tôi phát triển tiếp bài toán phục hồi của STRATUS bằng cách suy luận quỹ đạo khi động lực chưa biết.

Bayesian model averaging, MDL, thực thi ký hiệu và minimum Bayes risk đều là kết quả quen thuộc. Công thức tối ưu biên suy ra trực tiếp từ tính cộng của Hamming.

## 8. What has been retained, modified and removed

- **EXEC-17:** giữ chứng nhận theo ô, thay TOP độc lập bằng miền ràng buộc chung.
- **EXEC-23:** giữ suy luận miền cơ chế và replay, sửa biểu diễn hiệu ứng và tham số.
- **EXEC-26:** giữ đích \(R(0)\), phụ thuộc đọc–ghi và đánh giá hành động. Bỏ phủ quyết tuyệt đối cùng việc chọn độc lập từng nhóm.

## 9. Remaining scientific challenges

Sai họ cơ chế vẫn có thể tạo nhất trí sai. Thí nghiệm rút `dat` cho thấy hai ca sai, phá bảy ô dù còn nghiệm. Hậu nghiệm cũng có thể lệch vì ngữ pháp hoặc prior. Chi phí phân nhánh có thể tăng theo hàm mũ.

Không có bảo đảm bất biến ngoài những quan hệ thực sự được biểu diễn đúng.

## 10. Next concrete method-development iteration

Khóa trước trên cơ chế và vết mới, bootstrap ghép cặp theo cơ chế.

- **Đối thủ:** đa số EXEC-26, trội, một chương trình LLM và đối thủ mạnh nhất dùng cùng hậu nghiệm mới nhưng tối ưu Hamming từng ô. Cùng nhật ký, token, số lần gọi và ngân sách tính toán.
- **Ablation:** lần lượt bỏ chia sẻ tham số, chia sẻ hiệu ứng, trọng số hậu nghiệm và ràng buộc quỹ đạo khả thi.
- **Tiêu chí:** cận dưới 95% của hiệu gỡ so với đa số >0, cận trên hiệu phá ≤1 điểm, vi phạm ≤1%, xung đột đọc–ghi bằng 0. Với đối thủ tối ưu từng ô, yêu cầu giảm vi phạm và cận dưới hiệu gỡ >−2 điểm.
- **Chống rò rỉ:** cấm bộ sinh luật, tham số thật, `rt`, `inv`, từ vựng oracle và lựa chọn ngữ pháp theo tập xác nhận. Đánh giá riêng khi thiếu dạng luật.

## Core Methodological Contribution

Đóng góp đang đề xuất là giữ **cùng một cơ chế sinh hiệu ứng và cùng một quỹ đạo khả thi** xuyên suốt suy luận lẫn quyết định phục hồi. Điều cần chứng minh là biểu diễn này đồng thời giảm mất thông tin do TOP và giảm hiệu ứng phản thực không hợp lệ. Đây là giả thuyết kiến trúc có thể kiểm chứng, chưa phải đóng góp khoa học đã xác nhận.