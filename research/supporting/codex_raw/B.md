# Task B — Kiểm định các hạn chế của SkillForge

**Kết luận chính:** RQ1 có cơ sở mạnh nếu phát biểu thành vấn đề **nhận diện hiệu ứng nhân quả và độ bao phủ của validation**. RQ2 có phản ví dụ toán học trực tiếp, nhưng chưa có bằng chứng rằng thay objective sẽ cải thiện SkillForge thực tế. Hạn chế đáng nghiên cứu nhất nằm ở sự kết hợp giữa **activation nội sinh, lựa chọn ứng viên từ mẫu nhỏ và đánh giá từng skill riêng lẻ trước khi triển khai cả thư viện**.

Nguồn chính là toàn văn [Wan et al., SkillForge](https://aclanthology.org/2026.emnlp-main.1954.pdf), đối chiếu bản raw, bản giữ layout và ghi chú nghiên cứu. Các phép tính dưới đây được thực hiện bằng Python trong bộ nhớ. Tôi chưa kiểm tra mã nguồn thực nghiệm của tác giả.

Quy ước: **[Nguồn]** là nội dung bài báo, **[Suy luận]** là kết quả phân tích, **[Chưa xác minh]** là điều cần dữ liệu hoặc code để kết luận.

## 1. Stage 3 thực sự ước lượng đại lượng nào?

**[Nguồn — §2.2, Eq. 3–5, tr. 44489]**

Với skill \(s\), bài định nghĩa

\[
\delta_t^{[s]}=r_t^s-r_t^\varnothing\in\{-1,0,1\}.
\]

Gọi \(A_t^s=1\) nếu agent mở skill khi skill khả dụng. Theo cách diễn giải mỗi task có một cặp kết quả validation,

\[
\widehat\delta_s=
\frac{\sum_t A_t^s(r_t^s-r_t^\varnothing)}
{\sum_t A_t^s}.
\]

Quy tắc giữ ứng viên là

\[
s\in C^*
\iff u_s\ge5\ \land\ \widehat\delta_s>0.
\]

Tác giả mô tả trực tiếp là “strictly positive average impact when invoked”.

### Ba đại lượng dễ bị đánh đồng

| Đại lượng | Ý nghĩa |
|---|---|
| \(\mathbb E[Y_s-Y_0\mid A_s=1]\) | Chênh lệch trên những episode agent tự mở skill |
| \(\mathbb E[Y_s-Y_0]\) | Giá trị của việc cung cấp skill theo chính sách tự mở hiện tại |
| \(\mathbb E[Y_{\text{open}}-Y_{\text{skip}}\mid H]\) | Hiệu ứng của việc mở skill tại cùng trạng thái quyết định \(H\) |

**[Suy luận]** Eq. 4 hướng tới đại lượng thứ nhất theo cách ghép baseline của tác giả. Nó không tự động nhận diện hai đại lượng còn lại.

Đây là điểm cần giữ khi phát biểu RQ1. Conditioning trên activation **không mặc nhiên là lỗi thống kê** nếu đại lượng đích chính là hiệu quả có điều kiện và baseline được ghép phù hợp.

## 2. RQ1 — Self-initiated activation có gây selection bias?

### 2.1. Khi conditioning vô hại

Giả sử:

- Activation chỉ phụ thuộc đặc điểm task đã quan sát.
- Baseline và treatment có phân phối độ khó tương đương sau khi ghép task.
- Skill không ảnh hưởng kết quả khi không mở.

Khi đó

\[
\mathbb E[Y_s-Y_0]
=P(A_s=1)\mathbb E[Y_s-Y_0\mid A_s=1].
\]

Nếu xác suất mở dương, hai đại lượng cùng dấu. Vì Eq. 5 chỉ kiểm tra dấu, việc bỏ các episode không mở **không làm sai quyết định giữ/loại trong giới hạn mẫu lớn** dưới các giả định này.

Tuy nhiên, thứ hạng utility giữa các skill có thể khác do tần suất mở khác nhau.

### 2.2. Vì sao giả định trên đáng nghi trong SkillForge?

**[Nguồn — §2.3, Appendix B.6–B.7]**

- Metadata của mọi skill được đưa vào system prompt ngay từ đầu.
- Agent có thể quyết định mở tại bất kỳ lượt nào.
- Quyết định phụ thuộc context hiện tại và các layer đã đọc.
- Bài gọi phán đoán của LLM là “the sole gating mechanism”.

Như vậy \(A_s\) có thể phụ thuộc vào lịch sử rollout ngẫu nhiên, lỗi đã xảy ra, trạng thái công cụ và mức tiến triển của agent.

**[Suy luận]** Ghép theo task chưa chắc ghép được trạng thái trước activation. Ngoài ra, metadata có thể ảnh hưởng hành vi ngay cả khi agent không mở skill.

### 2.3. Phản ví dụ 1 — Skill hoàn toàn vô dụng vẫn được giữ

Dùng đúng \(u_s=5\) theo Eq. 5 và tỷ lệ baseline \(0.668\) của Gemini 3.0 Flash trên Airline, Table 1.

**[Giả lập lý thuyết]** Mỗi rollout có trạng thái tiềm ẩn \(H\sim\mathrm{Bernoulli}(0.668)\). Agent chỉ mở skill khi đang đi đúng hướng, \(A=H\). Skill không thay đổi kết quả, dù mở hay không.

Baseline là rollout độc lập trên cùng task.

| Đại lượng | Giá trị |
|---|---:|
| Hiệu ứng nhân quả thật của skill | 0 |
| Success khi agent mở | 1 |
| Success baseline độc lập | 0.668 |
| Kỳ vọng Eq. 4 | **+0.332** |
| Xác suất được giữ khi có đúng 5 lần mở | **86.7%** |

Dòng cuối bằng \(1-0.668^5\).

Đảo điều kiện để agent chỉ mở khi đã mắc lỗi, estimator có kỳ vọng \(-0.668\), dù skill vẫn vô dụng.

Đây là **selection bias do trạng thái rollout**, tồn tại ngay cả khi số mẫu tăng vô hạn. Các giả định về \(H\) là giả định phản ví dụ, không phải thống kê được quan sát trong bài.

### 2.4. Một vấn đề riêng biệt — Skill hữu ích nhưng không được quan sát

**[Nguồn — Eq. 5]** Tất cả ứng viên có ít hơn năm lần mở đều bị loại, kể cả chưa từng được mở.

Đây là vấn đề coverage và thiếu overlap. Nếu \(P(A_s=1)=0\), dữ liệu tự mở không thể cho biết hiệu ứng của việc ép mở.

Tuy nhiên, skill không bao giờ được mở cũng có thể có utility triển khai bằng 0 với router hiện hành. Cần chứng minh khả năng chuyển lợi ích từ forced activation sang natural activation trước khi coi việc loại skill đó là sai.

**Phán quyết RQ1:** Giả thuyết hợp lý, nhưng cần tách ba cơ chế khác nhau gồm conditioning bias, thiếu coverage và nhiễu mẫu nhỏ.

---

## 3. Ngưỡng năm lần mở, nhiễu và winner’s curse

### 3.1. Năm lần mở không tương đương năm task độc lập

**[Nguồn — Eq. 4–5]** \(u_s\) đếm validation **episodes** có mở, trong khi mẫu số Eq. 4 là số **tasks** trong \(T_{\mathrm{val}}^{[s]}\).

**[Chưa xác minh]** Bài không giải thích đủ:

- Mỗi task validation chạy bao nhiêu lần cho từng ứng viên.
- Nếu cùng task mở trong nhiều lượt chạy thì Eq. 4 tổng hợp thế nào.
- Baseline được tái sử dụng hay chạy mới cho mỗi skill.
- Có ghép seed, user simulator hoặc trạng thái trước activation không.

Appendix B.1 nói mặc định năm trials/task cho đánh giá consistency. Không đủ cơ sở để suy ra Stage 3 cũng có năm cặp rollout độc lập trên mỗi task.

Đây là **khoảng trống đặc tả estimator**, chưa thể kết luận implementation sai.

### 3.2. Phản ví dụ 2 — Tỷ lệ giữ nhầm cao ngay cả khi không có selection bias

Dùng \(u_s=5\), \(p=0.668\) như trên. Giả sử skill vô dụng, mọi episode đều mở và hai nhánh độc lập với cùng xác suất thành công.

\[
X,Y\overset{iid}{\sim}\mathrm{Binomial}(5,0.668).
\]

Eq. 5 giữ skill khi \(X>Y\). Tính chính xác bằng tổng xác suất nhị thức:

| Đại lượng | Kết quả |
|---|---:|
| Utility thật | 0 |
| \(P(X>Y)\) | **36.84%** |
| \(\mathbb E[(X-Y)/5\mid X>Y]\) | **+31.23 điểm %** |

Tức là trong tập skill vô dụng được giữ, lift quan sát trung bình vẫn có thể rất lớn.

Đây là winner’s curse do chọn theo dấu của estimator nhiễu. Nó xảy ra ngay cả khi activation hoàn toàn ngoại sinh.

**Lưu ý quan trọng:** 36.84% không phải tỷ lệ false discovery thực nghiệm của SkillForge. Đây là xác suất giữ nhầm dưới mô hình null cụ thể.

### 3.3. Multiple testing

Nếu thử \(M\) ứng viên vô dụng với các estimator độc lập như trên,

\[
P(\text{giữ ít nhất một skill})
=1-(1-0.36839)^M.
\]

Với \(M=7\), xác suất là **95.99%**.

Số 7 được lấy từ kích thước thư viện Airline cuối cùng ở Appendix B.1 để minh họa quy mô. Bài không cho biết đó là số ứng viên thực sự được kiểm định tại Stage 3.

**[Suy luận]**

- Eq. 5 không kiểm soát FWER, FDR hay độ tin cậy của dấu effect.
- Nếu baseline dùng chung hoặc skill cùng áp dụng trên một nhóm task, giả định độc lập phía trên không còn đúng.
- Việc tăng số mẫu mà vẫn chỉ dùng điều kiện \(\widehat\delta>0\) không đưa xác suất giữ skill null về 0. Với nhiễu đối xứng và xác suất hòa tiến về 0, xác suất này tiến về \(1/2\).

Điểm cuối khá quan trọng. Tăng budget giúp giảm độ lớn sai số, nhưng không tự giải quyết quy tắc chọn theo dấu ở biên null.

### 3.4. Trường hợp thật trong phụ lục

**[Nguồn — Appendix D.2, Stage 3, `escalate-emergency-flight-requests`]**

```text
usage_count: 21
avg_reward_with: 0.714
avg_reward_baseline: 0.810
reward_lift: −0.095
keep: false
```

Các tỷ lệ phù hợp với 15/21 và 17/21. Quyết định loại tương ứng chênh lệch ròng hai lần thành công.

Nếu đó là 21 cặp nhị phân, ngay cả trường hợp thuận lợi nhất cho bằng chứng suy giảm, hai cặp bất đồng đều có lợi cho baseline, kiểm định McNemar exact hai phía vẫn cho \(p=0.5\).

**Kết luận:** Quyết định loại khớp Eq. 5. Diễn giải rằng skill thực sự gây hại khi deployment mạnh hơn bằng chứng thống kê được công bố. Phân tích trajectory của tác giả cung cấp giả thuyết cơ chế, chưa xác nhận effect tổng thể.

---

## 4. RQ2 — Average utility và Pass⁵ có thể xung đột không?

### 4.1. Cách tính Passᵏ chính xác

**[Nguồn — §3.1, Metrics]**

Với \(c_t\) lần thành công trong \(n=5\) lần chạy độc lập,

\[
\widehat{\mathrm{Pass}^k}(t)
=\frac{\binom{c_t}{k}}{\binom{n}{k}}.
\]

Sau đó lấy trung bình trên các task.

Đặc biệt,

\[
\widehat{\mathrm{Pass}^1}(t)=c_t/5,\qquad
\widehat{\mathrm{Pass}^5}(t)=\mathbf 1[c_t=5].
\]

Nếu các lần chạy i.i.d. với xác suất \(p_t\), đây là estimator không chệch của \(p_t^k\).

**Không có lỗi toán học trong công thức này.** Cần tránh đọc bản raw bị mất ký hiệu tổ hợp thành \((c_t/n)^k\).

### 4.2. Phản ví dụ 3 — Tăng Pass@1 nhưng giảm Pass⁵

Dùng đúng năm task có mở skill và năm trials/task. Giả định mọi rollout đều mở, nên loại bỏ hoàn toàn vấn đề RQ1.

| Task | Thành công baseline /5 | Thành công với skill /5 |
|---|---:|---:|
| 1 | 5 | 4 |
| 2 | 0 | 1 |
| 3 | 0 | 1 |
| 4 | 0 | 0 |
| 5 | 0 | 0 |
| **Pass@1** | **20%** | **24%** |
| **Pass⁵** | **20%** | **0%** |

Utility trung bình tăng 4 điểm %, nhưng mất task duy nhất từng thành công cả năm lần.

Hiện tượng vẫn tồn tại ở cấp phân phối thật. Chọn

\[
p_0=(1,0,0,0,0),\quad
p_s=(0.8,0.2,0.2,0,0).
\]

Khi đó

\[
\Delta\mathrm{Pass}^1=+0.04,
\]

\[
\Delta\mathrm{Pass}^5
=\frac{0.8^5+2(0.2^5)-1}{5}
=-0.134336.
\]

Đây là xung đột objective thật, không cần viện dẫn sai số lấy mẫu.

### 4.3. Điều kiện để xung đột xuất hiện

Với thay đổi nhỏ \(\Delta p_t\),

\[
\Delta\mathrm{Pass}^k
\approx k\,\mathbb E_t[p_t^{k-1}\Delta p_t].
\]

Trong khi average utility sử dụng trọng số đều, Pass⁵ nhạy hơn với thay đổi ở task có xác suất thành công cao.

Nếu \(p_t^s\ge p_t^0\) với mọi task, hai objective không xung đột. Muốn có trade-off phải xuất hiện tác động dị biệt, đặc biệt là regression ở một số task.

### 4.4. Một điểm yếu của chính Pass⁵

Do \(p^5\) lồi, tại cùng Pass@1, phân phối xác suất thành công phân cực hơn có thể cho Pass⁵ cao hơn.

Ví dụ hai hệ thống có \(p=(1,0)\) và \(p=(0.5,0.5)\) đều đạt Pass@1 bằng 0.5. Pass⁵ lần lượt là 0.5 và 0.03125.

Vì vậy, tối ưu Pass⁵ đơn độc có thể khuyến khích bảo vệ task dễ và bỏ qua task khó.

Tương tự,

\[
RC=\frac{\mathbb E[p_t^5]}{\mathbb E[p_t]}
\]

có thể bằng 1 khi hệ thống luôn giải đúng một nhóm task và luôn thất bại trên toàn bộ phần còn lại. Đây là consistency theo định nghĩa của bài, không đồng nghĩa coverage cao.

**Phán quyết RQ2:** Xung đột toán học đã được chứng minh. Hiệu quả thực nghiệm của objective thay thế vẫn mở. Nên nghiên cứu cải thiện Pass⁵ với ràng buộc không làm giảm Pass@1.

---

## 5. Phụ thuộc giữa skill và hạn chế kiến trúc

### 5.1. Validation đơn lẻ, deployment theo tập

**[Nguồn — §2.2 Stage 2–3, §2.3]**

- Stage 2 hợp nhất ứng viên theo trigger, tool patterns, constraints và failure modes.
- Stage 3 so sánh từng ứng viên với No Skill.
- Deployment cung cấp metadata của toàn bộ tập được giữ.

Gọi \(V(S)\) là hiệu quả của thư viện \(S\). Ngay cả nếu Stage 3 đo chính xác

\[
V(\{s\})-V(\varnothing),
\]

đại lượng cần cho quyết định giữ trong thư viện có thể là

\[
V(S)-V(S\setminus\{s\}).
\]

Hai đại lượng có thể trái dấu.

**Phản ví dụ kiến trúc** với các giá trị minh họa:

| Thư viện | Reward |
|---|---:|
| Không skill | 0.60 |
| Chỉ A | 0.70 |
| Chỉ B | 0.70 |
| A và B | 0.55 |

Cả hai đều qua validation riêng nhưng làm giảm reward khi cùng xuất hiện, chẳng hạn do cạnh tranh trigger hoặc hướng dẫn mâu thuẫn.

Stage 2 giảm trùng lặp về nội dung, không bảo đảm tính cộng được của utility.

### 5.2. Nhiều tầng activation bị nén thành một biến

**[Nguồn — §2.3, B.6, B.7]** Phần chính mô tả `load_skill(skill_name)` lấy layer tiếp theo. B.7 mô tả `load_skill_report(path)` lấy toàn bộ nội dung một skill.

**[Chưa xác minh]** Đây có thể là khác biệt implementation theo domain hoặc hai mức mô tả. Tuy nhiên, bài chưa làm rõ cách đếm activation khi có nhiều layer, nhiều calls hoặc nhiều skill cùng episode.

Biến nhị phân “đã mở” che mất liều lượng nội dung, thời điểm mở và hiệu ứng tương tác.

### 5.3. Selection đã tồn tại từ induction

**[Nguồn — §2.1, B.1, Fig. 3]** Chỉ task có cả trajectory thành công và thất bại mới thuộc \(T_{\mathrm{contrast}}\). Tác giả thay đổi temperature và reasoning budget để tăng số task như vậy.

Với \(m\) rollout i.i.d. giả định, xác suất được chọn là

\[
1-p^m-(1-p)^m.
\]

Quá trình này ưu tiên task có xác suất thành công trung gian. Các task luôn thất bại, kể cả task có thể cứu bằng skill chưa được khám phá, không tạo tín hiệu contrastive.

Đây là giới hạn coverage có chủ đích của phương pháp. Nếu nghiên cứu Stage 3, nên cố định tập ứng viên sau Stage 2 để tránh lẫn selection ở induction với selection ở validation.

---

## 6. Data split và ý nghĩa thống kê của các bảng

### 6.1. Data split

**[Nguồn — §2.1, Appendix B.1]**

- Giữ official test split.
- Chia ngẫu nhiên official training split thành hai nửa cho induction và validation.
- Áp dụng cùng quy trình cho Terminal-Bench.

**Không có bằng chứng leakage trực tiếp** trong mô tả này. Held-out test là ưu điểm quan trọng và giúp đánh giá thực tế cả pipeline sau quá trình selection.

**[Chưa xác minh]** Chưa có đủ thông tin trong bài để tái dựng chính xác split theo task ID, seed, số ứng viên qua từng stage hoặc mức biến thiên giữa nhiều lần chia dữ liệu. Random split cũng không bảo đảm độc lập theo task template hoặc procedural family.

### 6.2. Table 1 — Cải thiện nhất quán về mặt mô tả

SkillForge tăng Pass@1 và RC trên cả chín tổ hợp model–benchmark so với No Skill.

Ví dụ Gemini 3.0 Flash Airline:

| Metric | No Skill | SkillForge |
|---|---:|---:|
| Pass@1 | 0.668 | 0.701 |
| RC | 0.552 | 0.683 |
| Pass⁵ suy ra gần đúng | 0.369 | 0.479 |

Đây là bằng chứng chống lại phát biểu mạnh rằng average-utility filtering nhìn chung làm consistency tệ đi.

Tuy nhiên, Table 1 không kiểm định SkillForge với một bộ lọc trực tiếp tối ưu Pass⁵. Vì vậy nó không bác bỏ RQ2 về tính dưới tối ưu.

### 6.3. Table 2 — Có lỗi báo cáo xác định được

**[Nguồn — Appendix B.5, Table 2, tr. 44500]**

| Phát hiện | Kiểm tra |
|---|---|
| Baseline bị nhầm metric | B.5 gọi 55.2% là No Skill success baseline. Table 1 cho thấy 55.2% là **RC**, Pass@1 là **66.8%** |
| Weighted average sai | \(286/431=66.36\%\), làm tròn thành **66.4%**, không phải 66.6% |
| Số skill dưới 30 calls | Các giá trị 29, 24, 8, 9 cho thấy **bốn** skill, phần văn bản ghi ba |

Hai skill phổ biến nhất chiếm \(316/431=73.3\%\), phù hợp với bài.

Quan trọng hơn, conditional success trong Table 2 không phải causal lift. Tỷ lệ 33.3% của `itinerary-search-optimization` không chứng minh skill gây hại. Ngược lại, tỷ lệ 93.3% cũng không chứng minh skill hữu ích.

Khi dùng đúng baseline 66.8%, weighted conditional success 66.36% còn thấp hơn baseline tổng thể một chút. So sánh này vẫn chịu selection và có thể đếm lặp episode, nên không cho phép kết luận về effect.

**Đây là lỗi diễn giải và số học thật, nhưng không tự động vô hiệu hóa kết quả end-to-end của Table 1.**

### 6.4. Table 3 — Delivery ablation

Terminal-Bench cho kết quả:

| Phương pháp | Reward | Pass⁵ | Tokens |
|---|---:|---:|---:|
| No Skill | 0.5117 | 0.343 | 819,101 |
| Full Prompt | 0.4930 | 0.350 | 892,756 |
| On-Demand | 0.5352 | 0.423 | 682,266 |

Điểm đáng chú ý là Full Prompt giảm reward nhưng tăng Pass⁵ so với No Skill. Đây là **dấu hiệu thực nghiệm về khả năng lệch objective**, dù thay đổi nằm ở delivery và chưa có kiểm định cho chênh lệch này.

B.5 giải thích ít turns của Full Prompt là premature termination. Bảng tổng hợp riêng lẻ không đủ xác lập cơ chế nhân quả đó.

### 6.5. Table 4 — Có kiểm định, nhưng phạm vi hẹp

**[Nguồn — B.4 và Table 4]**

Tác giả dùng

\[
AUC_i=\frac15\sum_{k=1}^5\mathrm{Pass}_i^k,
\]

bootstrap theo task 10.000 lần và Wilcoxon signed-rank ghép cặp theo task.

| Phương pháp | AUC [95% CI] | p so với No Skill |
|---|---|---:|
| No Skill | 0.513 [0.468, 0.557] | — |
| Self-Generated | 0.508 [0.463, 0.554] | 0.631 |
| SkillForge | 0.581 [0.537, 0.626] | 0.003 |

**Điều được hỗ trợ:** Có bằng chứng thống kê cho khác biệt AUC giữa SkillForge và No Skill trên cấu hình τ²-Bench, Gemini 3.0 Flash được báo cáo. Ngay cả Bonferroni cho hai phép so sánh trong bảng, \(0.003\times2=0.006\) vẫn có ý nghĩa ở mức 5%.

**Điều chưa được hỗ trợ:**

- Pass⁵ hoặc RC riêng lẻ có ý nghĩa thống kê trên cả chín cấu hình.
- SkillForge khác Self-Generated có ý nghĩa thống kê trực tiếp.
- Stage 3 tốt hơn một objective validation thay thế.
- Kết quả bền vững qua nhiều lần induction, chia split và tạo skill pool.

Bootstrap theo task phù hợp để giữ cấu trúc repeated runs trong task. Nó không đo toàn bộ biến thiên của pipeline nếu skill pool được cố định. Wilcoxon cũng không phải kiểm định trực tiếp chênh lệch trung bình AUC, và cần lưu ý phân phối sai khác rời rạc, nhiều ties.

### 6.6. Figure 4 — Bằng chứng bất lợi cần đối diện

**[Nguồn — §3.2, Fig. 4]** Tác giả báo cáo No-validation/filter gần ngang SkillForge tại \(k=1\) nhưng giảm mạnh khi \(k\) tăng.

Điều này cho thấy chính bộ lọc average utility hiện tại có thể đã đem lại lợi ích đáng kể cho consistency.

Một nghiên cứu mới phải vượt qua bộ lọc hiện tại trong điều kiện cùng candidate pool và cùng validation budget. So sánh với bỏ validation là chưa đủ.

---

## 7. Phân loại phát hiện

| Phát hiện | Phán quyết |
|---|---|
| Nhầm RC với baseline success ở B.5 | **Lỗi thật** |
| Weighted average và số skill ít hơn 30 calls | **Lỗi thật, mức độ nhỏ** |
| Eq. 4 không bảo đảm nhận diện causal effect của activation | **Hạn chế nhận diện thật** |
| Ngưỡng năm lần mở không kiểm soát false selection | **Hạn chế thống kê thật** |
| Winner’s curse khi chọn theo dấu | **Có cơ sở toán học** |
| Average utility có thể tăng trong khi Pass⁵ giảm | **Đã chứng minh bằng phản ví dụ** |
| Validation riêng lẻ không bảo đảm utility khi ghép thư viện | **Hạn chế kiến trúc thật** |
| SkillForge thực tế chịu selection bias lớn | Chưa xác minh |
| Tối ưu Pass⁵ sẽ cải thiện deployment | Chưa xác minh |
| Conditioning luôn sai | Sai |
| Công thức Passᵏ bị sai | Không |
| Test leakage | Chưa có bằng chứng |
| Toàn bộ kết quả thiếu ý nghĩa thống kê | Sai, Table 4 có bằng chứng trong phạm vi cụ thể |

## 8. Hướng nghiên cứu tôi ưu tiên

Tôi sẽ phát biểu lại hai RQ theo hướng có khả năng bị bác bỏ rõ ràng.

**RQ1 — Khi nào activation nội sinh làm sai quyết định giữ skill?**

So sánh Eq. 4 với ba đối chứng trên cùng candidate pool:

1. Natural activation và đánh giá toàn bộ task theo intention-to-treat.
2. Randomized open/skip tại cùng trạng thái trước quyết định mở.
3. Randomized availability để đo cả hiệu ứng metadata và thay đổi routing.

Đo sign disagreement, false retention, false rejection và utility trên test độc lập. Phân tầng theo activation frequency và baseline difficulty.

**RQ2 — Có thể tăng repeated-run reliability mà vẫn bảo toàn single-run reward dưới cùng ngân sách validation không?**

So sánh Eq. 5 với estimator có shrinkage, selection theo cận tin cậy và objective trực tiếp cho Pass⁵ với ràng buộc Pass@1. Cần thêm đối chứng leave-one-skill-out để đo tương tác thư viện.

**Ưu tiên nghiên cứu:** Bắt đầu từ RQ1 kết hợp nhiễu selection, sau đó kiểm tra RQ2 như một objective downstream. Đóng góp có giá trị nhất sẽ là chứng minh rằng quyết định giữ skill thay đổi một cách có hệ thống và cải thiện kết quả triển khai sau khi kiểm soát ngân sách. Hai phản ví dụ toán học riêng lẻ chưa đủ tạo thành đóng góp hội nghị hàng đầu.