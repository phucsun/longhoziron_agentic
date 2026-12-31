# TASK A — Kiểm toán độ mới của RQ1 và RQ2

## 1. Kết luận nghiên cứu

**Cả hai RQ ở dạng hiện tại đều có rủi ro novelty cao.** RQ1 bị bao vây bởi các công trình về skill evaluation, routing, admission và contextual bandit. RQ2 còn khoảng trống thực nghiệm đáng kể hơn, nhưng ý tưởng tối ưu trực tiếp xác suất thành công mọi lần đã có tiền lệ toán học rất gần.

Tôi đã đọc các đoạn phương pháp, công thức và phần giới hạn liên quan trong cả 16 bản toàn văn nội bộ, đối chiếu ghi chú và tìm thêm tài liệu ngoài thư mục.

| Ý tưởng dự kiến | Nguy cơ mất novelty | Công trình đe dọa mạnh nhất |
|---|---|---|
| Phát hiện selection bias do agent tự mở skill | Rất cao | Skill Following, SkillApt |
| Đánh giá paired WITH/WITHOUT | Gần như chắc chắn đã có | Chính SkillForge, SkillApt, SkillAudit |
| Khám phá skill ít được mở | Rất cao | PAWL, COBRA-Skills |
| Tách routing khỏi content | Rất cao | Skill++, Skill-Use, Availability to Utility |
| Kiểm tra regression trước khi thêm skill | Rất cao | EvoSkillQA, Regression Tax |
| Dùng độ ổn định để duyệt ứng viên | Cao | Making Agents More Consistent |
| Tối ưu trực tiếp Pass^k | Cao về toán học | InfAlign, τ-bench, PKPO |
| Đo tổn thất Pass^k do **quyết định loại ứng viên** trong validation tự kích hoạt | **Chưa thấy bị giải quyết trực tiếp** | PAWL + Skill Following + TRACE là tổ hợp đối thủ gần nhất |

**Khuyến nghị:** Chưa nên phát triển một phương pháp chỉ gồm exploration + paired evaluation + thay mean bằng \(G_k\). Reviewer có đủ cơ sở xem đây là tổ hợp các kỹ thuật đã biết.

Khoảng trống đáng đầu tư nhất là **định lượng sai lầm của quyết định admission khi chính sách tạo bằng chứng khác với chính sách triển khai, dưới mục tiêu thành công lặp lại và ngân sách validation hữu hạn**.

Đây là đánh giá của tôi, chưa phải kết quả thực nghiệm.

---

## 2. Đọc lại SkillForge — hai giả thuyết cần sửa cách phát biểu

Nguồn: [SkillForge — Wan et al., EMNLP 2026](https://aclanthology.org/2026.emnlp-main.1954.pdf), §2.2–2.3, §3.1, Fig. 4, Appendix B.5.

### RQ1: Có selection, nhưng chưa chứng minh có estimation bias

Stage 3, Eq. 3–5 định nghĩa:

\[
\delta_t^{[s]}=r_t^s-r_t^\varnothing,
\]

\[
\bar\delta^{[s]}=
\frac{1}{|T_{\mathrm{val}}^{[s]}|}
\sum_{t\in T_{\mathrm{val}}^{[s]}}\delta_t^{[s]},
\]

\[
C^*=\{s\in C:u_s\geq5\land\bar\delta^{[s]}>0\}.
\]

Bài viết rõ:

> “Candidates loaded fewer than five times, including candidates never loaded on the validation split, are discarded…”

Có ba vấn đề khác nhau:

| Vấn đề | Trạng thái |
|---|---|
| Chỉ tính utility trên những task đã mở skill | Được xác nhận trực tiếp |
| Ứng viên ít mở bị loại bất kể chất lượng tiềm năng | Được xác nhận trực tiếp |
| Quy tắc đó làm giảm hiệu năng triển khai | Chưa được chứng minh |

Điểm quan trọng là SkillForge **đã sử dụng paired same-task comparison**. Phản biện rằng phương pháp so sánh những task dễ được mở với những task khó không được mở sẽ đánh sai phương pháp gốc.

Đặt \(A\) là biến mở skill, \(Y_1,Y_0\) là kết quả khi có và không có skill. Quy tắc gốc gần với:

\[
\theta_{\mathrm{call}}=E[Y_1-Y_0\mid A=1].
\]

Trong khi giá trị của việc đưa skill vào thư viện là:

\[
\theta_{\mathrm{deploy}}=E[Y_1-Y_0].
\]

Theo phân hoạch xác suất:

\[
\theta_{\mathrm{deploy}}
=P(A=1)\theta_{\mathrm{call}}
+P(A=0)E[Y_1-Y_0\mid A=0].
\]

**Suy luận quan trọng:** Nếu skill hoàn toàn không tác động khi chưa mở và chính sách kích hoạt được giữ nguyên, hai đại lượng có cùng dấu khi xác suất mở dương. Khi đó, conditioning có thể làm thay đổi độ lớn và thứ hạng, nhưng chưa đủ để khẳng định SkillForge giữ sai dấu utility trong giới hạn dữ liệu vô hạn.

Tuy nhiên, §2.3 cho biết tên và mô tả skill đã xuất hiện trước khi mở. Vì vậy, giả định không có tác động khi chưa mở cần được kiểm chứng.

RQ1 nên phân biệt:

- **Thiếu bằng chứng:** ứng viên hữu ích nhưng không đủ năm lượt mở.
- **Sai mục tiêu ước lượng:** utility trên nhóm được mở khác giá trị toàn thư viện.
- **Thay đổi chính sách:** ứng viên bị loại dưới metadata gốc có thể hữu ích dưới metadata mới.
- **Nhiễu do thư viện:** thêm skill làm thay đổi việc mở những skill khác.

Bốn hiện tượng này cần bằng chứng khác nhau.

### RQ2: SkillForge chưa thực sự tối ưu average utility toàn thư viện

Eq. 5 là một quy tắc ngưỡng trên **conditional paired mean**. Bài không giải bài toán tìm thư viện tối đa hóa tổng utility trung bình.

Trong khi đó, §3.1 sử dụng:

\[
\widehat{\mathrm{Pass}^k}(t)
=\frac{\binom{c_t}{k}}{\binom nk}.
\]

Thí nghiệm chính dùng \(n=5\).

Vì thế, RQ2 chính xác hơn sẽ là:

> Quy tắc admission dựa trên chênh lệch thành công từng lượt, có điều kiện trên việc mở skill, gây tổn thất bao nhiêu đối với Pass^k trên thư viện triển khai?

Fig. 4 đã cung cấp bằng chứng thuận cho validation gốc. Cần so sánh với **SkillForge đầy đủ**, kể cả khi nghiên cứu tập trung vào các lỗi của bộ lọc.

---

## 3. Prior work trong thư mục — các đối thủ trực tiếp

**Quy ước mức đọc**

- **M+**: đọc phương pháp và đối chiếu thêm công thức, thuật toán, kết quả hoặc limitations liên quan.
- **M**: đọc trực tiếp phần phương pháp liên quan trong toàn văn.
- **P**: đọc thiết kế nghiên cứu, chưa xem là bằng chứng kết quả.

URL của nhóm nội bộ được xác định từ mã arXiv trong bản lưu hoặc thông tin thư mục trong ghi chú. Tôi không xác minh độc lập mọi trạng thái xuất bản trên website hội nghị.

### 3.1. Nhóm có thể phủ định trực tiếp RQ1

| Công trình | Đã giải quyết — bằng chứng định vị | Khoảng trống so với RQ đề xuất | Đọc |
|---|---|---|---|
| [Skill Following](https://aclanthology.org/2026.findings-emnlp.244.pdf) | §3.1–3.2, §5.2, Limitations. Phân biệt overall availability effect và Retrieval-Invoked Actual-Use Effect (RAE). So sánh paired trên task được gọi. §4.4 có Schema-Empty, Filler-Dummy, Random và Corrupted controls. | Đánh giá hành vi sử dụng. Chưa thấy đánh giá tập ứng viên bị loại trong quá trình xây thư viện và tổn thất admission. | M+ |
| [SkillApt](https://arxiv.org/abs/2609.26863) | §3.2 Eq. 2 tách retrieval, applicability và execution. §3.3 Eq. 3 định nghĩa marginal execution utility từ paired WITH/WITHOUT. Học quyết định Load/Abstain khi giữ skill cố định. | Ứng viên đã được đề xuất trước quyết định applicability. Chưa giải quyết việc ứng viên biến mất khỏi thư viện do thiếu lượt mở ở Stage 3. | M+ |
| [PAWL — Skill Lock-In](https://arxiv.org/abs/2612.38463) | §4 Eq. 3, Algorithm 1, Evidence allocation, Appendix A.1. Shadow probation, ưu tiên ứng viên thiếu lượt thử, randomized no-skill audits, confidence sequence, successive halving, admission và retirement. | Bằng chứng bị giới hạn bởi applicability/routing. Mục tiêu là weighted residual mean. Chưa thấy admission theo Pass^k hoặc kiểm toán các ứng viên không được router tiếp cận. | M+ |
| [Skill++](https://arxiv.org/abs/2611.00544) | §3.1–3.2, Eq. 5–6. Tối ưu tên và mô tả skill đến sau để phân biệt với skill gần nhất, ràng buộc trung thành với body. | Giải quyết routing interference. Chưa thấy theo dõi ứng viên bị loại trước khi triển khai rồi đo khả năng phục hồi utility của chúng. | M+ |
| [From Availability to Utility](https://arxiv.org/abs/2612.01715) | Study Design, RQ1–5, Fig. 1. Paired NS/WS, cố định task–skill matching, theo dõi discovery, đọc file, sử dụng tài nguyên, conversion và negative transfer. | Skill đã được ghép phù hợp và cung cấp. Chưa kiểm tra quyết định giữ/loại ứng viên trong thư viện học được. | M+ |
| [Skill-Use](https://arxiv.org/abs/2608.04828) | §3.1–3.3. Rubric riêng cho Compliance, Boundary và Task-outcome. §3.2 có 79 skill, 177 task, 1.314 mục rubric. | Đã tách hành vi sử dụng và kết quả. Chưa phải phương pháp admission hoặc ước lượng giá trị ứng viên bị thiếu exposure. | M |
| [Skill Roulette](https://arxiv.org/abs/2611.23266) | §3.2–3.5, Table 3. Thiết kế target/filler, kiểm tra invocation trong nhiều harness và điều kiện metadata. Giữ cả trial gọi filler để tránh bias khi loại quan sát. | Tập trung invocation. Chưa đo giá trị nhân quả của admission. 20.400 trial là kế hoạch. | P |

### Hai công trình nguy hiểm nhất cho RQ1

**Skill Following** gần như đã phát biểu cảnh báo thống kê mà RQ1 muốn đưa ra.

Phần Limitations viết:

> “RAE is not an unbiased causal effect over a pretreatment task population…”

Chính tác giả xác định đây là một protocol-conditional paired contrast.

Do đó, chỉ phát hiện rằng utility của SkillForge trên nhóm được mở chưa đại diện cho toàn bộ task sẽ rất khó bảo vệ novelty.

**PAWL** còn đáng lo hơn ở cấp phương pháp.

Algorithm 1 có bước:

> “prioritize applicable shadow skills toward their current attempt quotas”

Phần triển khai ở phụ lục còn ghi:

> “it does not guarantee a decision or expire an unrouted candidate.”

Đây là khoảng trống khá cụ thể. PAWL đã xử lý thiếu exposure **trong tập có thể route**, nhưng vẫn phụ thuộc vào việc task phù hợp xuất hiện và ứng viên vượt qua applicability gate.

Muốn vượt PAWL, nên kiểm tra chính những ứng viên nằm ngoài vùng đó và chứng minh giá trị triển khai sau can thiệp.

---

### 3.2. Nhóm đe dọa RQ2 và consistency-aware admission

| Công trình | Đã giải quyết — bằng chứng định vị | Khoảng trống còn lại | Đọc |
|---|---|---|---|
| [Making Agents More Consistent: Skills Should Form Habits for Repeat Tasks](https://arxiv.org/abs/2609.25299) | Table I, C0–C3. C2 so sánh execution trace với key traces và độ biến thiên nội tại \(D_{\rm self}\). C3 kiểm tra chất lượng trước promotion. Có báo cáo Pass³. | Đã dùng consistency để kiểm tra ứng viên. C2 đo trace conformance, chưa thấy dùng marginal outcome Pass^k để chọn skill trong thư viện tự kích hoạt. | M+ |
| [TRACE](https://arxiv.org/abs/2608.22793) | §2.1–2.3, Algorithm 1, Table 1. Nhóm trajectory theo skill được gọi, contrast success/failure, khai thác nhóm không gọi, đánh giá Pass^k và Pass@k. | Validation kiểm tra ranh giới skill, identifier, đáp án ghi nhớ. Chưa thấy admission theo marginal \(G_k\). | M+ |
| [EvoSkillQA](https://arxiv.org/abs/2612.13341) | §3.2 Eq. 2 và các điều kiện admission tiếp theo. Accept/reject/defer dựa trên target, unseen-family, historical, cluster-adjacent và general replay. | Đã có regression-gated library evolution. Chưa thấy mục tiêu xác suất đúng mọi lần trên cùng task. | M+ |
| [The Regression Tax](https://arxiv.org/abs/2607.22520) | §3.3–3.6. Paired library vs none, phân thành Gain, Regression, Residual failure, Retained. Net effect bằng gains trừ regressions. | Đã phân rã lợi ích và tác hại. Chưa phân rã theo xác suất thành công lặp lại để quyết định admission từng ứng viên. | M+ |
| [Which Failure Does an Intervention Repair?](https://arxiv.org/abs/2611.29290) | §2, Fig. 2, Table 1. Matched factorial thay từng trục model, skill, harness, budget. Mỗi cell lặp ba lần, nhãn failure được cố định trước khi xem kết quả đối chứng. | Thiết kế kiểm soát mạnh cho attribution. Chưa thấy tối ưu quyết định giữ/loại dựa trên repeated-run utility của từng ứng viên. | M |

**Nhận xét:** `consistent.raw.txt` nguy hiểm hơn mô tả ban đầu trong ghi chú. Sau khi đọc Table I và C2/C3, không nên tuyên bố lần đầu đưa consistency vào skill admission.

Điểm còn phân biệt được là **execution-trace consistency** với **xác suất hoàn thành đúng tất cả các lần chạy**.

TRACE cũng đã khai thác trajectory không gọi skill. Vì vậy, đề xuất đơn giản như “học thêm từ no-skill trajectories” không còn đủ mới.

### 3.3. Ba công trình còn lại trong thư mục

| Công trình | Phần đã có | Phần chưa thấy | Đọc |
|---|---|---|---|
| [SKILL-KD](https://arxiv.org/abs/2607.28048) | §3.1–3.3. Contrastive teacher/student evidence và drift-aware consolidation bằng lịch sử chỉnh sửa. | Chưa thấy hiệu chỉnh selection trong admission hoặc tối ưu \(G_k\). | M |
| [Trace2Skill](https://aclanthology.org/2026.emnlp-main.758.pdf) | §2.2–2.4, Eq. 2. Parallel patch proposal, hierarchical consolidation, deterministic validation guardrails. | Validation chủ yếu bảo vệ tính hợp lệ của bản chỉnh sửa. Chưa thấy quyết định admission theo counterfactual repeated success. | M |
| [WebXSkill](https://aclanthology.org/2026.findings-emnlp.561.pdf) | §3.1–3.3. Tách nội dung hướng dẫn/code khỏi grounded và guided execution. | Có tiền lệ tách nội dung và cách thực thi. Chưa thấy kiểm toán quy tắc loại ứng viên do self-activation. | M |

---

## 4. Prior work mới tìm được ngoài thư mục

Đây là phần làm thay đổi nhiều nhất đánh giá novelty ban đầu.

Mức **W-M** nghĩa là kiểm tra trực tiếp đoạn phương pháp, định nghĩa hoặc thuật toán trong HTML/PDF trên web. **W-A** nghĩa là kiểm tra abstract hoặc đoạn tóm tắt nguồn gốc. **W-P** là thiết kế đang thực hiện.

### 4.1. Skill optimization và prompt optimization

| Công trình | Phần đã giải quyết | Phần còn thiếu | Đọc |
|---|---|---|---|
| [COBRA-Skills: Contextual Bandit-Guided Evolution for Agent Skill Optimization](https://arxiv.org/html/2609.11682v1) | §3.2, Algorithm 1, §5.4. Học reward predictor từ embedding skill và sử dụng LinearUCB để dành ngân sách cho ứng viên tiềm năng nhưng chưa được đánh giá đủ. | Chưa thấy xử lý chênh lệch giữa tập tự mở và tập triển khai, hoặc chọn theo marginal Pass^k. | W-M |
| [SkillAudit: Ground-Truth-Free Skill Evolution via Paired Trajectory Auditing](https://arxiv.org/html/2606.14239v1) | Introduction, Appendix A. Mỗi vòng chạy cùng task có/không có skill, dùng PACE diagnostics và structural checks để quyết định chỉnh sửa, trì hoãn hoặc rollback. | Đã có paired evaluation trong vòng tối ưu skill. Chưa thấy mục tiêu admission theo xác suất thành công mọi lần của thư viện. | W-M |
| [SkillBuffBench](https://arxiv.org/html/2611.22017v1) | §2.1, RQ1–3, Table 1. So sánh no skill, curated access và automatic invocation, thay đổi memory, paired theo task, ba lần lặp mỗi cell. | Rất gần thiết kế routing/content. Bản v1 ghi đánh giá đang tiến hành. Chưa có bằng chứng kết quả về admission. | W-P |
| [ProTeGi — Automatic Prompt Optimization with “Gradient Descent” and Beam Search, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.494.pdf) | Algorithm 3, tr. 4. UCB bandits để chọn prompt ứng viên trong quá trình tối ưu với ngân sách đánh giá hạn chế. | Prompt được chọn để đánh giá trực tiếp. Chưa có cơ chế agent tự quyết định có sử dụng ứng viên hay không. | W-M |

**COBRA-Skills là đối thủ mới cần bổ sung ngay vào ghi chú.**

Đoạn trước §3.2 mô tả rõ mục tiêu:

> “exploration of potentially valuable but insufficiently evaluated ones”

Nếu phương pháp đề xuất là cho skill ít được mở một exploration bonus rồi chạy thêm validation, reviewer có thể yêu cầu chứng minh sự khác biệt với COBRA-Skills và PAWL ngay từ đầu.

---

### 4.2. Bandit và off-policy evaluation

| Công trình | Kết quả liên quan | Khoảng trống khi chuyển sang SkillForge | Đọc |
|---|---|---|---|
| [Dudík, Langford & Li — Doubly Robust Policy Evaluation and Learning, 2011](https://arxiv.org/pdf/1103.4601) | §2.2, tr. 3. Kết hợp mô hình reward và xác suất chọn hành động để đánh giá chính sách từ logged feedback. | Không tự giải quyết việc agent có trạng thái nội tại không quan sát được, thiếu propensity và skill chưa từng được mở. | W-M |
| [Sachdeva, Su & Joachims — Off-policy Bandits with Deficient Support, KDD 2020](https://arxiv.org/pdf/2006.09438) | Tr. 3, định nghĩa unsupported action set \(U(x,\pi_0)\) và phân tích bias của IPS qua reward trên các action không có support. | Cung cấp lý thuyết nền cho skill không có exposure. Chưa mô hình hóa metadata, tự kích hoạt nhiều tầng hoặc tương tác thư viện. | W-M |

**Hệ quả cho RQ1:** Không nên đề xuất inverse propensity weighting như thể chỉ cần ước lượng tần suất mở.

Nếu ở một trạng thái \(x\),

\[
P_{\rm log}(A=s\mid x)=0,
\]

thì log hiện tại không chứa quan sát trực tiếp về kết quả của hành động mở \(s\) tại đó.

Ngay cả khi support dương, xác suất mở phụ thuộc vào diễn biến reasoning, tool output và trạng thái agent. Propensity chỉ theo task ID có thể bỏ sót các biến quan trọng.

Một đóng góp đủ mạnh phải chỉ rõ đại lượng nào được nhận dạng từ log, đại lượng nào cần can thiệp ngẫu nhiên và chi phí để thu thập bằng chứng mới.

---

### 4.3. Noncompliance, CACE, ITT và uplift modeling

| Công trình | Phần đã giải quyết | Khoảng trống khi áp dụng | Đọc |
|---|---|---|---|
| [Angrist, Imbens & Rubin — Identification of Causal Effects Using Instrumental Variables, JASA 1996](https://users.nber.org/~rdehejia/%21%40%24AEM/Topic%2004%20IV/readings/angrist_imbens_rubin_JASA_1996.pdf) | Abstract và khuôn khổ IV. Phân biệt tác động của assignment với tác động trên nhóm tuân thủ assignment dưới các giả định nhận dạng. | Không bảo đảm các giả định IV đúng cho việc mở skill. | W-A |
| [EGAP — 10 Things You Need to Know About the Local Average Treatment Effect](https://methods.egap.org/guides/research-questions/late_en.html) | Mục 2–3. Trình bày exclusion restriction cho one-sided noncompliance và monotonicity trong two-sided noncompliance. | Tài liệu phương pháp hỗ trợ thiết kế. Không nghiên cứu LLM agent. | W-M |
| [Gutierrez & Gérardy — Causal Inference and Uplift Modelling: A Review of the Literature](https://proceedings.mlr.press/v67/gutierrez17a/gutierrez17a.pdf) | Phần Two-Model approach, Class Transformation và mô hình hóa trực tiếp uplift. Ước lượng lợi ích gia tăng theo từng nhóm đối tượng. | Chưa xử lý action availability tự kích hoạt, tương tác thư viện và repeated-run admission. | W-M |

Phép ánh xạ tự nhiên sang SkillForge:

| Causal inference | SkillForge |
|---|---|
| Assignment \(Z\) | Cung cấp skill hoặc thay metadata |
| Treatment received \(D\) | Agent thực sự mở skill |
| Outcome \(Y\) | Thành công của task |
| ITT | Giá trị của việc cung cấp skill |
| CACE/LATE | Tác động trên nhóm thay đổi hành vi mở do can thiệp |
| Uplift | Task hoặc trạng thái nào được hưởng lợi khi có skill |

Một thiết kế randomized encouragement có vẻ rất hấp dẫn:

\[
\mathrm{CACE}
=\frac{E[Y\mid Z=1]-E[Y\mid Z=0]}
{E[D\mid Z=1]-E[D\mid Z=0]}.
\]

**Nhưng tôi không khuyến nghị mặc định sử dụng công thức này trong paper.**

SkillForge §2.3 cho agent thấy metadata từ đầu. Metadata có thể cung cấp một phần hướng dẫn, thay đổi reasoning, chiếm context hoặc làm agent bỏ qua skill khác. Tất cả đều có thể vi phạm exclusion restriction.

Nếu randomize metadata, có thể ước lượng trực tiếp tác động của **chính sách metadata** lên kết quả. Việc diễn giải thành tác động nhân quả của hành động mở skill đòi hỏi giả định bổ sung.

Đây có thể trở thành đóng góp phương pháp nếu nghiên cứu thực sự kiểm tra được các vi phạm đó.

---

### 4.4. Risk-sensitive RL và tối ưu trực tiếp Pass^k

| Công trình | Phần đã giải quyết | Phần còn thiếu | Đọc |
|---|---|---|---|
| [τ-bench — Yao et al.](https://arxiv.org/pdf/2406.12045) | Tr. 5, phần metrics. Định nghĩa Pass^k trên các lần thử i.i.d. và estimator tổ hợp không chệch. | Là metric đánh giá, chưa phải quy tắc chọn ứng viên SkillForge. | W-M |
| [InfAlign: Inference-aware Language Model Alignment](https://arxiv.org/pdf/2412.19792) | §4.3, Theorem 3. Xây dựng tối ưu theo Best-of-N và Worst-of-N, với WoN chọn output có reward nhỏ nhất từ \(N\) mẫu i.i.d. | Tập trung alignment và inference-time procedure. Chưa thấy admission trong thư viện skill tự kích hoạt. | W-M |
| [Pass@K Policy Optimization: Solving Harder Reinforcement Learning Problems, NeurIPS 2025](https://arxiv.org/pdf/2505.15201) | Abstract, phần xây dựng mục tiêu expected maximum reward và estimator trên batch. Tối ưu trực tiếp utility của nhiều mẫu. | Pass@k là thành công ít nhất một lần. Có thể chuyển đổi toán học sang mục tiêu đối ngẫu, nhưng bài không trực tiếp giải bài toán admission đang xét. | W-M |
| [Tamar et al. — Policy Gradient for Coherent Risk Measures, NeurIPS 2015](https://arxiv.org/pdf/1502.03919) | Phần định nghĩa coherent risk và risk-sensitive policy gradient. Bao gồm các mục tiêu liên quan CVaR. | Tiền lệ tối ưu ngoài kỳ vọng thông thường. CVaR và Pass^k có ý nghĩa xác suất khác nhau. | W-M |

### InfAlign là phản ví dụ novelty mạnh nhất cho cách sửa RQ2

Đây là **suy luận toán học của tôi** từ định nghĩa Worst-of-N ở §4.3.

Cho \(Y_1,\ldots,Y_k\) là các kết quả nhị phân độc lập trên cùng task:

\[
\min(Y_1,\ldots,Y_k)=\prod_{i=1}^kY_i.
\]

Suy ra:

\[
E[\min(Y_1,\ldots,Y_k)\mid t]=p_t^k.
\]

Vì vậy:

\[
\mathrm{Pass}^k
=E_t E[\min_iY_i\mid t].
\]

Đồng thời:

\[
p_t^k
=1-\big[1-(1-q_t)^k\big],
\qquad q_t=1-p_t.
\]

Tối đa hóa xác suất đúng mọi lần tương đương tối thiểu hóa xác suất sai ít nhất một lần.

Điều này làm yếu mạnh tuyên bố novelty kiểu:

> Chúng tôi lần đầu thay expected reward bằng một objective trực tiếp đo thành công mọi lần chạy.

InfAlign đã nghiên cứu một dạng mục tiêu tổng quát hơn rất gần về mặt toán học. PKPO cung cấp thêm tiền lệ tối ưu các hàm utility trên nhóm mẫu.

**Chưa xác minh được** có công trình nào đã sử dụng chính xác \(G_k\) làm tiêu chí admission cho một thư viện skill có self-initiated activation hay chưa. Trong những nguồn tìm được, tôi chưa thấy trường hợp trùng hoàn toàn.

---

## 5. Hai vấn đề toán học khiến RQ2 dễ bị reviewer bác

### 5.1. Khác dấu giữa \(G_1\) và \(G_k\) là hệ quả trực tiếp

Với hai xác suất thành công \(p'_t,p_t\):

\[
(p'_t)^k-p_t^k
=(p'_t-p_t)
\sum_{j=0}^{k-1}(p'_t)^{k-1-j}p_t^j.
\]

Do đó:

\[
G_k=E_t[\Delta p_t\,w_k(t)].
\]

\(w_k(t)\) luôn không âm.

Suy ra:

1. Nếu skill cải thiện mọi task, \(G_1\) và \(G_k\) không thể trái dấu.
2. Đảo dấu đòi hỏi có task được lợi và task bị hại.
3. Với thay đổi nhỏ, trọng số gần bằng \(kp_t^{k-1}\), nên task vốn có xác suất thành công cao nhận trọng số lớn hơn.

Tức là RQ2 có thể được nhìn như một vấn đề **phân bổ lợi ích và regression giữa các task có độ khó khác nhau**.

Regression Tax và EvoSkillQA đã cung cấp các thành phần thực nghiệm quan trọng của lập luận này.

Chỉ đưa ví dụ đảo dấu, kể cả ví dụ rất đẹp, khó tạo thành đóng góp lý thuyết.

### 5.2. Tối ưu Pass^k chưa đồng nghĩa làm agent ổn định hơn trên mọi task

Vì \(p^k\) là hàm lồi khi \(k>1\), nếu giữ nguyên trung bình \(E_t[p_t]\), tăng phân tán giữa các xác suất thành công theo task có thể làm tăng \(E_t[p_t^k]\) trong nghĩa mean-preserving spread.

Ví dụ minh họa:

| Hệ thống | Task A | Task B | Pass@1 | Pass⁵ |
|---|---:|---:|---:|---:|
| X | 0,5 | 0,5 | 0,5 | 0,03125 |
| Y | 1,0 | 0,0 | 0,5 | 0,5 |

Y luôn thất bại trên B nhưng đạt Pass⁵ cao hơn nhiều.

Đây là lý do cần tránh diễn giải Pass^k như một mục tiêu an toàn hoặc risk-sensitive phổ quát. Reviewer cũng có thể hỏi liệu phương pháp chỉ đang tập trung vào task dễ và hy sinh task khó.

Nên báo cáo ít nhất Pass@1, Pass^k, số task vốn ổn định bị mất, mức cải thiện trên task khó và chi phí.

---

## 6. Khoảng trống nghiên cứu có khả năng bảo vệ được

Tôi đề xuất chuyển từ câu hỏi chung về selection bias sang một đối tượng đo cụ thể.

### RQ1 mới — Recoverable false rejection

> Trong số skill bị loại bởi validation tự kích hoạt, bao nhiêu ứng viên thực sự làm tăng hiệu năng triển khai trên task mới nếu chỉ cho phép thay đổi metadata với ngân sách hữu hạn?

Các điều kiện cần giữ:

- Skill body cố định.
- Task đánh giá độc lập với task dùng để sửa metadata.
- Agent cuối cùng vẫn tự mở skill.
- Đưa skill trở lại thư viện đầy đủ.
- Tính cả tác động lên skill khác và task ngoài phạm vi.

Đặt \(B\) là thư viện hiện tại, \(s\) là ứng viên, \(m\) là metadata và \(\mathcal M_b\) là tập metadata có thể tìm với ngân sách \(b\).

\[
V_k(B)=E_t[p_t(B)^k].
\]

\[
U_k(s,m\mid B)
=V_k(B\cup\{(s,m)\})-V_k(B).
\]

Giá trị có thể khôi phục:

\[
U_k^{\mathrm{rec}}(s\mid B)
=\max_{m\in\mathcal M_b}U_k(s,m\mid B).
\]

Đại lượng nghiên cứu:

\[
P\left(
U_k^{\mathrm{rec}}(s\mid B)>\epsilon
\mid s\text{ bị loại}
\right).
\]

Trong thực nghiệm, cần chọn metadata trên development split rồi ước lượng utility trên test split riêng. Lấy maximum trực tiếp trên test sẽ tạo thêm selection bias.

**Điểm khác biệt với prior work:** Skill++ cung cấp cách cải thiện metadata, PAWL cung cấp cách phân bổ bằng chứng và Skill Following cung cấp paired contrast. Câu hỏi mới yêu cầu định lượng hậu quả của việc ứng viên đã bị validation loại bỏ, dưới khả năng phục hồi có giới hạn.

### RQ2 mới — Admission regret dưới ngân sách cố định

> Với cùng ngân sách rollout, bao nhiêu tổn thất Pass^k đến từ thiếu exposure, bao nhiêu đến từ sai mục tiêu utility và bao nhiêu đến từ nhiễu ước lượng?

Đây là điểm tôi đánh giá có triển vọng nhất.

Một thiết kế factorial:

| Phân bổ bằng chứng | Quy tắc utility | Mục đích |
|---|---|---|
| Natural activation | Conditional mean | SkillForge gốc |
| Natural activation | Conditional repeated success | Thay mục tiêu, giữ cách thu bằng chứng |
| Controlled exploration | Mean | Thay cách thu bằng chứng |
| Controlled exploration | Repeated success | Kiểm tra tác động kết hợp |
| PAWL-style probation | Residual mean | Baseline admission mạnh |
| COBRA-style UCB | Estimated utility | Baseline exploration mạnh |
| Skill++ metadata refinement | Mean và repeated success | Kiểm tra khả năng phục hồi bằng routing |

Cần định nghĩa chính xác repeated success trong nhánh conditional. Nếu một task có năm lượt chạy nhưng chỉ hai lượt mở, không thể tự động xem hai lượt đó là mẫu hợp lệ để ước lượng Pass⁵ của chính sách triển khai.

Đây là một điểm kỹ thuật thực sự có thể phát triển thêm.

---

## 7. Thí nghiệm quyết định có nên tiếp tục

Tôi sẽ ưu tiên một pilot kiểm tra khả năng bác bỏ giả thuyết trước khi xây thuật toán mới.

### Bước 1 — Phục dựng tập ứng viên trước Eq. 5

Lưu cả:

- Skill chưa được mở.
- Skill có 1–4 lượt mở.
- Skill đủ lượt mở nhưng mean không dương.
- Skill được giữ.

Hiện tại **chưa xác minh** repository hoặc dữ liệu phát hành của SkillForge có lưu toàn bộ rejected candidates và validation logs hay không. Đây là dependency quan trọng.

### Bước 2 — Kiểm tra từng ứng viên dưới bốn điều kiện

| Điều kiện | Đại lượng đo |
|---|---|
| Không có ứng viên | Baseline |
| Metadata gốc, mở tự nhiên | Deployment utility gốc |
| Metadata sửa, mở tự nhiên | Recoverable deployment utility |
| Cung cấp trực tiếp body | Diagnostic về tiềm năng nội dung |

Nhánh cuối chỉ cung cấp bằng chứng chẩn đoán. Kết luận false rejection cần dựa vào nhánh triển khai tự nhiên.

### Bước 3 — Kiểm tra ba khả năng phủ định

| Kết quả | Quyết định nghiên cứu |
|---|---|
| Ứng viên bị loại gần như không phục hồi được utility | Bác RQ1 theo hướng đề xuất |
| \(G_1\) và \(G_k\) hiếm khi đảo thứ hạng trên dữ liệu thật | RQ2 yếu về ý nghĩa thực tiễn |
| \(G_k\) có oracle advantage nhưng estimator thực tế thua mean ở cùng chi phí | Chuyển trọng tâm sang sample-efficient admission |
| PAWL hoặc COBRA-Skills đã xử lý gần hết tổn thất | Không nên đề xuất thêm heuristic exploration đơn giản |
| Tổn thất tập trung ở interaction giữa thiếu exposure và regression trên task ổn định | Đáng phát triển thành đóng góp chính |

Cần đánh giá uncertainty theo task và chạy lại quá trình lựa chọn trên các validation split độc lập. Chỉ bootstrap các rollout sau khi lựa chọn ứng viên sẽ bỏ qua một phần bất định của chính quy trình selection.

---

## 8. Đánh giá cuối cùng

| Hướng | Khuyến nghị |
|---|---|
| RQ1 nguyên bản — activation gây selection bias | **Không giữ nguyên.** Skill Following đã rất gần, và bias còn phụ thuộc estimand. |
| RQ2 nguyên bản — mean có thể làm Pass^k dưới tối ưu | **Giữ làm động cơ.** Hệ quả toán học quá trực tiếp để làm đóng góp chính. |
| Exploration cho skill ít mở | Dùng PAWL và COBRA-Skills làm đối chứng bắt buộc về mặt khoa học. |
| Chọn skill trực tiếp theo \(G_k\) | Dùng làm baseline. InfAlign làm yếu novelty của objective. |
| Phục hồi skill bị loại qua metadata | Có triển vọng nếu chứng minh được utility tự nhiên trên thư viện đầy đủ. |
| Định lượng và giảm admission regret dưới ngân sách hữu hạn | **Ưu tiên cao nhất.** Có khả năng tạo đóng góp thực nghiệm và phương pháp độc lập. |

Nếu cần chọn một câu hỏi trung tâm cho paper, tôi sẽ chọn:

> **How much repeated-run reliability is lost when an agent’s own activation policy determines which skills receive enough evidence to survive validation?**

Câu hỏi này vẫn cho phép kết quả âm. Nó buộc nghiên cứu phân biệt thiếu cơ hội đánh giá, giá trị nội dung, khả năng routing và sai mục tiêu admission. Trong phạm vi các nguồn đã kiểm tra, tôi chưa thấy công trình nào đo đầy đủ tổn thất đó.

**Giới hạn của kết luận:** Đây là rà soát novelty có mục tiêu, chưa phải systematic literature review toàn diện. Tôi chưa tái lập thực nghiệm, chưa kiểm tra code SkillForge và chưa xác nhận có thể truy xuất toàn bộ ứng viên bị loại. Vì vậy, khoảng trống nêu trên là một giả thuyết nghiên cứu đáng kiểm chứng, chưa phải xác nhận quyền ưu tiên hay bảo đảm đủ chuẩn hội nghị hàng đầu.