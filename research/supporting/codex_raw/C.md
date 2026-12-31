# Task C — Phản biện độc lập theo tiêu chuẩn NeurIPS/ICLR

**Phán quyết hiện tại: Reject (4/10) nếu đóng gói RQ1 và RQ2 thành một bài ngay bây giờ.** Tôi sẽ cho phép triển khai một pilot nhỏ, nhưng chưa đầu tư xây thuật toán mới.

RQ1 có nguy cơ thiếu tính mới và nhầm lẫn giữa các đại lượng cần ước lượng. RQ2 đáng nghiên cứu hơn, nhưng có nguy cơ chỉ phát hiện một tính chất toán học quen thuộc hoặc nhiễu thống kê do quá ít lần chạy.

Tôi đã đối chiếu ghi chú với toàn văn SkillForge và các phần liên quan trong những bài gần nhất được cung cấp. Các nhận định dưới đây phân biệt **bằng chứng từ nguồn**, **suy luận phản biện** và **đề xuất thí nghiệm**. Chưa có kết quả thực nghiệm riêng.

---

## 1. RQ1 có thể đang gọi sai tên vấn đề

**Mức độ: Có thể khiến bài bị reject ngay từ framing.**

### Bằng chứng

SkillForge §2.2, Eq. 3–5 định nghĩa rõ điều kiện giữ skill:

\[
u_s\geq 5,\qquad
\bar\delta_s=
\frac{1}{|T_{\mathrm{val}}^{[s]}|}
\sum_{t\in T_{\mathrm{val}}^{[s]}}
(r_t^s-r_t^\emptyset)>0.
\]

Tác giả chủ động đo lợi ích trên những task đã gọi skill.

Skill Following, §5.4 và Limitations, đã trực tiếp thảo luận vấn đề này:

> “RAE is not an unbiased causal effect over a pretreatment task population”

Họ gọi đây là một đại lượng so sánh có điều kiện theo giao thức.

### Phản biện

Nếu mục tiêu của SkillForge là đánh giá skill **dưới chính cơ chế tự kích hoạt hiện tại**, việc bỏ qua skill không bao giờ được gọi có thể hoàn toàn hợp lý.

Thậm chí, đặt \(A\) là sự kiện mở skill và \(\Delta\) là chênh lệch kết quả, ta có:

\[
E[\Delta]
=P(A)E[\Delta\mid A]
+P(\neg A)E[\Delta\mid\neg A].
\]

Nếu việc cung cấp skill không ảnh hưởng đến các episode không mở nó, số hạng thứ hai bằng 0. Khi đó, với \(P(A)>0\), lợi ích có điều kiện và lợi ích toàn tập **cùng dấu**.

Đây là suy luận toán học có điều kiện. Không thể mặc định giả thiết đó đúng, vì metadata cũng có thể ảnh hưởng hành vi.

Reviewer sẽ hỏi:

> Chính xác thì estimator đang bị bias đối với đại lượng nào, và bias đó dẫn đến quyết định sai nào?

### Thí nghiệm tối thiểu để lật ngược

Trên cùng pool ứng viên, so sánh:

- Quy tắc Eq. 5.
- Lợi ích trung bình trên toàn bộ task.
- Lợi ích dưới một cơ chế kích hoạt thay thế đã đóng băng.

Dùng held-out test để đo số quyết định giữ/loại thực sự làm giảm hiệu quả thư viện.

**Điều kiện bỏ:** Nếu các quy tắc gần như luôn đưa ra cùng quyết định, hoặc bất đồng không tạo ra tổn thất ngoài mẫu, bỏ framing selection bias.

---

## 2. RQ1 có nguy cơ chỉ tái phát hiện metadata routing

**Mức độ: Rất nghiêm trọng về novelty.**

### Bằng chứng

| Công trình | Những gì đã được xử lý |
|---|---|
| **Skill++**, Abstract | Viết lại tên và mô tả, bổ sung ranh giới áp dụng. Tỷ lệ chọn đủ skill tăng từ 36,4% lên 76,3% trong thiết lập thư viện tăng đến 731 skill. |
| **From Availability to Utility**, Abstract | 87 task, bốn họ model, 2.088 lượt chính và 1.044 lượt chẩn đoán. Phân biệt discovery và conversion. Chỉ dẫn đọc skill tăng 18,4 điểm phần trăm so với chỉ cung cấp package. |
| **SkillApt**, §7 | Học quyết định sử dụng skill từ các lần chạy WITH/WITHOUT trên cùng trạng thái task. |
| **TRACE**, phần cập nhật skill bank, `trace.raw.txt` dòng 311–345 | Tách trajectory không sử dụng skill để tìm mẫu hành vi chưa được thư viện bao phủ. |
| **PAWL**, §3, Eq. 1 | Phân tích ảnh hưởng của số lần tiếp xúc đến thống kê đánh giá skill, trong bài toán retirement. |

Các công trình này có mục tiêu khác nhau. Chưa có đủ căn cứ khẳng định chúng đã giải quyết chính xác việc loại nhầm tại Stage 3.

### Phản biện

Nếu kết quả chính là:

> Viết description rõ hơn giúp agent mở skill thường xuyên hơn và cải thiện accuracy.

thì reviewer có cơ sở xem đây là ứng dụng Skill++ vào SkillForge.

Điểm có thể còn mới nằm ở **thứ tự giữa validation và cải thiện routing**. Một skill bị loại trước khi sửa metadata có thể không bao giờ có cơ hội chứng minh giá trị.

### Thí nghiệm tối thiểu để lật ngược

Thiết kế factorial 2×2:

| | Metadata gốc | Metadata cải thiện |
|---|---|---|
| Validation gốc | A | B |
| Validation đề xuất | C | D |

Bổ sung đối chứng quan trọng:

- Lọc trước, chỉ sửa metadata của skill sống sót.
- Sửa metadata toàn bộ ứng viên trước, sau đó lọc.

Đánh giá thư viện cuối cùng với cùng ngân sách.

**Điều kiện bỏ:** Nếu sửa metadata trước khi chạy Eq. 5 đã thu được gần như toàn bộ lợi ích, không nên phát triển một thuật toán validation mới cho RQ1.

---

## 3. RQ2 hiện mới chứng minh khả năng đảo dấu, chưa chứng minh vấn đề thực tế

**Mức độ: Rất nghiêm trọng.**

### Bằng chứng

SkillForge §3.1 đã sử dụng Pass@1, Pass⁵ và relative consistency. Phương pháp gốc cũng có bằng chứng thực nghiệm thuận lợi:

- **Figure 4:** bỏ validation cho kết quả gần tương đương tại \(k=1\), nhưng suy giảm nhanh hơn khi \(k\) tăng.
- **Table 3:** Terminal-Bench đạt Pass⁵ lần lượt 34,3%, 35,0%, 42,3% cho No Skill, Full Prompt Guidance và On-Demand Loading.
- **Table 4:** trên τ²-Bench với Gemini 3 Flash, AUC của SkillForge là 0,581 so với 0,513 của No Skill, \(p=0,003\).

Table 4 kiểm định so với No Skill, chưa so với một validation rule tối ưu Pass⁵.

### Phản biện

Ghi chú §4 hoàn toàn đúng khi chỉ ra rằng \(G_1\) và \(G_5\) có thể khác dấu. Tuy nhiên, điều này dễ suy ra từ tính phi tuyến của \(p^5\).

Đặc biệt:

\[
p_1^5-p_0^5
=(p_1-p_0)
\underbrace{\sum_{j=0}^{4}p_1^{4-j}p_0^j}_{w\geq0}.
\]

Như vậy:

- Trên từng task, hai mục tiêu không đảo dấu ở mức xác suất thật.
- Đảo dấu khi tổng hợp đòi hỏi tồn tại cả task được giúp và task bị hại, với trọng số khác nhau.
- Nếu skill cải thiện hoặc giữ nguyên mọi task, cả hai mục tiêu đều đồng thuận.

The Regression Tax đã nghiên cứu gains và regressions. Abstract báo cáo 324 chuyển đổi hồi quy, triệt tiêu 59% số gains theo cách phân tích của họ.

Vì vậy, reviewer có thể xem RQ2 là **phân tích hồi quy có trọng số**.

### Thí nghiệm tối thiểu để lật ngược

Cần trả lời đồng thời ba câu:

1. Bao nhiêu ứng viên có quyết định khác nhau giữa \(G_1\) và \(G_5\)?
2. Bao nhiêu bất đồng còn tồn tại trên dữ liệu độc lập?
3. Thay đổi quyết định có cải thiện Pass⁵ của thư viện hoàn chỉnh không?

Đối chứng bắt buộc nên có một quy tắc đơn giản phạt regression trên task vốn dễ, với độ khó được ước lượng độc lập.

**Điều kiện bỏ:** Nếu quy tắc phạt regression đơn giản đạt kết quả tương đương, hoặc đảo dấu chỉ xuất hiện trên validation, bỏ đóng góp thuật toán dựa riêng vào \(G_5\).

---

## 4. Nhiễu thống kê có thể tạo ra toàn bộ hiện tượng RQ2

**Mức độ: Có thể làm mất giá trị toàn bộ kết quả.**

### Bằng chứng

SkillForge §3.1 và Appendix B.1 sử dụng năm lần chạy mỗi task để đánh giá consistency.

Ghi chú §5 đề xuất 12 task × 4 nhánh × 5 lần = 240 episode cho một ứng viên.

### Phản biện

Với \(n=k=5\):

\[
\widehat{\mathrm{Pass}^5}(t)
=\mathbf 1[c_t=5].
\]

Mỗi task chỉ cung cấp một quan sát nhị phân cho Pass⁵.

Một số hệ quả tính toán:

| Xác suất đúng một lần | Xác suất đúng cả 5 lần |
|---:|---:|
| 0,6 | 7,8% |
| 0,7 | 16,8% |
| 0,8 | 32,8% |
| 0,9 | 59,0% |

Với 12 task, chỉ một task chuyển trạng thái cũng làm Pass⁵ thay đổi **8,33 điểm phần trăm**.

Giả sử hai nhánh thực sự giống nhau, mỗi nhánh có \(p=0,8\), và các lượt chạy giữa hai nhánh độc lập. Xác suất hai nhánh khác trạng thái Pass⁵ trên một task vẫn khoảng:

\[
2(0.8^5)(1-0.8^5)\approx44,1\%.
\]

Con số này là minh họa toán học, không phải kết quả đo trên SkillForge.

Việc tìm skill có dấu đảo chiều giữa hàng chục ứng viên càng dễ dẫn đến winner's curse.

### Thí nghiệm tối thiểu để lật ngược

**Chạy A/A trước A/B.**

- Hai nhánh giống hệt nhau, khác seed.
- Đo tỷ lệ đảo dấu giả.
- So sánh tỷ lệ này với A/B thật.
- Xác nhận lại ứng viên bằng tập lượt chạy mới.
- Với ứng viên đáng quan tâm, tăng lên \(n=10\)–15 rồi sử dụng estimator tổ hợp của Pass⁵.
- Bootstrap theo task hoặc nhóm task gốc nếu có nhiều paraphrase.

240 episode phù hợp để kiểm tra pipeline và tìm tín hiệu lớn. Tôi sẽ không chấp nhận nó làm bằng chứng chính cho một kết luận tổng quát.

**Điều kiện bỏ:** Nếu bất đồng giữa \(G_1\) và \(G_5\) không vượt nền A/A một cách thuyết phục hoặc không tái lập ngoài mẫu, dừng RQ2.

---

## 5. Tối ưu Pass⁵ có thể tạo ra một agent kém hữu ích hơn

**Mức độ: Vấn đề về ý nghĩa khoa học và thực tiễn.**

### Bằng chứng

SkillForge §3.1 báo cáo cả Pass@1 và RC. Making Agents More Consistent, Abstract, cũng đánh giá khả năng tái tạo đầu ra cùng điều kiện non-inferiority và chi phí.

Cần phân biệt công trình thứ hai đo cả sự đồng thuận đầu ra và kiểm tra trace. Đại lượng đó khác xác suất trả lời đúng cả năm lần.

### Phản biện

Đạo hàm:

\[
\frac{d p^5}{dp}=5p^4.
\]

Cùng một mức cải thiện nhỏ về xác suất thành công, task có \(p=0,9\) nhận trọng số cận biên lớn gấp 81 lần task có \(p=0,3\).

Một thuật toán có thể tăng Pass⁵ bằng cách bảo vệ task dễ và từ bỏ những skill hữu ích cho task khó.

Reviewer sẽ hỏi vì sao đây là một cải thiện agent đáng mong muốn.

### Thí nghiệm tối thiểu để lật ngược

So sánh các quy tắc dưới ràng buộc:

\[
\max_L \mathrm{Pass}^5(L)
\quad \text{s.t.}\quad
\mathrm{Pass@1}(L)
\geq \mathrm{Pass@1}(L_0)-\epsilon.
\]

Báo cáo thêm:

- Pass², Pass³, Pass⁵.
- Kết quả theo nhóm độ khó xác định độc lập.
- Số task vốn ổn định bị mất.
- Số task khó được cứu.
- Chi phí inference.

**Điều kiện bỏ:** Nếu lợi ích Pass⁵ chủ yếu đến từ việc bỏ task khó và không thể đạt ngưỡng Pass@1 đã định trước, bỏ hướng tối ưu Pass⁵ đơn mục tiêu.

---

## 6. Đánh giá từng skill riêng lẻ chưa giải quyết bài toán lựa chọn thư viện

**Mức độ: Nghiêm trọng nếu tuyên bố cải thiện hệ thống.**

### Bằng chứng

SkillForge §2.2, Stage 2 đã xử lý redundancy, conflict và applicability trước validation. §2.3 giải thích metadata của toàn bộ thư viện xuất hiện trong system prompt.

The Regression Tax §5.1 nghiên cứu cả **presence-only effects** — skill có thể ảnh hưởng hành vi dù không được mở.

EvoSkillQA, Abstract và phần regression gating, đã xét historical regression, replay và cross-skill interference.

### Phản biện

Hai đại lượng sau có thể rất khác nhau:

\[
V(\{s\})-V(\emptyset)
\]

và

\[
V(L\cup\{s\})-V(L).
\]

Skill hữu ích khi đứng một mình có thể cạnh tranh với skill tốt hơn khi được đưa vào thư viện. Description mới cũng có thể làm thay đổi việc mở các skill cũ.

Nhánh F trong ghi chú còn cung cấp thông tin về thời điểm can thiệp. Nó có thể cải thiện kết quả kể cả khi nội dung skill không có giá trị.

### Thí nghiệm tối thiểu để lật ngược

Với mỗi ứng viên đáng chú ý:

1. Thử riêng ứng viên.
2. Thêm vào thư viện gốc đã đóng băng.
3. Đo thay đổi tần suất mở các skill khác.
4. Đo tác hại trên task gần nghĩa nhưng không cần skill.
5. So F với lời nhắc chung tại cùng thời điểm và một đối chứng chỉ có metadata.

**Điều kiện bỏ:** Nếu lợi ích biến mất khi thêm vào thư viện thực hoặc chỉ xuất hiện dưới forced activation, không nhận đó là một skill bị loại nhầm có thể khôi phục trong triển khai.

---

## 7. Thiếu dữ liệu trước Stage 3 có thể khiến nghiên cứu không trả lời đúng câu hỏi

**Mức độ: Blocker thực tế lớn nhất hiện nay.**

### Bằng chứng mới đáng chú ý từ bài gốc

Ghi chú §5 đúng khi nhận xét bảy skill Airline được giữ lại không đủ cho phân tích selection.

Tuy nhiên, **Appendix D.2 của SkillForge có một trường hợp cụ thể bị loại ở Stage 3**:

| Thuộc tính | Giá trị |
|---|---:|
| Skill | `escalate-emergency-flight-requests` |
| Usage count | 21 |
| Average reward with | 0,714 |
| Average reward baseline | 0,810 |
| Reward lift | −0,095 |
| Keep | False |

Tác giả giải thích skill này dẫn đến chuyển cho nhân viên quá sớm.

Đây là phản ví dụ quan trọng đối với lập luận rằng những skill bị loại thường có giá trị tiềm ẩn. Ít nhất có một trường hợp được mô tả mà validation hoạt động đúng theo mục tiêu.

Appendix B.1 cũng nêu:

- Hạ tầng ADK và Vertex AI.
- Các cấu hình decoding khác nhau khi thu thập trajectory.
- Pool giữ lại mặc định tối đa 50 skill.
- Bảy skill cuối cùng trong miền Airline.

**Chưa xác minh:** mã nguồn đúng phiên bản, toàn bộ ứng viên bị loại, log theo episode, seed và cách thực thi Stage 3 khi một task có nhiều lượt gọi.

### Phản biện

Tự viết vài skill yếu, sau đó chứng minh thuật toán của mình cứu được chúng, dễ tạo ra kết quả do thiết kế benchmark.

Thay Gemini bằng model local cũng có thể làm thay đổi hoàn toàn failure mode, đặc biệt là tool calling.

### Thí nghiệm tối thiểu để lật ngược

Nếu không có artifact gốc:

- Tái lập pipeline tạo ứng viên từ mixed-outcome trajectories.
- Lưu toàn bộ ứng viên trước Stage 3.
- Ghi nhận cả skill được giữ, bị loại do ít gọi và bị loại do lift không dương.
- Giữ một pool tự nhiên độc lập với bộ skill được thiết kế để stress-test.

Tuyên bố kết quả trong phạm vi bản tái lập và model sử dụng.

**Điều kiện bỏ:** Nếu không tạo được đủ ứng viên tự nhiên với các quyết định giữ và loại khác nhau, bỏ tuyên bố về lỗi validation của SkillForge nguyên bản.

---

# 8. Pilot khả thi với RTX 5060 Ti 16GB và M4 Pro 24GB

Tôi đề xuất **ưu tiên RQ2 trước**, sau đó kiểm tra RQ1 như một cơ chế có thể giải thích các quyết định sai.

Không cần thuê API lớn cho giai đoạn tìm tín hiệu.

## Giai đoạn 0 — Kiểm tra model và môi trường

Dùng model instruct có tool calling cỡ 7–8B, lượng tử hóa 4-bit làm điểm xuất phát. Khả năng chạy thực tế phụ thuộc context length, KV cache và backend, chưa được benchmark trên máy của người dùng.

- RTX chạy agent chính.
- Mac chạy môi trường, evaluator và có thể chạy simulator riêng nếu đủ bộ nhớ.
- Ưu tiên task có evaluator xác định được bằng chương trình.
- Đo token, thời gian, lỗi tool call và tỷ lệ thành công trước khi mở rộng.

Nếu simulator LLM quá tốn kém, có thể sử dụng simulator theo luật cho **pilot chẩn đoán** và công khai sự khác biệt với benchmark gốc.

## Giai đoạn 1 — Kiểm tra xem hiện tượng có tồn tại không

Dự toán dưới đây là thiết kế đề xuất, chưa phải số liệu runtime.

| Thí nghiệm | Episode |
|---|---:|
| Kiểm tra harness, 6 task × 3 lần | 18 |
| A/A, 20 task × 2 nhánh × 5 lần | 200 |
| Sàng lọc 6 ứng viên, 20 task × 6 × 5 lần | 600 |
| Xác nhận 2 ứng viên, 20 task mới × 3 nhánh × 10 lần | 600 |
| **Tổng** | **1.418** |

Hai nhánh A/A có thể cung cấp baseline cho sàng lọc nếu cùng giao thức. Ba nhánh xác nhận gồm baseline và hai phiên bản thư viện tương ứng.

Dự toán chưa bao gồm tạo skill, simulator và các thí nghiệm RQ1 bổ sung. Số task độc lập thực sự có sẵn sau khi chia tập cũng cần kiểm tra.

**Không chạy toàn bộ ngay.** Sau 218 episode đầu, đánh giá mức nhiễu và tốc độ trước khi quyết định tiếp tục.

## Giai đoạn 2 — Chỉ chạy khi có tín hiệu

Các baseline tối thiểu:

1. SkillForge Eq. 5.
2. All-task \(G_1\).
3. All-task \(G_5\).
4. Quy tắc phạt regression đơn giản.
5. Cải thiện metadata kiểu Skill++ kết hợp Eq. 5.
6. Phương pháp đề xuất với cùng ngân sách validation.

Nên tái sử dụng ma trận outcome theo task–skill–trial để tính nhiều quy tắc offline. Chỉ chạy lại những thư viện được chọn để đánh giá tương tác.

Đây là cách tiết kiệm compute có giá trị nhất trong thiết kế hiện tại.

---

# 9. Tiêu chí quyết định tiếp tục hay bỏ

Các ngưỡng dưới đây là **đề xuất quản trị nghiên cứu**, không phải tiêu chuẩn thống kê lấy từ paper.

| Quan sát sau pilot | Quyết định |
|---|---|
| Model gần như luôn thất bại hoặc không gọi được tool | Đổi model hoặc môi trường trước khi đánh giá giả thuyết |
| Tỷ lệ đảo dấu tương đương A/A | Bỏ RQ2 trong thiết lập này |
| Đảo dấu biến mất trên tập xác nhận | Bỏ RQ2 |
| Metadata rewrite + Eq. 5 giải quyết gần hết vấn đề | Bỏ phương pháp mới cho RQ1 |
| Chỉ forced activation có lợi | Bỏ tuyên bố về khả năng khôi phục bằng validation |
| Skill riêng lẻ tốt nhưng thư viện không cải thiện | Chuyển sang nghiên cứu tương tác hoặc dừng |
| Phạt regression đơn giản ngang bằng phương pháp mới | Bỏ đóng góp thuật toán phức tạp |
| Cả hai giả thuyết không tạo ra lợi ích ngoài mẫu với cùng compute | **Bỏ cả hướng** |

Tôi chỉ cân nhắc đầu tư cho submission hội nghị hàng đầu nếu có hiệu ứng lặp lại trên **ít nhất hai model hoặc hai môi trường**, đồng thời vượt các đối chứng đơn giản dưới ngân sách tương đương. Một pilot nhỏ có thể tìm ra hiện tượng, nhưng khó tự nó đáp ứng mức chứng cứ này.

---

# 10. Hướng tôi đánh giá đáng theo đuổi nhất

Thay vì đặt trọng tâm vào hai giả thuyết ban đầu, tôi sẽ đặt câu hỏi:

> **Với ngân sách validation hữu hạn, làm thế nào chọn một thư viện skill tối đa hóa xác suất thành công lặp lại, khi việc sử dụng skill phụ thuộc vào chính agent và các skill khác trong thư viện?**

Câu hỏi này có ba thành phần có thể kiểm chứng độc lập:

- **Estimation:** bằng chứng thu được từ ít lượt chạy có đủ đáng tin để quyết định giữ skill?
- **Selection:** quyết định theo lợi ích trung bình có gây tổn thất consistency ngoài mẫu?
- **Allocation:** nên dành lượt chạy bổ sung cho ứng viên nào để giảm sai lầm trong lựa chọn?

Thành phần thứ ba có tiềm năng đặc biệt phù hợp với giới hạn phần cứng. Một phương pháp phân bổ validation budget thích nghi có thể tạo ra đóng góp về hiệu quả mẫu, nếu chứng minh được nó vượt phân bổ đồng đều và các baseline thống kê đơn giản.

**Chưa xác minh tính mới của hướng này ngoài tập paper được cung cấp.** Cần rà soát thêm literature về adaptive sampling, best-arm identification và selection dưới mục tiêu phi tuyến trước khi tuyên bố novelty.

### Kết luận reviewer

| Hướng | Đánh giá hiện tại |
|---|---|
| RQ1 — Selection bias | Framing yếu, chồng lấn prior work cao |
| RQ2 — Average utility vs. Pass⁵ | Đáng pilot nhất, rủi ro nhiễu thống kê cao |
| Kết hợp RQ1 + RQ2 ngay | Quá nhiều yếu tố gây nhiễu |
| Validation dưới ngân sách hữu hạn | Hướng phát triển có tiềm năng nhất, chưa xác minh novelty |

**Khuyến nghị cuối cùng:** dành ngân sách đầu tiên để cố bác bỏ RQ2 bằng A/A và xác nhận độc lập. Nếu hiện tượng không sống sót qua hai phép thử này, dừng sớm. Nếu sống sót, lúc đó mới đáng nghiên cứu thuật toán lựa chọn skill và phân bổ ngân sách validation.