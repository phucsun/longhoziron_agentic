# Phản biện D2 — REVISE

**Điểm yếu quyết định:** D2 đang đồng nhất ba câu hỏi khoa học khác nhau: nhãn outcome có ích không, điểm phân kỳ có thực sự gây ra thành công không, và kiến thức rút ra có chuyển được sang task mới không. Thiết kế hiện tại chưa nhận diện được đồng thời cả ba. Phần thứ nhất đã có prior art trực tiếp, phần thứ hai cũng đã có công trình rất gần.

Tôi chỉ đọc tài liệu, tính lại thống kê từ CSV và tìm kiếm web. Không sửa file, không gọi tác nhân khác. Các số dòng dưới đây tính theo file `.raw.txt` trong `papers/`.

## 1. Chấm điểm

Thang 1–5, điểm cao là tốt đối với tám tiêu chí đầu, hai tiêu chí risk điểm cao nghĩa là rủi ro lớn.

| Tiêu chí | Điểm | Bằng chứng |
|---|---:|---|
| Originality | 2/5 | Ablation nhãn outcome trên cùng trajectory pool đã có trong Demystifying §5.4. |
| Scientific significance | 4/5 | Nếu chứng minh được causal attribution không dự báo khả năng chuyển skill, kết quả sẽ ảnh hưởng trực tiếp đến cách xây dựng agent memory. |
| Technical depth | 2/5 | Sáu nhánh hiện là ablation thực nghiệm, chưa có causal estimand hoặc phương pháp nhận diện rõ ràng. |
| Soundness | 2/5 | Đảo nhãn vẫn giữ thông tin outcome và cặp cùng kết quả đồng thời thay đổi nội dung đầu vào. |
| Generalizability | 2/5 | Chỉ xét task có mixed outcomes sẽ thiên về những task có xác suất thành công trung gian. |
| Experimental feasibility | 3/5 | Các nhánh thay nhãn tương đối dễ chạy nếu có raw traces, nhưng replay cần phục hồi trạng thái môi trường. |
| Reproducibility | 2/5 | CSV hiện tại không chứa trajectory, prefix, cấu hình decoding hoặc trạng thái để replay. |
| Computational cost | 2/5 | Sáu nhánh, nhiều lần sinh skill, đánh giá ngoài mẫu và nhiều continuation cho mỗi intervention tạo chi phí lớn. |
| Risk of incremental contribution | 5/5 | Reviewer có thể xem đây là Demystifying cộng thêm hai placebo controls. |
| Risk of concurrent work | 5/5 | Nhiều công trình năm 2026 đã độc lập nghiên cứu contrastive induction, outcome ablation và executed replay. |

## 2. Novelty audit

| Công trình | Đã giải quyết | Khoảng trống còn lại cho D2 |
|---|---|---|
| **[Demystifying Agent Skills](https://arxiv.org/abs/2608.14036)**, §5.4, Appendix Table 16 | Giữ nguyên trajectory pool, task, ngân sách và giao thức, so sánh có/không có nhãn outcome khi tạo skill. | Đảo nhãn, placebo cùng outcome, và kiểm tra chuyển giao sang task chưa gặp. |
| **[Credit Without Ground Truth](https://arxiv.org/abs/2608.19760)** | Audit các tín hiệu credit assignment bằng executed replay trên ALFWorld, báo cáo các tín hiệu được khảo sát không xác định bước có tác động nhân quả tốt hơn ngẫu nhiên. | Kiểm tra liệu tác động nhân quả tại bước nguồn có dự báo hiệu quả của skill được trích xuất trên task đích. |
| [Textual Gradients are a Flawed Metaphor](https://arxiv.org/abs/2512.13598), `flawedgrad:268–271,388–404` | Thử supervision sai và thiếu trong automatic prompt optimization, không phát hiện suy giảm có ý nghĩa với nhãn sai. | Chưa kiểm tra contrastive trajectory-to-skill hoặc replay. |
| [SkillCAT](https://arxiv.org/abs/2606.13317), `skillcat:353–372` | Ghép success/failure cùng task, dùng LLM tìm causal divergence. | Chưa chứng minh điểm phân kỳ bằng can thiệp. Đây là đối tượng phản biện trực tiếp tốt nhất. |
| [REFLECT](https://arxiv.org/abs/2606.09071), `reflect:14–23` | Dùng diagnosis-specific patch và controlled replay để xác nhận, tinh chỉnh attribution. | Chưa trả lời khả năng chuyển giao của skill sinh từ attribution đó. |
| [VERGE-Mem](https://arxiv.org/abs/2612.27839), `vergemem:19–29`; [PROACTAGENT](https://arxiv.org/abs/2604.20572), `askneeded:15–26` | Matched replay để đánh giá memory intervention hoặc paired continuation từ cùng prefix để học retrieval. | Chưa cô lập giá trị của thông tin outcome khi trích xuất skill. |

**Ngoài LLM agent**, ý tưởng nền cũng không mới:

- [Min et al., EMNLP 2022](https://aclanthology.org/2022.emnlp-main.759/) đã dùng random labels để kiểm tra vai trò nhãn trong in-context learning.
- [TW-CRL](https://arxiv.org/abs/2504.05585) học critical states từ successful/failed demonstrations trong inverse reinforcement learning và robotics.
- [Robust DPO under Preference Label-Flip Attacks](https://arxiv.org/abs/2610.24945) nghiên cứu đảo nhãn trên dữ liệu so sánh cặp.

**Kết luận novelty:** Gần nhất với giả thuyết chính là Demystifying. Gần nhất với nhánh replay là Credit Without Ground Truth, một prior art quan trọng chưa nằm trong danh sách D2. Tôi chưa tìm thấy công trình kết hợp chính xác **replay-verified attribution → skill induction → held-out transfer**. Đây là khoảng trống khả dĩ, chưa phải bằng chứng xác nhận tính mới tuyệt đối.

## 3. Kiểm tra bằng chứng và con số

### SkillForge — đúng số, suy luận quá mạnh

`skillforge:645–663` xác nhận judge đạt **77% agreement** và tác giả báo cáo giữ được phần lớn consistency gain. `skillforge:1027–1038` xác nhận temperature 0,5–1,0 và reasoning budget thay đổi.

Nhưng agreement 77% không chứng minh outcome information ít giá trị.

Ví dụ, giả sử lỗi nhãn độc lập, đối xứng, xác suất sai 0,23. Với một cặp thực sự gồm một thành công và một thất bại, nếu chỉ giữ cặp được judge đánh nhãn trái nhau:

\[
P(\text{đúng chiều}\mid\text{nhãn trái nhau})
=\frac{0.77^2}{0.77^2+0.23^2}
=91.81\%.
\]

Đây là **phản ví dụ toán học**, không phải ước lượng thực nghiệm cho SkillForge. Nó cho thấy judge 77% hoàn toàn tương thích với supervision tương phản rất hữu ích.

Ngoài ra, SkillForge còn lọc skill trên validation (`skillforge:149–154,245–246`). Bộ lọc này có thể loại bỏ skill sinh từ supervision sai.

**Chưa xác minh:** tỷ lệ gain chính xác được giữ lại trong Fig. 6, vì phần biểu đồ không được trích đầy đủ thành văn bản.

### Demystifying — bằng chứng ngược mạnh hơn D2 mô tả

Tính lại từ `demyst:3124–3175`, Table 16:

| Cấu hình | Có nhãn | Không nhãn | Chênh lệch |
|---|---:|---:|---:|
| Gemini TB2, 3s2f | 74,62% | 40,00% | +34,62 đpt |
| Gemini SkillsBench, 3s2f | 66,67% | 40,95% | +25,72 đpt |
| Codex TB2, 3s2f | 78,06% | 58,71% | +19,35 đpt |
| Gemini TB2, **5s0f** | 79,23% | 42,31% | **+36,92 đpt** |
| Gemini TB-Pro, 3s2f | 54,62% | 63,85% | −9,23 đpt |

Phát hiện đáng chú ý nhất là **5s0f vẫn giảm 36,92 điểm phần trăm**, trái với khái quát trong `demyst:1055–1064` rằng bỏ nhãn ít ảnh hưởng khi tất cả đều thành công.

Điều này gợi ý tác dụng của việc thông báo độ tin cậy của cả pool, prompt framing hoặc yếu tố khác ngoài tương phản success/failure. Chưa đủ dữ liệu để xác định cơ chế.

### Trace2Tower — đúng số nhưng không phải ablation tương đương

`trace2tower:2005–2035`, Table 7:

- Full 87,31 ± 0,75%.
- No Outcome 73,88%, giảm **13,43 đpt**.
- No Contrastive cũng 73,88%.
- Full trung bình ba lượt, mỗi ablation chỉ một lượt trên 134 task.

No Outcome thay đổi cấu trúc graph induction, số strategy giảm từ 118 xuống 106. Không thể quy toàn bộ chênh lệch cho việc bỏ nhãn trong prompt sinh skill.

### SkillsBench — kiểm tra độc lập từ CSV

Đọc lại 528 dòng dữ liệu, không có khóa `(task, model, mode)` trùng. Với `without`, đủ ba trial:

| Model | Task đủ 3 lượt | Có cả đúng và sai | Sau loại infra/manual |
|---|---:|---:|---:|
| Gemini 3.5 Flash | 86 | 22 | 19 |
| MiniMax M3 | 80 | 25 | 22 |
| Opus 4.8 | 1 | 0 | 0 |

Nguồn `sbdata/cov.csv`, các cột `selected_trials`, `pass_trials`, `infra_or_environment_failures`, `manual_review`.

Với ba lượt IID, xác suất đủ điều kiện tạo cặp tương phản là

\[
P(0<C<3)=1-p^3-(1-p)^3=3p(1-p).
\]

Do đó selection bias là hệ quả toán học. Ba lượt cũng không thể cung cấp đồng thời cặp SS và FF trên cùng task.

`flips.py:18–37` và `sim.py:5–39` không mô phỏng quá trình đổi nhãn, sinh skill hoặc replay. **Không có kết quả nào từ hai script này trực tiếp kiểm định H-D2.** Tôi đã đọc mã và tính độc lập thống kê liên quan từ CSV, không chạy hai script.

## 4. Những lỗi có thể đảo kết luận

1. **Đảo nhãn không xóa thông tin.** Với nhãn nhị phân \(Y\), ta có \(I(Y;1-Y)=H(Y)\). Generator còn có thể tự suy ra kết quả từ terminal observation, lỗi công cụ hoặc nội dung lời giải. Kết quả ngang nhau không chứng minh outcome information vô ích.

2. **Placebo cùng outcome không phải đối chứng sạch.** SS và FF thay đổi chất lượng, độ đa dạng và nội dung trajectory. Gộp SS với FF còn có thể che hai hiệu ứng trái dấu.

3. **Divergence token khác causal decision.** `agenticnoise:593–606` đo token đầu tiên khác nhau trên các lượt có phân kỳ. Điều này không chứng minh procedural divergence không mang thông tin. [On Randomness in Agentic Evals](https://arxiv.org/abs/2602.07150).

4. **D2 mô tả SkillGen chưa chính xác.** [SkillGen: Verified Inference-Time Agent Skill Synthesis](https://arxiv.org/abs/2605.10999) dùng nearest successful neighbor theo embedding và kiểm tra cùng loại task (`skillgenv:416–435`). Không nên quy chung thành ghép hai lượt cùng instance rồi tuyên bố điểm phân kỳ là nguyên nhân.

5. **Replay một lần chưa xác nhận nhân quả.** Một outcome flip có thể xuất hiện do stochastic continuation. Cần nhiều continuation cho cả hành động gốc và thay thế, cùng trạng thái và continuation policy.

6. **Hai giả thuyết không đối lập logic.** Generator có thể bỏ qua nhãn hiển thị nhưng tự nhận ra outcome, đồng thời những skill tốt nhất vẫn bắt nguồn từ causal decisions. Cả hai mệnh đề D2 có thể cùng đúng.

## 5. Phản biện mạnh nhất

> Ngay cả khi mọi kết quả mong đợi đều xuất hiện, paper vẫn chưa chứng minh rằng contrastive skill induction thiếu thông tin nhân quả. Nó chỉ chứng minh một generator chịu được corruption của metadata dưới một pipeline cụ thể. Bỏ nhãn đã được nghiên cứu, đảo nhãn có tiền lệ, và executed replay cũng đã có. Đâu là kiến thức khoa học mới vượt khỏi tổ hợp các ablation này?

Theo tôi, đây là phản biện đủ để reject phiên bản hiện tại.

## 6. Sửa tối thiểu

Đổi câu hỏi chính thành:

**Điểm phân kỳ có tác động nhân quả tại task nguồn có dự báo mức cải thiện của skill trên task chưa gặp hay không?**

Định nghĩa hai đại lượng riêng:

\[
\delta(s,a,b)=
P(Y=1\mid do(a),s,\pi)-
P(Y=1\mid do(b),s,\pi)
\]

và

\[
G(k)=E_{t\in T_{\rm test}}
[P_t(\text{success}\mid k)-P_t(\text{success}\mid\varnothing)].
\]

Thiết kế tối thiểu:

- Cố định decoding và reasoning budget khi thu trajectory.
- Trên cùng cặp, so sánh nhãn đúng, đảo, ngẫu nhiên độc lập và ẩn nhãn. Đo khả năng generator tự đoán outcome.
- So sánh skill từ divergence có \(\hat\delta\) cao với divergence ngẫu nhiên được ghép theo vị trí, chi phí và độ dài.
- Tách task induction, validation và test. Báo cáo trước và sau validation filtering.
- Đánh giá theo task với paired confidence interval, tính cả biến thiên giữa các lần sinh skill.

Nếu giữ giả thuyết «phần lớn lợi ích», cần định nghĩa trước, chẳng hạn \(G_{\rm random}\geq 0.5G_{\rm true}\), với \(G_{\rm true}>0\). Kiểm định trực tiếp \(G_{\rm random}-0.5G_{\rm true}\), tránh tỷ số bất ổn khi gain gần 0.

## 7. Phép thử rẻ nhất có thể bác bỏ

**Pilot ba nhánh trên cùng raw trajectory pairs**, dùng 15–20 task nguồn có mixed outcomes, một generator cố định, task đích độc lập:

1. Nhãn đúng.
2. Nhãn ngẫu nhiên độc lập, cân bằng thứ tự.
3. Không trajectory, cùng generator và format.

Chưa cần replay. Không dùng validation filter trong pilot.

Nếu cận trên khoảng tin cậy của \(G_{\rm random}-0.5G_{\rm true}\) nhỏ hơn 0 và \(G_{\rm true}>0\), bác bỏ phiên bản định lượng của H-D2 trong cấu hình đó. Nếu kết quả không đủ chính xác thì chưa thể kết luận tương đương.

CSV hiện có chỉ giúp chọn task, chưa đủ để chạy pilot.

## Phán quyết

**REVISE — độ tin cậy 4/5.**

- **Chuyển sang INVESTIGATE** nếu lấy khả năng dự báo transfer của causal attribution làm đóng góp trung tâm, có môi trường replay được và pilot cho thấy tín hiệu vượt matched random baseline.
- **Chuyển sang REJECT** nếu đóng góp chính vẫn là đảo nhãn hoặc bỏ nhãn rồi đo downstream success, hoặc dùng một lần replay để tuyên bố xác nhận nhân quả.

Phần đáng đầu tư nhất của D2 là **khoảng cách giữa causal relevance tại task nguồn và transfer utility tại task đích**. Đây cũng là phần chưa được giải quyết trực tiếp trong những công trình tôi đã kiểm tra.