# PARSER sau khi sửa hết lỗi code

**Kết luận chính:** điểm yếu căn bản nhất là PARSER bảo đảm mọi chunk đều được đọc, nhưng không bảo đảm thông tin cần thiết để **xác định đúng đối tượng và kiểm chứng chuỗi suy luận** đến được tác nhân chính. Đây là vấn đề về giao thức truyền thông tin và ra quyết định. Nó tồn tại ngay cả với tài liệu ngắn và bộ phân tích JSON hoàn hảo.

Tôi ưu tiên nghiên cứu cơ chế **truyền bằng chứng theo nhu cầu kiểm chứng**, với ngân sách truyền tin cố định.

## 1. Chẩn đoán kiến trúc

### Dữ kiện quan trọng

- **T7, 4B không RL:** HotpotQA đạt 72,92% ở cả 7K và 896K, trung bình 74,42%. RL nâng trung bình lên 84,57%. Trên 2Wiki, mức tăng là 4,19 điểm.
- **T3:** thay reader 4B bằng 9B chỉ tăng 84,57 → 84,77%. **T5:** reader có thinking đạt 85,55%. Không có bằng chứng mạnh rằng tăng năng lực reader đơn thuần giải quyết được vấn đề.
- **Phụ lục C.2:** mỗi benchmark chỉ có 128 câu hỏi dùng lại qua tám độ dài, thêm đoạn nhiễu ngẫu nhiên. Chưa kiểm soát độ mơ hồ thực thể, mật độ bằng chứng hay số ứng viên cạnh tranh.
- **F.2, Hình 10:** reader 152 đã gửi trích dẫn chứa đáp án đúng Prince Archil nhưng trường `answer` lại là Solomon II. Reader 132 gửi “Her husband was Prince Nicholas…” thiếu tiền ngữ. Lead chọn Nicholas.

Hình 10 đặc biệt quan trọng vì **bằng chứng đúng đã vượt qua toàn bộ đường truyền**. Mặt khác, Hình 9 cho thấy lead đôi khi tự giữ nhiều ứng viên và xác minh thành công.

### Suy luận theo thành phần

Đường dẫn dưới đây tương đối với repo PARSER. Ký hiệu `E` là `eval/`, `T` là `train/scripts/`.

| Thành phần | Quyết định và giả định ngầm | Giới hạn nguyên lý và điều kiện lộ ra |
|---|---|---|
| Biểu diễn | Ghép các đoạn liền kề theo độ dài, mỗi reader giữ một chunk cố định. §2.2, E.4, `E/preprocess_eval_data.py:35–57` | Giả định đơn vị vật lý phù hợp đơn vị ngữ nghĩa. Quan hệ đồng tham chiếu, bí danh hoặc điều kiện nằm ngoài chunk dễ bị mất. |
| Trích bằng chứng | Reader đóng băng, trả quote + answer hoặc từ chối. `E/prompt.py:20–36` | Giả định thông tin hữu ích phải đủ để trả lời cục bộ. Manh mối chỉ có giá trị khi kết hợp với chunk khác có thể không được truyền. |
| Giao tiếp | Reader chỉ nhận chunk và query. Lead nhận kết quả theo agent ID. `E/subagent_sp.py:41–56,98–105,168–190` | Giao thức không bắt buộc truyền chủ thể, tiền ngữ, vị trí câu hoặc điều kiện áp dụng. Đặc biệt yếu khi nhiều người gần trùng tên. |
| Tổng hợp | Gom phẳng JSON rồi để lead suy luận. §2.2, Hình 10 | Không phân biệt cấu trúc giữa phát biểu trực tiếp, suy diễn cục bộ và bằng chứng độc lập. Nhiều đoạn sao chép có thể tạo đồng thuận giả. |
| Phân rã | Lead tự sinh truy vấn trong ReAct, có thể hỏi nhiều câu cùng lượt. `E/prompt.py:7–12`, E.5 | Giả định lead biết cần hỏi gì từ quan sát hiện tại. Một thực thể trung gian sai có thể định hướng toàn bộ truy vấn sau. |
| Cập nhật trạng thái | Nối tiếp lịch sử token. `E/eval.py:456–479,529–541` | Không có thao tác tường minh để thu hồi niềm tin và vô hiệu hóa kết luận phụ thuộc khi tiền đề bị bác bỏ. |
| Dừng | Lead tự quyết định hoặc hết lượt. Reward EM cuối, observation bị mask. `T/parser_agent_loop.py:514–545`, `T/reward.py:21–35` | Đoán đúng và chứng minh đúng nhận cùng reward. Không có tín hiệu trực tiếp về bằng chứng còn thiếu hay giá trị của một lượt bổ sung. |
| Tính toán | Mỗi query phát tới toàn bộ T chunk. `E/subagent_sp.py:152–166`, Phụ lục A | Không thể dành riêng ngân sách cho một vùng đang tranh chấp. Khi KV bị đẩy khỏi bộ nhớ, prefill có thể tăng tới hệ số K theo phân tích của tác giả. |

**Giới hạn thông tin:** nếu hai tài liệu khác đáp án tạo cùng lịch sử quan sát đến lúc dừng, lead không thể phân biệt chúng từ lịch sử đó. Tăng năng lực suy luận không phục hồi được thông tin chưa truyền. Tuy nhiên, PARSER có thể hỏi lại, nên đây là giới hạn **dưới ngân sách hữu hạn**.

Khung phân tích [Xu et al., ICLR 2026](https://openreview.net/pdf?id=ddQFUuHDDt) đã phân biệt phụ thuộc xuyên chunk, nhiễu mô hình và lỗi tích hợp. Đóng góp mới cần vượt qua việc chỉ mô tả ba loại lỗi này.

## 2. Bốn ứng viên phương pháp

Các đề xuất dưới đây là **giả thuyết nghiên cứu**, chưa có kết quả thực nghiệm.

### Hạng 1 — Truyền bằng chứng theo nhu cầu kiểm chứng

**Gốc:** reader tự quyết định trích dẫn nào đủ. Lead không thể trực tiếp mở rộng trích dẫn.

**Thay thế:** reader trả ID câu và đáp án ngắn. Hệ thống lấy nguyên văn từ nguồn bằng thao tác xác định. Chỉ mở rộng những câu thiếu chủ thể hoặc mâu thuẫn với ràng buộc đã biết.

```text
hits = readers(query) → (paragraph_id, sentence_id, answer)
E = lookup(hits)
while remaining_budget:
    e = highest_identity_uncertainty(E, constraints)
    if sufficient(e): break
    E = expand(e, title_or_antecedent_or_neighbor)
return lead(E)
```

Kế thừa khả năng tra lại nguồn của [ReadAgent, ICML 2024](https://proceedings.mlr.press/v235/lee24c.html) và khai thác liên kết thực thể của [DFGN, ACL 2019](https://aclanthology.org/P19-1617/).

**Có thể mới:** phân bổ token truyền tin theo mức thiếu thông tin định danh giữa các bằng chứng cạnh tranh. Dùng token tiết kiệm từ việc bỏ sinh quote để mua ngữ cảnh gốc. Khác với CoEM (`2609.36935`, chưa xác minh venue), vốn trì hoãn nén trong bộ nhớ tuần tự.

**Chi phí:** đánh số câu, lookup CPU, thêm prefill cho lead. Rủi ro reader chọn sai ID, tiền ngữ ở quá xa.

**Đối thủ tối giản:** luôn gửi tiêu đề + câu trước + câu trúng, bỏ trường answer.

**Thử nhỏ:** 40 câu mơ hồ ghép cặp với 40 bản sạch, giữ nguyên query. Bác bỏ nếu mở rộng thích nghi không thắng cửa sổ cố định cùng token hoặc tăng recall nhưng không tăng EM.

### Hạng 2 — Duy trì nhiều giả thuyết có thể thu hồi

**Gốc:** một quỹ đạo ReAct, việc giữ ứng viên phụ thuộc hoàn toàn vào lead.

**Thay thế:** lưu tối đa hai đường suy luận cạnh tranh, mỗi đường có nguồn và các tiền đề phụ thuộc.

```text
H = top2(candidate_paths)
q = query_that_best_separates(H)
H = revise(H, readers(q))
invalidate_descendants(rejected_premises)
answer = best_supported_complete_path(H)
```

Kế thừa tìm kiếm đường suy luận của [Asai et al., ICLR 2020](https://openreview.net/pdf/fa277741cbc95eb3633390b11e24289ded2cca2f.pdf) và thiết kế nhiễu của [Jiang & Bansal, ACL 2019](https://aclanthology.org/P19-1262/).

**Có thể mới:** chọn truy vấn phân biệt hai giả thuyết thay vì mở rộng đường có điểm cao nhất, đồng thời thu hồi kết luận phụ thuộc.

**Chi phí:** trạng thái dài hơn, có thể tốn thêm một lượt nên phải thay thế lượt hỏi lại thông thường. Hỏng khi đường đúng bị loại sớm.

**Đối thủ:** prompt yêu cầu giữ hai ứng viên và kiểm tra chéo. Hình 9 chứng minh baseline đã có khả năng này.

**Thử:** 50 câu có hai bridge entity hợp lý. Bác bỏ nếu recall đường đúng sau hai lượt và EM không vượt prompt đối chứng.

### Hạng 3 — Phân bổ tính toán theo giá trị thông tin

**Gốc:** mỗi lần cần thêm bằng chứng đều broadcast toàn bộ.

```text
read_all(q1)
for action in {stop, local_verify, subset_read, broadcast}:
    score[action] = predicted_EM_gain(action) / cost(action)
execute_best_feasible_action()
```

Kế thừa truy hồi khi thiếu tự tin của [FLARE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.495/). PGM (`2611.39321`, chưa xác minh venue) đã học chọn chunk từ preview.

**Có thể mới:** học giá trị biên của từng hành động từ replay các quỹ đạo PARSER, dùng logistic regression nhỏ với đặc trưng xung đột, mức phủ và độ mới.

**Chi phí:** tạo dữ liệu phản thực ngoại tuyến. Hỏng khi router bỏ qua bridge chưa biết.

**Đối thủ:** broadcast lượt đầu, BM25 top-k các lượt sau.

**Thử:** 100 câu 28K, so đường EM–thời gian. Bác bỏ nếu không vượt BM25 hoặc lợi ích biến mất khi cache được giữ.

### Hạng 4 — Học trích manh mối chưa đủ trả lời

**Gốc:** quyết định nhị phân dựa trên khả năng trả lời cục bộ.

```text
reader(chunk,q) → DIRECT | BRIDGE | IRRELEVANT
send sentence_ids(DIRECT, BRIDGE)
train LoRA with supporting facts and hard negatives
```

Kế thừa giám sát bằng chứng của [HotpotQA, EMNLP 2018](https://aclanthology.org/D18-1259/) và liên kết thực thể của DFGN.

**Có thể mới:** huấn luyện reader phát hiện giá trị của bằng chứng đối với bước suy luận tiếp theo, kể cả khi chưa thể trả lời query hiện tại.

**Chi phí:** LoRA nhỏ, tăng phản hồi dương giả. Rủi ro làm quá tải lead.

**Đối thủ:** sửa prompt cho phép trả manh mối một phần.

**Thử:** vài nghìn cặp query–chunk, đo recall supporting facts ở cùng số token truyền. Bác bỏ nếu prompt đạt tương đương hoặc lợi ích không chuyển sang 2Wiki.

## 3. Lựa chọn và phản biện

Tôi chọn **hạng 1**, tiếp theo là 2 → 3 → 4. Hạng 1 có can thiệp nhân quả rõ, dễ cô lập khỏi năng lực planning, phù hợp Qwen3.5-4B và không đòi hỏi training lớn.

**Phản biện mạnh nhất:** Hình 10 có thể chỉ là lỗi suy luận của lead. Quote đúng đã chứa cả tên chồng, quan hệ vợ chồng và thông tin gia đình. Chỉ cần bỏ trường `answer` hoặc yêu cầu kiểm tra chủ thể có thể giải quyết phần lớn trường hợp. Khi đó đóng góp thích nghi quá nhỏ cho main track.

### Thí nghiệm quyết định trước khi đầu tư

1. Lấy 128–256 câu tự nhiên ở 7K–28K. Phân loại lỗi thành thiếu evidence, sai định danh, sai tổng hợp, sai phân rã và dừng sớm.
2. Replay cùng kết quả reader với bốn giao thức gồm nguyên bản đã sửa, quote-only, cửa sổ cố định và mở rộng thích nghi. Thêm oracle cung cấp đoạn nguồn đầy đủ để ước lượng dư địa.
3. Chạy end-to-end trên cả hai benchmark, thêm nhiễu đồng danh có kiểm soát. So cùng checkpoint, lượng tử hóa, ngân sách prefill/decode thực tế và thời gian trên cùng máy. Đo EM chuẩn, Sub_EM, recall bằng chứng và bootstrap ghép cặp theo câu hỏi.
4. Kiểm tra cả checkpoint [PARSER-4B đã RL](https://huggingface.co/inNexus/parser-qwen35-4b) nếu triển khai được. Tách riêng kết quả không RL.

Lưu ý đánh giá độc lập với kiến trúc: `eval/eval.py:568–578` chọn giữa hai prediction dựa trên điểm với nhãn vàng. Khi xây baseline đã sửa, cần cố định cách trích prediction trước khi chấm.

**Điều kiện dừng hướng nghiên cứu:** nếu oracle mở nguồn chỉ cải thiện rất ít trên dữ liệu tự nhiên, hoặc cửa sổ cố định hấp thụ gần hết lợi ích, chuyển sang hạng 2. Không nên xây cả hệ thống trước khi xác nhận nút thắt.

Tôi chỉ đọc tài liệu, mã nguồn và tra cứu web. Không sửa file, gọi Ollama, chạy mô hình hay sử dụng tác nhân khác.