# Kết luận độc lập

**Tôi đề nghị GO cho nghiên cứu về khả năng phục hồi trước khi thực thi, HOLD cho kiến trúc C, và REJECT việc tiếp tục lấy luật chọn thời điểm bù làm đóng góp chính.**

Có bằng chứng trực tiếp rằng hành động của agent có thể làm mất cơ hội quan sát thông tin cần cho phản thực. Tuy nhiên, tôi cũng tìm được bằng chứng rằng tương tác **sau lỗi** có thể lấy lại thông tin đó. Vì vậy, chưa đủ cơ sở kết luận phải chuyển sang C.

Câu hỏi khoa học đáng theo đuổi là:

> Khi nào một quyết định thực thi làm mất vĩnh viễn khả năng phân biệt những thế giới cần các cách phục hồi khác nhau?

Tôi đề xuất nghiên cứu một cơ chế duy trì khả năng phân biệt này trong quá trình lập kế hoạch.

---

## 1. EXEC-9 đến EXEC-26 thực sự mắc giới hạn gì?

### 1.1. Phân loại nguyên nhân

| EXEC | Bằng chứng | Giới hạn chính | Thuật toán tối ưu có thể khắc phục? |
|---|---|---|---|
| 9 | PROG_H giảm 64% token đầu ra, chất lượng ngang DIRECT_H trên nhóm lớn | Chi phí biểu diễn và tính toán | Có thể |
| 10 | Đồng thuận đúng 36/36, bất đồng sai 4/4, chỉ một hạt bất đồng | Bất định mô hình, đánh giá ít cơ chế | Chưa phân định |
| 11–12 | 598/700 vết mới đúng; 30/108 ca không cờ vẫn sai | Thiếu quan sát nhánh, sai giả định chứng nhận, lỗi sinh chương trình | Một phần |
| 13 | 539/800 bị bác cấu trúc; một nghiệm nhận nhiều hơn nhưng sai 18 | Lớp giả thuyết, nhận dạng tham số, luật từ chối | Một phần |
| 14–15 | F2 nhận 40, sai 3 trên xác nhận | Loại mất luật thật, lớp giả thuyết thiếu, nhánh bị che | Một phần |
| 16–18 | Chuyển sang đơn vị phân kỳ, từng ô, lan truyền chưa biết | Biểu diễn bất định, lỗi cài đặt, suy luận quá rộng hoặc thiếu | Có điều kiện |
| 19 | Phần lớn cải thiện an toàn đến từ cổng từ chối | Luật quyết định, đánh đổi rủi ro–độ phủ | Có thể cải thiện |
| 20–22 | Chuyển từ chọn ô sang chọn can thiệp và thời điểm | Không gian hành động, tính nhất quán toàn cục | Có điều kiện |
| 23 | Từng ô vi phạm 44/240; theo thành phần 0/240 | Ghép các quyết định cục bộ, bất biến chưa biết | Một phần |
| 24 | 40,8% so với tiên tri thời điểm 40,9% | Không gian hành động gần hết dư địa | Không, nếu giữ nguyên không gian đó |
| 25–26 | Trội đạt 45,7%, đa số 46,3%; vi phạm 6/240 | Luật quyết định, mẫu giả thuyết, khả thi toàn cục | Một phần |

Các vòng 16, 18–22, 25 được phân loại theo mã và tài liệu phát triển. Tôi chưa xác minh độc lập toàn bộ kết quả định lượng từng vòng này.

### 1.2. Không nên quy mọi thất bại cho thiếu thông tin

Có tám nguồn thất bại khác nhau.

1. **Model capacity.** LLM có thể sinh sai phụ thuộc, ngưỡng, phép làm tròn. EXEC-11 ghi nhận 33 lỗi phụ thuộc, 14 ngưỡng, 10 làm tròn. Chưa có thiết kế đủ để quy riêng cho năng lực model.
2. **Cài đặt.** Late binding, bỏ trường chuỗi, tập đọc DFS thiếu, xử lý thứ tự ghi và số thực. Các lỗi này sửa được.
3. **Lớp giả thuyết thiếu.** F2 chỉ cho phép một ngoại lệ trong khi cơ chế thật có thể có nhiều ngoại lệ. Bộ giải hoàn hảo trong lớp sai vẫn có thể trả kết quả sai.
4. **Thiếu quan sát.** Nhật ký cho biết giá trị ghi nhưng không nhất thiết cho biết nhánh nào đã chạy.
5. **Không nhận dạng được phản thực.** Hai cơ chế cùng giải thích toàn bộ bằng chứng nhưng cho R(0) khác nhau.
6. **Luật quyết định.** Biết một ô chắc chắn sai chưa đủ để biết ghi gì sẽ an toàn. Hamming loss còn coi hai giá trị sai bất kỳ là ngang nhau.
7. **Kiến trúc thực thi.** Agent có thể thay đổi những đầu vào mà bên khác đáng lẽ đã quan sát, hoặc tạo hiệu ứng không thể đảo ngược.
8. **Môi trường đánh giá.** Một họ luật tự dựng, đầu vào ngoại sinh cố định, ba ghi agent liên tiếp, chưa có chính sách agent tiếp tục làm nhiệm vụ trong vòng kín.

Điểm quan trọng nhất là nguồn 4 không tự động suy ra nguồn 5, và nguồn 5 không tự động suy ra nguồn 7. Thiếu quan sát hiện tại có thể được giải quyết bằng suy luận tốt hơn hoặc tương tác sau lỗi.

### 1.3. Bằng chứng mới tôi đã chạy

Tôi dùng Python chỉ đọc, tách trực tiếp hàm sinh môi trường và replay từ `exec8.py`, `exec15.py`. Không gọi model.

Với mỗi cơ chế 1100–1111 và 20 vết mới, tôi thay từng tham số trong họ luật, giữ nguyên các tham số khác, tìm cơ chế đối chứng thỏa:

\[
L_{\mathrm{train}}(h)=L_{\mathrm{train}}(h'),\qquad
L_{\mathrm{test}}(h)=L_{\mathrm{test}}(h'),\qquad
R_h(0)\ne R_{h'}(0).
\]

**Tìm được ít nhất 12/240 ca**, thuộc 6/12 cơ chế.

| Hạt | Số ca có nhân chứng |
|---|---:|
| 1100 | 4 |
| 1102 | 2 |
| 1104 | 1 |
| 1108 | 1 |
| 1109 | 3 |
| 1110 | 1 |

Đây là cận dưới từ tìm kiếm hạn chế, không phải tỷ lệ bất khả đầy đủ. Lớp đối chứng là họ luật tham số cho phép thay độc lập từng tham số, không giả định agent biết bộ sinh số giả ngẫu nhiên.

**Nhân chứng cụ thể, hạt 1100, vết 8002.**

Hai cơ chế khác duy nhất ở ngưỡng phụ phí đơn nhỏ, 267 và 210. Phụ phí đều là 25.

| Quan sát | Cơ chế 1 | Cơ chế 2 |
|---|---:|---:|
| Toàn bộ nhật ký huấn luyện | Giống nhau | Giống nhau |
| Toàn bộ nhật ký vết mới | Giống nhau | Giống nhau |
| Đơn R39 thực tế | 205 | 205 |
| Đơn R39 nếu agent chưa ghi | **235** | **210** |
| Thử đặt một đơn I1, số lượng 1 tại trạng thái cuối | **250** | **225** |

Hệ quả rất đáng chú ý:

- A không thể bảo đảm phục hồi chính xác đơn R39 trong cả hai thế giới.
- B phân biệt được hai thế giới bằng một truy vấn nếu có quyền chạy thử giao dịch an toàn và quan sát kết quả.
- Chưa cần C để giải sự nhập nhằng này.

Với hạt 1106, vết 8002, tôi cũng tái hiện việc `active=0` che mất nhánh giới hạn số lượng. Bỏ luật giới hạn cho hai nhật ký giống nhau nhưng R58 chuyển từ `limit, 0` thành `ok, 1276`. Một phép thử I1 với số lượng 12 phân biệt được hai luật.

**Giới hạn của nhân chứng 1106:** bản bỏ luật giới hạn thuộc lớp mở rộng. Tôi chưa tìm được nhân chứng bằng thay một tham số trong đúng họ sinh gốc cho hạt này.

Đây là bằng chứng cho cả hai phía của giả thuyết người dùng.

---

## 2. Điều kiện chính xác để A, B, C hơn nhau

### 2.1. Formulation thống nhất

Gọi \(h\) là thế giới thật, gồm cơ chế bên ghi, biến ẩn liên quan và ngẫu nhiên ngoại sinh cần thiết.

- \(p\) là chính sách thực thi trước khi phát hiện lỗi.
- \(l\) là lịch sử quan sát được.
- \(V(p,l)\) là tập thế giới còn tương thích.
- \(Z_h=R_h(0)\) là đích cố định.
- \(\rho\) là chính sách phục hồi.
- \(F_h(p,\rho)\) là kết quả cuối.
- \(G_h\) là tập kết quả thỏa yêu cầu phục hồi và bất biến.

Đặt

\[
D_h(p)=\{\rho:F_h(p,\rho)\in G_h\}.
\]

Với phục hồi chính xác, \(G_h=\{Z_h\}\), có thể bổ sung ràng buộc về đường thực thi.

A chỉ chọn phương án dựa trên nhật ký. B được chọn chính sách có phản hồi. C được chọn cả \(p\) lẫn chính sách phục hồi.

### 2.2. Định lý về thông tin cần và đủ

**Đã chứng minh, trong lớp hữu hạn, mục tiêu bảo đảm tuyệt đối.**

Một quan sát \(l\) đủ để phục hồi khi và chỉ khi

\[
\boxed{\bigcap_{h\in V(p,l)} D_h(p)\ne\varnothing.}
\]

Chứng minh ngắn: mọi thế giới sinh cùng quan sát buộc thuật toán chọn cùng một chính sách. Chính sách đó phải thành công trong tất cả các thế giới. Chiều ngược lại, chọn một phần tử của giao.

Ba hệ quả:

- Nếu chỉ được ghi thẳng trạng thái và đích chính xác, điều kiện trở thành mọi \(Z_h\) giống nhau và giá trị đó ghi được.
- Nếu được gọi một thao tác mà hiệu ứng phụ thuộc cơ chế thật, không cần nhận dạng \(Z_h\).
- Nếu \(D_h=\varnothing\) ngay cả khi biết \(h\), đây là bất khả vật lý hoặc bất khả do quyền hạn. Thêm thông tin không giúp.

Thông tin tối thiểu cần lưu vì thế phụ thuộc **tập chính sách phục hồi chấp nhận được**, không nhất thiết là mã cơ chế, trạng thái đầy đủ hay toàn bộ lịch sử.

### 2.3. Khi nào B hơn A?

Với ngân sách \(k\), định nghĩa đệ quy trên trạng thái niềm tin \(b\), bao gồm cả trạng thái hiện tại và đích phản thực của từng thế giới:

\[
W_0(b)=
\mathbf 1\{\exists a\;\forall h\in b:
F_h(a)\in G_h\}.
\]

\[
W_k(b)=W_0(b)\lor
\exists u\in U_{\rm safe}(b):
\forall o\in O(b,u),\
W_{k-1}(T(b,u,o)).
\]

\(T\) cập nhật cả thông tin lẫn hậu quả vật lý của thao tác.

B hơn A về khả năng bảo đảm chính xác khi \(W_k=1,\ W_0=0\), với A được phép thực hiện mọi phương án không phản hồi tương ứng.

**Phản ví dụ nhỏ.** Cơ chế ẩn \(\theta\in\{0,1\}\). Agent ghi \(x=1\), bên khác tính

\[
y=f_\theta(x),\quad f_\theta(1)=0,\quad f_\theta(0)=\theta.
\]

Ban đầu \(x=0\). Nhật ký luôn có \(y=0\), nhưng đích là \(y=\theta\).

- A không biết phải ghi 0 hay 1.
- B gọi thử \(f_\theta(0)\) trên bản sao, rồi ghi đúng.

Nếu không có phép thử, không có thao tác chung tự điều chỉnh theo \(\theta\), B và A đều thất bại.

### 2.4. Khi nào C hơn B?

Cho \(p_0\) là chính sách thực thi thông thường, và \(\mathcal P_T\) là các chính sách đạt cùng yêu cầu nhiệm vụ.

Đặt giá trị tối ưu sau khi dùng \(p\):

\[
J(p)=C_{\rm pre}(p)+
\mathbb E\left[
L_{\rm task}+
\mathbf 1_{\rm fault}
\min_{\rho\in B}
\mathbb E[L_{\rm recovery}+C_{\rm post}\mid l,p]
\right].
\]

C hơn B chính xác khi tồn tại \(p\in\mathcal P_T\) sao cho \(J(p)<J(p_0)\).

Công thức này tránh kết luận sai rằng chỉ cần phục hồi tốt hơn là C thắng. Chi phí chuẩn bị phát sinh cả trong những lần không có lỗi.

**Phản ví dụ C hơn B nghiêm ngặt.**

Giữ ví dụ trên nhưng bên ghi chỉ chạy một lần, sau đó bị giải thể. Không thể truy vấn lại.

Nhiệm vụ yêu cầu \(x=1\) tại hạn cuối.

- \(p_0\): ghi \(x=1\) trước khi bên kia chạy.
- \(p_1\): đợi bên kia chạy rồi ghi \(x=1\).

Cả hai hoàn thành nhiệm vụ. Với \(p_0\), mọi tương tác sau lỗi đều không tiết lộ \(\theta\). Với \(p_1\), nhật ký có \(y=\theta\), phục hồi bằng trả \(x=0\).

Đặc biệt, khi \(\theta=0\), **hai cách thực thi thậm chí có cùng trạng thái cuối**, nhưng khả năng bảo đảm phục hồi trên lớp thế giới khác nhau.

C thắng nhờ giữ lại một phép quan sát chỉ tồn tại trước thời hạn.

### 2.5. Khi nào C không bao giờ hơn B?

Một điều kiện đủ mạnh là **B có thể mô phỏng mọi lợi ích phục hồi của C sau lỗi**, với chi phí tổng không lớn hơn.

Cụ thể, với mỗi \(p\in\mathcal P_T\), tồn tại bộ mô phỏng từ trạng thái sau \(p_0\) có thể tái tạo thông tin và quyền can thiệp cần thiết cho chính sách phục hồi của \(p\), trong mọi thế giới tương thích.

Khi đó, ghép bộ mô phỏng với chính sách phục hồi của C tạo ra một chính sách B tốt ít nhất bằng C.

Các trường hợp quan trọng:

- Có bản sao trung thực, chạy lại được mọi bên ghi với cùng đầu vào và ngẫu nhiên ngoại sinh, rồi áp dụng được kết quả.
- Mọi kế hoạch đạt nhiệm vụ đều dẫn đến cùng bài toán niềm tin và cùng quyền phục hồi.
- Nhật ký đã đủ cho phục hồi tối ưu, mọi chuẩn bị thêm đều tốn chi phí.
- Không có lựa chọn thực thi thay thế.
- Hậu quả không thể đảo ngược là bắt buộc cho mọi cách đạt nhiệm vụ.

**Có một vấn đề định nghĩa cần khóa trước thí nghiệm:** nếu B được tối ưu chính sách trước lỗi theo mục tiêu phục hồi, B đã trở thành C. Phân biệt hai kiến trúc phải nằm ở thời điểm được phép tác động vào quyết định.

---

## 3. Có thể ước lượng khả năng phục hồi trước hành động đến đâu?

### 3.1. Làm được trong lớp có cấu trúc

Với tập cơ chế \(V\), lịch ngoại sinh khả dĩ \(\Xi\), ngân sách phục hồi \(k\), có thể tính

\[
\underline r_k(p)=
\min_{\xi\in\Xi}
\min_{l\text{ có thể xảy ra}}
W_k(b_{p,\xi,l}).
\]

Nếu bằng 1 thì kế hoạch được bảo đảm phục hồi trong lớp giả định.

Có thể thay tiêu chí nhị phân bằng mất mát xấu nhất, regret, hoặc Bayes risk nếu có phân phối đủ căn cứ.

Thông tin cần thiết gồm:

- Cấu trúc hoặc giới hạn của luật chưa biết.
- Quyền gọi, quyền ghi và chi phí.
- Những quan sát nào sẽ còn truy cập được sau mỗi bước.
- Mô hình lịch bên ngoài.
- Định nghĩa nghiệp vụ về phục hồi.

### 3.2. Bất khả khi không có giả định

**Đã chứng minh bằng phản ví dụ.**

Cho lịch sử hữu hạn chỉ chứa những truy vấn thuộc tập \(Q\). Chọn đầu vào chưa từng thấy \(q^\star\).

Dựng \(h_0,h_1\) trùng nhau trên \(Q\), nhưng khác nhau tại \(q^\star\). Nếu một hành động khiến \(q^\star\) không bao giờ được quan sát nữa, trong khi R(0) phụ thuộc vào nó, không bộ ước lượng dựa trên lịch sử cũ nào có thể xác định đúng khả năng phục hồi riêng cho cả hai thế giới.

Không có dữ liệu bổ sung hay giả định cấu trúc, không thể phân biệt giữa:

- Chưa biết nhưng có thể học sau.
- Chưa biết và sắp mất cơ hội học.
- Chưa biết nhưng hoàn toàn không cần học để phục hồi.

Đây là lý do tôi không khuyến nghị bắt đầu bằng huấn luyện một model dự đoán `recoverability score`. Nhãn quan sát được dễ trộn năng lực của bộ phục hồi hiện tại với giới hạn thật của môi trường.

---

## 4. Một cơ chế tôi đề xuất

### Duy trì các tập thế giới xung đột về phục hồi

Ý tưởng là tìm **những tập cơ chế mà nếu cùng tồn tại trong một trạng thái niềm tin thì không còn chính sách phục hồi chung**, sau đó dùng chính những tập này để điều chỉnh kế hoạch thực thi.

Điểm cần giữ là khả năng giải quyết xung đột trong tương lai. Không nhất thiết phải xác định cơ chế ngay bây giờ.

### 4.1. Công thức

Cho trạng thái vật lý và thông tin \(s\), ngân sách hậu phục hồi \(k\).

Định nghĩa họ tập xung đột tối thiểu:

\[
\mathcal H_k(s)=
\min_{\subseteq}
\left\{
S\subseteq V_s:
\bigcap_{h\in S}D_h^k(s)=\varnothing
\right\}.
\]

Ở đây \(D_h^k(s)\) chứa chính sách phản hồi hợp lệ, thực thi được trong ngân sách \(k\), thành công ở \(h\).

Một tập \(S\) có ý nghĩa khoa học rõ ràng: nếu agent còn không phân biệt được mọi thành viên của \(S\) khi tới trạng thái này, phục hồi bảo đảm đã bất khả.

Tính chất:

\[
W_k(b)=1
\iff
\nexists S\in\mathcal H_k(s):S\subseteq b.
\]

Chứng minh trực tiếp bằng tính tối thiểu theo bao hàm trong tập hữu hạn.

Dùng tập thay vì chỉ dùng cặp là cần thiết. Ví dụ:

\[
D_1=\{a,b\},\quad
D_2=\{b,c\},\quad
D_3=\{a,c\}.
\]

Mọi cặp đều phục hồi được bằng một hành động chung, nhưng cả ba thì không.

### 4.2. Thuật toán

1. Xây tập thế giới tương thích với bằng chứng hiện tại, giữ một cơ chế chung xuyên suốt các lần bên ghi xuất hiện.
2. Sinh kế hoạch nhiệm vụ rẻ nhất đang khả thi.
3. Tại từng điểm có thể phát hiện lỗi, giải bài toán phục hồi có phản hồi trên trạng thái niềm tin tương ứng.
4. Nếu thất bại, trích một tập xung đột tối thiểu \(S\).
5. Truy ngược qua kế hoạch để tìm bước khiến \(S\) lần đầu không còn giải được. Bước này có thể làm mất quan sát, mất quyền gọi, hết thời gian hoặc làm biến đổi trạng thái không thể đảo ngược.
6. Đưa ràng buộc trở lại bộ lập kế hoạch. Chỉ chấp nhận kế hoạch thay thế nếu nó phân biệt được \(S\), giữ lại một chính sách phục hồi chung, hoặc tránh làm phát sinh xung đột đó.
7. Lặp cho tới khi tìm được kế hoạch có chứng nhận hoặc chứng minh không tồn tại trong ngân sách.

Đây là cách tìm kiếm theo phản ví dụ. Không cần liệt kê trước mọi rủi ro phục hồi.

Điểm khó nhất nằm ở bước 5–6. Một ràng buộc chỉ cấm đúng kế hoạch vừa thất bại sẽ suy biến thành vét cạn. Muốn có đóng góp thuật toán, phải suy ra được điều kiện chung loại bỏ cả một họ kế hoạch, đặc biệt khi nhiều sự kiện sử dụng cùng luật ẩn.

### 4.3. Tính chất có thể chứng minh

Trong miền hữu hạn, nếu bộ kiểm phục hồi chính xác và mỗi ràng buộc chỉ loại các kế hoạch thật sự không thể giải xung đột:

- **Soundness:** kế hoạch được chứng nhận có chính sách phục hồi cho mọi tình huống lỗi đã định nghĩa.
- **Completeness:** nếu không loại nhầm và mỗi vòng loại ít nhất một ứng viên thất bại, thuật toán kết thúc và tìm được nghiệm nếu có.
- **Tối ưu chi phí:** nếu mỗi vòng chọn ứng viên rẻ nhất còn lại, nghiệm đầu tiên được chứng nhận là nghiệm rẻ nhất thỏa yêu cầu.

Chưa có bảo đảm tăng tốc. Số tập xung đột tối thiểu có thể tăng theo hàm mũ.

### 4.4. Phản ví dụ mạnh nhất chống lại chính đề xuất

Giả sử mọi hành động trước lỗi đều có thể được mô phỏng sau lỗi trên bản sao trung thực, và không có thời hạn mất quyền truy cập.

Khi đó, mọi xung đột có thể phá trước lỗi cũng có thể phá sau lỗi. B thực hiện việc phân biệt chỉ khi lỗi thật sự xảy ra. C có thể tốn chi phí vô ích trên mọi lần thực thi.

Ví dụ, một phép thử giá 1, lỗi xảy ra với tần suất 1%, phép thử sau lỗi vẫn giá 1.

- Chuẩn bị trước mọi lần tốn 1.
- Thử sau lỗi có chi phí kỳ vọng 0,01.

Một cơ chế C tốt phải tự chọn chính sách thông thường trong trường hợp này.

### 4.5. Đối thủ mạnh nhất đã có

Tôi đã đối chiếu các nguồn phương pháp sau ở mức xác minh tài liệu công khai, chưa thực hiện systematic review.

| Phương pháp | Phần đã bao phủ |
|---|---|
| [Leave no Trace](https://arxiv.org/abs/1711.06782) | Học khả năng reset và dùng nó để hạn chế hành động khó phục hồi |
| [Relative Reachability](https://arxiv.org/abs/1806.01186) | Bảo toàn khả năng đạt các trạng thái so với đường nền |
| [Attainable Utility Preservation](https://arxiv.org/abs/1902.09725) | Hạn chế suy giảm khả năng đạt các mục tiêu phụ |
| [Safe Exploration](https://arxiv.org/abs/1606.04753) | Khám phá có ràng buộc an toàn và khả năng quay lại |
| [Factored Bayes-Adaptive POMDP](https://arxiv.org/abs/1811.05612) | Lập kế hoạch đồng thời trên trạng thái vật lý và bất định mô hình |
| [Dual Control](https://arxiv.org/abs/1105.2211) | Tính giá trị thông tin do hành động điều khiển tạo ra |
| [Decision Region Determination](https://arxiv.org/abs/1402.5886) | Chọn phép thử để loại xung đột giữa các vùng quyết định chồng lấn |
| [Sagas](https://www.cs.princeton.edu/techreports/1987/070.pdf) | Lập trước thao tác bù trong giao dịch dài có xen kẽ |

Transaction, canary, shadow execution và dry-run là những đối thủ hệ thống đặc biệt mạnh nếu môi trường hỗ trợ chúng.

**Đối thủ đáng ngại nhất là DRD kết hợp strong planning trên belief state và mô hình phản thực hai thế giới.** DRD đã có cấu trúc siêu cạnh cho các giả thuyết không cùng nằm trong một vùng quyết định. Bayes-adaptive planning có thể đưa cả cơ chế chưa biết, thời điểm lỗi và giá trị thông tin vào trạng thái.

Một người nắm đủ kỹ thuật này có thể tái tạo formulation tổng quát của tôi khá trực tiếp.

Vì vậy:

- Ý tưởng quan tâm phục hồi trước khi hành động đã có.
- Dùng tập thế giới xung đột cũng đã có tiền lệ rất gần.
- Đưa tất cả vào POMDP tăng cường là khả thi về nguyên tắc.
- **Phần chưa được xác lập** là thuật toán truy ngược và tái sử dụng ràng buộc xung đột qua nhiều lịch thực thi có chung cơ chế ẩn, với chứng nhận chặt hơn hoặc chi phí thấp hơn bộ giải tổng quát.

Tôi chưa nhận novelty cho cơ chế này.

---

## 5. Thí nghiệm phân xử A, B, C

### 5.1. Bắt đầu bằng thí nghiệm trần kiến trúc

Không cần LLM ở giai đoạn đầu. Dùng miền hữu hạn đủ nhỏ để vét cạn chính sách.

| Miền | Thiết kế | Dự đoán |
|---|---|---|
| E0 | Nhật ký xác định hoàn toàn phản thực | A tối ưu |
| E1 | Nhật ký mơ hồ, truy vấn sau lỗi an toàn và rẻ | B đủ |
| E2 | Một lần quan sát duy nhất trước lỗi, sau đó mất quyền | C có thể hơn B |
| E3 | Phản thực mơ hồ nhưng có thao tác chung tự điều chỉnh | A hoặc B đủ |
| E4 | Hiệu ứng không đảo ngược nhưng tránh được bằng thứ tự thực thi khác | C có thể thắng nhờ quyền can thiệp |
| E5 | Hiệu ứng không đảo ngược bắt buộc | Cả ba bất khả |
| E6 | Hệ cho phép transaction hoặc shadow replay đầy đủ | Baseline hệ thống có thể tối ưu |
| E7 | Nhiều bước dùng chung luật ẩn, các nhóm phụ thuộc chéo | Kiểm giá trị thuật toán đề xuất |

Đặc biệt, E2 và E4 phải được tách riêng. E2 đo mất **thông tin**, E4 đo mất **khả năng hành động**.

### 5.2. Oracle cần có

| Oracle | Câu hỏi được trả lời |
|---|---|
| Biết cơ chế thật, giữ nguyên quyền hành động | Có phục hồi được về vật lý không? |
| Biết R(0), giữ nguyên quyền | Nút thắt nằm ở nhận dạng đích hay khả năng đạt đích? |
| A tối ưu trên toàn bộ lớp tương thích | Trần của lịch sử thụ động |
| B tối ưu bằng vét cạn cây chính sách | Giá trị thật của phản hồi sau lỗi |
| C tối ưu bằng vét cạn kế hoạch và cây phục hồi | Giá trị thật của thay đổi thực thi trước lỗi |
| Replay hoàn hảo có quyền ghi | Mốc tham chiếu khi có hạ tầng mạnh |

Không dùng oracle R(0) ghi thẳng 100% để kết luận một kiến trúc thực tế còn dư địa tương ứng. Oracle đó có thể đã được cấp quyền mà phương pháp thật không có.

### 5.3. Giao thức công bằng

- Cùng yêu cầu nhiệm vụ, thời hạn, quyền API, ngân sách và phân phối bên ghi.
- A và B có cùng chính sách thực thi trước lỗi. Chính sách này phải là baseline mạnh tối ưu cho nhiệm vụ thông thường.
- C có quyền chọn lại kế hoạch, bao gồm chính kế hoạch baseline.
- Thêm đối chứng chọn ngẫu nhiên giữa các kế hoạch tương đương về nhiệm vụ để kiểm tra C có thật sự chọn đúng.
- Ghép cặp theo cơ chế, biến ngoại sinh và thời điểm lỗi.
- Phản thực loại bỏ cả các hành động chuẩn bị của agent nếu chúng có hiệu ứng lên hệ thống.
- Chấm cả lần thành công không xảy ra lỗi.
- Tách quyền truy vấn bản sao với quyền thực hiện giao dịch thật. Một đơn thử làm giảm tồn kho không được coi là quan sát miễn phí.

Hàm đánh giá tổng:

\[
J=
\mathbb E[
L_{\rm task}
+C_{\rm pre}
+\mathbf1_{\rm fault}
(C_{\rm post}+L_{\rm fidelity}+L_{\rm irreversible})
].
\]

Bất biến nghiêm trọng và quyền hạn là ràng buộc cứng. Báo thêm độ trễ, tỷ lệ nhiệm vụ hoàn thành, tỷ lệ phục hồi chính xác, hư hại còn lại và rủi ro đuôi.

Nếu C tốn thêm \(c\) trước lỗi và giảm mất mát kỳ vọng khi có lỗi được \(d\), với các yếu tố khác bằng nhau, điểm hòa vốn là

\[
p_{\rm fault}>\frac{c}{d}.
\]

Nên báo toàn bộ đường hòa vốn. Điều này hữu ích hơn chọn tùy ý một tỷ lệ lỗi thuận lợi.

### 5.4. Phép kiểm trực tiếp giả thuyết mất thông tin

Thiết kế hai môi trường giống nhau tuyệt đối cho đến khi lỗi xảy ra:

- Một môi trường giữ bên ghi cho phép truy vấn sau lỗi.
- Một môi trường thu hồi quyền truy vấn đúng lúc lỗi được phát hiện.

Giữ nguyên nhiệm vụ, luật ẩn, dữ liệu và chi phí.

Nếu lợi ích C xuất hiện chủ yếu trong môi trường thứ hai, đồng thời biến mất khi khôi phục quyền truy vấn, có bằng chứng nhân quả cho cơ chế mất cơ hội quan sát.

Sau đó tắt riêng khả năng thay đổi thứ tự thực thi, giữ nguyên mọi thành phần khác để kiểm tra lợi ích có thực sự đến từ quyết định trước lỗi.

### 5.5. GO / REJECT đề xuất

Đây là tiêu chí đề xuất để khóa trước khi chạy.

**GO kiến trúc C** nếu:

1. Oracle C giảm ít nhất 10 điểm phần trăm mất mát phục hồi chuẩn hóa so với oracle B trên ít nhất hai họ môi trường độc lập có giao diện thực tế.
2. Lợi ích chi phí tổng dương, cận dưới khoảng tin cậy theo cụm cơ chế lớn hơn 0, trong dải tần suất lỗi được biện minh độc lập.
3. Có thể quy phần cải thiện cho việc duy trì thông tin hoặc quyền can thiệp bằng ablation.
4. Không giảm tỷ lệ hoàn thành nhiệm vụ quá 1 điểm và không vi phạm ràng buộc cứng trên miền vét cạn.

**GO cơ chế đề xuất** nếu đạt cùng chứng nhận với bộ giải chính xác, đồng thời giảm ít nhất một bậc độ lớn chi phí tìm kiếm trên miền có luật lặp, hoặc giải được miền lớn hơn rõ rệt trong cùng ngân sách.

**REJECT** nếu:

- Oracle B đã ngang C sau khi tính chi phí.
- C chỉ thắng khi được cấp transaction, bản sao hoặc quyền quan sát mà B không được cấp.
- Lợi ích chỉ xuất hiện do cố tình thiết kế deadline bất lợi cho B, không tìm được giao diện thực tế tương ứng.
- DRD kết hợp strong planning tái tạo được chất lượng và hiệu quả tính toán.
- Phương pháp chỉ cải thiện bằng dự đoán tốt hơn, thay prompt hoặc tăng số lần lấy mẫu.

36 cơ chế đã xem chỉ nên dùng phát triển. Xác nhận cần thêm họ sinh mới và một môi trường độc lập với hệ cửa hàng hiện tại.

---

## 6. Phần nào riêng của LLM agent và long-horizon?

### LLM agent

Hiện tại, **chưa có phần lý thuyết nào bắt buộc phải dùng LLM**.

Bài toán lõi tồn tại với mọi bộ điều khiển hoạt động trên hệ thống hộp đen.

LLM trở nên có ý nghĩa phương pháp khi:

- API có nhiều cách thực hiện cùng một ý định nhưng tính phục hồi khác nhau.
- Agent phải suy ra phạm vi tác động và thao tác thay thế từ tài liệu ngôn ngữ tự nhiên không đầy đủ.
- Lỗi là hiểu sai mục tiêu và chỉ được phát hiện sau nhiều bước.
- Chính sách tiếp tục làm nhiệm vụ phụ thuộc vào kết quả quan sát và quá trình phục hồi.

Một thử nghiệm có giá trị là giao cho LLM cùng một nhiệm vụ có nhiều cách thực hiện hợp lệ, rồi kiểm tra cơ chế có làm thay đổi lựa chọn công cụ theo bằng chứng về khả năng phục hồi hay không.

### Long-horizon

Độ dài nhật ký tự nó chưa tạo ra vấn đề long-horizon về phương pháp.

Đặc trưng quan trọng hơn là khoảng cách giữa ba thời điểm:

\[
t_{\rm decision}
<
t_{\rm last\ opportunity}
<
t_{\rm error\ discovery}.
\]

Quyết định hiện tại làm mất một cơ hội mà tới khi phát hiện lỗi agent mới biết mình cần.

Đó là phụ thuộc dài hạn thực sự. Tăng context window không thể khôi phục dữ liệu chưa từng được tạo ra.

Nên biến thiên độc lập:

- Khoảng trễ phát hiện lỗi.
- Thời gian tồn tại quyền truy vấn.
- Số lần tái sử dụng cùng cơ chế ẩn.
- Độ sâu lan truyền tác động.
- Số quyết định nhiệm vụ tương lai phụ thuộc vào trạng thái phục hồi.

Nếu hiệu quả chỉ tương quan với số token nhật ký, đóng góp vẫn thiên về xử lý ngữ cảnh.

---

## 7. Core Methodological Contribution

**Đã học được về khoa học**

Phục hồi trong hệ nhiều bên ghi có hai tài nguyên riêng biệt: bằng chứng để chọn chính sách thích hợp và khả năng vật lý để thực hiện chính sách đó. Cả hai có thể thay đổi theo quyết định trước lỗi.

**Hạn chế kiến trúc đã xác định**

Kiến trúc chỉ suy luận sau lỗi ngầm chấp nhận trạng thái thông tin và quyền can thiệp mà chính sách thực thi ban đầu để lại. Trong một số môi trường, đây là giới hạn không thuật toán hậu xử lý nào vượt qua được.

**Cơ chế đã phát triển ở mức lý thuyết**

Biểu diễn những tập thế giới không có chính sách phục hồi chung, truy ngược thời điểm chúng trở thành không thể giải quyết, và dùng chúng làm ràng buộc cho việc chọn kế hoạch nhiệm vụ.

**Khác công trình gần nhất**

DRD giải quyết xung đột giữa vùng quyết định; strong planning giải quyết chính sách có phản hồi. Điểm đang nghiên cứu là việc chính kế hoạch nhiệm vụ làm thay đổi đồng thời các vùng quyết định phục hồi, khả năng quan sát và quyền can thiệp, với cùng cơ chế ẩn xuyên nhiều bước.

**Trạng thái đóng góp**

| Mức | Trạng thái |
|---|---|
| Điều kiện cần và đủ cho phục hồi trên tập thế giới hữu hạn | Đã chứng minh |
| Tồn tại môi trường A tối ưu, B hơn A, C hơn B | Đã chứng minh bằng xây dựng |
| Nhật ký EXEC có phản thực không nhận dạng được trong họ luật tham số | Đã chạy, ít nhất 12/240 ca EXEC-15 |
| Tương tác sau lỗi có thể phân biệt một số nhân chứng | Đã chạy trên hàm bên ghi mô phỏng |
| Các giao diện thật cho phép tương tác đó an toàn | Chưa xác minh |
| C có lợi ích thực tế sau chi phí | Chưa xác minh |
| Thuật toán tập xung đột có novelty và ưu thế tính toán | Chưa xác minh |

**Đề nghị quyết định cho vòng tiếp theo:** làm thí nghiệm oracle A/B/C trước. Chỉ đầu tư vào thuật toán lập kế hoạch trước lỗi nếu chứng minh được khoảng cách C–B còn tồn tại khi B được trang bị tương tác hậu phục hồi mạnh nhất với cùng quyền hạn.

Đây là tiến bộ về formulation và nhận diện giới hạn thông tin. Chưa có căn cứ tuyên bố đã tìm ra một kiến trúc mới vượt phương pháp hiện có.