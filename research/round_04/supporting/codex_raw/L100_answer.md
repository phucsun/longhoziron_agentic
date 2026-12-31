# Phản biện trước khoá EXEC-27

**Phán quyết: Chưa nên khoá bản hiện tại.** Giữ hướng nghiên cứu và tập xác nhận. Cần sửa cách đo chứng thực, đối chứng và phạm vi kết luận trước khi chạy.

## 1. Current method and remaining limitations

Ba vấn đề có thể làm đổi kết luận, theo thứ tự ưu tiên.

- **`doi.py::chungthuc()` đo cung chuyển dòng Python.** `sys.settrace` ghi cả chuyển dòng tuần tự, vòng lặp, lời gọi hàm phụ và comprehension. Hai chương trình tương đương có thể nhận điểm khác nhau khi viết `if` nhiều dòng hoặc biểu thức điều kiện một dòng. Chưa có cơ sở gọi đây là mức chứng thực của nhánh ngữ nghĩa.
- **`hoi.py::ids` thiên vị biểu diễn của h0.** Chỉ xét lần gọi đổi `W` hoặc `L` theo h0. Ở “sau”, 8/27 lần gọi h0 sai trên cùng đầu vào bị loại. Đối chứng độc lập mất cơ hội phát hiện lỗi mà chính h0 không biểu diễn. Việc hỏi hết `ids` đạt 0 lỗi trên dev chưa chứng minh tập này đầy đủ.
- **TGT và DIV thay đổi đồng thời nhiều yếu tố.** TGT nhận vị trí, điểm chứng thực, yêu cầu khác trạng thái cuối và được sửa khi trùng h0. DIV thiếu cả ba điều kiện sau cùng liên quan đến mục tiêu và sửa trùng. Chưa quy được lợi ích cho chứng thực.

## 2. Root-cause analysis

Giả định yếu nhất là đường chạy hiếm đồng nghĩa với thiếu bằng chứng về quyết định. Một điều kiện bị h0 bỏ hoàn toàn sẽ không tạo cung hiếm. Ngược lại, nhánh xử lý định dạng hiếm có thể không ảnh hưởng phục hồi.

Ngoài ra, `chamdoi.py::sp.get(k,99)` mặc định ô thiếu ánh xạ có độ tin cậy cao. Cần đếm và tách nhóm này.

## 3. Proposed architectural improvement

Thay mức hiếm tuyệt đối bằng **giá trị kỳ vọng của việc hỏi đối với trạng thái phục hồi cuối**. Giữ chứng thực làm tín hiệu bất định khi kho giả thuyết đồng thuận sai.

## 4. Why the improvement should work

Hai lần gọi cùng hiếm có thể khác hoàn toàn về hậu quả. Một ghi bị ghi đè ngay, một ghi làm thay đổi chuỗi nhập hàng. Cơ chế hiện tại không phân biệt được chúng.

## 5. Mathematical formulation and algorithm

Với tập giả thuyết khớp log, đặt rủi ro Bayes theo Hamming:

\[
R(D)=\sum_k[1-\max_v P(S_k=v\mid D)].
\]

Chọn \(q\) tối đa hoá

\[
R(D)-\mathbb E_y R(D\cup\{(q,y)\}).
\]

Sau mỗi câu trả lời, cập nhật giả thuyết và chạy lại phản thực. Khi kho đồng thuận, cần mô hình hoá khả năng thiếu giả thuyết bằng chứng thực đã hiệu chuẩn trên dev. Nếu không, giá trị hỏi bằng 0 ngay tại lỗi im lặng.

## 6. Experimental evidence

**(a) Đúng có điều kiện.** Kiểm JSONL xác nhận 13 ca, nhưng `IND4` của 1309/sau không hợp lệ. Nên viết “sau sáu lần thử”, tránh hàm ý sáu bản hợp lệ. 13 ca thuộc **8 cơ chế**. Đảo A/B cho 3 cặp đúng cả hai, 8 sai cả hai, 2 đổi lựa chọn. Đây là bằng chứng về sở thích sai trên tập đã chọn, chưa chứng minh bộ chọn tổng quát lệch. MENU giảm 13→4 và 37→17, nhưng cung cấp cả công thức và cấu trúc luật thật, nên chỉ là can thiệp oracle giàu thông tin.

**(b) Đúng về trạng thái trọn vẹn.** TGT có 0/24 đối thủ đúng khi h0 sai, nhưng cung cấp giá trị đúng cho **11/37 ô**. Không nên kết luận không có khả năng sửa. Báo động cả 4/4 ca h0 đúng là hệ quả trực tiếp của yêu cầu phải khác.

**(c) Chưa xác lập.** Chênh lệch +5,0 điểm, khoảng bootstrap [−0,2; 9,9]. Chưa đạt H1 và chưa có kiểm định không kém hơn ở “sau”. Chứng thực không tốn thêm token sinh, vẫn cần h0 và thực thi.

## 7. Comparison with previous versions

Tiền lệ gần có thể xác minh là [Rothermel et al., Prioritizing Test Cases for Regression Testing](https://niplav.site/doc/cs/reduction/prioritizing_test_cases_for_regression_testing_rothermel_et_al_2001.pdf), ưu tiên kiểm thử theo độ phủ nhánh bổ sung, và [Böhme et al., AFLFast](https://mboehme.github.io/paper/CCS16.pdf), ưu tiên đường chạy ít gặp. Chưa xác minh công trình trùng toàn bộ bài toán hỏi phản thực. Không nhận tính mới cho nguyên lý ưu tiên độ phủ hiếm.

## 8. What has been retained, modified and removed

Giữ bootstrap ghép theo cơ chế và cách lấy kỳ vọng hoà của `rr`. Với câu hỏi, dùng chung hoán vị phá hoà giữa các phương pháp. Đa số hiện ưu tiên h0 khi hoà, cần báo thêm kết quả hoà ngẫu nhiên.

Giữ mô phỏng luật thật nếu khai rõ quyền truy vấn môi trường. `SIM` dùng trạng thái đang cập nhật, còn thứ tự hỏi được cố định trước. ORACLE sai-sớm không phải trần tối ưu.

## 9. Remaining scientific challenges

75% được chọn sau dev, hợp lệ cho xác nhận mới nếu khoá trước, nhưng H4 đổi từ −3,1 ở 50% sang −4,4 ở 75%, cả hai khoảng đều chứa 0. Thêm AURC và đối chứng đa dạng. H6 cần báo cả token vào. Ngưỡng 10 ô sai cần bổ sung số cơ chế có lỗi.

## 10. Next concrete method-development iteration

Trước khoá:

1. So sánh trên toàn bộ lần gọi và `ids`; thử biến đổi mã bảo toàn ngữ nghĩa.
2. Thêm TGT không nhận điểm chứng thực nhưng cùng yêu cầu khác trạng thái và ngân sách sửa.
3. Khoá H1–H6, phép phá hoà, xử lý bản không hợp lệ, kiểm định chính và phụ.
4. Tách thử nghiệm giá trị hỏi thích nghi thành vòng tiếp theo.

## Core Methodological Contribution

Kết quả đáng giữ là bất đồng giúp định vị lỗi ngay cả khi kho thiếu lời giải đúng. Đóng góp thuật toán sâu vẫn chưa được chứng minh. Bước tiến cần kiểm chứng là chuyển từ độ hiếm đường chạy sang mức giảm tổn thất phục hồi do thông tin mới.