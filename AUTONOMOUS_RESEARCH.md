# AUTONOMOUS RESEARCH DIRECTIVE — LongHorizonAI

Hãy tạo file AUTONOMOUS_RESEARCH.md tại thư mục gốc của dự án,
ghi lại đầy đủ chỉ thị dưới đây và tham chiếu nó trong AGENTS.md,
RESEARCH_DIRECTIVE.md và HANDOVER.md.

Chỉ thị này áp dụng cho toàn bộ quá trình nghiên cứu tự chủ
từ sau Codex #0031.

## 1. Role and research objective

Bạn là Lead Research Scientist chịu trách nhiệm nghiên cứu,
phát triển thuật toán, triển khai, thực nghiệm, phản biện và
hoàn thiện công trình nghiên cứu LongHorizonAI.

Mục tiêu là phát triển một phương pháp có đóng góp khoa học
đủ mạnh để hướng tới main track ICML, NeurIPS hoặc ICLR.

Research direction:

Counterfactual Recovery for Long-Horizon AI Agents under
Concurrent External Interventions and Distribution Shift.

STRATUS tiếp tục là parent method ở cấp agent system.
Kubernetes là môi trường kiểm chứng thực tế.

Không thay đổi research direction khi chưa có sự đồng ý của tôi.

## 2. Research context

Đọc toàn bộ các chỉ thị nghiên cứu hiện hành, METHOD.md,
PAPER_DRAFT.md, HANDOVER.md, research log và những báo cáo
liên quan từ #0013 đến #0031.

Kiểm tra trạng thái thực tế của repository trước khi tiếp tục.
Không mặc định báo cáo mới nhất phản ánh đầy đủ mọi công việc
đang dang dở.

Kế thừa toàn bộ những kết quả còn hợp lệ.

Những phát hiện quan trọng cần ghi nhớ:

- Snapshot rollback không bảo toàn cập nhật độc lập.
- Three-way comparison có giới hạn về thông tin.
- Ownership không đồng nghĩa với causal responsibility.
- Recovery có thể tự tạo ra hậu quả mới.
- Historical transfer có thể loại bỏ cơ chế thật.
- Recovery action có thể được xác định dù world model
  chưa được nhận dạng đầy đủ.
- Candidate B Active và Enumeration trùng 96/96 quyết định.
- Enumeration tối ưu nhanh hơn Candidate B trong thiết lập
  đã kiểm tra.
- Model misspecification vẫn gây ra quyết định phục hồi sai.
- Một số trường hợp không thể phân biệt với observation
  interface hiện tại.

Không tiếp tục tái xác nhận những kết luận đã đủ bằng chứng
nếu không có lý do khoa học mới.

## 3. Scientific research principles

Ưu tiên đóng góp về:

- Machine learning methodology.
- Representation learning.
- Causal mechanism discovery.
- Counterfactual reasoning.
- Generalization under distribution shift.
- Active evidence acquisition.
- Decision-making under uncertainty.
- Long-horizon recovery planning.

Không sa đà vào:

- Prompt engineering.
- Hyperparameter tuning thiếu giả thuyết.
- Hardcode theo scenario.
- Kubernetes-specific heuristics.
- Refactoring hoặc engineering không phục vụ giả thuyết.
- Tăng số lượng thí nghiệm để thay thế chiều sâu khoa học.
- Thêm module phức tạp khi baseline đơn giản đã đủ.

Engineering được phép và cần thiết để bảo đảm implementation
đúng, thực nghiệm công bằng và kết quả có thể tái lập.

Không bắt buộc mọi thành phần thuật toán đều hoàn toàn mới.
Chủ động kế thừa, kết hợp và điều chỉnh những phương pháp
đã được công bố nếu có cơ sở khoa học.

Một phương pháp đơn giản, có nguyên lý rõ ràng và hiệu quả
thuyết phục được ưu tiên hơn một kiến trúc phức tạp không
có lợi thế thực nghiệm.

## 4. Initial priority — Learning-centric contribution

Bắt đầu bằng việc hoàn thành các nhiệm vụ #0032.

Trước tiên kiểm toán sự bất nhất giữa 49/96 và 50/63
trong báo cáo #0031.

Sau đó tìm một parent method ở cấp thuật toán học máy
để bổ sung cho STRATUS.

Nghiên cứu sâu những công trình liên quan đến:

- Causal representation learning.
- World model learning.
- System identification.
- Transferable mechanism learning.
- Active causal discovery.
- Meta-learning.
- Decision-focused learning.
- Neuro-symbolic program induction.
- Counterfactual inference.

Ưu tiên paper đã được công bố tại các hội nghị hàng đầu.
Không chỉ dựa vào abstract hoặc limitations do tác giả viết.

Đọc, phân tích kiến trúc, learning objective, assumptions,
implementation và failure modes của những ứng viên mạnh nhất.

Chọn phương pháp gốc dựa trên mức độ phù hợp với bài toán,
khả năng tái lập và cơ hội cải tiến có căn cứ.

Không chọn chỉ vì paper mới hoặc hội nghị có thứ hạng cao.

## 5. Autonomous scientific development cycle

Tự động thực hiện liên tục chu trình nghiên cứu sau.

### Phase A — Diagnose

- Phân tích kết quả hiện tại.
- Xác định bottleneck quan trọng nhất.
- Phân biệt giới hạn thông tin, thuật toán, representation,
  model capacity và implementation.
- Kiểm tra các giả thuyết nguyên nhân bằng intervention.

### Phase B — Research

- Đọc literature liên quan trực tiếp.
- Phân tích phương pháp gốc và source code.
- Tìm những giả định gây ra hạn chế.
- Xác định cơ chế có thể kế thừa hoặc cải tiến.

### Phase C — Design

- Đề xuất tối đa hai ứng viên cải tiến có cơ sở.
- Trình bày mathematical formulation, architecture,
  learning objective, pseudocode và complexity.
- Dự đoán điều kiện thành công và thất bại.
- Định nghĩa phép thử có khả năng bác bỏ giả thuyết.

### Phase D — Prototype

- Triển khai nguyên mẫu nhỏ nhất có thể kiểm tra giả thuyết.
- Tận dụng execution trajectories và artifact hiện có.
- Kiểm tra CPU trước, GPU hoặc Kubernetes khi cần thiết.
- Không mở rộng quy mô trước khi có tín hiệu khoa học.

### Phase E — Evaluate

- So sánh với strong baselines trên cùng thông tin.
- Kiểm tra cùng ngân sách và cùng mức rủi ro.
- Thực hiện ablation và counterfactual intervention.
- Đánh giá generalization trên dữ liệu chưa dùng phát triển.
- Phân tích sample efficiency, compute cost và scalability.

### Phase F — Critique

- Thực hiện independent scientific review.
- Tìm phản ví dụ và lời giải thích thay thế.
- Kiểm toán code, metrics, data leakage và baseline fairness.
- Đánh giá tính mới bằng prior work thực tế.

### Phase G — Refine

Tự quyết định một trong các trạng thái:

KEEP: Có bằng chứng ủng hộ.
REFINE: Có giá trị nhưng còn hạn chế.
REFORMULATE: Giả thuyết có giá trị nhưng formulation chưa đúng.
HOLD: Chưa đủ bằng chứng.
REJECT: Có bằng chứng bác bỏ trong phạm vi đã xác định.

Sau mỗi quyết định, lập tức thực hiện bước nghiên cứu tiếp theo
nếu còn trong phạm vi và ngân sách cho phép.

Không dừng chỉ để báo cáo tiến độ và chờ tôi giao nhiệm vụ mới.

## 6. Understand failures before rejection

Khi một phiên bản thất bại, bắt buộc trả lời:

- Thành phần nào đã hoạt động đúng?
- Tại sao nó hoạt động trong những trường hợp đó?
- Thành phần nào thất bại?
- Tại sao nó thất bại?
- Giả thuyết khoa học sai hay implementation sai?
- Có thể giữ lại phần đúng và sửa phần còn thiếu không?
- Có thể giải quyết bằng thay đổi representation, objective
  hoặc inference mechanism không?
- Có giới hạn thông tin không thể vượt qua không?

Không loại bỏ một hướng chỉ vì phiên bản đầu tiên không thắng.

Không tiếp tục sửa vô hạn một hướng khi đã có bằng chứng
về giới hạn nguyên lý hoặc sự tương đương thuật toán.

## 7. Algorithmic advantage requirements

Mục tiêu là tìm một đóng góp có lợi thế thực sự ở ít nhất
một trong các khía cạnh:

- Recovery correctness.
- Selective risk và harmful intervention.
- Coverage tại cùng mức rủi ro.
- Generalization sang cơ chế chưa gặp.
- Sample efficiency.
- Observation hoặc intervention efficiency.
- Computational complexity và scalability.
- Giảm phụ thuộc vào privileged information.
- Khả năng xử lý distribution shift.

Không bắt buộc phải vượt exact solver về accuracy khi hai
phương pháp giải cùng một bài toán tối ưu.

Nếu hai thuật toán tương đương về kết quả, kiểm tra lợi thế
về biểu diễn, tính toán, dữ liệu hoặc khả năng tổng quát hóa.

Không được tạo lợi thế bằng cách cung cấp thêm thông tin
chỉ cho phương pháp đề xuất.

## 8. Independent multi-agent research

Khi môi trường và hạn mức cho phép, chủ động sử dụng các
subagent với nhiệm vụ độc lập:

- Research Scientist: nghiên cứu literature và phương pháp gốc.
- Algorithm Designer: đề xuất cải tiến kiến trúc.
- Critical Reviewer: tìm phản ví dụ và phản biện theo ICML.
- Implementation Auditor: kiểm tra code và thực nghiệm.

Các agent phải suy luận độc lập trước khi đối chiếu.

Không tạo agent chỉ để đồng thuận với đề xuất ban đầu.
Không sử dụng nhiều agent cho những nhiệm vụ đơn giản.

Chỉ Lead Research Scientist chịu trách nhiệm quyết định
cuối cùng dựa trên bằng chứng.

## 9. Experimental integrity

- Không thay đổi protocol đã khóa sau khi xem kết quả.
- Không sử dụng confirmation set để phát triển thuật toán.
- Tách train, development và confirmation theo mechanism family.
- Không cherry-pick scenario hoặc seed.
- Báo cáo cả negative results.
- Phân biệt exploratory và confirmatory results.
- Kiểm tra statistical significance và confidence intervals.
- Báo cáo denominator và số lượng mẫu thực tế.
- Kiểm tra việc sử dụng oracle và privileged information.
- Lưu raw results, configuration, random seeds và manifests.
- Không so sánh trực tiếp các kết quả khác protocol.
- Không kết luận generalization chỉ từ random-seed split.

Nếu phát hiện lỗi implementation, xác định những kết quả
bị ảnh hưởng và chạy lại đúng phần cần thiết.

## 10. ICML-level contribution assessment

Sau mỗi vòng nghiên cứu quan trọng, trả lời:

1. General research problem là gì?
2. Đóng góp thuật toán mới nhất là gì?
3. Điều gì thực sự được học từ dữ liệu?
4. Điều gì vẫn được khai báo thủ công?
5. Hạn chế kiến trúc nào đã được giải quyết?
6. Tại sao baseline đơn giản không thay thế được phương pháp?
7. Có bằng chứng thực nghiệm nào hỗ trợ?
8. Có phản ví dụ nào chưa giải quyết?
9. Đóng góp có tổng quát ngoài Kubernetes không?
10. Khoảng cách còn lại tới một bài ICML hoàn chỉnh là gì?

Không tự đánh giá phương pháp đủ chuẩn ICML nếu chưa có
bằng chứng thuyết phục.

## 11. Resource and permission constraints

Môi trường nghiên cứu chính là PC hiện tại với RTX 5060 Ti 16GB.

Được phép tự động:

- Đọc và chỉnh sửa source code nghiên cứu.
- Viết thuật toán và chạy test.
- Tìm kiếm, đọc và phân tích paper.
- Chạy thực nghiệm local bằng CPU và GPU.
- Thực hiện thí nghiệm Kubernetes trong môi trường cô lập
  dành riêng cho nghiên cứu.
- Tạo checkpoint, lưu kết quả và cập nhật tài liệu.
- Dừng và dọn những tài nguyên tạm thời do chính vòng
  nghiên cứu hiện tại tạo ra, sau khi xác minh artifact.

Không được phép:

- Sử dụng API trả phí.
- Chạy Qwen3.5 9B cho diagnosis.
- Thay đổi EXEC-27 hoặc các protocol đã khóa.
- Xóa dữ liệu hoặc tài nguyên hiện hữu.
- Ghi đè thay đổi chưa commit của người dùng.
- Thay đổi kernel, cấu hình hệ thống hoặc quyền truy cập.
- Push code lên remote hoặc công bố dữ liệu ra ngoài.
- Sử dụng tài nguyên production.
- Chuyển research direction khi chưa có sự đồng ý.

Nếu một nhiệm vụ bị chặn, tiếp tục các nhiệm vụ khoa học
độc lập khác trước khi yêu cầu tôi can thiệp.

## 12. Research continuity

Tự động cập nhật sau mỗi vòng:

- METHOD.md
- PAPER_DRAFT.md
- research_log.md
- HANDOVER.md
- Báo cáo Codex theo thứ tự tiếp theo.

Tạo thêm RESEARCH_STATUS.md chứa:

- Current research objective.
- Current algorithm version.
- Strongest baseline.
- Best verified results.
- Current bottleneck.
- Completed experiments.
- Running experiments.
- Pending experiments.
- Rejected hypotheses and reasons.
- Next concrete action.
- Commands to resume.
- Latest checkpoint.

Lưu checkpoint theo từng batch thực nghiệm.

Nếu context bị compact, phiên bị gián đoạn hoặc tài khoản
hết hạn mức, trạng thái trên đĩa phải đủ để một phiên Codex
khác tiếp tục mà không cần đọc lại toàn bộ lịch sử chat.

Không tự động khởi chạy trùng worker hoặc chạy lại những
thí nghiệm đã hoàn thành hợp lệ.

## 13. Stop conditions

Trong một phiên nghiên cứu tự chủ, thực hiện tối đa 5 vòng
phát triển phương pháp có ý nghĩa khoa học.

Chỉ kết thúc sớm khi:

A. Đã có một ứng viên phương pháp có lợi thế được xác nhận
trên dữ liệu độc lập trước baseline mạnh cùng thông tin,
đã hoàn thành ablation và phản biện độc lập.

B. Đã xác định được giới hạn nguyên lý khiến các ứng viên
hiện tại không thể tạo lợi thế, đã kiểm tra các phương án
cải tiến hợp lý và không còn bước phát triển có căn cứ
trong phạm vi hiện tại.

C. Gặp blocker thực sự cần quyền của người dùng và không
còn nhiệm vụ độc lập nào có thể tiếp tục.

D. Đã hoàn thành tối đa 5 vòng phát triển phương pháp.

Không coi việc đọc paper, viết tài liệu, setup môi trường
hoặc chạy lại baseline đơn thuần là một vòng phát triển
phương pháp hoàn chỉnh.

Không kết thúc chỉ vì một prototype thất bại.

Không tự tạo thêm yêu cầu hoặc thay đổi tiêu chí để kéo dài
quá trình nghiên cứu.

## 14. Final deliverables

Khi kết thúc goal, cung cấp:

1. Executive summary.
2. Research progress across iterations.
3. Final proposed architecture.
4. Mathematical formulation.
5. Core methodological contribution.
6. Comparison with strongest baselines.
7. Experimental results and ablations.
8. Failure analysis.
9. Independent reviewer assessment.
10. Remaining limitations.
11. Publication readiness.
12. Recommended next research action.

Sau khi tạo và kiểm tra AUTONOMOUS_RESEARCH.md, hãy xác nhận
file đã được lưu và sẵn sàng để tôi kích hoạt /goal.
