## 1. Phân tích tám kiến trúc

Tôi chọn **MHM-LRU làm kiến trúc gốc để cải tiến**. Lý do chính là có thể thay đổi trực tiếp thuật toán quản lý bộ nhớ, chạy không cần huấn luyện và kiểm chứng bằng các chỉ số trung gian mà chính tác giả đã định nghĩa.

Trong phần dưới, **Đo** là kết quả tác giả công bố, **Suy luận** là nhận định của tôi. HQA viết tắt cho HotpotQA.

### 1. MemAgent — 2507.02259

- **Kiến trúc:** Đọc tuần tự, mỗi chunk sinh lại toàn bộ memory từ câu hỏi, memory cũ và chunk mới. Huấn luyện RL qua nhiều lượt hội thoại độc lập, dùng phần thưởng cuối chuỗi (§3–4).
- **Đo:** Qwen2.5-7B-Instruct sau RL đạt HQA 82,03% tại 28K, 74,22% tại 896K và 71,88% tại 3,5M (Bảng 1).
- **Điểm yếu đo được:** LongBench-QA giảm từ 48,2% xuống 45,3% khi chuyển từ memory 1.024/chunk 5.000 sang memory 4.096/chunk 1.928 (Bảng 9). PGM đo lại tỷ lệ giữ gold facts chỉ còn 60,06% tại 896K (PGM, Bảng 4).
- **Suy luận:** Tăng dung lượng memory đồng thời tăng số lần ghi đè có thể phản tác dụng. Bảng 9 chưa cô lập riêng hai biến này.

### 2. ReMemR1 — 2509.23040

- **Kiến trúc:** Lưu lịch sử các memory; mô hình sinh truy vấn callback, lấy memory cũ có độ trùng từ cao nhất rồi tích hợp vào bước tiếp theo. RL có phần thưởng nhiều cấp (§2.2–2.3, phương trình 3).
- **Đo:** Qwen2.5-7B đạt HQA 80,8% tại 6.400 tài liệu, so với MemAgent 75,8% (Bảng 1a).
- **Điểm yếu đo được:** Qwen2.5-3B trên 2Wiki giảm từ 53,5% tại 50 tài liệu xuống 37,8% tại 6.400 tài liệu (Bảng 1b). Callback bằng luật chỉ đạt 27,3% tại độ dài cuối (Bảng 4).
- **Suy luận:** Callback không thể khôi phục dữ kiện chưa từng được ghi vào memory. Lịch sử memory cũng tạo chi phí lưu trữ tăng theo tài liệu.

### 3. InfMem — 2602.02704

- **Kiến trúc:** `PreThink → Retrieve → Write`, tự quyết định cần tìm gì, lấy bao nhiêu đoạn và khi nào dừng. Có chỉ mục toàn tài liệu, truy cập được cả phần chưa đọc (§3.2, Algorithm 1).
- **Đo:** Qwen3-4B + RL đạt HQA 66,13% tại 896K, vượt MemAgent + RL 51,70%; bản không huấn luyện đạt 49,07% (Bảng 1).
- **Điểm yếu đo được:** Với Qwen2.5-7B + RL, InfMem thua MemAgent tại 28K, 59,20% so với 65,58%; tại 896K cũng thua 57,51% so với 58,39% (Bảng 1).
- **Suy luận:** Lợi ích của bộ điều khiển phụ thuộc backbone và nhiệm vụ. Khả năng truy xuất toàn cục khiến giao thức khác đáng kể với đọc streaming thuần túy.

### 4. GRU-Mem — 2602.10560

- **Kiến trúc:** Thêm cổng quyết định có cập nhật memory và có kết thúc đọc hay không, học các quyết định bằng RL (§3).
- **Đo:** Qwen2.5-7B-Instruct, trung bình HQA 7K–896K đạt 76,37% với exit gate, thời gian 209,33 giây, so với MemAgent 76,07% và 463,38 giây (Bảng 1, §4).
- **Điểm yếu đo được:** Trên Qwen2.5-3B, bật exit gate làm HQA giảm từ 69,04% xuống 65,33%. Trên 7B, tác vụ MQ giảm từ 96,43% xuống 84,12% (Bảng 1).
- **Suy luận:** Mô hình nhỏ khó đánh giá chính xác thời điểm đã đủ bằng chứng. Tác giả cũng ghi nhận huấn luyện kém ổn định hơn (§5).

### 5. MHM-LRU — 2607.01523

- **Kiến trúc:** Chia memory thành nhiều head văn bản độc lập. Mỗi bước đọc toàn bộ memory nhưng chỉ ghi lại head lâu nhất chưa được cập nhật. Không cần huấn luyện (§4, phương trình 5–6).
- **Đo:** Qwen2.5-14B-Instruct, tổng memory 4.096 token chia thành 4 head. HQA tại 896K đạt 49,74%, so với MemAgent không RL 21,62%; BABILong 1M đạt 41,41% (§5.1, Bảng 1–2).
- **Điểm yếu đo được:** Tại 896K, tỷ lệ từng ghi được đáp án MCR là 69,16%, tỷ lệ giữ lại sau khi đã ghi MRR là 73,96%. Chọn head theo relevance đạt MRR 74,71% nhưng accuracy chỉ 45,31% (Bảng 3).
- **Suy luận:** LRU giảm ghi đè nhưng vẫn thay head bất kể giá trị của dữ kiện. Chỉ tối ưu MRR chưa đảm bảo cải thiện đáp án.

### 6. PARSER — 2609.06702

- **Kiến trúc:** Lead agent điều phối các subagent đọc chunk song song, tổng hợp phát hiện và đặt truy vấn tiếp theo để giải quyết các mắt xích còn thiếu (§3).
- **Đo:** Qwen3.5-4B, HQA Sub_EM trung bình 7K–896K đạt 84,57%; riêng 896K đạt 85,42%, so với ReMemR1 73,44% (Bảng 1a).
- **Điểm yếu đo được:** Tại 896K, thay chunk 4.096 token bằng toàn tài liệu làm kết quả giảm từ 85,42% xuống 53,13% (Bảng 4). Phụ lục F.2 ghi nhận subagent nhầm hai người có tên gần giống nhau.
- **Suy luận:** Chất lượng phân đoạn và xác minh danh tính quyết định đáng kể kết quả. Chạy tuần tự trên một GPU có thể làm mất lợi thế tốc độ song song.

### 7. MemDuet — 2610.19928

- **Kiến trúc:** System 1 nhỏ đề xuất hành động trên cửa sổ chunk; System 2 lớn xác minh, cập nhật memory và đánh giá lại các quyết định còn lại theo trạng thái mới (§3).
- **Đo:** Qwen3.5-2B + Qwen2.5-7B-Instruct đạt HQA 82,03% tại 896K, 75,78% tại 3,5M; tốc độ tương ứng gấp 18,688 và 49,613 lần RL-MemAgent (Bảng 1, §4.1).
- **Điểm yếu đo được:** Tại 896K, bỏ xác minh hoặc bỏ đánh giá lại trạng thái đều làm accuracy giảm xuống 78,13%; bỏ Stage II huấn luyện giảm xuống 29,69% (Bảng 3).
- **Suy luận:** Phần xác minh có giá trị thực nghiệm rõ ràng, nhưng tái tạo năng lực chọn chunk của mô hình nhỏ mà không huấn luyện là trở ngại lớn.

### 8. PGM — 2611.39321

- **Kiến trúc:** Tạo preview không phụ thuộc câu hỏi cho toàn tài liệu, selector chọn chunk cần đọc, reader cố định cập nhật hoặc giữ memory. Selector học từ supporting facts và phần thưởng đáp án (§3).
- **Đo:** PGM-Selective-7B đạt SubEM trung bình 78,75% trên HQA 28K–896K, so với ReadAll 75,00%. Tại 896K, hai bản đạt 75,00% và 68,75% (Bảng 1). Bài ghi mô hình 7B nhưng phần thiết lập không xác định rõ backbone khởi tạo của PGM.
- **Điểm yếu đo được:** Tại 224K, selector học được đạt 76,56%, chọn gold chunks đạt 85,94% (Bảng 3a). Tại 896K, memory vẫn chứa 64,43% token không liên quan (Bảng 4).
- **Suy luận:** Chọn đúng nguồn trước khi ghi còn nhiều dư địa cải thiện. Preview toàn tài liệu cũng đòi hỏi một lượt đọc trước.

## 2. Có so sánh trực tiếp được không?

**Không thể lập bảng xếp hạng chung đáng tin cậy từ các số trên.** Nên ưu tiên so sánh trong cùng bảng của từng bài.

| Khác biệt | Bằng chứng và hệ quả |
|---|---|
| Backbone và huấn luyện | MHM dùng Qwen2.5-14B-Instruct không RL, MemAgent dùng checkpoint RL, PARSER dùng Qwen3.5-4B (MHM §5.1, MemAgent Bảng 1, PARSER Bảng 1). |
| Quyền truy cập tài liệu | MemAgent đọc một chiều; ReMemR1 truy hồi memory cũ; InfMem truy xuất toàn tài liệu; PGM có preview trước khi chọn (§3 của từng bài, ReMemR1 §2.2). |
| Ngân sách memory | MHM dùng tổng 4.096 token (§5.1); PGM giới hạn 1.024 token (Phụ lục A); ReMemR1 còn lưu lịch sử (§2.2). |
| Chấm điểm | PARSER và PGM ghi rõ Sub_EM/SubEM; ReMemR1 mô tả exact match trong phần reward (§2.3). Không nên giả định tất cả script chuẩn hóa giống nhau. |
| Độ dài và tập mẫu | ReMemR1 báo số tài liệu (Bảng 1); PARSER quy đổi 6.400 đoạn thành 896K token (Bảng 1); PGM đánh giá 128 câu mỗi độ dài (§4.1). |
| Chi phí | MemDuet đo thời gian và output token tương đối (Bảng 1); PGM cộng input/output kể cả preview (Bảng 1, §4.1). Hai tỷ lệ chi phí không tương đương. |

Ví dụ rõ nhất: cùng tên MemAgent tại HQA 896K, bài gốc báo **74,22%** (Bảng 1), MHM báo **21,62%** (Bảng 1), PGM báo **75,00%** (Bảng 1). Đây là các baseline với điều kiện khác nhau.

## 3. Đề xuất cải tiến MHM-LRU

Tôi sẽ giữ nguyên backbone, prompt trả lời cuối, số head và tổng ngân sách memory. Chỉ thay logic quản lý ghi nhớ. Ba thay đổi dưới đây đều là **giả thuyết chưa thực nghiệm**.

### A. Ghi thử rồi kiểm tra mất dữ kiện — ưu tiên cao nhất

**Thay:** Bước ghi đè vô điều kiện trong phương trình 6 của MHM.

**Căn cứ:** MRR chỉ đạt 73,96% tại 896K (MHM, Bảng 3). MemDuet cho thấy bỏ xác minh làm accuracy giảm từ 82,03% xuống 78,13% tại cùng độ dài (Bảng 3).

Ý tưởng là giữ nguyên LRU, nhưng cho phép từ chối bản cập nhật nếu nó xóa một dữ kiện cầu nối chưa được thay thế.

```text
h = least_recently_updated(memory)
old = memory[h]
draft = writer(question, memory, chunk, h)
lost = facts(old) - facts(draft) - facts(other_heads)
protected = unresolved_bridge_facts(lost, question, memory)
if protected and not contradicted(protected, chunk):
    draft = merge_within_budget(protected, draft)
memory[h] = draft
```

- **Gần nhất:** MemDuet xác minh hành động trước khi ghi; GRU-Mem có cổng cập nhật. Khác biệt đề xuất là kiểm tra trực tiếp dữ kiện bị mất giữa hai phiên bản.
- **Thử nhỏ:** Dùng parser theo luật trích tên riêng, ngày tháng, số và quan hệ từ memory. So sánh với LRU nguyên bản trên 32 câu HQA 112K, tăng lên 448K nếu có tín hiệu. Đây là ngân sách thử nghiệm tôi đề xuất.
- **Bỏ nếu:** MRR không tăng, hoặc tăng nhưng số câu đúng không tăng sau khi chạy toàn bộ tập kiểm tra cùng độ dài.

### B. Ghi có điều kiện theo độ mới của bằng chứng

**Thay:** Mỗi chunk luôn phải tạo một memory mới.

**Căn cứ:** PGM-Selective tại 896K giảm từ 181,13 xuống 80,43 lượt cập nhật trung bình mà vẫn giữ 86,69% gold facts như ReadAll (Bảng 4). Accuracy tăng từ 68,75% lên 75,00% (Bảng 1).

```text
anchors = entities(question) ∪ unresolved_entities(memory)
evidence = extract_sentences(chunk, anchors)
novel = remove_duplicates(evidence, memory)
if novel is empty and not periodic_audit():
    continue
h = least_recently_updated(memory)
memory[h] = writer(question, memory, chunk, h)
advance_update_clock(h)
```

- **Gần nhất:** PGM, GRU-Mem và MemDuet. Ở đây dùng luật cục bộ, không cần selector được huấn luyện hay preview toàn tài liệu.
- **Thử nhỏ:** Trên cùng 32 câu HQA 112K, đo thêm tỷ lệ chunk chứa supporting facts bị bỏ qua.
- **Bỏ nếu:** MCR giảm hoặc không tiết kiệm được ít nhất 25% số lượt gọi writer. Ngưỡng này là tiêu chí kỹ thuật đề xuất.

### C. Truy hồi lại đoạn gốc khi xuất hiện thực thể cầu nối

**Thay:** Sau khi ghi memory, cho phép sửa lỗi bỏ sót từ những chunk đã đọc bằng chỉ mục trên CPU.

**Căn cứ:** MCR của MHM tại 896K chỉ đạt 69,16% (Bảng 3). ReMemR1 tại 6.400 tài liệu trên HQA 7B đạt 80,8%, vượt MemAgent 75,8% (Bảng 1a).

```text
index.add(chunk_id, chunk)
new_entities = entities(memory_new) - entities(memory_old)
for entity in unresolved(new_entities):
    hits = index.search(entity, before=chunk_id)
    passage = best_unseen_passage(hits, question)
    if passage and retrieval_budget_remaining():
        h = least_recently_updated(memory)
        memory[h] = writer(question, memory, passage, h)
```

- **Gần nhất:** ReMemR1 truy hồi memory; InfMem truy hồi nguồn gốc. Đề xuất giới hạn ở phần tài liệu đã đọc và chỉ kích hoạt khi xuất hiện thực thể mới.
- **Thử nhỏ:** BM25 cục bộ, tối đa 2 lần truy hồi mỗi câu, mỗi lần 1 đoạn 512 token. Đây là cấu hình thử đề xuất.
- **Bỏ nếu:** Không tăng accuracy hoặc MCR khi so với baseline được cấp cùng số lượt gọi bổ sung.
- **Đánh đổi:** Chỉ mục tăng theo độ dài tài liệu. Phải báo cáo riêng chi phí này, vì phương án không còn là streaming với tổng bộ nhớ hằng số.

### Thiết lập phù hợp phần cứng

Đây là kế hoạch thực nghiệm của tôi, chưa phải kết quả đã chạy.

| Thành phần | Lựa chọn |
|---|---|
| GPU RTX 5060 Ti 16GB | Qwen2.5-14B-Instruct lượng tử hóa 4-bit, batch 1; giảm xuống 7B nếu thiếu VRAM |
| MacBook 24GB | Chuẩn bị dữ liệu, BM25, đánh giá, phân tích trajectory |
| Baseline | MHM-LRU nguyên bản cùng checkpoint lượng tử hóa |
| Memory | 4 head × 1.024 token, theo MHM §5.1 |
| Thứ tự thử | Baseline → A → B → C → tổ hợp những thay đổi có lợi |
| Chỉ số | SubEM, MCR, MRR, supporting-fact recall, input/output token, thời gian, peak VRAM |

Cần phân biệt MCR/MRR của MHM dựa trên sự xuất hiện của đáp án trong memory với tỷ lệ giữ supporting facts của PGM. Tôi sẽ đo cả hai vì giữ được chuỗi đáp án chưa chắc đã giữ được chuỗi suy luận.

**Mốc thành công:** Trước hết vượt MHM-LRU chạy lại trên cùng máy và cùng cấu hình bằng so sánh ghép cặp từng câu. Sau đó mới kiểm tra khả năng vượt mốc công bố 49,74% tại 896K (MHM, Bảng 1). Chưa có cơ sở để tuyên bố vượt PARSER hoặc MemDuet.

## 4. Phản ví dụ mạnh nhất cho phương án A

**Bảo vệ dữ kiện sai có thể khiến memory ngày càng khó sửa.**

PARSER, Phụ lục F.2, có một ca thực tế rất phù hợp:

- Câu hỏi hỏi chồng của Princess Elene of Georgia.
- Bằng chứng đúng liên kết Elene với Prince Archil of Imereti.
- Một đoạn khác nói về Grand Duchess Elena Vladimirovna of Russia và chồng bà là Prince Nicholas.
- Subagent nhầm hai thực thể, khiến lead agent tiếp nhận bằng chứng sai.

Nếu memory ban đầu lưu quan hệ sai `Elene → Prince Nicholas`, phương án A có thể xem đây là dữ kiện cầu nối quan trọng và liên tục phục hồi nó sau mỗi lần writer cố sửa. **MRR có thể tăng trong khi accuracy giảm.**

PGM cũng đưa ra một cảnh báo độc lập: tại HQA 112K, ép reader viết lại memory ở chunk 16 vẫn giữ đúng ngày sinh và trả lời đúng, dù đã vô hiệu hóa nhánh `KEEP_MEMORY` (Phụ lục C). Điều này cho thấy bản thân việc viết lại chưa chắc là nguyên nhân gây lỗi.

Vì vậy, phép thử quyết định cho A là tạo tập câu hỏi có **thực thể gần tên, thông tin gây nhiễu xuất hiện trước và bằng chứng phân giải xuất hiện sau**. Nếu A giữ sai lâu hơn LRU nguyên bản, tôi sẽ loại cơ chế bảo vệ cứng và chuyển sang kiểm tra tính nhất quán của quan hệ trước khi bảo vệ.

**Kết luận:** Tôi ưu tiên thử A trên MHM-LRU vì thay đổi nhỏ, không cần RL, không cần API, giữ nguyên giới hạn memory và có thể kiểm chứng trực tiếp giả thuyết về mất bằng chứng. Nếu lỗi chủ yếu nằm ở việc chưa từng ghi được bằng chứng, kết quả MCR sẽ chỉ ra rằng cần chuyển trọng tâm sang C.