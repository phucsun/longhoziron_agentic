# Đề xuất duy nhất — Học cách bảo toàn khả năng quan sát trước khi hành động

**Luận điểm:** Một agent thực thi dài hạn phải quyết định cần thu thập bằng chứng gì *trước khi chính hành động của nó làm mất khả năng xác định hậu quả về sau*.

Tôi đề xuất **Prospective Observability Learning (POL)**. Agent học từ tương tác phản thực trong sandbox để nhận biết những thông tin cần đo trước hành động, sao cho sau nhiều bước nó vẫn phân biệt được các lịch sử thực thi đòi hỏi cách xử lý khác nhau.

Đây là hướng tôi chọn vì nó tạo ra một giới hạn thông tin thực sự, đồng thời đặt bài toán nghiên cứu vào biểu diễn và ước lượng trạng thái, phù hợp với kết quả dự án.

## 1. Phương pháp gốc

[ReAct — Yao et al., ICLR 2023](https://openreview.net/pdf?id=WE_vluYUL-X), **đã xác minh công bố**.

ReAct xen kẽ suy luận bằng ngôn ngữ và hành động tương tác với môi trường.

```text
Lịch sử τₜ → LLM → Thought / Action → Environment
     ↑                                     │
     └──────────── Observation ────────────┘
```

Có thể biểu diễn chính sách bằng \(a_t\sim\pi_\theta(\cdot\mid\tau_t)\).

ReAct cho phép chủ động tìm kiếm thông tin. Tuy nhiên, kiến trúc không có thành phần chuyên biệt dự đoán hành động hiện tại sẽ làm mất khả năng phân biệt những trạng thái nào trong tương lai.

POL thay đổi đường thực thi hành động.

```text
                         Learned effect model
                                  ↓
LLM → Proposed action → Observability planner
                            ↓            ↓
                      Pre-action probes  │
                            ↓            ↓
                      Evidence store → Execute
                            ↓            ↓
                      Belief updater ← Observation
                            ↓
                           LLM
```

## 2. Giả định và phản ví dụ

Giả định ngầm cần phá vỡ là agent có thể trì hoãn việc thu thập bằng chứng cho đến khi phát sinh nhu cầu kiểm chứng.

Xét một API kho hàng chỉ cung cấp tổng tồn kho và thao tác `decrement(1)`. API không hỗ trợ lịch sử giao dịch, idempotency key hay truy vấn trạng thái yêu cầu.

Agent cần trừ đúng một đơn vị cho một đơn hàng. Lệnh trả về timeout. Sau nhiều công việc khác, agent đọc tồn kho.

| | Thế giới A | Thế giới B |
|---|---:|---:|
| Tồn kho trước lệnh, chưa đo | 101 | 100 |
| Lệnh thực sự thành công | Có | Không |
| Phản hồi | Timeout | Timeout |
| Tồn kho hiện tại | 100 | 100 |
| Quyết định đúng | Không gọi lại | Gọi lại |

Giả sử không có tác nhân khác thay đổi kho và yêu cầu đã kết thúc.

Hai lịch sử quan sát giống hệt nhau, kể cả khi lưu toàn bộ nhật ký thô. Trạng thái đầy đủ khác nhau ở nghĩa vụ đã hoàn thành hay chưa.

Với hai thế giới đồng xác suất, mọi chính sách chỉ sử dụng lịch sử này có xác suất thành công tối đa \(1/2\). Đọc lại vô hạn lần cũng vậy.

Một phép đo trước hành động phá vỡ giới hạn đó.

**Điểm nghiên cứu sâu hơn:** Trong môi trường hàng trăm API, agent phải học được *đo cái gì, vào thời điểm nào, cho hành động nào*, khi chưa biết trước mô hình tác dụng phụ.

## 3. Cơ chế tính toán

### Học khả năng phân biệt từ các nhánh thực thi

Tại sandbox huấn luyện, tạo các nhánh từ nhiều trạng thái ban đầu, can thiệp vào kết quả thực thi và tiếp tục chạy một đoạn hành động dài \(H\).

Mỗi nhánh \(i\) cung cấp:

- \(x_i(q)\): kết quả phép đo \(q\) trước hành động.
- \(z_i\): lịch sử quan sát sau hành động.
- \(y_i\): quyết định phục hồi đúng, xác định bằng bộ kiểm tra trạng thái độc lập.

Xây dựng tập các cặp gây nhầm lẫn:

\[
C=\{(i,j):z_i\equiv z_j,\;y_i\ne y_j\}.
\]

Một phép đo hữu ích khi phân tách được một cặp như vậy.

\[
d_q(i,j)=\mathbf1[x_i(q)\ne x_j(q)].
\]

Huấn luyện mô hình dự đoán khả năng phân biệt từ mô tả công cụ, tham số, lịch sử và hành động dự kiến. Khi triển khai, mô hình phải tổng quát hóa sang trạng thái chưa gặp.

### Chọn phép đo

Với ngân sách \(B\), chọn tập phép đo:

\[
S^*=\arg\max_{\sum_{q\in S}c_q\le B}
\sum_{(i,j)\in C}w_{ij}
\left[1-\prod_{q\in S}(1-d_q(i,j))\right].
\]

Trong triển khai, sử dụng các nhánh dự đoán từ mô hình đã học để tính mục tiêu này.

Đây là bài toán maximum coverage có trọng số. Phần tối ưu sử dụng thuật toán tham lam thông thường. Tôi không xem thuật toán chọn tập là đóng góp mới.

### Thực thi

```python
a = policy(history)
branches = effect_model.predict(history, a, horizon=H)
pairs = conflicting_recovery_pairs(branches)

S = greedy_distinguishing_probes(pairs, budget)
evidence = execute_reads(S)
result = execute(a)

belief = update(belief, a, evidence, result)
history.append(a, result, belief)
```

Bộ cập nhật duy trì phân phối trên các giả thuyết về hậu quả hành động, cập nhật khi có quan sát mới:

\[
b_{t+1}(s')\propto P(o_{t+1}\mid s')
\sum_s P(s'\mid s,a_t)b_t(s).
\]

Với \(K\) nhánh, \(M\) phép đo ứng viên và tối đa \(B\) phép đo chi phí đơn vị, chọn tham lam trực tiếp tốn \(O(BMK^2)\), ngoài chi phí sinh nhánh.

**Đóng góp cần chứng minh** là học biểu diễn dự đoán khả năng phân biệt phục vụ quyết định tương lai, bao gồm hậu quả tích lũy của nhiều hành động.

## 4. Vì sao model mạnh vẫn có thể thất bại?

ReAct hoàn toàn có thể tự nghĩ ra việc đọc kho trước khi trừ. Không thể chứng minh mọi chính sách ReAct đều thất bại.

Điều chứng minh được là **sau khi bỏ lỡ phép đo, năng lực suy luận không thể phục hồi thông tin đã mất**.

Vấn đề thực nghiệm là liệu model mạnh có thường xuyên bỏ lỡ phép đo cần thiết khi tác dụng phụ gián tiếp, nhiều công cụ và hậu quả xuất hiện muộn hay không.

Bỏ toàn bộ lời nhắc đặc biệt và luật dự phòng, POL vẫn còn ba thành phần tính toán độc lập:

1. Mô hình hậu quả học từ các can thiệp phản thực.
2. Bộ chọn phép đo trước hành động.
3. Bộ cập nhật trạng thái bất định theo bằng chứng.

## 5. Đối chứng mạnh nhất

| Đối chứng | Khi nào POL có thể thắng |
|---|---|
| Đọc lại toàn bộ nhật ký trước mỗi hành động | Nhật ký chưa từng chứa phép đo cần thiết |
| Đọc lại toàn bộ trạng thái khả dụng | Chi phí đọc lớn, vượt ngân sách |
| Optimistic concurrency control | API không cung cấp phiên bản hoặc giao dịch nguyên tử xuyên công cụ |
| Prompt “kiểm lại trước khi làm” | Quan hệ giữa hành động và phép đo cần thiết khó suy ra từ mô tả |
| Đọc trước mọi đối tượng được ghi | Hậu quả xảy ra ở đối tượng liên quan gián tiếp |
| Model mạnh tự lập kế hoạch đo với cùng ngân sách | POL học được cấu trúc tác dụng phụ mà model chưa biết |

Đối chứng nguy hiểm nhất là **đọc trước mọi đối tượng liên quan bằng một bộ phân tích phụ thuộc đơn giản**. Nếu đối chứng này đạt kết quả tương đương với cùng chi phí, giá trị kiến trúc của POL giảm mạnh.

Nếu snapshot đầy đủ miễn phí hoặc API hỗ trợ exactly-once đáng tin cậy, tôi dự đoán POL không có lợi thế.

## 6. Công trình gần nhất và rủi ro trùng

- **LLM agent:** [Did It Happen?](https://sciety.org/articles/activity/10.21203/rs.3.rs-10730245/v1) đã nghiên cứu hai nhánh commit ẩn với timeout giống nhau và giới hạn \(1/2\). [Retry Safety in LLM Agents](https://arxiv.org/abs/2612.22975) cũng nghiên cứu lookup và idempotency. Chưa xác minh công bố hội nghị của hai công trình này. **Phản ví dụ timeout không còn mới.**
- **Cơ sở dữ liệu:** [Oracle Transaction Guard](https://docs.oracle.com/database/121/CNCPT/E41396-15.pdf#page=260) lưu kết quả commit theo định danh giao dịch. POL nghiên cứu trường hợp client phải tự tìm bằng chứng khi server thiếu hỗ trợ đó.
- **Lập kế hoạch cổ điển:** [Bonet & Geffner, 2000](https://cdn.aaai.org/AIPS/2000/AIPS00-006.pdf) đã lập kế hoạch trên belief states. [Nghiên cứu sensor placement cho diagnosability](https://www.fs.isy.liu.se/en/Publications/Articles/SAFE_12_DE_EF_MK.pdf) đã tối ưu lựa chọn cảm biến để phân biệt lỗi.

Rủi ro trùng cao nếu chỉ ghép belief tracking với sensor selection. Khoảng trống tôi muốn kiểm chứng là **học phép đo trước hành động từ các cặp lịch sử có cùng quan sát nhưng khác quyết định phục hồi, rồi chuyển giao sang chuỗi công cụ mới**. Tôi chưa xác minh được tính mới tuyệt đối của tổ hợp này.

## 7. Thí nghiệm nhân quả tối thiểu trên Mac

Dùng Python và SQLite, sao chép database để rẽ nhánh. Model mạnh chạy qua CLI. Không cần fine-tune LLM.

**Môi trường:** 12 công cụ quản lý kho, đơn hàng và vận chuyển. Mỗi episode dài 30–50 hành động, có các tác dụng phụ gián tiếp như đặt hàng làm thay đổi lượng hàng khả dụng ở kho khác.

Huấn luyện bộ dự đoán nhỏ bằng dữ liệu sinh tự động từ sandbox. Giữ riêng các tổ hợp công cụ chưa xuất hiện khi huấn luyện.

**Thiết kế:** 40 tình huống kiểm thử, mỗi tình huống có hai nhánh hậu quả, dùng chung tiền tố. So sánh các phương pháp với cùng model, ngân sách đọc và giới hạn hành động.

Ba can thiệp quyết định:

- Cho phép hoặc cấm phép đo trước hành động.
- Giữ nguyên hoặc hoán vị bằng chứng đã thu thập.
- Thay mô hình học bằng mô hình hậu quả oracle để đo khoảng cách do ước lượng.

Đo tỷ lệ hoàn thành đúng toàn bộ nghĩa vụ, lỗi thực thi lặp, số lần đọc và chi phí token. Chấm bằng trạng thái database ẩn.

**Điều kiện dừng hướng nghiên cứu**, đặt trước cho pilot:

- Model mạnh với prompt và nhật ký đạt trên 95% ở cùng ngân sách.
- POL không hơn đối chứng rẻ mạnh nhất ít nhất 10 điểm phần trăm.
- Hoán vị bằng chứng không làm giảm hiệu quả.
- Chỉ oracle thắng, mô hình học không chuyển giao được sang tổ hợp mới.

40 tình huống là pilot sàng lọc, chưa đủ để kết luận thống kê chắc chắn.

## Điểm yếu nhất

**Khả năng học được mô hình hậu quả có tính chuyển giao với chi phí hợp lý.** Nếu phải khám phá gần như toàn bộ môi trường bằng sandbox trước khi triển khai, POL dễ trở thành một hệ thống lập kế hoạch cổ điển với mô hình miền đắt đỏ.

Vì vậy, tôi sẽ đặt thí nghiệm chuyển giao lên đầu. Chính khả năng dự đoán bằng chứng cần thu thập cho những chuỗi hành động chưa gặp quyết định hướng này có đủ chiều sâu để trở thành một method paper hay không.