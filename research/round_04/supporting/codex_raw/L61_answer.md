# Hai hướng thiết kế độc lập

Tôi đề xuất chuyển trọng tâm sang **thông tin mà kiến trúc buộc phải đánh mất hoặc làm sai lệch trong quá trình suy luận**. Đây là hai hạn chế có thể phát biểu thành bài toán toán học, kể cả khi LLM có năng lực suy luận rất tốt.

Tôi đã đọc các ghi chú được chỉ định, kiểm tra tài liệu liên quan trên web, không sửa file và không mở tập 397 câu. Các kết quả thực nghiệm đề xuất dưới đây đều chưa chạy.

---

# 1. Memory with Retrieval Recourse — Bộ nhớ có tính đến khả năng tìm lại

**Đặt cược lớn nhất của tôi.**

### 1. Phương pháp gốc

[Baleen, NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/file/e8b1cbd05f6e6a358a81dee52493dd06-Paper.pdf). Đã xác minh nơi đăng.

### 2. Kiến trúc gốc

```text
Question → Retrieve → Condense → Retrieve → Condense → Answer
                         ↑                     ↑
                    compact context       compact context
```

Mỗi chặng nén bằng chứng đã lấy thành ngữ cảnh nhỏ để phục vụ chặng sau.

### 3. Hạn chế cấu trúc

Khi ngân sách bộ nhớ hữu hạn, hệ thống phải quyết định giữ gì **trước khi biết truy vấn tương lai**.

Hai đoạn hữu ích ngang nhau có thể mang giá trị lưu trữ hoàn toàn khác nhau. Một đoạn dễ tìm lại khi biết tên thực thể. Đoạn kia chỉ xuất hiện nhờ một truy vấn tình cờ ở chặng đầu.

Hàm mục tiêu đánh giá độ liên quan hiện tại không biểu diễn sự khác biệt này.

### 4. Bằng chứng

- 56/100 câu MuSiQue có nguồn cần thiết xuất hiện trước khi biết cầu nối.
- Tài liệu 43 cho thấy khi biết cầu nối, BM25 có thể tăng độ phủ từ 78% lên 95%.

Hai quan sát kết hợp tạo ra câu hỏi mới. Trong 56 câu đó, **bao nhiêu nguồn thực sự cần được nhớ vì không thể tìm lại với ngân sách còn lại?**

Chưa có số liệu trả lời.

### 5. Insight

Giá trị của bộ nhớ là mức tổn thất kỳ vọng nếu quên, sau khi đã cho phép tác tử tối ưu việc truy hồi lại.

Đây là bài toán tối ưu ngẫu nhiên hai giai đoạn (*stochastic optimization with recourse*).

### 6. Cơ chế mới

```text
Retrieved passages
        ↓
Future-query distribution
        ↓
Simulated future retrieval
        ↓
Joint memory allocation
        ↓
Retained evidence + actual future retrieval
        ↓
Reasoning
```

Học phân phối các truy vấn tương lai từ quỹ đạo huấn luyện. Với mỗi tương lai giả định, mô phỏng những nguồn có thể lấy lại. Tối ưu tập bộ nhớ chung cho các tương lai đó.

Trong huấn luyện, dùng decomposition và supporting paragraphs của MuSiQue để tạo nhãn. Khi suy luận chỉ dùng trạng thái hiện tại.

### 7. Công thức và giả mã

Gọi \(E_z\) là tập bằng chứng cần thiết trong tương lai \(z\), \(R_z\) là tập có thể tìm lại, \(M\) là bộ nhớ.

\[
M^*=\arg\max_{c(M)\le B}
\mathbb E_z
[\mathbf1(E_z\subseteq M\cup R_z)].
\]

Đặt \(D_z=E_z\setminus R_z\). Khi đó:

\[
F(M)=\sum_z p_z\mathbf1[D_z\subseteq M].
\]

```python
scenarios = predict_future(state)
for z in scenarios:
    recovered = simulate_retrieval(z, budget)
    D[z] = required(z) - recovered

memory = solve_budgeted_set_selection(D, probabilities)
```

Với \(n\) đoạn và \(S\) kịch bản, biểu diễn chính xác bằng ILP gồm \(n+S\) biến nhị phân và \(O(nS)\) ràng buộc. Trường hợp tổng quát NP-hard. Thử nghiệm nhỏ giải chính xác, sau đó distill sang mạng chọn tập.

Ước lượng \(D_z\) trực tiếp bằng mạng dự đoán tập là phương án tránh sinh nhiều quỹ đạo lúc chạy.

### 8. Khác biệt thuật toán

Baleen học nén ngữ cảnh. Phương pháp này tối ưu **khả năng hoàn thành chuỗi bằng chứng sau khi được phép tìm lại**, có tính đến sự bổ sung giữa các đoạn.

Ví dụ, hai đoạn cùng cần cho một chuỗi có thể vô dụng riêng lẻ nhưng rất giá trị khi giữ chung. Xếp hạng từng đoạn độc lập không biểu diễn được điều đó.

### 9. Vì sao có thể hơn

- Giải phóng bộ nhớ khỏi nguồn dễ tái tạo.
- Bảo vệ nguồn chưa liên quan nhưng khó phục hồi.
- Phân bổ bộ nhớ theo xác suất hoàn thành toàn bộ chuỗi.

Có thể xây dựng phản ví dụ chứng minh chính sách giữ theo relevance có tỷ lệ xấp xỉ tiến về 0.

### 10. Bài gần nhất và nguy cơ mất tính mới

- [MEM1](https://arxiv.org/abs/2506.15841) học quản lý bộ nhớ bằng RL.
- [MEMENTO](https://arxiv.org/abs/2612.10360) giữ KV hữu ích cho truy vấn tương lai.
- [MEGRAG](https://arxiv.org/abs/2608.02195) biểu diễn bằng chứng nhiều chặng bằng đồ thị.

Nguy cơ cao nếu chỉ dự đoán future relevance. Phần cần bảo vệ là tối ưu tập bằng chứng có tính đến khả năng truy hồi lại dưới ngân sách hữu hạn. Chưa xác minh được rằng chưa có công trình trùng trực tiếp.

### 11. Thử nghiệm nhỏ nhất

Trên 100 câu `diag`, dùng oracle decomposition để cô lập giới hạn kiến trúc.

So sánh cùng ngân sách bộ nhớ và truy hồi:

1. BM25 trên toàn bộ lịch sử đã lấy.
2. Giữ theo relevance hiện tại.
3. Giữ theo oracle future relevance.
4. Giữ theo oracle future relevance nhân xác suất không tìm lại.
5. Tối ưu tập \(D_z\).

Đo complete-support recall và số token.

**Bác bỏ:** nếu phần lớn nguồn xuất hiện sớm đều dễ tìm lại, hoặc phương án 5 không hơn phương án 4 đáng kể ngay với oracle. Khi đó không đáng phát triển bộ tối ưu tập.

### 12. Chi phí

BM25 và ILP chạy CPU trên Mac. Mạng dự đoán dùng encoder 100–300M tham số, huấn luyện trên GPU 16GB. LLM 4B–8B lượng tử hóa chạy cục bộ. Không cần RL toàn mô hình.

### 13. Phản biện mạnh nhất

Lưu toàn văn mọi đoạn vào RAM rồi tìm lại bằng BM25 gần như miễn phí. Nếu giải pháp này ngang phương pháp mới về cả chất lượng và chi phí, giả định khan hiếm bộ nhớ thiếu sức thuyết phục.

Phải tính riêng ngân sách RAM, truy cập, mã hóa và token đọc. Không được cấm baseline lưu lịch sử để tạo lợi thế.

### 14. Bỏ hết heuristic còn gì?

Còn hàm mục tiêu hai giai đoạn và bài toán chọn tập có tính bổ sung. Model mạnh vẫn phải quyết định dưới bất định về tương lai. Tuy nhiên, nếu baseline độc lập hoặc lịch sử BM25 đạt tương đương, tôi sẽ bỏ hướng này.

---

# 2. Selection-Aware Evidence Inference — Suy luận có mô hình hóa cách bằng chứng được chọn

### 1. Phương pháp gốc

[FLARE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.495/) và [IRCoT, ACL 2023](https://aclanthology.org/2023.acl-long.557/). Đã xác minh.

### 2. Kiến trúc gốc

```text
Reasoning → Tentative hypothesis → Query → Evidence
    ↑                                       │
    └───────────────────────────────────────┘
```

FLARE dùng nội dung dự đoán để truy hồi. IRCoT dùng bước suy luận đã sinh.

### 3. Hạn chế cấu trúc

Giả thuyết hiện tại ảnh hưởng đến quá trình lấy mẫu bằng chứng. Vì thế, nguồn tìm được có chứa giả thuyết chưa chắc cung cấp nhiều thông tin xác nhận nó.

Một retriever hoàn hảo về độ liên quan vẫn có thể khuếch đại hiện tượng này.

### 4. Bằng chứng

Quan sát 10%→19% cho thấy truy vấn chứa đáp án sai thay đổi phân phối đoạn được lấy về. Chưa chứng minh nó làm giảm độ chính xác cuối cùng.

### 5. Insight

Mỗi truy vấn là một phép đo có thiên lệch riêng. Cần học phân phối kết quả của phép đo khi giả thuyết đúng và khi giả thuyết sai.

### 6. Cơ chế mới

```text
Candidate hypotheses → Query actions
          ↓                  ↓
      Belief state     Retrieval channel
          ↑                  ↓
          └── Likelihood-ratio update
```

Huấn luyện mô hình nhỏ dự đoán kết quả truy hồi có điều kiện theo hành động truy vấn và tính đúng của giả thuyết.

Kết quả gồm hỗ trợ, phản bác, chỉ đồng xuất hiện và không liên quan.

### 7. Công thức và giả mã

Với giả thuyết \(H\), truy vấn \(a\), quan sát \(o\):

\[
b'(h)\propto b(h)P_\theta(o\mid h,a,s).
\]

Chọn truy vấn bằng thông tin tương hỗ kỳ vọng:

\[
a^*=\arg\max_a I_\theta(H;O\mid a,s).
\]

```python
belief = initial_distribution(question)
for step in budget:
    a = maximize_expected_information(belief, actions)
    obs = encode(retrieve(a))
    belief *= channel(obs, hypotheses, a, state)
    belief = normalize(belief)
```

Với \(A\) hành động, \(H\) giả thuyết và \(C\) loại quan sát, tính điểm \(O(AHC)\) mỗi lượt, ngoài chi phí truy hồi.

Phải điều kiện hóa theo lịch sử và nguồn đã thấy để tránh đếm bằng chứng lặp nhiều lần.

### 8. Khác biệt thuật toán

Đưa retriever vào mô hình xác suất như một kênh quan sát phụ thuộc hành động. Cùng một đoạn có thể dẫn đến mức cập nhật khác nhau tùy truy vấn đã tạo ra nó.

### 9. Vì sao có thể hơn

Một đoạn nhắc tên ứng viên sau truy vấn chứa chính tên đó có thể xuất hiện thường xuyên ngay cả khi ứng viên sai. Likelihood ratio gần 1 sẽ tự làm giảm giá trị xác nhận.

Truy vấn chứa giả thuyết vẫn hữu ích khi thực sự có sức phân biệt.

### 10. Bài gần nhất và nguy cơ mất tính mới

[CoRM-RAG](https://arxiv.org/abs/2605.01302) đã học đánh giá bằng chứng trước truy vấn thiên lệch. [InfoGain-RAG](https://arxiv.org/abs/2509.12765) đã dùng information gain để xếp hạng và lọc tài liệu.

Bayesian experimental design cũng là nền tảng lâu đời. Tính mới phải nằm ở việc ước lượng kênh truy hồi phụ thuộc hành động từ các truy vấn can thiệp ghép cặp và dùng nó xuyên suốt suy luận nhiều chặng.

### 11. Thử nghiệm nhỏ nhất

Tạo cặp ứng viên đúng/sai cùng loại từ tập train. Với mỗi cặp, chạy truy vấn trung tính, truy vấn chứa ứng viên đúng và ứng viên sai.

So sánh:

- BM25 trung tính.
- Truy hồi đối xứng cho cả hai ứng viên.
- Bộ phân loại bằng chứng không biết truy vấn.
- Bộ ước lượng kênh biết truy vấn.

Đo Brier score, accuracy và tỷ lệ đổi từ đúng sang sai. Tách thực thể giữa train/test.

**Bác bỏ:** nếu truy hồi đối xứng đơn giản đạt tương đương, hoặc biết hành động truy vấn không cải thiện dự báo ngoài mẫu.

### 12. Chi phí

Khoảng 5.000–20.000 câu train, mỗi câu ba truy vấn BM25. Encoder nhỏ hoặc MLP trên embedding đóng băng. Phù hợp GPU 16GB. Đây là dự toán, chưa benchmark.

### 13. Phản biện mạnh nhất

Nếu reader hiểu hoàn hảo quan hệ ngữ nghĩa, đồng xuất hiện sai không có giá trị xác nhận ngay từ đầu. Khi đó thiên lệch truy hồi chủ yếu làm lãng phí ngân sách, còn lợi ích hiệu chỉnh posterior có thể rất nhỏ.

### 14. Bỏ hết heuristic còn gì?

Còn mô hình kênh quan sát và quy tắc chọn hành động theo information gain. Model mạnh vẫn chịu hạn chế về những nguồn có thể quan sát, nhưng chưa chắc cần bộ hiệu chỉnh riêng. Phải thử trên model mạnh ngay ở pilot.

---

# Xếp hạng

| Tiêu chí | Hướng 1 | Hướng 2 |
|---|---|---|
| Hạn chế còn với model mạnh | Cao | Trung bình |
| Liên hệ dữ liệu đã đo | Cao | Khá cao |
| Tiềm năng đóng góp thuật toán | Cao | Khá cao |
| Rủi ro trùng ý tưởng | Trung bình | Cao |
| Khả thi phần cứng | Cao | Cao |
| Khả năng bị baseline đơn giản đánh bại | Cao | Cao |

**Tôi đặt cược vào hướng 1.** Phép thử đầu tiên tôi sẽ làm là đo giá trị oracle của việc nhớ có tính đến khả năng tìm lại, trên đúng 100 câu thăm dò.

Nếu vượt được cả BM25 toàn lịch sử lẫn oracle chấm điểm từng đoạn độc lập, ta có cơ sở để phát triển một method paper với ba đóng góp gắn kết gồm cách đặt bài toán, thuật toán chọn tập và bộ ước lượng học được. Nếu không vượt được, có thể dừng sớm trước khi tốn công huấn luyện.