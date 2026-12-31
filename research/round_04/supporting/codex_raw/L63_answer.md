# Đề xuất độc lập — Nối quan hệ với một cạnh còn khuyết

**Luận điểm:** Có thể song song hóa việc tìm bằng chứng cho nhiều chặng. Vấn đề nghiên cứu đáng theo đuổi là làm sao dùng chính cấu trúc suy luận để phát hiện và phục hồi bằng chứng mà các worker độc lập đã bỏ sót, trong ngân sách đọc lại hữu hạn.

## 1. Nhiều chặng có buộc thực thi tuần tự?

Cần tách bốn loại phụ thuộc.

| Phụ thuộc | Điều gì phụ thuộc vào điều gì? | Có bắt buộc tuần tự? |
|---|---|---|
| Logic | Kết luận cần đồng thời thỏa nhiều tiền đề | Không |
| Thông tin | Biết \(x\) giúp xác định đoạn nào chứa \(r(x,y)\) | Có, nếu muốn truy xuất chọn lọc bằng \(x\) |
| Thực thi | Một thao tác cần kết quả của thao tác trước mới chạy được | Tùy kế hoạch thực thi |
| Truyền thông | Các máy phải trao đổi đủ thông tin để ghép bằng chứng | Tùy giới hạn tải, bộ nhớ và số vòng |

**Phản ví dụ.** Cho truy vấn

\[
Q(z)=\exists x,y:\ R(a,x)\land S(x,y)\land T(y,z).
\]

Ba worker trích độc lập ba quan hệ. Một máy nhận cả ba bảng rồi nối. Độ sâu suy luận logic là ba chặng, độ sâu đọc bằng LLM là một vòng. Với \(h\) quan hệ đã có, cây nối cân bằng có độ sâu toán tử \(O(\log h)\), dù bảng trung gian có thể rất lớn.

**Kết quả đã có.** [Beame, Koutris, Suciu, PODS 2013](https://arxiv.org/abs/1306.5972) xét \(p\) máy, tải nhận mỗi máy \(O(N/p^{1-\varepsilon})\) bit. Với truy vấn hội đầy đủ, không tự nối, trong mô hình một vòng, điều kiện cần là

\[
\varepsilon\ge 1-1/\tau^*(Q),
\]

với \(\tau^*\) là số phủ đỉnh phân số. Chặn dưới nhiều vòng của họ áp dụng cho mô hình MPC dựa trên bộ dữ liệu, có hạn chế định tuyến.

Không được suy rộng kết quả đó thành chặn dưới cho mọi LLM, hoặc cho truy vấn chỉ cần một đáp án có hằng đầu vào. Phản ví dụ trên trả giá bằng việc tập trung dữ liệu về một máy.

## 2. Điểm yếu cấu trúc nặng nhất

**Phép nối không phân biệt được dữ kiện không tồn tại với dữ kiện chưa được trích.**

Worker đọc một đoạn chứa 100 quan hệ hợp lệ, chưa biết chủ thể nào sẽ được sử dụng. Nó phải xuất gần hết hoặc chấp nhận nguy cơ bỏ đúng cạnh cần thiết. Model mạnh vẫn chịu giới hạn độ dài đầu ra và chi phí truyền.

Nghiêm trọng hơn, một cạnh sai có thể tạo thành đường suy luận hoàn chỉnh, trong khi đường đúng bị đứt. Hệ thống nhìn thấy một đáp án duy nhất và không có lý do nội tại để đọc lại.

Nếu mỗi cạnh đúng được giữ độc lập với xác suất \(0{,}95\), xác suất giữ nguyên đường mười chặng chỉ còn \(0{,}599\). Tăng precision của những bộ đã xuất không tự phục hồi những bộ vắng mặt.

Đây là lý do tôi sẽ nghiên cứu **sự thiếu hụt của toàn đường suy luận**.

## 3. Một cơ chế cốt lõi — Nối cho phép khuyết một cạnh

Với truy vấn chuỗi \(R_1,\ldots,R_h\), worker xuất tối đa \(b\) bộ mỗi đoạn, kèm vị trí nguồn. Giữ văn bản gốc và chỉ mục BM25 tại nơi đọc.

Ngoài phép nối đầy đủ, tính mọi cách hoàn thành truy vấn nếu cho phép **đúng một quan hệ chưa được chứng minh**.

Với vị trí \(i\), đặt

\[
L_i=\pi_{x_{i-1}}(R_1\Join\cdots\Join R_{i-1}),
\]

\[
U_i=\pi_{x_i}(R_{i+1}\Join\cdots\Join R_h).
\]

\(L_1=\{a\}\). Tại cạnh cuối, \(U_h\) là biến tự do.

Mỗi cặp \(u\in L_i,v\in U_i\) chưa có \(R_i(u,v)\) là một giả thuyết kiểm tra được. Ví dụ đã biết A làm việc tại B, đồng thời C đặt trụ sở tại D. Ta có thể hỏi trực tiếp liệu B có thuộc C hay không, dù lần đọc đầu chưa từng trích quan hệ đó.

Không dựng tích Descartes. Dùng chỉ mục đoạn chứa đồng thời hai đầu mút để sinh ứng viên, thêm truy xuất một đầu cho cạnh biên hoặc trường hợp bí danh.

Với yêu cầu đọc lại \(e\), ưu tiên

\[
s(e)=
\frac{\widehat P(e\text{ đúng}\mid\text{nguồn})
\cdot \widehat P(\text{phần đường còn lại đúng})
\cdot w(e)}
{c_{\rm read}(e)+\lambda c_{\rm transmit}(e)}.
\]

\(w(e)\) là trọng số của đáp án mà cạnh này có thể phục hồi, giảm khi nhiều yêu cầu cùng hỗ trợ một đáp án. Ước lượng xác suất trên tập phát triển riêng.

```text
T ← trích song song, giới hạn b bộ/đoạn
P ← các đường đầy đủ trong T
F ← tính các tập đầu mút bằng quét xuôi và ngược
H ← sinh yêu cầu kiểm tra cạnh khuyết từ F và chỉ mục
H ← H ∪ yêu cầu kiểm tra cạnh của đường thắng hiện tại
A ← chọn theo s(e) trong ngân sách B
V ← đọc song song nguồn của A với đầu mút đã gắn
T ← thêm cạnh được chứng minh, loại cạnh bị bác có bằng chứng
trả đường có bằng chứng tốt nhất hoặc từ chối
```

Việc kiểm tra vẫn diễn ra khi đã có đáp án. Đây là điều kiện thiết yếu để bắt đường sai hoàn chỉnh.

### Chi phí

Gọi \(N\) là token văn bản, \(n\) số đoạn, \(M\le nb\) số bộ, \(H\) số ứng viên thực sự sinh ra, \(k\) số yêu cầu được chọn, \(\ell\) độ dài đoạn đọc lại, \(t\) kích thước bộ.

| Đại lượng | Chi phí |
|---|---|
| Token văn bản đọc bằng LLM | \(N+O(k\ell)\) |
| Token truyền dữ kiện và yêu cầu | \(O(Mt+kt)\), nếu nguồn lưu cục bộ |
| Độ sâu LLM | Hai vòng, chưa tính lập kế hoạch chung |
| Bộ nhớ | \(O(N+M+H)\), kể cả chỉ mục |
| Tính toán ký hiệu | \(O(M+H\log k)\) cộng chi phí tra chỉ mục, với chuỗi và tập đầu mút băm |

Trường hợp xấu \(H=\Theta(M^2)\). Cần đo cả số lượt duyệt danh sách chỉ mục. Hai vòng logic trên MacBook không bảo đảm giảm thời gian thực.

### Xác suất đúng

Giả sử một đường đúng duy nhất, mỗi cạnh bị sót độc lập với xác suất \(p\). Khi có đúng một cạnh sót, gọi \(q\) là xác suất có điều kiện sinh, chọn và phục hồi thành công cạnh đó. Khi ấy

\[
P_{\rm giữ}\ge(1-p)^h+hp(1-p)^{h-1}q.
\]

Nếu \(\delta\) chặn xác suất kiểm tra làm mất đường đúng hoặc đường sai thắng, thì

\[
P_{\rm đúng}\ge\max(0,P_{\rm giữ}-\delta).
\]

Với \(h=5,p=0{,}1,q=0{,}8\), khả năng giữ đường tăng từ 59,0% lên ít nhất 85,3%, trước khi tính \(\delta\).

Đây là phân tích có điều kiện. Khi lỗi tương quan, thay hai số hạng nhị thức bằng xác suất thực nghiệm có 0 và 1 cạnh sót. Hai cạnh cùng mất là điểm mù rõ ràng.

## 4. Phần nào đã có?

| Công trình | Phần đã có | Phần cần chứng minh thêm |
|---|---|---|
| [SLIDERS](https://arxiv.org/abs/2604.22294) | Trích bằng chứng, nguồn, SQL đối soát lặp | Dùng đường khuyết để quyết định đọc lại nguồn nào |
| [DocSage](https://arxiv.org/abs/2603.11798) | Lược đồ nối được, bảng, sửa lỗi theo bất định | Phục hồi bộ chưa từng xuất dù các bộ hiện có đều tự tin |
| [QUEST](https://arxiv.org/abs/2507.06515) | Chỉ mục đoạn, tối ưu chi phí trích theo từng tài liệu | Giá trị đọc lại phụ thuộc khả năng hoàn thành đường xuyên tài liệu |
| Semi-join | Truyền miền khóa và loại bộ không khớp | Giữ khóa không khớp làm yêu cầu tìm bằng chứng |
| Magic sets | Lan truyền ràng buộc từ truy vấn xuống quan hệ | Ghép ràng buộc hai phía quanh cạnh vắng để gọi lại LLM |
| Adaptive query processing | Đổi kế hoạch theo kết quả quan sát | Chọn kiểm tra theo nguy cơ mất đường đúng |

Phép nối thiếu cạnh có họ hàng gần với abduction, why-not provenance và sửa cơ sở dữ liệu. **Chưa xác minh tính mới** đối với ba dòng này. Đóng góp khả dĩ nằm ở chính sách phân bổ lượt đọc dưới lỗi trích và ngân sách, không nằm ở phép đại số riêng lẻ.

## 5. Trả lời phản biện trong bốn câu

Trích song song và nối SQL là đối chứng trực tiếp của chúng tôi. Thuật toán dùng những đường suy luận thiếu một cạnh để tạo yêu cầu đọc mới, kể cả khi bảng hiện tại đã cho đáp án duy nhất. Với cùng ngân sách, chúng tôi dự đoán nó phục hồi nhiều đường đúng hơn đọc lại theo độ tự tin hoặc truy xuất xuôi. Nếu bỏ phép sinh đường khuyết mà kết quả không giảm, đóng góp này thất bại.

## 6. Thí nghiệm tự nhiên nhỏ nhất

Dùng Qwen3.5-4B trên MacBook, 48 câu MuSiQue 16K ba hoặc bốn chặng, chọn trước theo cấu trúc câu hỏi, không chọn theo lỗi model. Cho mọi phương pháp cùng phân rã câu hỏi chuẩn, che đáp án trung gian và đoạn hỗ trợ.

Chạy bốn phương pháp.

1. Trích đầy đủ rồi nối.
2. Trích giới hạn rồi đọc lại theo độ tự tin.
3. **Truy xuất xuôi BM25 top 5 theo chủ thể vừa tìm được, giữ nhiều ứng viên và kiểm chứng nguồn.**
4. Cơ chế đề xuất.

Đối chứng 3 bắt buộc phải thắng được về hiệu quả chi phí, vì số liệu 207/219 của bạn cho thấy nó rất mạnh.

Đặt cùng trần token, đo thêm thời gian thực, token sinh, đáp án đúng kèm đủ nguồn, số cạnh sót được cứu và đường sai được tạo. Dùng chung kết quả trích ban đầu cho 2 và 4. Không tiêm lỗi trong phép thử chính.

48 câu đủ sàng lọc cơ chế, chưa đủ tuyên bố ưu thế nhỏ. Báo cáo từng cặp thắng–thua và khoảng tin cậy.

## 7. Khi nào bỏ?

- Dưới 5/48 câu có đúng một cạnh sót có thể phục hồi. Bỏ MuSiQue làm nơi chứng minh cơ chế này.
- Có đủ trường hợp nhưng truy xuất xuôi phục hồi ngang hoặc tốt hơn với chi phí thấp hơn.
- Lợi ích biến mất khi đối chứng cũng được đọc lại cùng ngân sách.
- Lỗi chủ yếu đến từ phân rã sai, đồng nhất thực thể sai hoặc nhiều cạnh cùng mất.
- Công trình trước đã thực hiện cùng chính sách và không còn dự đoán thực nghiệm riêng.

**Quyết định của tôi:** Chưa đặt cược vào kiến trúc đọc song song nói chung. Đặt cược vào giả thuyết hẹp hơn, có thể bác bỏ được rằng hai nửa đường suy luận cung cấp tín hiệu tìm bằng chứng bị mất tốt hơn truy xuất từ một phía.