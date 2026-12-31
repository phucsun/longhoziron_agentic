# Phản biện D3 — **REJECT**

**Kết luận chính:** D3 đặt ra một vấn đề thực tế đáng nghiên cứu, nhưng phần mới hiện khá hẹp, còn giả thuyết trung tâm đang bị chính mô phỏng của đề xuất phản bác. Tôi đã chạy lại mô phỏng, bổ sung ràng buộc Pass@1 và đánh giá trên tập task tách biệt. Kết quả vẫn bất lợi cho D3.

Phạm vi đánh giá chỉ gồm D3 (`dirs.md:19–26`). Tôi không sửa file và không gọi tác nhân khác.

## 1. Chấm điểm

Thang 1–5, điểm cao là tốt cho bảy tiêu chí đầu. Ba tiêu chí cuối đo mức chi phí/rủi ro, điểm cao là bất lợi.

| Tiêu chí | Điểm | Bằng chứng |
|---|---:|---|
| Originality | 2/5 | Ghép Pass^k với constrained best-arm identification và skill admission đã có tiền lệ gần. |
| Scientific significance | 3/5 | Sai lệch giữa mục tiêu validation và độ tin cậy khi triển khai là vấn đề thực, nhưng chưa chứng minh được tổn thất thực nghiệm đáng kể. |
| Technical depth | 2/5 | Hiện chỉ có estimator tổ hợp, empirical Bayes và quy tắc chọn theo điểm, chưa có kết quả lý thuyết mới. |
| Soundness | 2/5 | Mô phỏng gốc chưa thực hiện ràng buộc trong H-D3 và nhầm lẫn giữa chọn ứng viên với giữ tập skill. |
| Generalizability | 2/5 | Mô hình sinh hiệu ứng logit độc lập không mô tả routing, đồng kích hoạt hay tương tác skill. |
| Experimental feasibility | 3/5 | Mô phỏng rất rẻ, nhưng kiểm chứng ngoài mẫu bằng agent thật cần nhiều rollout và dữ liệu hiện có không đủ. |
| Reproducibility | 3/5 | Tái lập được các số mô phỏng với seed cố định, song thiếu đặc tả thuật toán chính và protocol đánh giá thư viện. |
| Computational cost | 4/5 | Một vòng validation 10 ứng viên, 37 task, 5 lượt đã cần 2.035 episode nếu dùng chung baseline. |
| Risk of incremental contribution | 5/5 | Thay điểm trung bình bằng một thống kê bounded rồi áp dụng gate sẵn có rất dễ bị xem là cải tiến nhỏ. |
| Risk of concurrent work | 4/5 | PAWL, PACE, COBRA-Skills và Certifying That an Agent Skill Helps đều đang xử lý các phần sát đề tài. |

## 2. Novelty — công trình gần nhất

Phân biệt nguồn **[L]** là toàn văn local đã đọc các đoạn liên quan, **[W]** là kết quả tra cứu web.

| Công trình | Phần đã giải quyết | Khoảng trống còn lại cho D3 |
|---|---|---|
| **[L] SkillForge**, §2.2, Eq. 3–5, §3.1 | Giữ skill khi đủ lượt gọi và tác động trung bình dương, báo cáo Pass^5. | Chưa so sánh các quy tắc admission tối ưu trực tiếp Pass^5 dưới cùng ngân sách. |
| **[L] PAWL**, [2612.38463](https://arxiv.org/abs/2612.38463), `pawl.raw.txt:15–25` | Sparse usage, routing, feedback bias, đối chứng bằng random withholding, confidence bounds khi kiểm tra lặp. | Chưa thấy tối ưu moment bậc k có ràng buộc Pass@1. |
| **[L] PACE**, [2606.08106](https://arxiv.org/abs/2606.08106), `pace.raw.txt:9–24` | Gate ghép cặp, kiểm soát false commit, optional stopping và tiết kiệm validation. | Chưa thấy phân tích regret do chọn sai metric Pass^k. |
| **[L] Certifying That an Agent Skill Helps**, [2611.40028](https://arxiv.org/abs/2611.40028), `certify.raw.txt:21–28` | Admission bằng paired testing, kiểm soát nhiều skill và resubmission. | Chưa thấy bài toán chọn thư viện theo độ tin cậy lặp lại. |
| **[L] COBRA-Skills**, [2609.11682](https://arxiv.org/abs/2609.11682), `cobra.raw.txt:19–24` | Contextual bandit phân bổ evaluation cho các skill triển vọng. | Chưa thấy mục tiêu đồng thời Pass^k và Pass@1 như D3. |
| **[W] Constrained Best Arm Identification**, [NeurIPS 2025](https://papers.neurips.cc/paper_files/paper/2025/hash/917373186cceb7efe90742ea8a51ca78-Abstract-Conference.html) | Chọn phương án có reward cao nhất thỏa ràng buộc cost, kể cả phân phối phi tham số, có lower bound và thuật toán tối ưu tiệm cận. | Chưa trực tiếp xử lý cấu trúc task lặp, routing và thư viện skill. |
| **[W] Bian & Tan**, [Asymptotically Optimal Linear Best Feasible Arm Identification with Fixed Budget, UAI 2025](https://proceedings.mlr.press/v286/bian25a.html) | Chọn arm khả thi tốt nhất dưới ngân sách cố định trong mô hình tuyến tính. | Giả định mô hình khác D3, chưa giải quyết riêng repeated-run reliability. |

**Gần nhất về ứng dụng:** PAWL. **Gần nhất về cấu trúc toán học:** constrained best-arm identification.

Cụ thể, với một block gồm \(k\) rollout trên cùng task, đặt

\[
R=\prod_{j=1}^{k}Y_j,\qquad
C=1-\frac1k\sum_{j=1}^{k}Y_j.
\]

Khi đó \(E[R]=\mathrm{Pass}^k\), \(E[C]=1-\mathrm{Pass@1}\), dưới giả định độc lập có điều kiện theo task. D3 chọn một ứng viên trở thành bài toán chọn arm có reward cao nhất với ràng buộc cost.

Đây là **suy luận quy giản của tôi**. Nó không chứng minh các định lý của những bài trên áp dụng nguyên xi cho ngân sách và baseline dùng chung của D3. Tuy nhiên, nó làm suy yếu đáng kể novelty của formulation.

Tôi chưa tìm thấy bài trùng toàn bộ D3 trên web. Chưa thể kết luận không tồn tại công trình như vậy. Các bài local mới cuối năm 2026 được đánh giá theo bản cung cấp, chưa xác minh độc lập tình trạng xuất bản.

## 3. Kiểm toán công thức và số liệu

### 3.1. Estimator đúng, nhưng phương sai lớn

Với \(C_t\sim\mathrm{Binomial}(n,p_t)\),

\[
\widehat{P}_k=\frac1T\sum_t
\frac{\binom{C_t}{k}}{\binom nk},
\qquad
E[\widehat P_k]=\frac1T\sum_t p_t^k.
\]

Công thức đúng khi \(n\ge k\) và các lượt chạy độc lập có điều kiện theo task. Khớp `sim.py:8,14–17` và `skillforge.raw.txt:382–390`.

Khi \(n=k=5\), mỗi task chỉ đóng góp 0 hoặc 1. Với \(p=0,8\),

- Phương sai estimator Pass@1 trên một task là \(0,032\).
- Phương sai estimator Pass^5 là \(0,8^5(1-0,8^5)=0,2203\).

Hai con số ứng với hai estimand khác nhau nên không tự chứng minh G1 tốt hơn. Chúng giải thích vì sao chọn theo G5 có thể chịu nhiễu lớn.

Ngoài ra, \(p^5\) là hàm lồi. Ở cùng Pass@1, tăng độ phân tán xác suất thành công giữa các task có thể làm Pass^5 tăng. Ví dụ, hai task có xác suất \((0,5;0,5)\) cho Pass^5 bằng \(0,03125\), còn \((0;1)\) cho \(0,5\). **Một phương pháp bỏ hẳn task khó vẫn có thể thắng theo mục tiêu D3.**

### 3.2. Tái lập mô phỏng gốc

Đã chạy lại `sim.py:4–28`, seed 0, 600 lần lặp. Các số là mức tăng Pass^5 thật của ứng viên được chọn.

| T | Dị biệt σ | Chọn G1 | Chọn G5 | EB |
|---:|---:|---:|---:|---:|
| 15 | 0,3 | **0,0390** | 0,0268 | 0,0307 |
| 37 | 0,3 | **0,0490** | 0,0392 | 0,0393 |
| 15 | 1,0 | **0,0443** | 0,0387 | 0,0396 |
| 37 | 1,0 | **0,0550** | 0,0473 | 0,0500 |
| 15 | 2,0 | **0,0613** | 0,0604 | 0,0607 |
| 37 | 2,0 | **0,0710** | 0,0657 | 0,0676 |

`dirs.md:23` trích số chính xác. G1 có trung bình cao hơn cả sáu cấu hình.

Tại \(T=37,\sigma=1\), SE ghép cặp của chênh lệch G5−G1 xấp xỉ 0,0013. Chênh lệch −0,0077 lớn khoảng sáu SE. `sim.py:26` nguyên bản chỉ in SE riêng của G5.

### 3.3. Kiểm tra trực tiếp H-D3

Tôi chạy thêm biến thể trong bộ nhớ, giữ nguyên generator và seed, với các lựa chọn cần thiết vì D3 chưa đặc tả đầy đủ:

- Loại task validation khỏi tập tính hiệu quả thật.
- Cho cả hai phương pháp quyền giữ baseline, xử lý hòa bằng cách ưu tiên baseline.
- D3 tối đa hóa \(\widehat G_5\) với \(\widehat G_1\ge0\).
- Đối chứng tối đa hóa \(\widehat G_1\).

| T | σ | G1 | D3 có ràng buộc | D3 − G1 | SE ghép cặp |
|---:|---:|---:|---:|---:|---:|
| 15 | 0,3 | 0,0363 | 0,0256 | −0,0107 | 0,0014 |
| 37 | 0,3 | 0,0480 | 0,0368 | −0,0112 | 0,0013 |
| 15 | 1,0 | 0,0415 | 0,0359 | −0,0057 | 0,0013 |
| 37 | 1,0 | 0,0534 | 0,0464 | −0,0070 | 0,0013 |
| 15 | 2,0 | 0,0567 | 0,0562 | −0,0006 | 0,0012 |
| 37 | 2,0 | 0,0623 | 0,0596 | −0,0027 | 0,0010 |

**D3 thua về trung bình ở cả 6/6 cấu hình.** Ô \(15,2\) chưa phân biệt được với nhiễu Monte Carlo.

Đáng chú ý, tại \(37,2\), D3 có **54,2%** lần chọn dẫn đến \(G_1\) thật âm dù ràng buộc thực nghiệm được thỏa mãn. Ràng buộc trên point estimate không bảo đảm an toàn ngoài mẫu.

Kết quả này bác bỏ phiên bản tự nhiên của H-D3 trong generator hiện tại. Chưa bác bỏ mọi thuật toán có thể xây dựng cho vấn đề này.

### 3.4. Con số 0,65 so với 0,38 gây hiểu nhầm

Tái lập đúng \(0,6478\) và \(0,3837\) tại \(T=37,\sigma=2\), `sim.py:24–26`.

Nhưng trong biến thể đánh giá tách biệt, **91,97% ứng viên có \(G_5>0\)**. Quy tắc luôn giữ đạt khoảng **0,920 accuracy**, vượt xa cả hai quy tắc.

Đây là confounder nghiêm trọng nhất của bằng chứng thuận lợi cho D3. Cần báo cáo regret, false-retain, false-reject và balanced accuracy, kèm baseline luôn giữ.

### 3.5. SkillsBench không đủ để xác nhận kết luận

Đã đếm trực tiếp `sbdata/cov.csv`.

| Số lượt được chọn | Số dòng |
|---:|---:|
| 0 | 125 |
| 1 | 18 |
| 2 | 23 |
| 3 | 362 |

Không có dòng nào đạt 5 lượt. `flips.py:20–25` chỉ lấy các cặp đủ ba lượt và tính Pass^3.

Từ ba lượt không thể nhận diện phi tham số \(E[p^5]\) nói chung. Hai phân phối latent có thể trùng ba moment đầu nhưng khác moment thứ năm. Ngoài ra CSV không có danh sách ứng viên cạnh tranh, lịch sử invocation hay quyết định admission.

Vì vậy SkillsBench hiện tại không xác nhận H-D3. Ngoại suy bằng beta-binomial sẽ phụ thuộc giả định mô hình.

## 4. Những lỗi có thể đảo kết luận

1. **Sai đơn vị quyết định.** `sim.py:23` chọn đúng một ứng viên. SkillForge giữ một tập \(C^*\) theo Eq. 5 (`skillforge.raw.txt:284–293`). Hiệu quả của tập skill không suy ra từ hiệu quả từng phần tử nếu có tương tác.

2. **Sai đối chứng SkillForge.** Trong mô phỏng chọn ứng viên, baseline chung triệt tiêu khỏi `argmax`. Không hề có điều kiện \(u_s\ge5\) hoặc routing. Hàm `gate()` ở dòng 30–39 chạy thí nghiệm khác, chưa nối với lựa chọn G5.

3. **Selection bias khi conditioning trên invocation.** `sim.py:34–36` đặt xác suất gọi phụ thuộc trực tiếp kết quả \(Y\). Với null skill và \(P\sim\mathrm{Beta}(1,2;0,65)\), mức lệch kỳ vọng gộp là

\[
\frac{2rE[P(1-P)]}{1+r(2E[P]-1)}
\approx0,0815,\quad r=0,3.
\]

Khớp kết quả mô phỏng \(+0,082\). Đây là bias được đưa vào generator, chưa phải bằng chứng SkillForge có bias cùng cỡ. Vấn đề nhận diện đã được nêu trong `estimands.raw.txt:15–21`.

4. **Chưa chứng minh decomposition.** Thiếu invocation, sai mục tiêu và nhiễu ước lượng có tương tác. `dirs.md:22` chưa định nghĩa các oracle đối chứng hoặc thứ tự phân rã. Hiện chưa có cơ sở để cộng ba thành phần thành tổng regret.

5. **Generator tạo thuận lợi cho G1.** `sim.py:11–14` dùng cùng phân phối dị biệt cho mọi ứng viên, khác nhau chủ yếu ở dịch chuyển logit trung bình. Ở giới hạn nhiều task, cả \(E[Q]\) và \(E[Q^5]\) đều tăng theo dịch chuyển này. Vì thế thứ hạng population gần như được thiết kế để trùng nhau. Đây cũng là lý do chưa nên khái quát kết quả âm sang agent thật.

## 5. Phản biện mạnh nhất

> Nếu mỗi k-rollout block đã là một bounded reward dùng được với phương pháp constrained best-arm identification hiện có, đóng góp thuật toán mới nằm ở đâu? Và nếu benchmark mô phỏng của chính tác giả cho thấy tối ưu metric mục tiêu làm giảm hiệu quả ngoài mẫu, bằng chứng nào cho thấy selection mismatch là vấn đề quan trọng hơn estimation noise trong hệ thống thật?

Theo tôi, bản hiện tại chưa trả lời được cả hai vế.

## 6. Sửa tối thiểu và phép thử bác bỏ rẻ nhất

**Sửa tối thiểu:** chuyển câu hỏi thành *khi nào lựa chọn theo Pass@1 gây regret Pass^k đủ lớn để bù chi phí ước lượng moment bậc cao?*

- Cố định bài toán chọn một thư viện trong \(M\) thư viện có sẵn, định nghĩa rõ baseline, ngân sách và tolerance Pass@1.
- Cho ứng viên có mức dị biệt riêng và hiệu ứng phụ thuộc độ khó task. Bổ sung trường hợp thứ hạng G1/G5 thật sự đảo chiều.
- So sánh G1, G5, EB, gate ghép cặp, luôn giữ và oracle. Báo cáo regret cùng xác suất vi phạm ràng buộc.
- Đóng góp kỹ thuật cần có ít nhất một kết quả về điều kiện đảo thứ hạng, ngưỡng ngân sách hoặc phân bổ rollout hiệu quả hơn phương pháp chuẩn.

**Phép thử rẻ nhất:** kiểm tra paired regret bằng mô phỏng CPU với test tách biệt và cùng quyền giữ baseline. Tôi đã thực hiện bước này ở §3.3, không cần API hay GPU. Phiên bản hiện tại không vượt qua.

Bước phân biệt tiếp theo là sweep tương quan giữa hiệu ứng skill và độ khó task, cùng phương sai riêng từng ứng viên. Nếu D3 chỉ thắng ở các generator được chỉnh đặc biệt để tạo đảo thứ hạng, chưa có căn cứ thực nghiệm để đầu tư rollout lớn.

## Phán quyết cuối

**REJECT đối với D3 như đang viết.**

Đổi sang **INVESTIGATE** nếu chứng minh được một miền tham số có ý nghĩa thực tế mà regret do sai mục tiêu vượt estimation noise, đồng thời kiểm soát được vi phạm Pass@1 ngoài mẫu.

Đổi sang **REVISE** ở mức bài hội nghị khi có thêm bằng chứng từ agent thật, đối chứng với constrained best-arm identification/PACE/PAWL và đóng góp kỹ thuật vượt việc thay metric trong gate hiện có.