## 1. Phản biện giả thuyết

**Có nhiều cơ chế gây hụt không đồng nghĩa với việc chẩn đoán chúng có giá trị.** Điều cần chứng minh là sự khác biệt về hiệu quả tương đối của các hành động có thể dự báo được, trước khi trả chi phí thực hiện.

### Ba bài toán riêng biệt

Gọi \(X=(q,s)\) là thông tin quan sát được, \(Z\) là cơ chế gây hụt tiềm ẩn, \(Y_a\in\{0,1\}\) là thành công nếu thực hiện hành động \(a\), \(C_a\) là chi phí.

| Bài toán | Đại lượng cần ước lượng |
|---|---|
| Phát hiện hụt | \(P(Y_{\text{stop}}=0\mid X)\) |
| Chẩn đoán | \(P(Z\mid X)\) |
| Chọn hành động | \(Q_a(X)=E[Y_a-\lambda C_a\mid X]\) |

Với ngân sách cứng, loại các hành động không khả thi. Với bài toán nhiều bước, thay \(Y_a\) bằng phần thưởng cuối của quá trình tiếp tục sau \(a\).

### (a) So với dây chuyền cố định tốt nhất

Gọi \(g\in G\) là một dây chuyền phục hồi, có thể bao gồm quy tắc dừng chung. Gọi \(D\) là kết quả chẩn đoán.

\[
V_{\rm fixed}=\max_g E[U_g]
\]

\[
V_D=E_D\left[\max_g E[U_g\mid D]\right]-c_D
\]

Trong đó \(U_g=Y_g-\lambda C_g\), \(c_D\) là chi phí chẩn đoán quy đổi sang utility.

**Điều kiện cần và đủ** trong mô hình này là

\[
\underbrace{E_D[\max_g E(U_g\mid D)]-\max_g E(U_g)}_{\text{giá trị thông tin của chẩn đoán}}>c_D.
\]

Nếu \(c_D=0\), lợi ích dương khi và chỉ khi không tồn tại một dây chuyền cùng tối ưu trên hầu hết mọi nhóm \(D\).

Nói cách khác, phải có **đảo thứ hạng hành động**, tính cả chi phí. Chỉ khác nhau về xác suất thành công là chưa đủ.

Với ngân sách cứng, phải so sánh giá trị sau khi trừ ngân sách chẩn đoán khỏi ngân sách còn lại.

### (b) So với chính sách trực tiếp từ trạng thái

Nếu \(D=f(X)\), chính sách trực tiếp đủ linh hoạt và cùng ngân sách thông tin, thì

\[
E[\max_a E(U_a\mid X)]
\geq E[\max_a E(U_a\mid D)].
\]

Chính sách trực tiếp có thể mô phỏng toàn bộ pipeline chẩn đoán rồi chọn hành động.

**Chẩn đoán tường minh không thể thắng chính sách trực tiếp tối ưu về mặt thông tin trong trường hợp này.**

Nó vẫn có thể hữu ích khi:

- Chẩn đoán thu thêm thông tin mới qua một phép thử.
- Dữ liệu huấn luyện ít, cấu trúc chẩn đoán giúp giảm sai số ước lượng.
- Mô hình trực tiếp bị giới hạn năng lực hoặc khả năng khái quát.
- Cần khả năng giải thích, kiểm toán hoặc chuyển miền.

Hai trường hợp giữa là giả thuyết thực nghiệm về học máy, không phải định lý về ưu thế của chẩn đoán.

### Phản ví dụ

Giả sử hai cơ chế xuất hiện ngang nhau, bảng dưới là xác suất thành công với chi phí bằng nhau.

| Cơ chế thật | Lấy sâu | Viết lại |
|---|---:|---:|
| Đoạn vàng xếp hạng thấp | 0,90 | 0,60 |
| Lệch từ vựng | 0,50 | 0,40 |

Chẩn đoán hoàn hảo vẫn vô ích. Luôn lấy sâu.

Nếu đổi hàng thứ hai thành \(0,20;0,80\), chẩn đoán hoàn hảo có giá trị. Nhưng nếu \(Z\perp X\), agent không thể khai thác lợi thế đó từ trạng thái hiện tại.

**Ba điều kiện cần kiểm tra riêng** là dị biệt hiệu quả, khả năng dự báo dị biệt và lợi ích ròng sau chi phí.

---

## 2. Biết được gì trước và sau can thiệp?

Cần phân biệt dấu hiệu quan sát được với nguyên nhân thực sự.

| Hiện tượng nghi ngờ | Tín hiệu trước can thiệp, không dùng vàng | Bằng chứng sau can thiệp |
|---|---|---|
| Truy vấn rỗng, lỗi định dạng, sai bộ lọc | Kiểm tra cú pháp, log, số hit | Sửa lỗi rồi tra lại |
| Từ khóa quá phổ biến | IDF thấp, nhiều tài liệu trùng từ, điểm đầu bảng sát nhau | Thêm ràng buộc giúp tập kết quả tập trung hơn |
| Lệch từ vựng | Tỷ lệ OOV cao, thiếu thực thể trong top-k, điểm lexical thấp | Dense hoặc expansion tìm được bằng chứng mới |
| Đoạn liên quan nằm sâu | Điểm giảm chậm, top-k thiếu bao phủ | Mở rộng k xuất hiện bằng chứng phù hợp |
| Query sai đối tượng hoặc sai bước suy luận | Mâu thuẫn với thực thể, thời gian, quan hệ đã xác lập | Rewrite có ràng buộc khôi phục bằng chứng |
| Thiếu cầu nối multi-hop | Còn biến chưa giải quyết, thiếu quan hệ giữa hai thực thể | Truy vấn trung gian tìm được cầu nối |
| Chunk bị cắt | Câu cụt, đại từ thiếu tiền ngữ, biên bảng | Đọc chunk lân cận giải quyết thiếu hụt |
| Reader bỏ sót bằng chứng | Có đoạn khớp mạnh nhưng trả lời rỗng hoặc không dẫn chứng | Đọc lại cùng tập với cách trình bày khác |
| Kho không chứa đáp án | Rất khó xác định chắc chắn | Nhiều phương pháp thất bại vẫn chưa chứng minh được |

Hai lưu ý:

- BM25–dense disagreement chỉ quan sát được **sau khi chạy cả hai**. Nếu chạy chúng mặc định vì rẻ, có thể coi đó là trạng thái đầu vào cho quyết định dùng LLM.
- Rewrite thành công không chứng minh nguyên nhân là truy vấn sai. Nó có thể đồng thời bổ sung từ đồng nghĩa, thay đổi thực thể và thay đổi phân bố xếp hạng.

Tôi sẽ tránh xây taxonomy nguyên nhân cứng ngay từ đầu. Có thể học trực tiếp **kiểu đáp ứng với can thiệp** và sau đó kiểm tra xem chúng có tương ứng với cơ chế dễ giải thích hay không.

---

## 3. Phép thử rẻ nhất đáng làm

### Thiết kế

Bắt đầu bằng **một quyết định phục hồi tại trạng thái đóng băng**, chưa chạy toàn bộ agent nhiều bước cho mọi nhánh.

Lấy khoảng 300 truy vấn độc lập, chia theo tài liệu hoặc nhóm câu hỏi cùng nguồn để tránh rò rỉ. Chọn trạng thái bằng detector thực tế, không dùng vàng để xác định trạng thái nào được phục hồi.

Nếu có điều kiện, giữ thêm mẫu ngẫu nhiên từ các trạng thái detector cho là thành công để đo lỗi bỏ sót.

Với mỗi trạng thái, chạy các nhánh trên cùng snapshot.

| Nhánh | Hành động | Chi phí |
|---|---|---|
| A | BM25 top-50 | Rất thấp |
| B | Dense top-50 | Rất thấp |
| C | Hybrid, hợp nhất và xếp hạng lại | Rất thấp |
| D | Expansion rồi hybrid | 1 lượt 4B ngắn |
| E | Rewrite rồi hybrid | 1 lượt 4B ngắn |
| F | LLM chọn chunk từ cùng candidate pool | 1 lượt 4B |

Đọc hết chỉ chạy trên mẫu phân tầng khoảng 40–60 truy vấn để thăm dò trần hiệu quả và chi phí. Chưa đủ để kết luận về nhánh này trên toàn bộ phân phối.

**Điểm quan trọng:** mọi nhánh phải trả cùng ngân sách bằng chứng cuối, chẳng hạn 5 chunk hoặc 2.000 token. Báo cáo thêm Recall@50 để tách lỗi sinh ứng viên khỏi lỗi chọn bằng chứng.

Nếu top-50 được phép giữ toàn bộ còn top-5 chỉ giữ 5, so sánh recall sẽ thiên vị lấy sâu theo cấu trúc.

### Chỉ tiêu

- Chính ở vòng sàng lọc: đoạn vàng xuất hiện trong ngân sách bằng chứng cuối.
- Multi-hop: đủ tất cả đoạn vàng cần thiết, báo cáo thêm tỷ lệ bao phủ từng đoạn.
- Chi phí: token đầu vào, token sinh, số lượt gọi và thời gian thực đo.
- Xác nhận cuối: độ đúng câu trả lời của agent trên tập riêng, vì tăng retrieval recall chưa chắc tăng QA accuracy.

Vàng chỉ dùng để chấm outcome, không đưa vào prompt, feature, detector hoặc quyết định tại inference.

### Bốn giả thuyết cần phân biệt

**H1 — Một hành động trội.** So sánh từng cặp trên cùng truy vấn bằng McNemar exact cho outcome nhị phân và bootstrap ghép cặp cho utility. Điều chỉnh Holm khi kiểm nhiều cặp.

**H2 — Bổ trợ thực sự.** Với hai hành động, đo

\[
p_{10}=P(Y_A=1,Y_B=0),\quad
p_{01}=P(Y_A=0,Y_B=1).
\]

Nếu cả hai đáng kể, có bổ trợ ở mức outcome quan sát. Tiềm năng của oracle nhị phân là

\[
E[\max(Y_A,Y_B)]-\max(EY_A,EY_B)
=\min(p_{10},p_{01}).
\]

Nhưng đây chỉ là **trần lạc quan**, chưa phải lợi ích chính sách khả thi.

**H3 — Khác biệt do ngẫu nhiên.** Chạy lại các nhánh LLM với 3 seed trên khoảng 60–100 truy vấn, gồm cả mẫu ngẫu nhiên và các trường hợp bất đồng. Nếu lấy mẫu lệch, dùng trọng số xác suất lấy mẫu khi tổng hợp.

So sánh bất đồng giữa hai hành động với bất đồng giữa hai lần chạy cùng hành động. Ví dụ, hai hành động có xác suất thành công độc lập đều bằng 0,5 sẽ tạo oracle gap 25 điểm phần trăm dù không có tín hiệu lựa chọn nào.

**H4 — Khác biệt do compute.** Đối chứng bắt buộc:

- Rewrite so với expansion có cùng giới hạn token và cùng model.
- Hai hành động khác nhau so với chạy hai lần hành động tốt nhất với seed khác.
- Router so với lựa chọn ngẫu nhiên có cùng tỷ lệ sử dụng từng hành động.
- Router so với dây chuyền cố định tốt nhất tại cùng ngân sách token hoặc thời gian.

Báo cáo đường cong chất lượng–chi phí tại vài mức ngân sách, tránh kết luận chỉ từ một \(\lambda\) tùy chọn.

### Ước lượng chống lệch oracle

Dùng **nested cross-fitting 5 fold**, chia theo nguồn tài liệu.

Trong mỗi vòng:

1. Trên train, chọn hành động cố định và dây chuyền tốt nhất trong danh sách định trước.
2. Huấn luyện router trực tiếp và router có chẩn đoán trên cùng dữ liệu.
3. Khóa chính sách rồi đánh giá trên fold chưa thấy.

\[
\widehat\Delta =
\frac1n\sum_i
\left[
U_{i,\hat\pi_{-i}(X_i)}
-U_{i,\hat g_{-i}}
\right].
\]

Dùng bootstrap theo nhóm tài liệu, huấn luyện lại toàn bộ quy trình trong bootstrap nếu đủ khả năng. Vì các outcome đã cache, bước này tương đối rẻ.

Không dùng \(\max_a Y_{ia}\) làm ước lượng hiệu quả router. Không chọn baseline tốt nhất trên chính tập test rồi diễn giải như một chính sách được chọn độc lập.

Nếu có nhiều seed, dùng seed độc lập để đánh giá các quyết định đã chọn bằng seed khác. Điều này giúp giảm thiên lệch khi ước lượng khả năng bổ trợ ổn định.

### Cỡ mẫu và ngưỡng dừng

Với chênh lệch nhị phân ghép cặp, đặt \(d=p_{10}+p_{01}\). Xấp xỉ với mức ý nghĩa 5%, power 80%:

\[
n\approx \frac{7,84d}{\Delta^2}.
\]

Giả sử \(d=0,20\):

| Mức tăng cần phát hiện | Số truy vấn độc lập |
|---|---:|
| 10 điểm % | 157 |
| 7 điểm % | 320 |
| 5 điểm % | 628 |
| 3 điểm % | 1.743 |

Đây là tính toán cho một so sánh chính, chưa tính phụ thuộc theo tài liệu hay chọn nhiều mô hình.

**Kế hoạch tiết kiệm đề xuất:**

- **80 truy vấn:** sàng lọc chi phí, bất đồng, độ ổn định và loại nhánh bị trội rõ.
- **300–350 truy vấn:** kiểm tra router so với baseline mạnh nhất.
- **600–700 truy vấn:** chỉ mở rộng nếu tín hiệu khoảng 5 điểm phần trăm có ý nghĩa thực dụng.

Đặt trước mức lợi ích tối thiểu, ví dụ 5 điểm phần trăm tại cùng chi phí, hoặc giảm 20% chi phí tại chất lượng suy giảm không quá 2 điểm.

Dừng vì vô vọng nếu cận trên khoảng tin cậy của lợi ích thấp hơn mức tối thiểu. Nếu khoảng tin cậy còn rộng, kết luận chưa đủ bằng chứng. Nếu kiểm định nhiều lần giữa chừng, dùng alpha spending hoặc dành tập xác nhận cuối độc lập.

Vòng đầu 300 truy vấn với D, E, F cần khoảng 900 lượt gọi 4B, chưa tính lặp seed. Có thể hoãn F đến khi xác định lỗi nằm ở chọn chunk.

---

## 4. Nếu có tín hiệu, đề xuất một thuật toán

### Chính sách phục hồi tuần tự dựa trên giá trị thông tin và ngân sách

Tôi chọn mô hình chân trời ngắn, tối đa hai hành động LLM phục hồi. Với vài trăm mẫu, chưa có lý do để bắt đầu bằng deep RL.

**Trạng thái**

\[
x_t=(q_t,R_t,F_t,H_t,b_t)
\]

- \(R_t\): tập bằng chứng hiện có và thứ hạng.
- \(F_t\): IDF, score gap, độ bao phủ thực thể, overlap BM25–dense, số chunk mới, dấu hiệu thiếu cầu nối.
- \(H_t\): hành động đã chạy và kết quả quan sát.
- \(b_t\): ngân sách còn lại.

Chạy mặc định các phép tra cứu gần miễn phí nếu chúng không gây tác dụng phụ lên context. Giữ kết quả dưới dạng candidate pool.

**Mô hình chẩn đoán mềm**

Học phân phối trên một số ít kiểu đáp ứng \(z\), chẳng hạn:

- Có khả năng được cứu bằng mở rộng candidate pool.
- Có khả năng được cứu bằng biến đổi query.
- Có khả năng được cứu bằng đọc và chọn lại bằng chứng.

Dùng mixture-of-experts nhỏ, với gate logistic và các expert Bernoulli:

\[
P(Y_a=1\mid x)=
\sum_z P_\theta(z\mid x)P_\phi(Y_a=1\mid z,x).
\]

Huấn luyện bằng outcome các nhánh đã chạy trên train, regularization mạnh. Các nhóm này là biến ẩn thống kê. Chưa được phép diễn giải là nguyên nhân nhân quả nếu thiếu kiểm chứng.

**Giá trị hành động**

Gọi \(p(x)\) là xác suất bằng chứng hiện tại đã đủ, được hiệu chuẩn trên train.

\[
V_0(x,b)=p(x)
\]

\[
Q_h(x,b,a)=
-\lambda c_a+
E[V_{h-1}(X',b-c_a)\mid x,a]
\]

\[
V_h(x,b)=\max\left\{
p(x),\max_{a:c_a\le b} Q_h(x,b,a)
\right\}.
\]

Ước lượng chuyển trạng thái bằng các outcome quan sát được sau hành động, ví dụ số thực thể mới, số chunk mới và mức tăng bằng chứng được hỗ trợ. Ở bước hai, chỉ học từ những chuỗi thực sự đã chạy hoặc có thể tái lập chính xác từ cache.

Điểm quan trọng là một hành động có thể đáng chạy dù xác suất cứu trực tiếp thấp, nếu kết quả của nó giúp chọn bước tiếp theo tốt hơn.

**Bất định và quyết định**

Dùng bootstrap ensemble khoảng 30 mô hình nhẹ để ước lượng trung bình và độ lệch chuẩn của lợi ích biên.

\[
L_a=\widehat E[Q_a-p(x)]
-\beta\widehat{\mathrm{SD}}[Q_a-p(x)].
\]

Chọn \(a^*=\arg\max L_a\). Dừng nếu:

- Không còn hành động khả thi.
- \(\max_a L_a\leq0\).
- Đã đạt giới hạn bước.

Dùng cận chi phí bảo thủ hoặc giới hạn token cứng để không vượt ngân sách. \(\beta\) chọn trên validation. Đây là quy tắc bảo thủ thực dụng, không có bảo đảm confidence bound chính xác chỉ từ bootstrap.

**Cập nhật sau mỗi hành động**

Khi quan sát \(o\) sau khi chạy \(a\):

\[
P(z\mid x,a,o)\propto
P(o\mid z,x,a)P(z\mid x).
\]

Cập nhật candidate pool, feature, ngân sách và tính lại giá trị. Không cần đáp án vàng trong quá trình này.

### Phần kế thừa và đóng góp

**[Dựa trên trí nhớ, chưa kiểm nguồn]**

| Hướng nghiên cứu | Ý tưởng kế thừa |
|---|---|
| Algorithm selection | Chọn thuật toán theo đặc trưng từng instance |
| Value of information | Định giá thông tin thu được qua hành động |
| Pandora / Weitzman | Cân bằng chi phí mở thêm lựa chọn với giá trị kỳ vọng |
| Learning to defer | Chuyển sang phương án đắt hơn khi có lợi |
| CRAG | Đánh giá chất lượng retrieval để kích hoạt sửa sai |
| Self-Route | Định tuyến giữa RAG và phương án đọc context dài |
| Adaptive-RAG | Điều chỉnh chiến lược truy xuất theo đặc điểm câu hỏi |

Không áp dụng trực tiếp quy tắc chỉ số Weitzman cổ điển vì các hành động phục hồi có tương quan, phụ thuộc lịch sử và làm thay đổi truy vấn tiếp theo.

**Đóng góp tiềm năng** là học kiểu đáp ứng với các can thiệp phục hồi từ dữ liệu ghép cặp, cập nhật chẩn đoán sau từng lần thử và kiểm chứng giá trị gia tăng của cấu trúc chẩn đoán dưới ngân sách.

Chưa thể khẳng định tính mới học thuật nếu chưa rà soát tài liệu.

Ablation quyết định gồm:

1. Dây chuyền cố định tốt nhất.
2. Router trực tiếp cùng feature, ngân sách và năng lực mô hình tương đương.
3. Router chẩn đoán mềm.
4. Router chẩn đoán mềm có cập nhật sau can thiệp.

Nếu (3) không thắng (2), không nên tuyên bố chẩn đoán tường minh là đóng góp.

---

## 5. Khi nào nên bỏ hướng này?

| Kết quả thực nghiệm | Quyết định |
|---|---|
| Hybrid sâu gần miễn phí đã cứu gần hết trường hợp có thể cứu | Bỏ routing phức tạp |
| Một hành động nằm trên đường biên chất lượng–chi phí ở mọi nhóm đáng kể | Dùng hành động đó |
| Bổ trợ giữa các hành động không vượt đáng kể bất đồng giữa các seed | Tập trung vào độ ổn định hoặc lấy mẫu lại |
| Oracle gap lớn nhưng router ngoài mẫu không khai thác được | Bỏ giả thuyết chẩn đoán từ trạng thái hiện có |
| Router trực tiếp ngang hoặc hơn router chẩn đoán | Bỏ lớp chẩn đoán tường minh |
| Lợi ích biến mất khi cân bằng compute | Xem đây là hiệu ứng tăng compute |
| Retrieval cải thiện nhưng QA cuối không cải thiện | Chuyển trọng tâm sang reader hoặc suy luận |
| Hiệu quả mất khi đổi tài liệu hoặc miền | Chưa đủ cơ sở cho tuyên bố tổng quát |

**Kết luận:** Tôi sẽ đặt câu hỏi nghiên cứu đầu tiên là:

> Với cùng ngân sách, trạng thái trước phục hồi có dự báo được hành động nào mang lại lợi ích biên lớn nhất trên truy vấn chưa thấy hay không?

Chỉ khi câu trả lời là có mới kiểm tra câu hỏi thứ hai về giá trị riêng của chẩn đoán cơ chế. Thứ tự này tránh đầu tư vào một taxonomy lỗi đẹp nhưng không thay đổi được quyết định.

*Các công thức và thiết kế thực nghiệm trên là suy luận độc lập. Các ngưỡng thực nghiệm là đề xuất, chưa phải kết quả đo. Phần liên hệ công trình dựa trên trí nhớ, chưa kiểm nguồn. Không sửa file, gọi tác nhân khác hay gọi Ollama.*