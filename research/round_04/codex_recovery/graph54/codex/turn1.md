## 1. Định nghĩa và độ phức tạp

Gọi \(\Omega(D)\) là các gán hữu hạn \((\theta_m,u_1,\ldots,u_n,z_1,\ldots,z_n)\) giải thích được toàn bộ log \(D\). \(z_j\) chọn cơ chế nếu nguồn ghi \(j\) chưa rõ. Với mỗi \(w\in\Omega(D)\), phát lại log sau khi bỏ lần ghi \(t\), giữ nguyên \(\theta_m,u_j,z_j\); gọi trạng thái cuối là \(R_t(w)\).

Giá trị phục hồi **xác định được** khi \(\Omega(D)\ne\varnothing\) và \(\{R_t(w):w\in\Omega(D)\}\) có đúng một phần tử. Nếu \(\Omega(D)=\varnothing\), đó là log/mô hình không nhất quán, không phải một phục hồi duy nhất.

Với hàm cơ chế biểu diễn tường minh hoặc tính được trong thời gian đa thức, không xác định được có chứng cứ NP: hai thế giới cùng khớp log nhưng cho hai trạng thái phục hồi khác nhau. Bài toán này NP-đầy đủ: mã hóa SAT bằng một \(\theta=(a,\alpha,b)\); các lần ghi kiểm mệnh đề đều cho giá trị factual 1 khi \(a=0\), còn khi \(a=1\) chúng cho giá trị mệnh đề trên \(\alpha\). Một lần ghi cuối factual luôn cho 0, nhưng trong twin cho \(b\) khi \(a=1\). Thế giới \(a=0\) luôn khớp log; có hai kết quả phục hồi khi và chỉ khi công thức SAT thỏa được. Vậy, **với lời hứa log nhất quán**, xác định được là coNP-đầy đủ. Đây là kết quả phức tạp cổ điển áp dụng cho CSP hữu hạn; độ khó vẫn còn trong mô hình ghi có \(\theta\) dùng chung.

## 2. Khi nào lan truyền cục bộ chính xác?

**Định lý đủ.** Giả sử log có thứ tự đầy đủ; quan hệ cơ chế/nguồn ghi là đúng và đủ; phản hồi được tính lại từ trạng thái twin hiện tại, predicate cũng được kiểm tra lại theo thứ tự. Nếu ở mọi tiền tố, tập trạng thái twin khả dĩ bằng tích Descartes của các tập biên từng tọa độ, và mọi tổ hợp lựa chọn cục bộ đều có thể cùng mở rộng thành một thế giới phù hợp, thì lan truyền tập giá trị từng lần ghi cho đúng tập trạng thái cuối. Chứng minh quy nạp theo lần ghi: giả thiết tích cho phép ghép chính xác mọi trạng thái tiền tố với mọi lựa chọn bước kế; áp dụng hàm chuyển chính xác thu được tập kế tiếp.

Phản ví dụ nhỏ cho từng giả thiết:

- Bỏ tính đầy đủ log: agent ghi \(x\leftarrow1\), rồi một ghi ngoài log đặt \(z\leftarrow2\). Bỏ agent thì \(z=2\); replay thiếu ghi ngoài dự đoán sai \(z\).
- Bỏ tính lại phản hồi: agent đặt \(x=1\), sau đó response \(y\leftarrow x\), factual \(y=1\). Giữ giá trị factual cho \(y\) cho kết quả 1; twin đúng phải tính lại thành 0.
- Bỏ tính chữ nhật: agent đặt \(x=1\); hai ghi dùng chung \(\theta\in\{0,1\}\), mỗi ghi viết \(a\) hoặc \(b\) bằng 0 nếu \(x=1\), bằng \(\theta\) nếu \(x=0\). Ghi cuối \(q=a\oplus b\). Factual \(a=b=q=0\) không ràng buộc \(\theta\); twin luôn \(a=b=\theta,q=0\). Lan truyền biên riêng cho \(a,b\) ghép nhầm \(0,1\), suy ra \(q\in\{0,1\}\). Bốn lần ghi, đều nhị phân.

## 3. Thuật toán chính xác không liệt kê thế giới

Biên dịch thành CSP/factor graph: biến \(\theta_m,u_j,z_j\); ràng buộc factual cho mỗi lần ghi; biến trạng thái twin chỉ từ ngay trước \(t\) trở đi; mỗi bước twin ràng buộc cập nhật theo thứ tự. Để kiểm tra không xác định, tạo hai bản sao thế giới độc lập \(w,w'\), buộc cả hai khớp \(D\), cùng bỏ \(t\), rồi hỏi \(R_t(w)\ne R_t(w')\).

```text
nếu CSP factual không thỏa: trả INCONSISTENT
nếu CSP hai-bản-sao với R != R' thỏa: trả NOT_IDENTIFIABLE
lấy một nghiệm factual w; trả R_t(w)
```

Dùng variable elimination hoặc solver CSP/SAT chính xác, không liệt kê mọi nghiệm. Với \(N\) biến/ràng buộc, miền lớn nhất \(d\), treewidth \(k\) của graph hai-bản-sao sau thứ tự khử, thời gian \(O(Nd^{k+1})\), bộ nhớ \(O(Nd^k)\). Phục hồi có lợi thế cấu trúc: hai trajectory trùng hoàn toàn trước \(t\); chỉ cần twin-replay hậu tố trong nón ảnh hưởng, còn log ngoài nón vẫn cung cấp ràng buộc cho \(\theta_m\). Đây là cắt tỉa factor chính xác, không làm mất liên kết tham số dùng chung; độ phức tạp xấu nhất vẫn hàm mũ.

## 4. Khi họ cơ chế có thể sai

Bảo đảm tính được: khai báo một **bao sai lệch hữu hạn** cho mỗi đầu vào/transition, rồi chỉ commit nếu mọi mô hình trong bao khớp log đều cho cùng \(R_t\). Bảo đảm đúng nếu cơ chế thật nằm trong bao. Không có bao đáng tin thì không có bảo đảm hữu hạn nào chống được sai lệch tùy ý.

Sai lệch phát hiện được khi không một tham số/nhánh khai báo nào giải thích transition factual. Sai lệch không thể phát hiện từ log khi hai cơ chế trùng ở mọi đầu vào factual nhưng khác ở đầu vào counterfactual chưa quan sát. Chúng tạo cùng dữ liệu; cần giả định bao, phép đo mới hoặc từ chối.

## 5. Công trình gần nhất và phần còn lại

Reviewer gần như chắc chắn viện dẫn **abduction–action–prediction trong structural causal models**, gồm twin network và suy luận chính xác bằng variable elimination. Điều đó đã bao phủ nền tảng phản thực; uniqueness trên mô hình hữu hạn và CSP cũng là kỹ thuật cổ điển. Chưa có cơ sở từ các tệp được đọc để tuyên bố mới thuật toán suy luận tổng quát.

Phần có thể còn lại là đặc tả bài toán thời gian rời rạc với \(\theta_m\) dùng chung, nguồn ghi mơ hồ và điều kiện khi quy tắc cục bộ tương đương suy luận chung; thuật toán khai thác nón ảnh hưởng vẫn cần chứng minh lợi ích ngoài cắt tỉa chuẩn. #0053 tự ghi rõ không phải solver mới; `test_reading` hậu nghiệm trùng trên 8.000 ca của một generator. Đó là bằng chứng trong panel ấy, không phải định lý tổng quát. Nguyên nhân khoa học cần kiểm tra là mất tương quan do phép chiếu biên; dự đoán bác bỏ được là ca có tham số dùng chung và đầu ra hậu duệ phụ thuộc tương tác sẽ làm quy tắc cục bộ khác suy luận chung.
