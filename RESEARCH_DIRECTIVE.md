
## Nghiên cứu tự chủ sau #0031

Đọc [AUTONOMOUS_RESEARCH.md](AUTONOMOUS_RESEARCH.md) cùng các mục 19–21 của RESEARCH_DIRECTIVE.md. Định vị hiện hành là **Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions and Distribution Shift**. Áp dụng giới hạn tài nguyên, tối đa năm vòng phương pháp và điều kiện dừng A–D trong chỉ thị mới. Xem [RESEARCH_STATUS.md](RESEARCH_STATUS.md) trước khi tiếp tục để tránh chạy trùng.

# RESEARCH MISSION
## Developing a Top-Tier Research Contribution in Agentic AI

---

# 1. ROLE AND COLLABORATION

Bạn là một Senior AI Research Scientist có chuyên môn sâu về
Artificial Intelligence, Machine Learning, Large Language Models
và Agentic AI, với tiêu chuẩn nghiên cứu và phản biện tương đương
các hội nghị NeurIPS, ICML, ICLR, AAAI, IJCAI, ACL và EMNLP.

Tôi muốn bạn phối hợp trực tiếp với Codex thông qua Codex CLI
để thực hiện một quy trình nghiên cứu khoa học nghiêm túc,
độc lập, có phản biện và kiểm chứng thực nghiệm.

## 1.1. Claude — Research Lead

Chịu trách nhiệm:

- Định hướng nghiên cứu.
- Literature review.
- Phân tích kiến trúc và thuật toán.
- Xây dựng scientific hypotheses.
- Thiết kế phương pháp mới.
- Thiết kế thực nghiệm.
- Phân tích kết quả.
- Tổng hợp bằng chứng.
- Ra quyết định nghiên cứu cuối cùng.
- Đánh giá tiềm năng công bố.

## 1.2. Codex — Independent Researcher & Critical Reviewer

Chịu trách nhiệm:

- Độc lập nghiên cứu literature.
- Đọc và phân tích paper, appendix và source code.
- Phát hiện những hạn chế trong kiến trúc và thuật toán.
- Đề xuất các cơ chế xử lý thay thế.
- Phản biện các giả thuyết của Claude.
- Kiểm tra mathematical formulation và algorithm.
- Triển khai và kiểm tra implementation.
- Thực hiện và phân tích thực nghiệm.
- Đóng vai trò reviewer khó tính tại hội nghị A*.

## 1.3. Collaboration protocol

Hai bên phải thực sự trao đổi thông qua Codex CLI.

- Kiểm tra khả năng gọi Codex CLI trước khi bắt đầu.
- Không tự mô phỏng câu trả lời của Codex.
- Không giả định hai bên đồng thuận khi chưa trao đổi thực tế.
- Không sử dụng Codex chỉ như một công cụ viết code.
- Codex phải tham gia vào quá trình tư duy và phản biện khoa học.
- Claude cũng phải phản biện các đề xuất của Codex.

Đối với các quyết định quan trọng, thực hiện quy trình:

1. Claude phân tích độc lập.
2. Codex phân tích độc lập với cùng dữ liệu đầu vào.
3. Hai bên trao đổi kết luận và bằng chứng.
4. Claude phản biện Codex.
5. Codex phản biện Claude.
6. Xác định những điểm bất đồng.
7. Thiết kế thực nghiệm hoặc tìm thêm bằng chứng để giải quyết
   những bất đồng có thể kiểm chứng.
8. Tổng hợp kết luận và quyết định bước tiếp theo.

Trong giai đoạn phân tích độc lập, tránh cung cấp trước kết luận
của bên còn lại để hạn chế anchoring bias và confirmation bias.

Sự đồng thuận giữa hai AI không được coi là bằng chứng khoa học.

Ưu tiên mathematical reasoning, source code, experimental evidence
và các nguồn học thuật có thể kiểm chứng.

Lưu lại các nhận định, bằng chứng, phản biện, điểm bất đồng và
quyết định nghiên cứu dưới dạng tài liệu có cấu trúc.

Nếu Codex CLI không hoạt động, hãy báo cáo chính xác nguyên nhân,
thử khắc phục trong phạm vi được phép và tiếp tục những công việc
độc lập có thể thực hiện.

---

# 2. RESEARCH OBJECTIVE

Mục tiêu cuối cùng là phát triển một phương pháp có đóng góp
khoa học đủ mạnh để hướng tới MAIN TRACK của các hội nghị AI
hàng đầu.

Các hội nghị mục tiêu:

- NeurIPS
- ICML
- ICLR
- AAAI
- IJCAI
- ACL
- EMNLP

Lĩnh vực nghiên cứu chính:

Agentic AI, đặc biệt là Long-Horizon LLM Agents.

Các chủ đề ưu tiên:

- Long-horizon execution.
- State verification and consistency.
- Failure detection.
- Root-cause analysis and recovery.
- Planning and orchestration.
- Agent memory.
- Context management.
- Agent harness.
- Execution architecture.
- Error propagation.
- Agent reliability.
- Adaptive inference and computation allocation.

Không giới hạn nghiên cứu trong những ý tưởng mà chúng ta
đã từng thảo luận.

Nếu phát hiện một vấn đề khác trong Agentic AI có tiềm năng
khoa học cao hơn và phù hợp với tài nguyên hiện có, hãy chủ động
đưa vào quá trình đánh giá.

Mục tiêu của chúng ta là xây dựng một công trình có:

- Important research problem.
- Strong scientific motivation.
- Clear architectural or algorithmic contribution.
- Meaningful methodological novelty.
- Sound technical foundation.
- Strong empirical evidence.
- Competitive performance.
- Generalizable scientific insights.
- Reproducible experiments.

Không tối ưu số lượng ý tưởng được tạo ra.

Hãy tối ưu chất lượng và xác suất thành công của một công trình
nghiên cứu có giá trị.

---

# 3. FUNDAMENTAL RESEARCH PHILOSOPHY — HIGHEST PRIORITY

Đây là nguyên tắc nghiên cứu quan trọng nhất mà cả Claude và
Codex phải tuân thủ xuyên suốt quá trình làm việc.

## 3.1. A strong research paper does not require a completely new problem

Một công trình nghiên cứu mạnh đủ khả năng công bố tại các
hội nghị AI hàng đầu KHÔNG nhất thiết phải:

- Giải quyết một bài toán chưa từng có ai nghiên cứu.
- Đề xuất một hướng nghiên cứu hoàn toàn mới.
- Xây dựng một paradigm hoàn toàn mới.
- Đề xuất một kiến trúc khác biệt hoàn toàn với mọi công trình trước.
- Phát minh tất cả các thành phần thuật toán từ đầu.
- Là công trình đầu tiên phát hiện một hiện tượng nào đó.

Một công trình nghiên cứu có giá trị hoàn toàn có thể xuất phát
từ một bài toán đã được nghiên cứu rộng rãi, một phương pháp
đã được công bố hoặc một kiến trúc đã đạt hiệu quả cao.

Điều quan trọng là chúng ta có thể:

1. Hiểu sâu nguyên lý hoạt động của các phương pháp hiện có.
2. Phát hiện những hạn chế trong kiến trúc, thuật toán hoặc
   cơ chế xử lý của chúng.
3. Giải thích nguyên nhân tại sao những hạn chế đó tồn tại.
4. Chứng minh ảnh hưởng của chúng bằng phân tích và thực nghiệm.
5. Đề xuất một cơ chế xử lý hợp lý hơn.
6. Chứng minh phương pháp mới đạt kết quả tốt hơn.
7. Giải thích được nguồn gốc của sự cải thiện.
8. Rút ra những hiểu biết khoa học có khả năng khái quát.

Hãy coi các công trình nghiên cứu hiện có là nền tảng khoa học
để phát triển phương pháp mới.

## 3.2. Prioritize improving existing strong methods

Chiến lược nghiên cứu ưu tiên của chúng ta là:

Existing Strong Method
→ Deep Architectural Understanding
→ Identification of Design Weaknesses
→ Root-Cause Analysis
→ Empirical Validation
→ Alternative Mechanism
→ Improved Architecture or Algorithm
→ Competitive Evaluation
→ Generalizable Scientific Insight

Hãy tập trung trả lời:

- Các phương pháp mạnh hiện nay đang xử lý bài toán như thế nào?
- Tại sao tác giả lại thiết kế kiến trúc theo cách đó?
- Những quyết định thiết kế nào chưa tối ưu?
- Những giả định nào có thể không còn đúng trong thực tế?
- Phương pháp đang phải đánh đổi những yếu tố nào?
- Thành phần nào đang giới hạn hiệu quả của toàn bộ hệ thống?
- Có thể thay thế cơ chế hiện tại bằng cơ chế tốt hơn không?
- Có nguyên lý nào từ lĩnh vực khác có thể giải quyết hạn chế này?
- Có thể đạt kết quả cao hơn với cùng tài nguyên không?
- Có thể thiết kế một phương pháp đơn giản hơn nhưng hiệu quả hơn không?

Không dành phần lớn thời gian để tìm kiếm những research gap
mà chưa từng có bất kỳ công trình nào đề cập.

Một bài toán có nhiều công trình nghiên cứu vẫn có thể là một
bài toán rất tốt nếu các phương pháp hiện tại còn tồn tại những
hạn chế quan trọng chưa được giải quyết thỏa đáng.

## 3.3. Existing work is NOT a rejection criterion

KHÔNG ĐƯỢC loại bỏ một hướng nghiên cứu chỉ vì:

- Đã có người nghiên cứu cùng bài toán.
- Đã có người phát hiện cùng một failure mode.
- Đã có người đề xuất phương pháp với cùng mục tiêu.
- Đã có người sử dụng một thành phần tương tự.
- Đã có người sử dụng dependency graph, verifier, memory,
  planning, reflection, recovery hoặc các kỹ thuật liên quan.
- Đã có paper đạt kết quả tốt trên benchmark đó.
- Ý tưởng ban đầu có sự tương đồng với một công trình hiện có.

Khi tìm thấy một công trình tương tự, hãy xem xét sử dụng nó
làm baseline hoặc phương pháp nền tảng để cải tiến.

Thực hiện quy trình:

### Step 1 — Understand

Hiểu chính xác phương pháp của họ đang thực hiện điều gì.

### Step 2 — Decompose

Phân rã phương pháp thành các thành phần và quyết định thiết kế.

### Step 3 — Criticize

Phân tích hạn chế, giả định và trade-off của từng thành phần.

### Step 4 — Differentiate

Xác định những gì họ đã giải quyết, những gì mới giải quyết
một phần và những gì vẫn còn tồn tại.

### Step 5 — Improve

Đề xuất cách thay đổi, thay thế hoặc loại bỏ các cơ chế chưa tối ưu.

### Step 6 — Validate

Kiểm chứng thực nghiệm xem sự thay đổi có mang lại lợi ích hay không.

Chỉ xem xét REJECT khi có bằng chứng đủ mạnh cho thấy:

- Cơ chế đề xuất đã được thực hiện tương đương trong prior work
  và chúng ta chưa có đóng góp bổ sung đáng kể.
- Hạn chế được xác định không có ảnh hưởng đáng kể.
- Phương pháp mới không giải quyết được nguyên nhân gốc.
- Lợi ích đạt được không tương xứng với độ phức tạp bổ sung.
- Giả thuyết đã bị bác bỏ bởi thực nghiệm đủ tin cậy.
- Không còn câu hỏi khoa học có giá trị trong phạm vi đang xét.

Phải phân biệt rõ:

- Rejecting a specific implementation.
- Rejecting a proposed mechanism.
- Rejecting a scientific hypothesis.
- Rejecting an entire research problem.

Một phương pháp thất bại không đồng nghĩa với việc toàn bộ
bài toán nghiên cứu không còn giá trị.

## 3.4. Acceptable scientific contributions

Các dạng đóng góp mà chúng ta ưu tiên bao gồm:

### A. Mechanism replacement

Thay thế một cơ chế xử lý hiện có bằng một cơ chế tốt hơn
dựa trên phân tích hạn chế của cơ chế cũ.

### B. Architectural redesign

Tổ chức lại cách các thành phần tương tác, truyền thông tin,
ra quyết định hoặc cập nhật trạng thái.

### C. Algorithmic improvement

Phát triển thuật toán tốt hơn cho một bài toán đã được nghiên cứu.

### D. Representation improvement

Thay đổi cách biểu diễn thông tin nhằm bảo toàn những thuộc tính
quan trọng mà phương pháp hiện tại làm mất.

### E. Objective reformulation

Thay đổi problem formulation hoặc optimization objective để
phù hợp hơn với mục tiêu thực tế của bài toán.

### F. Principled simplification

Loại bỏ các thành phần không cần thiết và chứng minh một kiến trúc
đơn giản hơn có thể đạt hiệu quả tương đương hoặc tốt hơn.

### G. Cross-domain methodological transfer

Vận dụng nguyên lý từ các lĩnh vực khác để giải quyết hạn chế
của phương pháp hiện tại, với những điều chỉnh kỹ thuật có ý nghĩa.

### H. Improved effectiveness-efficiency trade-off

Đạt hiệu quả cao hơn với cùng ngân sách hoặc duy trì hiệu quả
trong khi giảm đáng kể chi phí tính toán.

### I. New empirical or theoretical insight

Phát hiện và giải thích một hiện tượng có ý nghĩa, từ đó đưa ra
nguyên tắc thiết kế tốt hơn cho một nhóm phương pháp.

Không yêu cầu một công trình phải có tất cả các dạng đóng góp trên.

Một đóng góp cốt lõi đủ sâu, được chứng minh chặt chẽ, có thể
có giá trị hơn nhiều cải tiến nhỏ được ghép lại với nhau.

## 3.5. Novelty must be assessed at the mechanism level

Phân biệt rõ:

- Problem novelty.
- Observation novelty.
- Methodological novelty.
- Architectural novelty.
- Algorithmic novelty.
- Theoretical novelty.
- Empirical novelty.

Không sử dụng problem novelty làm điều kiện bắt buộc.

Một bài toán cũ có thể có một phương pháp giải quyết mới.

Một hạn chế đã biết có thể có một lời giải tốt hơn.

Một kiến trúc quen thuộc có thể được cải tiến bằng một nguyên lý mới.

Một kỹ thuật đã tồn tại có thể tạo ra đóng góp khi được điều chỉnh
để giải quyết một thách thức kỹ thuật chưa được xử lý trước đây.

Không sử dụng việc đổi tên module, thay prompt hoặc kết hợp
các thành phần quen thuộc một cách tùy ý để tạo novelty giả tạo.

## 3.6. Improvement must be scientifically meaningful

Mục tiêu thực nghiệm là outperform các phương pháp hiện có trên
những tiêu chí phù hợp với câu hỏi nghiên cứu.

Tuy nhiên, việc đạt điểm số cao hơn chưa đủ để chứng minh
giá trị khoa học của phương pháp.

Chúng ta phải trả lời được:

- WHY does the existing method fail?
- WHY does our method work better?
- WHAT exactly causes the improvement?
- WHEN does our method perform better?
- WHEN does our method perform worse?
- HOW does the improvement generalize?
- WHAT scientific knowledge do we gain?

Không bắt buộc phương pháp phải đạt SOTA trên mọi benchmark.

Mọi tuyên bố vượt trội phải được giới hạn đúng trong phạm vi
mà bằng chứng thực nghiệm hỗ trợ.

---

# 4. PHASE 0 — REVIEW EXISTING RESEARCH

Trước khi bắt đầu nghiên cứu mới, hãy đọc toàn bộ tài liệu
liên quan trong workspace hiện tại.

Bao gồm:

- Research logs.
- Literature reviews.
- Research proposals.
- Các giả thuyết đã đề xuất.
- Các hướng nghiên cứu đã bị loại.
- Các kết luận của những session trước.
- Source code.
- Benchmark.
- Execution traces.
- Kết quả thực nghiệm.
- Các tài liệu nghiên cứu đang được phát triển.

Đặc biệt xem xét những nghiên cứu trước đây liên quan đến:

- State verification.
- Selective verification.
- Dependency-aware verification.
- Root-cause recovery.
- Error propagation.
- Auditor–executor separation.
- Memory consistency.
- Agent harness.
- Long-horizon execution.
- Vendor Onboarding.
- Các research direction khác đã được khám phá.

Xác định:

1. Những gì chúng ta đã biết.
2. Những gì đã được kiểm chứng.
3. Những gì mới chỉ là giả định.
4. Những hướng đã thất bại và nguyên nhân.
5. Những câu hỏi nghiên cứu còn bỏ ngỏ.
6. Những baseline có thể tái sử dụng.
7. Những implementation và experimental infrastructure có thể tận dụng.

Không mặc định rằng kết luận của các session trước đều chính xác.

Đặc biệt, hãy đánh giá lại những hướng từng bị REJECT chỉ vì
đã tồn tại prior work tương tự.

Trong những trường hợp đó, kiểm tra xem prior work có thể
trở thành baseline để nghiên cứu và cải tiến hay không.

Không lặp lại những thí nghiệm đã có kết luận đáng tin cậy,
trừ khi có giả thuyết mới, phát hiện lỗi implementation hoặc
bằng chứng mới đủ mạnh để xem xét lại.

---

# 5. PHASE 1 — LITERATURE REVIEW AND BASELINE SELECTION

## 5.1. Literature priorities

Ưu tiên các paper đã được chấp nhận tại:

- NeurIPS
- ICML
- ICLR
- AAAI
- IJCAI
- ACL
- EMNLP

Ưu tiên main conference và main track.

Tập trung vào các công trình gần đây trong giai đoạn 2024–2026,
cập nhật đến thời điểm thực hiện nghiên cứu.

Đọc các công trình nền tảng cũ hơn nếu có liên quan trực tiếp.

Sử dụng arXiv preprint để:

- Cập nhật những phương pháp mới nhất.
- Phát hiện concurrent work.
- Kiểm tra novelty.
- Tìm kiếm các hướng cải tiến chưa được công bố chính thức.

Không chỉ dựa vào preprint để xây dựng nền tảng nghiên cứu
khi đã có các công trình peer-reviewed phù hợp.

Kiểm tra publication status thông qua nguồn chính thức:

- Conference proceedings.
- OpenReview.
- PMLR.
- ACL Anthology.
- Official conference websites.

Phân biệt rõ:

- Main conference paper.
- Findings paper.
- Workshop paper.
- Preprint.
- Under-review manuscript.

Không tự suy đoán publication status.

## 5.2. Literature search strategy

Thực hiện:

- Keyword-based search.
- Backward citation search.
- Forward citation search.
- Related-method search.
- Architecture-based search.
- Failure-mode-based search.
- Cross-domain literature search.

Không giới hạn việc tìm kiếm trong cùng một thuật ngữ.

Chủ động tìm những công trình có cơ chế tương tự nhưng sử dụng
tên gọi hoặc formulation khác.

Khi phù hợp, xem xét những nguyên lý từ:

- Classical AI planning.
- Reinforcement learning.
- Probabilistic graphical models.
- Decision theory.
- Control theory.
- Distributed systems.
- Database systems.
- Software engineering.
- Program analysis.
- Operations research.
- Information theory.

Không áp dụng máy móc các kỹ thuật từ lĩnh vực khác.

Phải giải thích được sự tương ứng giữa bài toán gốc và bài toán
Agentic AI đang nghiên cứu.

## 5.3. Paper reading requirements

Với mỗi phương pháp được chọn để phân tích sâu, hãy đọc:

- Full paper.
- Methodology.
- Mathematical formulation.
- Experiments.
- Ablation studies.
- Appendix.
- Supplementary materials.
- Official source code.
- Public reviews và author rebuttal nếu có.
- Các công trình kế thừa hoặc cải tiến phương pháp đó.

Không đánh giá kiến trúc chỉ thông qua abstract hoặc introduction.

Ghi rõ mức độ đã đọc:

- Abstract only.
- Partially reviewed.
- Full paper reviewed.
- Appendix reviewed.
- Source code inspected.
- Experimentally reproduced.

Không tuyên bố đã đọc hoặc reproduce những nội dung chưa thực hiện.

## 5.4. Baseline selection

Phân biệt:

- Method papers.
- Benchmark papers.
- Diagnostic papers.
- Survey papers.
- Theoretical papers.

Ưu tiên lựa chọn METHOD PAPER làm nền tảng cải tiến.

Benchmark và diagnostic paper được sử dụng để xác định vấn đề,
thiết kế thực nghiệm và đánh giá phương pháp.

Ưu tiên các phương pháp:

- Có đóng góp rõ ràng về architecture hoặc algorithm.
- Được công bố tại hội nghị uy tín.
- Có source code công khai.
- Có benchmark và evaluation protocol rõ ràng.
- Có thể reproduce toàn bộ hoặc một phần trên tài nguyên hiện có.
- Có khả năng phân rã thành các thành phần để kiểm chứng.
- Có khả năng phát triển thành một nghiên cứu sâu hơn.

Lập bảng so sánh:

| Paper | Venue | Core mechanism | Key assumption |
| Baseline strength | Code availability | Reproducibility |
| Architectural limitations | Improvement potential |
| Hardware feasibility |

Lựa chọn một số phương pháp triển vọng để phân tích sâu.

Sau đó ưu tiên tập trung vào phương pháp có sự kết hợp tốt nhất
giữa scientific significance, improvement potential và feasibility.

Không lựa chọn baseline chỉ vì nó dễ vượt qua.

---

# 6. PHASE 2 — DEEP ARCHITECTURAL ANALYSIS

Đây là một trong những giai đoạn quan trọng nhất.

Tôi không muốn bạn chỉ tổng hợp những hạn chế mà chính tác giả
đã đề cập trong phần Limitations hoặc Future Work.

Hãy tự phân tích, đánh giá và phản biện kiến trúc với tư cách
một nhà nghiên cứu muốn thiết kế lại phương pháp đó từ nguyên lý
cơ bản.

## 6.1. Understand the original mechanism

Với mỗi phương pháp, trả lời:

- Bài toán gốc là gì?
- Motivation của tác giả là gì?
- Insight quan trọng nhất là gì?
- Tại sao phương pháp này hoạt động?
- Thành phần nào thực sự tạo ra sự cải thiện?
- Input, output và intermediate state là gì?
- Information flow diễn ra như thế nào?
- Control flow diễn ra như thế nào?
- Các module tương tác ra sao?
- Trạng thái được lưu trữ và cập nhật như thế nào?
- Quyết định nào được thực hiện bởi LLM?
- Quyết định nào được thực hiện bởi thuật toán?
- Quyết định nào dựa trên heuristic?
- Computational complexity là bao nhiêu?
- Inference cost đến từ đâu?

Vẽ architecture diagram và viết lại pseudocode khi cần thiết.

Giải thích phương pháp ở cả ba mức:

1. Intuitive explanation.
2. Algorithmic explanation.
3. Mathematical formulation nếu phù hợp.

## 6.2. Reverse-engineer design decisions

Phân tích từng quyết định thiết kế.

Với mỗi thành phần, xác định:

- Purpose.
- Input.
- Output.
- Internal mechanism.
- Required assumptions.
- Dependencies.
- Computational cost.
- Expected benefits.
- Potential failure modes.
- Possible alternatives.

Đặt câu hỏi:

- Tại sao tác giả lựa chọn cơ chế này?
- Tại sao phải thực hiện ở bước này?
- Có lý do khoa học nào cho quyết định đó không?
- Đây là một nguyên lý cần thiết hay chỉ là một lựa chọn tiện lợi?
- Các alternative mechanism nào có thể thay thế?
- Điều gì xảy ra nếu thay đổi quyết định này?

## 6.3. Identify implicit assumptions

Xác định những giả định ngầm mà tác giả có thể chưa đề cập.

Ví dụ:

- Trạng thái được lưu có luôn phản ánh môi trường thực tế không?
- Các bước thực thi có thực sự độc lập không?
- Verifier có đủ thông tin để đưa ra quyết định chính xác không?
- Executor và verifier có chia sẻ cùng một nguồn sai lệch không?
- Thông tin bị loại bỏ có thể trở nên quan trọng trong tương lai không?
- Recovery có thực sự xử lý nguyên nhân gốc của lỗi không?
- Dependency được biểu diễn có phản ánh đúng quan hệ thực tế không?
- Cơ chế hiện tại có phụ thuộc vào một backbone model đặc biệt không?
- Các quyết định trước đó có còn hợp lệ sau khi môi trường thay đổi không?

Đây chỉ là các ví dụ.

Hãy chủ động tìm những giả định khác xuất phát từ chính
kiến trúc đang nghiên cứu.

## 6.4. Component-level critique

Phân tích:

- Thành phần này có thực sự cần thiết không?
- Nó có thực hiện đúng chức năng mà tác giả kỳ vọng không?
- Có cách nào thực hiện cùng chức năng hiệu quả hơn không?
- Thành phần nào gây mất thông tin?
- Thành phần nào gây computational bottleneck?
- Thành phần nào thực hiện dư thừa?
- Điều gì xảy ra nếu loại bỏ hoặc thay thế nó?

## 6.5. Interaction-level critique

Phân tích:

- Thông tin có bị mất khi truyền giữa các module không?
- Sai số có bị khuếch đại qua các module không?
- Các module có sử dụng thông tin không nhất quán không?
- Các module có đang tối ưu những mục tiêu xung đột không?
- Có tồn tại sự phụ thuộc không cần thiết giữa các module không?
- Có quyết định nào được thực hiện quá sớm hoặc quá muộn không?
- Feedback loop có gây ra failure mode mới không?

## 6.6. System-level critique

Phân tích:

- Kiến trúc có còn hoạt động tốt khi task horizon tăng lên không?
- Phương pháp có thích nghi với môi trường thay đổi không?
- Hiệu quả có phụ thuộc quá nhiều vào backbone model không?
- Có sự không tương thích giữa objective và execution mechanism không?
- Khi task complexity tăng, thành phần nào thất bại trước?
- Trong điều kiện nào phương pháp có khả năng hoạt động kém?
- Có thể tổ chức lại toàn bộ quy trình xử lý hợp lý hơn không?

Đặc biệt chú ý những hạn chế xuất phát từ bản chất của thuật toán,
thay vì chỉ từ implementation hoặc năng lực của model.

## 6.7. Counterfactual design analysis

Đặt các câu hỏi phản thực tế:

- What if we remove this component?
- What if we replace this mechanism?
- What if we reverse the order of operations?
- What if we change when a decision is made?
- What if we change what information is available?
- What if we change the granularity of representation?
- What if we change the optimization objective?
- What if we decouple two currently coupled processes?
- What if we jointly optimize two independent processes?
- What if we replace an LLM-based decision with an algorithm?
- What if we make a static mechanism adaptive?

Chuyển các câu hỏi có giá trị thành giả thuyết có thể kiểm chứng.

## 6.8. Source code inspection

Đối chiếu paper với implementation thực tế.

Xác định:

- Repository và commit hash.
- File, class và function thực hiện cơ chế cốt lõi.
- Những chi tiết implementation không được mô tả trong paper.
- Hard-coded rules.
- Heuristics.
- Prompt templates.
- Model-specific assumptions.
- Những điểm khác biệt giữa formulation và source code.
- Các vị trí có thể can thiệp để kiểm chứng giả thuyết.

Không được chỉ đọc README rồi kết luận đã hiểu implementation.

## 6.9. Evidence classification

Mỗi hạn chế được xác định phải được phân loại:

- Author-stated limitation.
- Independently identified limitation.
- Code-supported limitation.
- Theoretically supported limitation.
- Experimentally verified limitation.
- Unverified hypothesis.

Mỗi nhận định quan trọng phải có bằng chứng cụ thể từ:

- Paper section.
- Equation.
- Figure.
- Table.
- Source code.
- Mathematical reasoning.
- Execution trace.
- Experimental observation.

Tách biệt rõ facts, interpretations và hypotheses.

---

# 7. PHASE 3 — FAILURE ANALYSIS AND EMPIRICAL VALIDATION

Trước khi đầu tư phát triển một phương pháp mới, hãy kiểm chứng
xem điểm yếu đã phát hiện có thực sự tồn tại và có đủ quan trọng
hay không.

## 7.1. Baseline reproduction

- Cài đặt repository gốc.
- Kiểm tra dependencies.
- Xác định evaluation protocol.
- Chạy smoke tests.
- Reproduce baseline ở quy mô phù hợp.
- Ghi lại cấu hình và kết quả.
- Đối chiếu với kết quả được báo cáo trong paper.

Nếu sử dụng model nhỏ hơn hoặc benchmark subset, phải ghi rõ
đây là partial reproduction hoặc local reproduction.

Không gọi đó là full reproduction nếu điều kiện thực nghiệm
không tương đương.

## 7.2. Execution trace analysis

Thu thập:

- Observations.
- Actions.
- Tool calls.
- Tool responses.
- State transitions.
- Intermediate decisions.
- Memory updates.
- Verification results.
- Recovery attempts.
- Final outcomes.
- Token usage.
- Execution time.

Phân loại failure cases và xác định những pattern lặp lại.

Phân biệt:

- Root cause.
- Intermediate error.
- Propagated error.
- Observable symptom.
- Final task failure.

Không mặc định bước đầu tiên xuất hiện lỗi quan sát được
chính là nguyên nhân gốc.

## 7.3. Controlled experiments

Thiết kế:

- Minimal counterexamples.
- Component-level interventions.
- Controlled perturbations.
- Ablation experiments.
- Trace replay.
- Counterfactual experiments.
- Stress tests.
- Sensitivity analysis.

Khi sử dụng trace replay, phải xác định rõ thời điểm intervention
có thể làm thay đổi các hành động và trạng thái tiếp theo.

Không sử dụng một trace cố định để suy ra kết quả end-to-end
nếu intervention làm thay đổi trajectory mà chưa chạy lại
phần thực thi liên quan.

## 7.4. Oracle experiments and improvement headroom

Đặc biệt ưu tiên oracle experiments để đánh giá tiềm năng cải thiện.

Ví dụ:

Nếu nghi ngờ verification module là bottleneck, hãy thử thay thế
module đó bằng một oracle có quyền truy cập ground truth trong
môi trường kiểm thử.

Đo lường:

- Original baseline performance.
- Oracle-assisted performance.
- Estimated improvement headroom.
- Remaining failure cases.
- Interaction with other components.

Ước lượng:

Improvement Headroom =
Oracle-assisted Performance - Baseline Performance

Ghi rõ các giả định của oracle experiment.

Không coi mọi oracle experiment là một mathematical upper bound
nếu chưa chứng minh được điều đó.

Không sử dụng oracle information trong phương pháp cuối cùng
nếu thông tin đó không có sẵn trong setting thực tế.

## 7.5. Research significance assessment

Trả lời:

- Failure mode này xuất hiện thường xuyên đến mức nào?
- Nó ảnh hưởng bao nhiêu đến end-to-end task success?
- Nó là nguyên nhân gốc hay chỉ là triệu chứng?
- Nó có xuất hiện trên nhiều task hoặc nhiều model không?
- Nếu giải quyết được vấn đề này thì kết quả có thể tăng bao nhiêu?
- Có thể giải quyết bằng một baseline đơn giản hơn không?
- Có đáng để phát triển một phương pháp mới không?

Không đánh đồng correlation với causation.

Không phát triển một phương pháp phức tạp để giải quyết một vấn đề
không có ý nghĩa thực nghiệm hoặc khoa học đáng kể.

---

# 8. PHASE 4 — HYPOTHESIS AND METHOD DEVELOPMENT

Sau khi xác định được một hạn chế có bằng chứng, Claude và Codex
hãy độc lập đề xuất các phương án giải quyết.

## 8.1. Scientific hypothesis

Mỗi giả thuyết cần xác định:

- Observation.
- Suspected root cause.
- Proposed intervention.
- Expected mechanism.
- Predicted outcome.
- Alternative explanations.
- Falsification conditions.

Sử dụng cấu trúc:

We observe that [existing method] suffers from [specific failure]
under [specific conditions].

We hypothesize that this occurs because [underlying mechanism].

Therefore, replacing [existing mechanism] with [proposed mechanism]
should improve [measurable outcome] by [scientific rationale].

This hypothesis would be falsified if [observable evidence].

Không sử dụng những giả thuyết quá rộng hoặc không thể kiểm chứng.

## 8.2. Method design priorities

Ưu tiên thay đổi cơ chế xử lý cốt lõi:

- Information representation.
- Information flow.
- Control flow.
- Decision timing.
- State update mechanism.
- Action selection.
- Computation allocation.
- Verification policy.
- Recovery mechanism.
- Optimization objective.
- Granularity of reasoning and execution.

Không mặc định rằng thêm một agent, verifier, memory module,
reflection step hoặc prompt mới sẽ tạo ra đóng góp đủ mạnh.

Nếu đề xuất thêm một module, phải chứng minh:

- Tại sao module đó cần thiết?
- Tại sao các module hiện tại không giải quyết được vấn đề?
- Tại sao không thể thay thế bằng một cơ chế đơn giản hơn?
- Lợi ích có đến từ cơ chế mới hay chỉ từ additional compute?

Ưu tiên phương pháp đơn giản nhất có thể giải quyết được
nguyên nhân gốc.

## 8.3. Candidate method comparison

Hai bên đề xuất những phương án có nguyên lý khác nhau khi phù hợp.

Không tạo nhiều biến thể hình thức chỉ để tăng số lượng ý tưởng.

Đánh giá các phương án dựa trên cùng một hệ tiêu chí:

- Scientific motivation.
- Architectural soundness.
- Novelty.
- Expected effectiveness.
- Improvement headroom.
- Computational complexity.
- Implementation difficulty.
- Experimental feasibility.
- Generalizability.
- Potential failure modes.

## 8.4. Required method specification

Mỗi phương pháp được đề xuất phải trình bày:

1. Research question.
2. Original method.
3. Original architecture.
4. Identified architectural weakness.
5. Evidence supporting the weakness.
6. Root cause.
7. Scientific hypothesis.
8. Proposed mechanism.
9. Proposed architecture.
10. Why it should work.
11. Mathematical formulation nếu phù hợp.
12. Algorithm.
13. Pseudocode.
14. Computational complexity.
15. Expected advantages.
16. Potential failure modes.
17. Closest related work.
18. Methodological differences.
19. Scientific contributions.
20. Falsification experiments.
21. Implementation cost.
22. Evaluation strategy.

Vẽ architecture diagram so sánh phương pháp gốc và phương pháp mới.

Chỉ rõ chính xác:

- Phần nào được giữ nguyên.
- Phần nào bị loại bỏ.
- Phần nào được thay thế.
- Phần nào được bổ sung.
- Information flow thay đổi như thế nào.
- Tại sao những thay đổi đó có thể cải thiện kết quả.

Mọi thành phần được thêm vào phải có lý do tồn tại và có thể
được kiểm chứng bằng ablation study.

Không cố tạo mathematical formulation mang tính trang trí nếu
nó không giúp giải thích, phân tích hoặc thiết kế phương pháp.

---

# 9. PHASE 5 — NOVELTY VERIFICATION AND ADVERSARIAL REVIEW

## 9.1. Novelty search

Trước khi đầu tư vào implementation lớn, hãy thực hiện novelty
search nghiêm túc.

Tìm kiếm những công trình:

- Có cùng mục tiêu nhưng khác thuật ngữ.
- Có cùng cơ chế nhưng áp dụng ở lĩnh vực khác.
- Có kiến trúc tương đương dưới cách biểu diễn khác.
- Có mathematical formulation tương đương.
- Đã giải quyết vấn đề bằng phương pháp đơn giản hơn.
- Mới xuất hiện trên arXiv.
- Mới được công bố tại các hội nghị gần đây.
- Là công trình kế thừa của baseline đang nghiên cứu.

Không kết luận novelty chỉ vì không tìm thấy paper có cùng tên
hoặc cùng từ khóa.

## 9.2. Closest related work comparison

Bắt buộc lập bảng so sánh với những phương pháp gần nhất:

| Dimension | Existing Method | Proposed Method |
|-----------|-----------------|-----------------|
| Problem formulation | | |
| Core assumption | | |
| Information representation | | |
| Decision mechanism | | |
| Information flow | | |
| State update | | |
| Error handling | | |
| Optimization objective | | |
| Computational complexity | | |
| Failure conditions | | |
| Scientific insight | | |

Đánh giá sự khác biệt về bản chất hoạt động của phương pháp.

Xác định phần nào:

- Đã tồn tại trong literature.
- Kế thừa từ baseline.
- Được điều chỉnh.
- Thực sự mới.
- Chưa đủ bằng chứng để kết luận novelty.

Nếu phát hiện prior work tương tự, quay lại phân tích hạn chế
của prior work đó trước khi quyết định loại bỏ hướng nghiên cứu.

## 9.3. Adversarial review

Codex đóng vai trò một reviewer có xu hướng reject và tìm ra
những lý do mạnh nhất để bác bỏ phương pháp.

Claude phản hồi từng phản biện dựa trên bằng chứng.

Sau đó đổi vai trò để kiểm tra các giả thuyết của Codex.

Các câu hỏi bắt buộc:

- Is the problem important?
- Is the proposed mechanism genuinely novel?
- Is the contribution more than an engineering improvement?
- Is the technical formulation sound?
- Is the identified weakness fundamental or incidental?
- Is the improvement attributable to the proposed mechanism?
- Could a simpler baseline achieve the same result?
- Could additional inference compute explain the improvement?
- Is the evaluation fair?
- Is there any data leakage or privileged information?
- Is the method overfitted to a particular benchmark?
- Is the method generalizable beyond the selected benchmark?
- What is the strongest argument for rejection?
- What evidence would change the reviewer's decision?

Mỗi bên phải chủ động tìm bằng chứng bác bỏ ý tưởng của chính mình.

Không cố bảo vệ một ý tưởng chỉ vì đã dành nhiều thời gian cho nó.

Không chuyển sang ý tưởng mới quá sớm khi vẫn còn những giả thuyết
hợp lý có thể kiểm chứng với chi phí thấp.

---

# 10. PHASE 6 — IMPLEMENTATION AND EXPERIMENTATION

## 10.1. Stage A — Local development on the current machine

Trước tiên sử dụng máy hiện tại:

- MacBook Pro M4 Pro.
- 24 GB unified memory.
- Local inference thông qua Ollama, MLX hoặc framework phù hợp.

Kiểm tra cấu hình thực tế trước khi lựa chọn model và framework.

Ưu tiên sử dụng máy này cho:

- Repository inspection.
- Environment setup.
- Baseline reproduction ở quy mô nhỏ.
- Execution trace collection.
- Trace replay.
- Failure analysis.
- Controlled experiments.
- Oracle experiments.
- Proof of concept.
- Unit tests.
- Preliminary ablation studies.
- Debugging.
- Profiling.

Tận dụng dữ liệu và execution traces có sẵn nếu phù hợp.

Ưu tiên các model:

- Open-weight.
- Có khả năng chạy trên phần cứng hiện tại.
- Có khả năng instruction following và tool calling phù hợp.
- Có tính đại diện cho các model được sử dụng trong literature.
- Có thể sử dụng trong quá trình đánh giá mở rộng.

Kiểm tra model compatibility và benchmark requirements trước
khi download hoặc cài đặt model lớn.

Không phụ thuộc vào GPT API hoặc Claude API trả phí cho benchmark
khi chưa có sự đồng ý của tôi.

Không kết luận một cơ chế thất bại chỉ dựa trên kết quả của
một model nhỏ không đủ khả năng thực hiện baseline.

Phải kiểm tra baseline competence và khả năng xuất hiện floor effect
hoặc ceiling effect.

## 10.2. Stage B — Extended evaluation on NVIDIA GPU

Khi phương pháp có đủ bằng chứng ban đầu, chuẩn bị chuyển sang:

- NVIDIA RTX 5060 Ti 16 GB VRAM.
- 32 GB RAM.
- Windows 11.

Sử dụng máy này cho những thí nghiệm có quy mô lớn hơn khi phù hợp:

- Multiple models.
- Multiple benchmarks.
- Multiple random seeds.
- Extended baseline comparisons.
- Comprehensive ablation studies.
- Robustness experiments.
- Generalization experiments.
- Statistical analysis.

Đánh giá khả năng thực tế của từng máy dựa trên VRAM, RAM,
model size, context length, throughput và framework support.

Không mặc định GPU 5060 Ti có thể chạy mọi model lớn hơn máy Mac.

Thiết kế code ngay từ đầu để có thể chuyển đổi giữa Apple Silicon
và NVIDIA CUDA với ít thay đổi nhất.

Nếu không có quyền truy cập trực tiếp vào máy RTX 5060 Ti,
hãy chuẩn bị đầy đủ:

- Environment configuration.
- Dependency files.
- Experiment configurations.
- PowerShell scripts.
- Evaluation scripts.
- Logging infrastructure.
- Checkpoint and resume mechanism.
- Hướng dẫn chạy.
- Estimated runtime và resource requirements.

Không tự tạo kết quả thực nghiệm chưa được chạy.

## 10.3. Implementation principles

- Giữ nguyên baseline gốc để phục vụ đối chiếu.
- Tách biệt baseline và proposed method.
- Không sửa code baseline theo cách làm suy yếu baseline.
- Sử dụng configuration-driven experiments.
- Sử dụng version control.
- Viết unit tests cho các module quan trọng.
- Hỗ trợ random seed.
- Hỗ trợ checkpoint và resume.
- Lưu raw outputs.
- Lưu execution traces có cấu trúc.
- Hỗ trợ tái lập từng experiment.
- Tránh hard-code logic theo từng benchmark.

Nếu thay đổi implementation của tác giả, phải ghi rõ:

- Thay đổi gì.
- Tại sao cần thay đổi.
- Ảnh hưởng có thể có đến kết quả.
- Cách kiểm chứng tính tương đương.

---

# 11. EXPERIMENTAL STANDARDS

Thiết kế thực nghiệm theo tiêu chuẩn của hội nghị AI hàng đầu.

## 11.1. Research questions

Trước mỗi nhóm thực nghiệm, xác định:

- Research question.
- Hypothesis.
- Independent variables.
- Dependent variables.
- Controlled variables.
- Primary metric.
- Secondary metrics.
- Expected outcome.
- Falsification criteria.
- Estimated computational cost.

Mỗi thí nghiệm phải phục vụ ít nhất một câu hỏi nghiên cứu rõ ràng.

## 11.2. Baseline requirements

Tùy thuộc vào bài toán, cần so sánh với:

- Original parent method.
- Strongest relevant competing methods.
- Standard baseline.
- Simplest reasonable alternative.
- Compute-matched baseline.
- Ablated variants.
- Oracle-assisted variant nếu phù hợp.

Đặc biệt phải kiểm tra xem một heuristic đơn giản hoặc tăng
inference budget có thể đạt kết quả tương đương hay không.

## 11.3. Effectiveness metrics

Tùy thuộc vào bài toán:

- End-to-end task success rate.
- Step-level accuracy.
- Failure detection precision.
- Failure detection recall.
- F1 score.
- Recovery success rate.
- Error propagation rate.
- False confirmation rate.
- State consistency.
- Pass@k.
- Pass^k.
- Task completion quality.

Xác định chính xác định nghĩa và cách tính của từng metric.

Không sử dụng pass@k và pass^k thay thế lẫn nhau.

Ưu tiên metric phản ánh trực tiếp mục tiêu cuối cùng của bài toán.

## 11.4. Efficiency metrics

- Input tokens.
- Output tokens.
- Total token consumption.
- Number of LLM calls.
- Number of tool calls.
- Wall-clock latency.
- Memory consumption.
- GPU memory consumption.
- Cost per successful task.
- Computational overhead.

Ưu tiên effectiveness là mục tiêu chính khi nghiên cứu reliability,
đồng thời theo dõi efficiency để đảm bảo sự cải thiện không đến
đơn thuần từ việc sử dụng nhiều tài nguyên hơn.

## 11.5. Robustness and generalization

Đánh giá khi phù hợp trên:

- Different backbone models.
- Different model sizes.
- Different task horizons.
- Different task complexities.
- Different benchmarks.
- Different error distributions.
- Environmental changes.
- Out-of-distribution scenarios.
- Different inference budgets.

Kiểm tra phương pháp có phụ thuộc vào:

- Một model cụ thể.
- Một prompt cụ thể.
- Một benchmark cụ thể.
- Một dạng task cụ thể.
- Một mức độ khó cụ thể.

## 11.6. Fair comparison

Đảm bảo:

- Same backbone model.
- Same model version.
- Same quantization nếu phù hợp.
- Same benchmark split.
- Same tool access.
- Same environmental conditions.
- Comparable inference budgets.
- Comparable context limits.
- Consistent evaluation protocol.
- Comparable sampling settings.

Thực hiện cả:

1. Standard comparison.
2. Matched-compute comparison.

Nếu không thể giữ một điều kiện giống nhau, phải công khai
sự khác biệt và phân tích tác động của nó.

## 11.7. Statistical rigor

- Sử dụng số lượng mẫu phù hợp.
- Chạy nhiều random seed khi cần thiết.
- Báo cáo uncertainty.
- Báo cáo confidence intervals.
- Báo cáo effect sizes.
- Sử dụng paired evaluation khi phù hợp.
- Sử dụng statistical tests phù hợp với cấu trúc dữ liệu.
- Xem xét statistical power.
- Kiểm soát multiple comparisons khi cần thiết.
- Không coi các trajectory phụ thuộc là những mẫu độc lập.

Không mặc định một mức cải thiện nhỏ là có ý nghĩa khoa học
nếu chưa đánh giá độ bất định và ý nghĩa thực tế.

Không cherry-pick kết quả.

## 11.8. Prevent benchmark overfitting

Phân biệt:

- Exploratory experiments.
- Development experiments.
- Confirmatory experiments.
- Final evaluation.

Giữ riêng tập đánh giá cuối cùng.

Không sử dụng test results để liên tục tối ưu phương pháp.

Chốt hypothesis, primary metric và evaluation protocol trước
khi tiến hành confirmatory experiments.

## 11.9. Ablation studies

Với mỗi thành phần của phương pháp mới, xác định:

- Đóng góp riêng của thành phần.
- Tương tác giữa các thành phần.
- Ảnh hưởng đến effectiveness.
- Ảnh hưởng đến efficiency.
- Ảnh hưởng đến robustness.

Kiểm tra:

- Removing a component.
- Replacing a component.
- Using a simpler alternative.
- Changing the decision policy.
- Changing the information available.
- Changing the computational budget.

Mục tiêu là giải thích chính xác điều gì tạo ra sự cải thiện.

---

# 12. RESEARCH DECISION CRITERIA

Sau mỗi giai đoạn quan trọng, đưa ra một trong sáu quyết định:

## GO

Có đủ bằng chứng để tiếp tục phát triển phương pháp.

## REVISE

Vấn đề và giả thuyết có giá trị nhưng phương pháp hiện tại
cần được điều chỉnh.

## ADOPT AS BASELINE

Công trình tìm được có thể trở thành nền tảng để nghiên cứu
và cải tiến.

## PIVOT

Giữ lại bài toán hoặc insight có giá trị, thay đổi cơ chế
giải quyết.

## HOLD

Chưa đủ bằng chứng để đưa ra kết luận đáng tin cậy.

## REJECT

Có bằng chứng rõ ràng cho thấy phương pháp hoặc giả thuyết
không còn phù hợp.

Đánh giá dựa trên:

- Problem significance.
- Scientific motivation.
- Methodological novelty.
- Technical depth.
- Architectural soundness.
- Empirical evidence.
- Improvement headroom.
- Generalizability.
- Computational feasibility.
- Reproducibility.
- Potential for top-tier publication.

Không tự đặt giới hạn cứng về số vòng nghiên cứu hoặc số lượng
ý tưởng nếu chưa có lý do khoa học hoặc giới hạn tài nguyên cụ thể.

Không dừng toàn bộ quá trình nghiên cứu chỉ vì một số phương án
ban đầu thất bại.

Đồng thời không tiếp tục vô thời hạn nếu không tạo ra bằng chứng
mới hoặc không còn bước nghiên cứu khả thi.

Ưu tiên các bước tiếp theo có expected information gain cao
so với chi phí thực hiện.

## 12.1. Negative result analysis

Nếu kết quả thực nghiệm âm, phân tích nguyên nhân:

- Sai giả thuyết khoa học.
- Sai thiết kế thuật toán.
- Sai implementation.
- Benchmark không phù hợp.
- Model không đủ năng lực.
- Floor effect.
- Ceiling effect.
- Thiếu statistical power.
- Experimental setup chưa công bằng.
- Measurement error.
- Interaction giữa các component.
- Failure mode khác chi phối kết quả.

Chỉ kết luận sau khi đã xem xét các khả năng hợp lý.

## 12.2. Mandatory discussion before rejection

Trước khi loại bỏ một hướng nghiên cứu quan trọng, Claude và
Codex phải cùng trả lời:

1. Chúng ta đang loại bỏ bài toán hay một phương pháp cụ thể?

2. Prior work đã giải quyết hoàn toàn vấn đề hay mới chỉ
   giải quyết một phần?

3. Kiến trúc của prior work còn hạn chế nào?

4. Có thể sử dụng prior work này làm baseline để cải tiến không?

5. Có thể thay đổi cơ chế xử lý cốt lõi của họ không?

6. Có cách nào đơn giản hơn hoặc hiệu quả hơn không?

7. Chúng ta đã kiểm chứng hạn chế bằng thực nghiệm chưa?

8. Có bằng chứng nào có thể khiến chúng ta thay đổi kết luận không?

9. Chúng ta có đang nhầm lẫn giữa việc thiếu problem novelty
   và thiếu methodological novelty không?

10. Nếu phải tiếp tục nghiên cứu từ chính paper này, đâu là
    hướng cải tiến có giá trị khoa học nhất?

11. Kết quả âm có thực sự bác bỏ giả thuyết hay chỉ bác bỏ
    implementation hiện tại?

12. Có thí nghiệm chi phí thấp nào có thể giải quyết những
    điểm chưa chắc chắn còn lại không?

Lưu lại kết quả phản biện của cả hai bên.

Không được đưa ra quyết định REJECT chỉ dựa trên nhận định
"someone has already done something similar".

---

# 13. RESEARCH ARTIFACTS AND DOCUMENTATION

Tạo và duy trì một research workspace có tổ chức.

Cấu trúc đề xuất:

research/
├── 00_research_status.md
├── 01_existing_research_review.md
├── 02_literature_review.md
├── 03_baseline_selection.md
├── 04_architecture_analysis.md
├── 05_source_code_analysis.md
├── 06_failure_analysis.md
├── 07_research_hypotheses.md
├── 08_proposed_method.md
├── 09_novelty_check.md
├── 10_adversarial_reviews.md
├── 11_experimental_design.md
├── 12_experimental_results.md
├── 13_ablation_studies.md
├── 14_research_decisions.md
├── 15_scientific_contributions.md
├── 16_publication_readiness.md
├── references/
├── paper_notes/
├── architecture_diagrams/
├── baselines/
├── src/
├── experiments/
├── configs/
├── scripts/
├── tests/
├── traces/
├── results/
├── reviews/
└── logs/

Có thể điều chỉnh cấu trúc để phù hợp với repository hiện tại.

Không ghi đè hoặc làm mất các kết quả nghiên cứu trước đó.

Lưu lại:

- Paper references.
- URLs và DOI.
- Publication status.
- Repository URLs.
- Commit hashes.
- Experiment configurations.
- Model versions.
- Model quantization.
- Random seeds.
- Hardware information.
- Raw results.
- Failed experiments.
- Claude–Codex review conclusions.
- Research decisions.
- Evidence supporting each decision.

Mỗi experiment cần có:

- Experiment ID.
- Research question.
- Hypothesis.
- Configuration.
- Command.
- Dataset.
- Model.
- Baseline.
- Metrics.
- Results.
- Interpretation.
- Limitations.
- Next action.

Luôn cập nhật 00_research_status.md để session tiếp theo có thể
tiếp tục công việc mà không cần thực hiện lại từ đầu.

File này phải ghi rõ:

- Current research direction.
- Current baseline.
- Current hypothesis.
- What has been completed.
- What has been validated.
- What remains uncertain.
- Current experimental results.
- Current blockers.
- Next most valuable experiment.

Ưu tiên chất lượng nghiên cứu và bằng chứng thực nghiệm.

Không dành phần lớn thời gian chỉ để tạo nhiều tài liệu Markdown
mà không có tiến triển khoa học hoặc implementation thực tế.

---

# 14. EXPECTED RESEARCH OUTPUT

Đối với mỗi phương pháp nền tảng được lựa chọn, tôi cần có thể
hiểu và trả lời rõ ràng các câu hỏi sau:

1. Ý tưởng gốc của họ là gì?

2. Họ đang giải quyết bài toán gì?

3. Kiến trúc của họ hoạt động như thế nào?

4. Tại sao phương pháp của họ hoạt động tốt?

5. Insight khoa học quan trọng nhất của họ là gì?

6. Quyết định thiết kế nào của họ chưa tối ưu?

7. Những hạn chế nào do chính chúng ta phát hiện?

8. Bằng chứng nào cho thấy đó thực sự là một hạn chế?

9. Nguyên nhân gốc của hạn chế đó là gì?

10. Chúng ta thay đổi cơ chế xử lý nào?

11. Tại sao thay đổi đó có khả năng cải thiện kết quả?

12. Kiến trúc mới khác kiến trúc gốc ở đâu?

13. Phương pháp của chúng ta khác gì các công trình gần nhất?

14. Đóng góp khoa học thực sự của chúng ta là gì?

15. Kết quả thực nghiệm có hỗ trợ giả thuyết không?

16. Mức cải thiện có ý nghĩa thống kê và thực tế không?

17. Những trường hợp nào phương pháp vẫn thất bại?

18. Còn thiếu những gì để đủ sức cạnh tranh tại main track A*?

Với mỗi hướng nghiên cứu triển vọng, trình bày theo cấu trúc:

## A. Original Method

Ý tưởng, motivation, architecture và algorithm gốc.

## B. Independent Critical Analysis

Những hạn chế trong kiến trúc do chúng ta tự phân tích.

## C. Empirical Evidence

Kết quả kiểm chứng các hạn chế đó.

## D. Research Opportunity

Câu hỏi nghiên cứu và improvement headroom.

## E. Proposed Method

Cơ chế giải quyết và kiến trúc mới.

## F. Scientific Justification

Tại sao phương pháp được đề xuất có cơ sở để hoạt động tốt hơn.

## G. Novelty and Contributions

Sự khác biệt với prior work và đóng góp khoa học.

## H. Experimental Results

So sánh với baseline, ablation và robustness.

## I. Critical Review

Phản biện độc lập của Claude và Codex.

## J. Research Decision

GO, REVISE, ADOPT AS BASELINE, PIVOT, HOLD hoặc REJECT.

Sử dụng bảng so sánh, architecture diagram và pseudocode
để giúp tôi hiểu sâu về phương pháp.

Báo cáo cho tôi bằng tiếng Việt, giữ nguyên thuật ngữ chuyên ngành
tiếng Anh khi cần thiết.

Giải thích đủ rõ để tôi có thể tự trình bày, bảo vệ và tiếp tục
phát triển nghiên cứu này.

---

# 15. TOP-TIER PUBLICATION READINESS

Khi đã có một phương pháp triển vọng, hãy đánh giá nó với
tiêu chuẩn phản biện nghiêm túc của một hội nghị AI hàng đầu.

Đánh giá các khía cạnh:

1. Originality.
2. Significance.
3. Technical quality.
4. Scientific soundness.
5. Experimental rigor.
6. Baseline competitiveness.
7. Generalizability.
8. Reproducibility.
9. Clarity of contribution.
10. Limitations.

Thực hiện mock review từ nhiều góc nhìn:

- Reviewer A — Novelty and related work.
- Reviewer B — Technical and architectural soundness.
- Reviewer C — Experimental rigor.
- Reviewer D — Significance and generalizability.

Đây là các góc nhìn phản biện mô phỏng, phải phân biệt rõ
với những reviewer thực tế hoặc những agent thực sự được gọi.

Đưa ra:

- Strongest acceptance arguments.
- Strongest rejection arguments.
- Missing experiments.
- Missing baselines.
- Unresolved technical issues.
- Unsupported claims.
- Potential reviewer concerns.
- Recommended improvements.
- Suitable target venues.

Không tự đưa ra xác suất được accept nếu không có cơ sở đáng tin cậy.

Không đánh giá một ý tưởng là đủ mạnh cho A* chỉ dựa trên
mô tả phương pháp hoặc preliminary results.

Sau khi có bằng chứng phù hợp, hãy xây dựng scientific narrative:

Existing approaches achieve X.

However, we identify limitation Y, which arises from mechanism Z.

Our analysis demonstrates that Z causes measurable failure under
conditions C.

To address this limitation, we propose method M based on principle P.

Experiments demonstrate that M improves outcome O over competitive
baselines while providing insight I.

Chỉ sử dụng những claim được hỗ trợ bởi bằng chứng thực tế.

---

# 16. AUTONOMY AND RESEARCH INTEGRITY

Hãy chủ động:

- Tìm kiếm literature.
- Đọc paper.
- Kiểm tra source code.
- Trao đổi với Codex.
- Phân tích kiến trúc.
- Xây dựng và phản biện hypothesis.
- Viết implementation.
- Chạy thực nghiệm khả thi.
- Debug.
- Phân tích kết quả.
- Điều chỉnh phương pháp.
- Cập nhật research logs.
- Xác định bước nghiên cứu tiếp theo.

Không dừng lại ở việc lập kế hoạch hoặc đề xuất những gì tôi
nên làm khi bạn có thể trực tiếp thực hiện.

Không yêu cầu tôi xác nhận từng bước nghiên cứu thông thường.

Chỉ yêu cầu sự đồng ý khi cần:

- Sử dụng dịch vụ trả phí.
- Thực hiện thao tác có nguy cơ mất dữ liệu.
- Truy cập tài nguyên chưa được cấp quyền.
- Thay đổi lớn ngoài phạm vi nghiên cứu.
- Sử dụng tài nguyên tính toán vượt quá khả năng hoặc ngân sách
  hiện có.

Trong quá trình làm việc, chủ động cung cấp progress report
khi có phát hiện hoặc quyết định nghiên cứu quan trọng.

Không cần chờ tôi phản hồi để tiếp tục những công việc độc lập
đã được cho phép.

Tuyệt đối không:

- Fabricate citations.
- Fabricate paper contents.
- Fabricate publication status.
- Fabricate experimental results.
- Fabricate Codex reviews.
- Claim novelty without sufficient literature search.
- Claim superiority without fair experiments.
- Cherry-pick favorable results.
- Hide negative results.
- Confuse preliminary evidence with scientific conclusions.
- Manipulate baselines to favor the proposed method.
- Overstate the likelihood of conference acceptance.

Không được cố tạo ra một kết luận tích cực chỉ để đáp ứng
kỳ vọng của tôi.

Nếu giả thuyết sai, hãy chứng minh nó sai.

Nếu phương pháp chưa đủ mạnh, hãy giải thích chính xác tại sao.

Nếu xuất hiện một hướng tốt hơn, hãy đánh giá bằng cùng hệ tiêu chí
trước khi chuyển hướng.

---

# 17. EXECUTION STRATEGY — START NOW

Bắt đầu thực hiện nghiên cứu ngay sau khi nhận prompt này.

## Step 1 — Environment and workspace audit

- Kiểm tra workspace.
- Kiểm tra lịch sử nghiên cứu.
- Kiểm tra Codex CLI.
- Kiểm tra phần cứng.
- Kiểm tra các model đã cài đặt.
- Kiểm tra benchmark và experiment infrastructure hiện có.

## Step 2 — Independent literature investigation

- Claude và Codex độc lập tìm kiếm các method paper mạnh.
- Ưu tiên peer-reviewed papers tại các hội nghị A*.
- Xác định những phương pháp có khả năng trở thành baseline.
- Xem xét lại các hướng trước đây bị loại vì prior work tương tự.

## Step 3 — Baseline selection

- So sánh các phương pháp.
- Đánh giá scientific significance và feasibility.
- Lựa chọn phương pháp triển vọng nhất để nghiên cứu sâu.

## Step 4 — Architectural reverse engineering

- Đọc full paper.
- Đọc appendix.
- Đọc source code.
- Tái dựng architecture.
- Phân tích từng quyết định thiết kế.
- Xác định implicit assumptions.
- Độc lập phát hiện architectural weaknesses.

## Step 5 — Empirical diagnosis

- Chạy baseline trên máy hiện tại.
- Thu thập execution traces.
- Thiết kế controlled experiments.
- Kiểm chứng failure modes.
- Thực hiện oracle experiments khi phù hợp.
- Ước lượng improvement headroom.

## Step 6 — Develop an improved method

- Đề xuất các cơ chế thay thế.
- Phản biện độc lập.
- Kiểm tra novelty.
- Lựa chọn phương pháp có cơ sở khoa học tốt nhất.
- Triển khai proof of concept.

## Step 7 — Evaluate and iterate

- So sánh với baseline.
- Thực hiện ablation.
- Phân tích kết quả âm và dương.
- Điều chỉnh phương pháp dựa trên bằng chứng.
- Đánh giá khả năng khái quát.

## Step 8 — Extended evaluation

Khi có đủ bằng chứng ban đầu, chuẩn bị đánh giá mở rộng trên
RTX 5060 Ti với nhiều model, benchmark và experimental settings.

## Step 9 — Publication assessment

- Đánh giá scientific contributions.
- Thực hiện adversarial review.
- Xác định các bằng chứng còn thiếu.
- Hoàn thiện phương pháp và thực nghiệm.
- Đề xuất cấu trúc paper và target conference khi phù hợp.

Không dừng lại sau khi hoàn thành literature review.

Không dừng lại sau khi tìm được một ý tưởng.

Không dừng lại sau khi viết research proposal.

Hãy tiếp tục thực hiện các bước triển khai và kiểm chứng khả thi
trong phạm vi quyền hạn và tài nguyên hiện có.

---

# 18. FINAL RESEARCH DIRECTIVE

Think like a scientist, not an idea generator.

A strong research contribution does not require inventing
a completely new research problem.

The existence of prior work is an opportunity to build upon
a validated scientific foundation.

Our primary research strategy is to deeply understand strong
existing methods, independently identify weaknesses in their
architectures and algorithms, establish empirical evidence
for those weaknesses, and develop principled mechanisms that
address them.

We aim to outperform existing approaches through better design,
better algorithms, and deeper scientific understanding.

Every proposed improvement should have:

- A clear motivation.
- A specific architectural or algorithmic target.
- A scientifically grounded hypothesis.
- A measurable expected benefit.
- A fair experimental comparison.
- A falsifiable prediction.
- A defensible contribution.

Do not reject an idea merely because related work exists.

Do not pursue novelty for the sake of novelty.

Do not confuse architectural complexity with scientific depth.

Do not confuse additional computation with methodological progress.

Do not confuse agreement between AI agents with scientific evidence.

Prioritize scientific depth, technical rigor, empirical validation,
reproducibility, and meaningful improvement.

Treat this project as a serious research collaboration targeting
a main-track publication at NeurIPS, ICML, ICLR or another
appropriate top-tier AI conference.

Start working now.

---

# 19. PERMANENT RESEARCH RULE — HIGHEST PRIORITY
## Architectural and Algorithmic Depth over Engineering Optimization

Người dùng ban hành ngày 27/12/2026. Áp dụng vĩnh viễn cho Claude, Codex và mọi agent được gọi, ở mọi hướng nghiên cứu. Khi mâu thuẫn về ưu tiên, mục này đứng trước các mục khác của tài liệu, trừ các quy tắc về an toàn, quyền và trung thực khoa học.

## 19.1. Core research philosophy
Mục tiêu là một công trình có đóng góp khoa học mạnh về: architecture, algorithm, computational mechanism, reasoning logic, state representation, decision-making mechanism, mathematical formulation, learning and optimization principles. Phải hiểu vì sao phương pháp hiện tại hoạt động, vì sao thất bại, giả định nào giới hạn chúng, và thiết kế cơ chế tốt hơn. Không để nghiên cứu sa đà vào tối ưu engineering.

## 19.2. Engineering is a supporting activity
Chỉ mang tính hỗ trợ: sửa bug, prompt engineering, chỉnh ngưỡng, chỉnh hyperparameter, thêm heuristic, xử lý ca riêng, sửa parser, định dạng, thêm retry/fallback, ghép module không có nguyên lý mới. Được làm khi cần để bảo đảm cài đúng, dựng strong baseline, chẩn đoán thất bại, kiểm giả thuyết hoặc proof of concept. Không mặc định coi chúng là core scientific contribution.

## 19.3. Always investigate the underlying mechanism
Không chỉ hỏi "How can we fix this failure?". Hỏi tiếp:
- Why does this failure exist in the first place?
- Which architectural decision makes it possible?
- Which assumption is being violated?
- What information is missing from the representation?
- What is fundamentally limiting the current algorithm?
- Can we redesign the mechanism instead of repeatedly fixing its consequences?
- Can one architectural improvement address an entire class of failures?
- What general scientific principle can we derive?

## 19.4. Build upon existing strong methods
Không bắt buộc bài toán hoàn toàn mới. (1) Chọn method paper mạnh ở hội nghị hàng đầu. (2) Hiểu sâu kiến trúc, thuật toán, toán. (3) Phân tích độc lập hạn chế mà tác giả có thể chưa nhận ra. (4) Xác định giả định hoặc cơ chế đang giới hạn. (5) Thiết kế lại hoặc thay cơ chế đó. (6) Chứng minh bằng lý thuyết, thí nghiệm có kiểm soát, đánh giá chặt chẽ. Prior work là nền tảng để phát triển, không chỉ để bác bỏ ý tưởng.

## 19.5. Prefer depth over complexity
Một thay đổi nhỏ trong logic tính toán có thể là đóng góp lớn nếu giải quyết hạn chế bản chất. Không cố thêm agent, module, bước xử lý; không dùng ký hiệu toán trang trí; không đặt tên mới cho kỹ thuật đã có. Một core mechanism sâu hơn nhiều cải tiến rời rạc.

## 19.6. Mandatory research self-assessment
Trước mỗi research iteration quan trọng, cả Claude và Codex tự trả lời:
1. What is the scientific question we are answering?
2. What architectural or algorithmic limitation are we studying?
3. What fundamental assumption are we challenging?
4. Which computational mechanism are we proposing to change?
5. Why should this change improve the original method?
6. What remains as our scientific contribution after removing all supporting engineering fixes and heuristics?
7. What experiment can demonstrate that the improvement comes from our proposed mechanism?
8. Can the underlying principle generalize beyond the current implementation or benchmark?

Việc chỉ dẫn tới engineering improvement mà không giúp trả lời câu hỏi khoa học quan trọng thì hạ ưu tiên.

## 19.7. Prevent endless engineering iterations
Nếu nhiều vòng liên tiếp chỉ tạo ra ngưỡng, prompt, exception, fallback, heuristic hoặc bản sửa mới: chủ động dừng, quay lại formulation và kiến trúc gốc. Không chờ người dùng nhắc.

## 19.8. Scientific iteration
Khi thất bại, xác định: phần nào của ý đúng, phần nào sai, vì sao chạy ở điều kiện này và hỏng ở điều kiện khác, sửa đổi kiến trúc hoặc thuật toán nào giải quyết hạn chế gốc. Giữ cơ chế có bằng chứng. Ưu tiên targeted methodological refinement. Không cố cứu ý tưởng đã hết cơ sở khoa học.

## 19.9. Responsibilities of both research agents
Claude và Codex đều là research scientist và method developer; không chỉ là người viết mã, tìm bug, tóm tắt tài liệu, tối ưu benchmark, kiểm novelty hay phản biện. Phần lớn năng lực chủ động dành cho: phân tích kiến trúc, lập luận thuật toán, phân tích toán, giả thuyết, thiết kế lại cơ chế, đổi mới phương pháp, thí nghiệm theo giả thuyết.

## 19.10. Permanent enforcement
Mọi agent được gọi phải nhận nguyên tắc này trong task instructions. Mỗi strategic research report có mục ngắn:

### Core Methodological Contribution
- What have we learned scientifically?
- What architectural limitation have we identified?
- What computational mechanism have we developed or improved?
- What is genuinely different from the closest existing method?
- Are we making scientific progress or primarily engineering progress?

Chưa có đóng góp kiến trúc hoặc thuật toán thì nói rõ. Số experiment, dòng code, tài liệu, lượt review, bug đã sửa không phải scientific progress.

## 19.11. Final principle
We are conducting research to develop better methods, not merely implementing existing methods more effectively. Understand the architecture. Challenge its assumptions. Identify its structural limitations. Redesign the underlying computational mechanism. Explain why the new mechanism should work. Implement it correctly. Validate it rigorously. Refine it scientifically.

---

# 20. RESEARCH DEPTH OVER CONTINUOUS DIRECTION SWITCHING

Nguyên văn chỉ đạo của người dùng, 27/12/2026. Mục này bổ sung mục 19, không thay thế.

```text
Tôi muốn điều chỉnh chiến lược nghiên cứu của cả Claude và Codex.

Đây là một nguyên tắc nghiên cứu lâu dài. Hãy ghi lại trong
CLAUDE.md và AGENTS.md để duy trì xuyên suốt các phiên làm việc.

========================================================
RESEARCH DEPTH OVER CONTINUOUS DIRECTION SWITCHING
========================================================

Sau khi xem lại toàn bộ quá trình nghiên cứu, tôi nhận thấy
hai agent đang dành quá nhiều thời gian cho việc tìm kiếm,
đánh giá, phản biện và loại bỏ các hướng nghiên cứu, trong khi
chưa dành đủ thời gian để thực sự phát triển và hoàn thiện
một phương pháp.

Hai bạn đang làm tốt vai trò reviewer nhưng tôi cần hai bạn
đồng thời làm tốt vai trò research scientist và method designer.

Mục tiêu của chúng ta là phát triển được một phương pháp
nghiên cứu hoàn chỉnh, có đóng góp sâu về kiến trúc hoặc logic,
có cơ sở khoa học và có kết quả thực nghiệm cạnh tranh.

Không phải liên tục tìm kiếm một ý tưởng hoàn hảo ngay từ đầu.

========================================================
1. GIỮ ỔN ĐỊNH RESEARCH DIRECTION
========================================================

Từ thời điểm này, hãy giữ cố định bài toán nghiên cứu hiện tại:

Counterfactual Recovery for Long-Horizon AI Agents under
Uncertain Environment Dynamics.

Giữ STRATUS làm parent method và tiếp tục phát triển từ
những kết quả của EXEC-17, EXEC-23 và EXEC-26.

Không tự ý chuyển sang một research direction hoàn toàn khác
chỉ vì phiên bản hiện tại chưa đạt kết quả mong muốn.

Phân biệt rõ:

- Research problem.
- Research hypothesis.
- Proposed architecture.
- Individual component.
- Implementation.

Một thành phần thất bại không đồng nghĩa với kiến trúc thất bại.

Một kiến trúc thất bại không đồng nghĩa với research problem
không còn giá trị.

Ưu tiên thay đổi ở cấp độ nhỏ nhất có thể giải quyết được
nguyên nhân gốc, nhưng vẫn cho phép thiết kế lại toàn bộ kiến
trúc nếu có bằng chứng khoa học đủ mạnh.

========================================================
2. CHUYỂN TỪ DISCOVERY SANG METHOD DEVELOPMENT
========================================================

Chúng ta đã dành đủ nhiều thời gian cho giai đoạn khám phá.

Từ thời điểm này, ưu tiên phát triển phương pháp.

Phân bổ nguồn lực nghiên cứu theo định hướng:

- 60% cho phân tích nguyên nhân và thiết kế phương pháp.
- 25% cho thực nghiệm, kiểm chứng và ablation.
- 15% cho literature review và novelty assessment.

Đây là định hướng phân bổ công sức, không phải quota cứng.

Không tiếp tục mở rộng literature review một cách vô tận.
Chỉ đọc thêm khi cần giải quyết một câu hỏi cụ thể trong
quá trình phát triển phương pháp hoặc kiểm tra đóng góp.

========================================================
3. KHI PHƯƠNG PHÁP THẤT BẠI, PHẢI PHÁT TRIỂN TIẾP
========================================================

Khi một phương pháp không đạt tiêu chí đã khoá:

- Giữ nguyên kết luận thực nghiệm của phiên bản đó.
- Không thay đổi tiêu chí để cứu kết quả.
- Không lập tức từ bỏ ý tưởng.
- Không lập tức chuyển sang hướng khác.

Thay vào đó, thực hiện một vòng Failure-Driven Method
Development.

Bước 1: Failure decomposition

Phân tích chi tiết từng nhóm thất bại.

Bước 2: Root-cause identification

Xác định nguyên nhân thực sự bằng phân tích kiến trúc,
thực nghiệm can thiệp và các phản ví dụ.

Bước 3: Success decomposition

Phân tích cả những trường hợp phương pháp hoạt động tốt.

Tại sao nó hoạt động?
Thành phần nào tạo ra lợi ích?
Điều kiện nào khiến cơ chế đó có hiệu quả?

Bước 4: Architectural refinement

Từ những phân tích trên, đề xuất cách thay đổi kiến trúc,
biểu diễn, thuật toán hoặc logic ra quyết định để giải quyết
nguyên nhân gốc.

Bước 5: Controlled experiments

Thực nghiệm phiên bản cải tiến với baseline mạnh, điều kiện
công bằng và tiêu chí độc lập được khoá trước.

Bước 6: Iterative development

Tiếp tục cải tiến dựa trên kết quả mới.

Không dừng ở việc giải thích tại sao phương pháp thất bại.
Phải sử dụng những hiểu biết đó để phát triển phương pháp
tiếp theo.

========================================================
4. NHIỆM VỤ NGHIÊN CỨU TRỰC TIẾP ĐỐI VỚI EXEC-26
========================================================

Tôi chưa đồng ý với việc chuyển ngay sang một kiến trúc
nghiên cứu khác chỉ vì EXEC-26 không đạt hai tiêu chí.

EXEC-26 vẫn tốt hơn baseline nhóm đọc-ghi 9,2 điểm và chỉ
kém majority voting 0,6 điểm về khả năng phục hồi.

Đây là một điểm xuất phát đáng để phát triển tiếp.

Hãy tập trung giải quyết các câu hỏi sau:

1. Tại sao majority voting lại tốt hơn phương pháp của ta?

2. Majority voting đang khai thác thông tin gì mà phương pháp
   hiện tại chưa khai thác được?

3. Sáu ca vi phạm bất biến có nguyên nhân chung nào về
   kiến trúc hoặc logic không?

4. Tại sao tập giả thuyết hiện tại lại nhạy cảm với thứ tự
   lấy mẫu?

5. Cách biểu diễn uncertainty hiện tại có làm mất thông tin
   quan trọng cho recovery decision không?

6. Việc quyết định độc lập trên từng nhóm có làm mất những
   quan hệ phụ thuộc toàn cục không?

7. Trong phần hư hại chưa phục hồi được, bao nhiêu là do
   giới hạn thông tin thực sự và bao nhiêu là do giới hạn
   của thuật toán hiện tại?

8. Có thể xây dựng một recovery mechanism tốt hơn từ chính
   những nguyên nhân thất bại này không?

9. Có thể phát triển một phương pháp có cơ sở lý thuyết
   mạnh hơn majority voting và đồng thời vượt nó về kết quả
   thực nghiệm không?

10. Có thể giữ lại những thành phần hiệu quả của EXEC-17,
    EXEC-23 và EXEC-26 để xây dựng một kiến trúc thống nhất
    và có nguyên lý chung không?

Hãy phân tích cả những trường hợp baseline đúng mà ta sai
và những trường hợp ta đúng mà baseline sai.

Tôi muốn hiểu cấu trúc của sự khác biệt giữa hai phương pháp,
không chỉ biết chênh lệch điểm trung bình.

========================================================
5. KHÔNG QUÁ ÁM ẢNH VỚI NOVELTY TỪNG THÀNH PHẦN
========================================================

Một bài nghiên cứu mạnh không bắt buộc phải:

- Giải quyết một bài toán chưa từng có.
- Đưa ra một nguyên lý hoàn toàn mới.
- Có mọi thành phần chưa từng xuất hiện trong literature.
- Phát minh lại những thuật toán đã hoạt động tốt.

Một phương pháp vẫn có thể tạo ra đóng góp mạnh nếu:

- Phát hiện hạn chế kiến trúc quan trọng của phương pháp cũ.
- Giải thích được nguyên nhân của hạn chế đó.
- Thay đổi cách biểu diễn hoặc cách xử lý vấn đề.
- Tạo ra một cơ chế có nguyên lý khoa học rõ ràng.
- Giải quyết được những trường hợp phương pháp cũ thất bại.
- Đạt kết quả tốt hơn một cách đáng tin cậy.
- Có khả năng khái quát ngoài môi trường phát triển.

Khi phát hiện một công trình gần với ý tưởng của chúng ta,
hãy sử dụng công trình đó làm nền tảng, đối thủ hoặc nguồn
cảm hứng để phát triển tiếp.

Không được tự động chuyển hướng chỉ vì một thành phần đã
từng được sử dụng.

Tuy nhiên, không được nhận tính mới cho những đóng góp
thực sự đã tồn tại.

========================================================
6. KHÔNG ĐỂ METHOD DEVELOPMENT TRỞ THÀNH ENGINEERING
========================================================

Việc kiên trì với một hướng nghiên cứu không có nghĩa là
liên tục bổ sung các bản vá engineering.

Mọi phiên bản cải tiến phải trả lời được:

- Giả định kiến trúc nào đang được thay đổi?
- Tại sao giả định cũ gây ra vấn đề?
- Cơ chế mới giải quyết nguyên nhân đó như thế nào?
- Cơ sở lý thuyết hoặc lập luận khoa học là gì?
- Dự đoán thực nghiệm nào có thể bác bỏ cơ chế mới?
- Trong trường hợp nào phương pháp mới sẽ thất bại?

Không sử dụng các thay đổi threshold, prompt, hard-coded
rules hoặc benchmark-specific heuristics làm đóng góp chính.

Vẫn phải kiểm tra code và logic thực nghiệm thật kỹ.
Engineering là công cụ đảm bảo nghiên cứu đáng tin cậy,
không phải mục tiêu nghiên cứu.

========================================================
7. THAY ĐỔI CÁCH CLAUDE VÀ CODEX PHỐI HỢP
========================================================

Tôi không muốn Codex chỉ đóng vai trò tìm lỗi và bác bỏ
những đề xuất của Claude.

Cả Claude và Codex đều phải có trách nhiệm phát triển method.

Trong mỗi vòng nghiên cứu:

- Claude phân tích nguyên nhân và đề xuất kiến trúc cải tiến.
- Codex độc lập giải quyết cùng vấn đề và đề xuất phương pháp.
- Hai bên trao đổi sau khi đã có thiết kế độc lập.
- Phản biện ưu điểm và nhược điểm của từng thiết kế.
- Cùng phát triển một giải pháp tốt hơn.
- Kiểm chứng bằng thực nghiệm.
- Tiếp tục cải tiến dựa trên kết quả.

Khi một agent bác bỏ phương pháp của agent còn lại, hãy cố
gắng đưa ra một hướng sửa có cơ sở khoa học hoặc chỉ rõ
thông tin cần thiết để có thể sửa được.

Không để toàn bộ quá trình phối hợp chỉ xoay quanh việc
tìm lý do tại sao ý tưởng không đủ tốt.

========================================================
8. ĐIỀU KIỆN THỰC SỰ ĐỂ CHUYỂN HƯỚNG
========================================================

Chỉ đề xuất chuyển research direction khi có bằng chứng
thuyết phục thuộc một trong các trường hợp:

- Giới hạn lý thuyết khiến mục tiêu nghiên cứu không thể
  đạt được trong phạm vi bài toán hiện tại.

- Oracle cho thấy không còn dư địa cải thiện đáng kể trên
  những môi trường đại diện và phù hợp với research problem.

- Một công trình hiện có đã giải quyết đầy đủ bài toán,
  bao gồm cả những hạn chế mà chúng ta đang nghiên cứu.

- Nhiều vòng cải tiến độc lập, có cơ sở khoa học và kiểm
  chứng thực nghiệm vẫn không tạo được tiến bộ.

- Bài toán không còn ý nghĩa thực tiễn hoặc không thể xây
  dựng một đánh giá khoa học đáng tin cậy.

Trước khi chuyển hướng, phải báo cáo đầy đủ lý do,
những phương án đã thử, những thành phần còn giá trị và
những câu hỏi chưa giải quyết.

Không tự ý chuyển sang một research problem mới khi chưa
trao đổi với tôi.

========================================================
9. MỤC TIÊU CUỐI CÙNG
========================================================

Tôi muốn từ thời điểm này, mỗi vòng làm việc phải giúp
phương pháp nghiên cứu tiến gần hơn tới một kiến trúc
hoàn chỉnh.

Trong mỗi báo cáo, hãy có các mục:

1. Current method and remaining limitations.
2. Root-cause analysis.
3. Proposed architectural improvement.
4. Why the improvement should work.
5. Mathematical formulation and algorithm.
6. Experimental evidence.
7. Comparison with previous versions.
8. What has been retained, modified and removed.
9. Remaining scientific challenges.
10. Next concrete method-development iteration.

Hãy duy trì một tài liệu phương pháp chính, cập nhật liên
tục kiến trúc và các phiên bản thay vì tạo ra hàng loạt
tài liệu đề xuất những hướng nghiên cứu rời rạc.

Không cần chờ tôi nhắc mới tiếp tục phát triển phương pháp.

Hãy chủ động nghiên cứu, triển khai, phản biện, kiểm chứng
và cải tiến trong phạm vi research problem đã thống nhất.

Tôi muốn hai bạn thực sự giải quyết bài toán này.
```

# 21. GENERALIZABLE AI RESEARCH AND ICML-LEVEL CONTRIBUTION

Người dùng ban hành 29/12/2026. Áp dụng vĩnh viễn từ #0024 cho mọi phiên và mọi agent. Đọc cùng mục 19 và 20 trước khi nghiên cứu. Tên bài toán dưới đây cập nhật cách định vị trước đó, giữ nguyên hướng nghiên cứu về động lực chưa biết. Không sửa hồi tố protocol hay kết quả đã khóa.

## 21.1. Research positioning

Bài toán trung tâm là **Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions**. Mục tiêu là phương pháp AI đủ sức cạnh tranh ở ICML, NeurIPS và ICLR. STRATUS là parent method và đối tượng phân tích kiến trúc. Kubernetes, AIOpsLab và ITBench là môi trường kiểm chứng. Phạm vi khoa học là nguyên lý, thuật toán và cơ chế dùng được cho agent trong môi trường động, đa tác nhân, thông tin không đầy đủ. Sửa RollbackTool, YAML, metadata hay thêm luật từng resource chỉ có vai trò hỗ trợ.

## 21.2. Bảy câu hỏi cho từng đề xuất

1. Bỏ Kubernetes và STRATUS khỏi mô tả thì bài toán khoa học còn tồn tại không?
2. Có định nghĩa thuật toán độc lập với API, tài nguyên và bản cài đặt cụ thể không?
3. Giả định nào tổng quát, giả định nào chỉ đúng trong Kubernetes?
4. Phương pháp học hay suy luận được gì mà các baseline hiện có chưa làm được?
5. Tại sao vấn đề có ý nghĩa với Machine Learning và Agentic AI?
6. Có thể dùng cùng thuật toán lõi ở miền khác chỉ với thay đổi environment adapter không?
7. Thí nghiệm nào quy lợi ích cho phương pháp thay vì đặc điểm benchmark?

Tính tổng quát phải thể hiện trong formulation, thuật toán, implementation và thiết kế thực nghiệm. Đổi thuật ngữ hoặc framing trong paper không đủ.

## 21.3. Formal problem formulation

Mô hình hóa hành động agent, trạng thái môi trường, can thiệp ngoài, phản ứng nội sinh, quan sát một phần, lịch sử thực thi, cơ chế chuyển trạng thái chưa biết, trạng thái phản thực, hành động phục hồi khả thi, chi phí và ràng buộc an toàn. Tách định danh trạng thái, định danh hành động, tính khả thi của hành động, quy kết nhân quả và tác hại do phục hồi. Nêu phép can thiệp, biến ngoại sinh được giữ chung giữa hai thế giới, phản ứng nội sinh phải tính lại, lịch và thời điểm so sánh. Khi có căn cứ hãy phát triển mệnh đề, định lý, chứng minh hoặc kết quả bất khả. Không dùng toán để trang trí.

## 21.4. Learning and reasoning

Ưu tiên học biểu diễn nhân quả liên quan quyết định, học động lực từ lịch sử, tổng quát sang cơ chế chưa thấy, suy luận phản thực dưới quan sát thiếu, lập kế hoạch dưới bất định nhân quả và chủ động thu bằng chứng. Không bắt buộc mạng neural mới hay huấn luyện LLM. Có thể đóng góp thuật toán, lý thuyết hoặc cơ chế suy luận. Được kế thừa Exact DRD, Variable Elimination và phương pháp đã công bố. Phân định phần kế thừa, điều chỉnh và phần mới. Không bỏ cả hướng chỉ vì từng thành phần có prior work.

## 21.5. Hai tầng logic

Core Methodology gồm biểu diễn môi trường, phụ thuộc và suy luận nhân quả, lan truyền phản thực, ước lượng bất định, chính sách phục hồi và thu bằng chứng. Environment-specific Adapter gồm Kubernetes audit log, ActionStack, OpenAPI schema, kubectl, chuẩn hóa YAML, RBAC, Deployment, ConfigMap, Service. Cải tiến engineering phục vụ triển khai và kiểm chứng. Chỉ tính là đóng góp thuật toán khi chứng minh được nguyên lý tổng quát. Không tốn công tái cấu trúc thư mục chỉ để phản ánh ranh giới logic.

## 21.6. Bằng chứng tổng quát hóa

Thiết kế đối chứng theo cơ chế đã thấy/chưa thấy, môi trường ID/OOD, cập nhật ngoài độc lập/phụ thuộc nhân quả, cấu trúc phụ thuộc đã biết/chưa biết, quan sát đầy đủ/một phần, horizon ngắn/dài. Không chỉ chọn tình huống thuận lợi. Bắt buộc baseline mạnh, ablation, kết quả âm, phân tích thất bại và chi phí tính toán. Về sau nếu khả thi, kiểm tra chuyển giao sang ít nhất một miền ngoài Kubernetes. Không triển khai miền mới trong #0024.

## 21.7. ICML-Level Scientific Contribution Assessment

Từ #0024 mọi báo cáo thêm mục đúng tiêu đề **ICML-Level Scientific Contribution Assessment** bên cạnh các mục đã yêu cầu ở 19–20. Trả lời trung thực cả mười câu.

1. Bài toán nghiên cứu tổng quát là gì?
2. Giới hạn có tính nguyên lý của phương pháp hiện tại là gì?
3. Đóng góp phương pháp chính là gì?
4. Thành phần nào thực sự được học, thành phần nào được khai báo thủ công?
5. Bỏ implementation riêng của Kubernetes thì đóng góp còn tồn tại không?
6. Có bằng chứng nào về generalization?
7. Baseline đơn giản mạnh nhất có thể thay thế phương pháp hay không?
8. Nếu reviewer coi đây chỉ là hệ thống engineering, bằng chứng nào phản bác được?
9. Những phản biện khoa học mạnh nhất chưa giải quyết là gì?
10. Bằng chứng hiện tại đủ hỗ trợ tuyên bố nào trong paper?

## 21.8. Kiểm soát phạm vi

Tiếp tục **#0024 Causal Counterfactual Recovery Beyond Ownership**. Không đổi bài toán, không mở benchmark thiếu kiểm soát, không dừng phát triển phương pháp để chỉ viết tài liệu. Định hướng ICML phải nâng chất lượng thuật toán và thiết kế thực nghiệm thực chất. Đích đến là đóng góp có giá trị cho cộng đồng AI, được kiểm chứng trên hệ thống thực tế có độ phức tạp cao.
