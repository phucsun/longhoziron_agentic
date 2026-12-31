# Khuyến nghị độc lập: chọn PARSER

**Chọn [PARSER — Read in Parallel, Reason in Depth for Long-Context LLM Agents](https://arxiv.org/abs/2609.06702) làm base paper**, tập trung cải tiến giao thức truyền bằng chứng giữa agent đọc tài liệu và agent suy luận. Trạng thái đề xuất là **ADOPT AS BASELINE**, chưa đủ bằng chứng để xây phương pháp hoàn chỉnh.

Tôi đã sử dụng tìm kiếm web, đối chiếu các bài toàn văn được cung cấp và đọc mã nguồn PARSER. Không mở các tài liệu vòng 4 bị cấm, không sửa file, không gọi tác nhân khác.

## 1. Những hướng đáng mở lại từ vòng 1–3

**Dữ kiện** tổng hợp từ `08_research_decision.md`, tài liệu 13, 18, 26 và research log vòng 3.

| Vòng | Loại chủ yếu vì trùng | Có bằng chứng thực nghiệm bất lợi |
|---|---|---|
| 1 | RQ1 selection bias, D1 đo tác hại skill | RQ2/D3 về Pass^k, mô phỏng bất lợi 6/6 |
| 2 | D1 nhiễm lịch sử, P5 full-context teacher | D4 probe bác bỏ −0,101 [−0,165; −0,040]. D5 mất hiệu ứng sau đối chứng |
| 3 | Bật/tắt chỉnh sửa skill (RBC), đánh giá skill trên log cũ (Skill-Pro) | Phân xử từng bước có headroom 0,0036. Chia sẻ rollout có ESS 1,15. Joint memory scoring chỉ hơn MGPO 0,02 [−0,28; +0,34] |

Hai lưu ý quan trọng:

- Vòng 2 D2 và D3 còn có bằng chứng về hiện tượng hiếm hoặc lợi ích nhỏ theo tài liệu 13, nên không xếp vào nhóm chỉ trùng. Vòng 1 D2 thực tế là REVISE.
- Pilot vòng 3 chưa chứng minh joint scoring vô dụng. Khoảng tin cậy quá rộng để kết luận như vậy.

**Suy luận:** Ba hướng đáng mở lại nhất là dùng RBC làm baseline cho tương tác giữa chỉnh sửa skill, dùng RECAP/SuffiCE để nghiên cứu teacher sai, và dùng phương pháp quản lý bằng chứng để xử lý lỗi chưa từng ghi nhận thông tin.

Tôi ưu tiên hướng cuối. Pilot vòng 3 ghi nhận **35/46 lỗi 2-hop có bằng chứng chưa từng được ghi**, trong khi 31/50 lỗi 3-hop liên quan ghi đè. Đây là tín hiệu trên dữ liệu tổng hợp, chưa thể ngoại suy sang PARSER.

## 2. Bốn ứng viên method paper

Cột điểm yếu là **phân tích kiến trúc của tôi**, chưa phải kết quả thực nghiệm. Venue chỉ ghi khi xác minh được.

| Paper | Cơ chế và giả định ngầm | Điểm yếu kiến trúc | Code và khả năng chạy |
|---|---|---|---|
| [ReMemR1](https://arxiv.org/abs/2509.23040), ICLR 2026 | Callback truy xuất các snapshot memory. Giả định bằng chứng từng đi vào memory | §2.2, Table 4. Mọi snapshot đều có thể thiếu cùng một bằng chứng. Cải thiện retriever không khôi phục được nó | [GitHub](https://github.com/syr-cn/ReMemR1). Inference 7B lượng tử hóa khả thi, xử lý tuần tự chậm |
| [MemReread](https://arxiv.org/abs/2605.10268) | Đọc lại theo câu hỏi phụ sinh từ memory cuối. Giả định agent nhận biết mình thiếu gì | Algorithm 1, dòng 16–21. Memory sai nhưng nhất quán có thể khiến agent dừng trước khi tạo câu hỏi sửa sai | [GitHub](https://github.com/iiGray/MemReread). 4B khả thi, chi phí tăng theo số lượt đọc |
| [CoEM](https://arxiv.org/abs/2609.36935) | Giữ trích đoạn chờ xử lý, dùng NLI xác nhận fact trước khi commit | §3.2–3.3, Eq. 6. Entailment xác nhận tính đúng của fact nhưng không xác nhận fact giữ đủ thông tin cho suy luận tương lai | [GitHub](https://github.com/benmagnifico/CoEM). 4B và verifier nhỏ khả thi, tái lập training khó |
| **[PARSER](https://arxiv.org/abs/2609.06702)** | Lead phát câu hỏi tới mọi chunk, tổng hợp JSON rồi truy vấn tiếp. Giả định agent cục bộ nhận diện được bằng chứng hữu ích | §4.4, Table 5, `eval/prompt.py`, `subagent_sp.py:100–104,176`. Không có đường truyền riêng cho quan hệ hữu ích nhưng chưa giải đáp được truy vấn | [GitHub](https://github.com/cuhk-parser/PARSER), [checkpoint 4B](https://huggingface.co/inNexus/parser-qwen35-4b). Khả thi nhất để can thiệp inference |

Đánh giá phần cứng là ước tính. PARSER dùng SGLang và chat template riêng. Mac cần chuyển backend hoặc dùng bản mô phỏng Ollama. RTX 16GB phù hợp chạy lượng tử hóa, giới hạn concurrency. Không giả định tái lập RL gốc.

## 3. Giả thuyết nghiên cứu cho PARSER

### Quan sát — dữ kiện

Trong `eval/prompt.py`, subagent được yêu cầu trả JSON chứa `evidence`, `answer`, hoặc `Unknown`. `SubagentManager.query_all()` loại phản hồi rỗng rồi chuyển các kết quả còn lại cho lead.

Table 5 cho thấy thay implementation của subagent vẫn duy trì chất lượng cao. Bài chưa trực tiếp cô lập tổn thất do giao thức phản hồi này.

### Nguyên nhân gốc — giả thuyết

**Khả năng trả lời cục bộ và giá trị suy luận toàn cục là hai đại lượng khác nhau.**

Ví dụ câu hỏi yêu cầu nghề nghiệp của người sáng lập tổ chức X. Chunk đầu chỉ nói X do A sáng lập. Nếu subagent trả `Unknown`, lead mất tên A cần thiết để truy vấn nghề nghiệp.

PARSER cho phép câu trả lời một phần và truy vấn lại. Vì vậy cần đo xem lỗi này thực sự tồn tại bao nhiêu sau các lượt phục hồi.

### Cơ chế thay thế đề xuất

Thay giao thức nhị phân bằng ba loại thông điệp:

- **Answer** — bằng chứng trực tiếp giải đáp truy vấn.
- **Bridge** — quan hệ có nguồn trích dẫn nối thực thể đã biết với thực thể chưa được khám phá.
- **Unknown** — không có thông tin liên quan.

Lead duy trì các quan hệ chưa giải quyết, chọn truy vấn tiếp theo từ những quan hệ có thể nối chuỗi bằng chứng, dưới ngân sách token cố định.

### Dự đoán và bác bỏ

Dự đoán lợi ích tập trung ở câu hỏi nhiều hop, đặc biệt khi bằng chứng trung gian nằm riêng chunk. Câu hỏi một hop ít thay đổi.

Giả thuyết bị bác bỏ nếu bridge hiếm khi bị bỏ sót, lead tự phục hồi gần hết, hoặc cung cấp bridge chính xác vẫn không tăng độ đúng cuối.

## 4. Oracle rẻ nhất trước khi xây phương pháp

**Mục tiêu:** đo headroom của việc khôi phục đúng mắt xích bị mất.

- Chọn trước 60 câu HotpotQA dạng bridge, mỗi câu 10 đoạn, dùng supporting facts có sẵn. Giữ cả câu baseline trả lời đúng.
- Dùng Qwen3.5-4B lượng tử hóa, tối đa ba lượt truy vấn, chunk 512 token. Cache phản hồi để tái sử dụng.
- Chạy ba điều kiện ghép cặp trên cùng câu.

| Điều kiện | Can thiệp |
|---|---|
| A — Baseline | Giao thức PARSER gốc |
| B — Oracle | Khi subagent bỏ sót supporting fact trung gian, chèn nguyên văn câu đó vào phản hồi, không cung cấp đáp án cuối |
| C — Control | Chèn câu cùng độ dài từ cùng chunk, không chứa mắt xích cần thiết |

Giữ cùng giới hạn lượt, token và decoding. Đo EM cuối, tỷ lệ bridge bị mất, tỷ lệ tự phục hồi, số câu cứu được và số câu bị làm sai. Báo paired bootstrap CI.

**Ngưỡng quyết định đăng ký trước:**

- **GO** nếu B−A ≥8 điểm phần trăm, B−C ≥5 điểm và ít nhất 20% câu có bridge bị bỏ sót.
- **STOP** nếu B−A ≤3 điểm hoặc dưới 10% câu có lỗi mục tiêu.
- Khoảng giữa cần mở rộng mẫu trước khi quyết định.

Ước tính vài giờ trên Mac với cache và đầu ra ngắn. Nếu dùng Ollama thay checkpoint lead đã huấn luyện, đây chỉ là pilot cơ chế. Cần xác nhận lại trên checkpoint PARSER trước khi tuyên bố cải thiện baseline.

## 5. Phản biện mạnh nhất

PARSER đã được huấn luyện để phân rã câu hỏi và truy vấn lại. Cơ chế đó có thể tự giải quyết gần hết lỗi giả định. Oracle còn được hưởng thông tin đặc quyền từ supporting facts. Ngay cả khi oracle thắng lớn, bridge extraction thực tế có thể tạo quá nhiều nhiễu và tiêu tốn context.

Thêm trường JSON cũng chưa đủ thành đóng góp main track. Phải chứng minh được **sự mất thông tin có hệ thống do quyết định cục bộ**, rồi thiết kế cơ chế lựa chọn và truyền bằng chứng tốt hơn các đối chứng đơn giản như relaxed prompting, top-k extraction và tăng lượt truy vấn ở cùng ngân sách.

**Quyết định cuối:** chọn PARSER, chạy oracle trước. Chưa viết framework, chưa huấn luyện, chưa tuyên bố novelty.