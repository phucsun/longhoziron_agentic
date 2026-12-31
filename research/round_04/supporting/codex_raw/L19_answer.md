# Đánh giá độc lập — Có nên chọn chiến lược đọc thích nghi?

**Kết luận: REVISE.** Giả thuyết đáng kiểm nghiệm, nhưng chưa đủ bằng chứng để xây bộ điều khiển thích nghi. Tôi ưu tiên bảo toàn bằng chứng, kiểm tra khả năng kết luận của lead, rồi mới xét lợi ích của việc chọn chiến lược.

Tôi đã đọc tài liệu nội bộ, mã pilot, repo gốc và các phần liên quan trong toàn văn PARSER, gồm mô tả hình và trace minh họa. Phân tích **95 dòng đầu E2**, 370 truy vấn. Không sửa file, gọi Ollama, chạy inference hay thay đổi protocol. PARSER (2609.06702) có venue **chưa xác minh**.

## 1. PARSER đã thích nghi đến đâu?

**Dữ kiện.** PARSER thích nghi ở hai tầng, với mức độ khác nhau.

| Thành phần | Khả năng thích nghi |
|---|---|
| Lead | Phân rã câu hỏi, đổi truy vấn, hỏi song song hoặc tuần tự, quyết định tiếp tục |
| Reader | Điều chỉnh nội dung tìm kiếm theo truy vấn tự nhiên |
| Giao thức | Cố định broadcast toàn bộ chunk, trả JSON `evidence, answer` hoặc `Unknown` |
| Gather | Loại phản hồi không hợp lệ hoặc im lặng |

Repo gốc `eval/prompt.py:7–11` yêu cầu diễn đạt lại hoặc chia nhỏ truy vấn khi thiếu kết quả. Dòng 24–36 quy định trích nguyên văn và đầu ra nhị phân. `eval.py:28–46` chỉ cung cấp tham số `query`. `subagent_sp.py:41–49,152–182` cho thấy reader nhận chunk và truy vấn, còn gather chỉ chuyển findings hợp lệ.

Hình 1, 6–8 của bài minh họa phối hợp song song và tuần tự. Hình 10 đặc biệt quan trọng: finding gây hiểu lầm từ `agent_132` lấn át bằng chứng xác định đúng danh tính từ `agent_152`. Đây là lỗi sử dụng bằng chứng ngay cả khi bằng chứng đúng đã tới lead.

**Suy luận.** Lead có thể yêu cầu liệt kê, so sánh hoặc kiểm tra phủ định bằng ngôn ngữ tự nhiên ngay hôm nay. Prompt reader có thể hạn chế mức tuân thủ. Vì vậy, đối chứng bắt buộc là **đổi chỉ dẫn trong query nhưng giữ nguyên reader**.

Lead không phân biệt được không có thông tin, bỏ sót, mơ hồ, lỗi parse hay bị chuỗi dừng cắt. Những trạng thái chưa được khai thác có hệ thống gồm số ứng viên bị bỏ, nguồn chính xác, quan hệ còn thiếu, mâu thuẫn, độ mới, lịch sử từng chunk và ngân sách còn lại.

## 2. Trace thực sự chứng minh gì?

**Dữ kiện tính lại trên 95 câu.**

| Nhánh | Sub_EM | Strict |
|---|---:|---:|
| A | 73/95 | 69/95 |
| F | 77/95 | 63/95 |
| G | 79/95 | 66/95 |
| GF | 74/95 | 62/95 |

Theo Sub_EM, F cứu 9 câu và làm hỏng 5 câu so với A. Theo strict, tương ứng 4 và 10. Thêm findings vào G cứu 2, làm hỏng 7 theo Sub_EM.

Có 20 câu đứng ít nhất hai truy vấn liên tiếp theo cách tính độ mới của `stall.py` áp dụng trên findings đã nhận. A đúng 11/20, so với 62/75 ở nhóm còn lại. Chỉ 4/95 vừa đứng, F sai, G đúng. Có 27/370 truy vấn lặp nguyên văn.

**Cảnh báo.** `e2.py:final()` dùng gold để chọn giữa hai dạng đáp án. `run.py:sub_em()` cho phép khớp chuỗi hai chiều. Strict cũng chưa phải exact match. G không phải trần chính xác. Nên giữ điểm chính thức và bổ sung chấm độc lập với gold khi trích đáp án.

| Chiến lược | Lỗi nhắm tới | Chứng cứ hoặc giới hạn |
|---|---|---|
| Đọc gốc | Truy vấn rõ, bằng chứng trực tiếp | Baseline mạnh, chưa biết chi phí biên của thay đổi |
| APR liệt kê | Chốt nhầm thực thể | 10937 chọn nhầm phim |
| Mở nguồn | Mất chủ thể, thiếu văn cảnh | 12374 có đại từ, nhưng hai truy vấn đầu rỗng |
| Đọc lại có mục tiêu | Bỏ sót thuộc tính trong nguồn đã định vị | Chưa có phản thực nghiệm |
| Đổi truy vấn | Sai mắt xích, sai phạm vi tìm | 2184 cần tìm quan hệ khác |
| **Kiểm tra phân biệt** | Hai giả thuyết cạnh tranh | Hỏi thuộc tính khiến hai ứng viên cho kết quả khác nhau |
| Ép kết luận | Đã đủ nhưng tiếp tục tìm | 7612 được F cứu |

**Chưa chứng minh tính bổ trợ.** Các ca trên chỉ gợi ý cơ chế. Không biết APR và mở nguồn cứu cùng câu hay khác câu. Đứng có thể là hệ quả của độ khó, truy vấn dài, temperature 0 hoặc lỗi `Unknown`. Repo mặc định reader 0,7.

## 3. Đo dư địa oracle

**Đề xuất sau các cổng đã khóa.** So cùng model, giới hạn token, chi phí lịch sử, số lần sinh và ngân sách kết luận.

- Gốc B1 và B1f.
- Chiến lược cố định tốt nhất, chọn trên development.
- Ngẫu nhiên, cùng phân phối chi phí.
- Retry cùng chiến lược với seed độc lập.
- Heuristic đơn giản.
- Oracle theo câu.

Với xác suất đúng \(p_{ia}\) của chiến lược \(a\) trên câu \(i\), dư địa là

\[
\Delta=\frac1n\sum_i\max_a p_{ia}
-\max_a\frac1n\sum_i p_{ia}.
\]

Không dùng tỷ lệ “ít nhất một lần đúng”. Ngay cả năm lần thử độc lập có cùng xác suất 0,7 cũng đạt 99,76%.

**Ước lượng:** mỗi câu–chiến lược chạy 6 seed, dùng 3 chọn và 3 đánh giá, đảo hai nửa rồi lấy trung bình. Đây là ước lượng bảo thủ của oracle lý tưởng. So với retry được hưởng cùng quy trình chọn. Bootstrap ghép cặp theo câu, phân tầng tập dữ liệu.

Pilot 128 câu mới, sau đó 512–1.024 câu nếu hứa hẹn. Với tỷ lệ bất đồng 10%, phát hiện chênh 3 điểm ở power 80% cần khoảng 870 câu ghép cặp.

**Oracle theo bước:** lưu cùng tiền tố tại lần báo đầu, phân nhánh hành động, dùng chung chính sách tiếp diễn và ngân sách còn lại. Đo điểm cuối từng nhánh. Không cộng các lợi ích cục bộ thành lợi ích toàn hành trình.

**Dừng:** giữ nguyên P4, P5a, P5b. Bổ sung bỏ bộ chọn nếu cận trên CI95 của dư địa oracle đánh giá độc lập dưới 3 điểm, hoặc heuristic đạt tương đương trong ±1 điểm với chi phí thấp hơn.

## 4. Sáu phương pháp peer-reviewed gần nhất về cơ chế

Ba bài đầu đã đọc phần phương pháp liên quan. Ba bài cuối **chỉ đọc abstract**. Nhận xét giới hạn và cách sửa là suy luận của tôi.

| Phương pháp | Quyết định, trạng thái, mục tiêu | Giả định yếu và cách kế thừa |
|---|---|---|
| [Adaptive-RAG, NAACL 2024](https://aclanthology.org/2024.naacl-long.389/) | Classifier độ khó chọn không truy hồi, một hoặc nhiều bước nhằm cân bằng đúng và chi phí | Độ khó ban đầu đủ dự báo. Cập nhật sau từng finding |
| [FLARE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.495/) | Dự đoán câu tiếp theo, token xác suất thấp kích hoạt truy hồi và sinh lại | Tự tin sai vẫn lọt. Thêm kiểm tra nguồn |
| [DRAGIN, ACL 2024](https://aclanthology.org/2024.acl-long.702/) | Entropy, ảnh hưởng token và attention quyết định khi nào, tìm gì để cải thiện sinh | Cần tín hiệu nội bộ model. Thử độ mới và mâu thuẫn thay thế |
| [ReadAgent, ICML 2024](https://proceedings.mlr.press/v235/lee24c.html) | Chia episode, nén gist, mở lại nguyên văn theo nhu cầu để tăng phạm vi đọc | Gist phải giữ dấu vết hữu ích. Giữ ID nguồn và ứng viên |
| [Learning to Defer, ICML 2020](https://proceedings.mlr.press/v119/mozannar20b) | Học dự đoán hoặc chuyển chuyên gia để giảm rủi ro chung | Cần quan sát hiệu quả chuyên gia. Thu nhãn ghép cặp cho từng cách đọc |
| [Adaptive Neural Networks, ICML 2017](https://proceedings.mlr.press/v70/bolukbasi17a.html) | Bộ phân loại có trọng số chọn thoát sớm hoặc mạng tiếp theo theo chi phí và lỗi | Quyết định theo tầng. Thay tầng bằng hành động thu thập bằng chứng |

Khoảng trống tiềm năng là chọn **độ chi tiết và kiểu bằng chứng** dựa trên lịch sử đọc phân tán. Chưa đủ căn cứ tuyên bố mới.

## 5. Hai thuật toán có thể bác bỏ

### I. Heuristic theo nguyên nhân

Trạng thái gồm ledger trích dẫn, ID nguồn, số lượt đứng, tên cạnh tranh, chủ thể thiếu và ngân sách. Lợi ích ước lượng bằng loại thiếu hụt quan sát được.

```text
Đọc gốc và cập nhật ledger
Nếu chưa đứng hai lần → tiếp tục gốc
Nếu không có nguồn → đổi truy vấn
Nếu nhiều tên cạnh tranh → liệt kê và hỏi phân biệt
Nếu thiếu chủ thể → mở nguồn
Còn lại → ép kết luận
Cập nhật ledger, trừ ngân sách
Đã can thiệp một lần hoặc hết ngân sách → kết luận
```

Dành tối đa 20% ngân sách cho can thiệp, giữ riêng token trả lời. Hỏng khi tín hiệu mơ hồ bị giấu hoặc đứng xuất hiện quá muộn. Bác bỏ rẻ nhất bằng P5a rồi phát lại ghép cặp với ép kết luận.

### II. Chọn theo lợi ích biên

Dùng cùng trạng thái, thêm độ phủ và chi phí. Học hồi quy regularized từ các nhánh phản thực nghiệm.

\[
V(a,s)=\widehat P(\text{đúng}\mid s,a)
-\widehat P(\text{đúng}\mid s,\text{dừng})
-\lambda C(a,s).
\]

```text
Chọn hành động khả thi có V lớn nhất
Nếu V ≤ 0 → kết luận
Thực hiện, cập nhật nguồn và ngân sách
Lặp tối đa hai can thiệp
```

Không cần thêm LLM. Hỏng khi dữ liệu ít, lợi ích phụ thuộc chuỗi hành động hoặc phân phối thay đổi. Bác bỏ bằng kiểm định ngoài mẫu so với heuristic và hoán vị đặc trưng trạng thái.

## 6. Xếp hạng hiện tại

1. **C — Bảo toàn bằng chứng.** Giữ nguồn, chủ thể, tách quote khỏi answer, sửa mất phản hồi.
2. **D — Cải thiện tổng hợp và dừng.** Kiểm tra mâu thuẫn, ép kết luận, kiểm toán metric.
3. **A — Cải tiến cách đọc.** APR, câu hỏi gốc kèm truy vấn, kiểm tra phân biệt.
4. **B — Chọn chiến lược thích nghi.** Chỉ nâng hạng khi có bổ trợ ổn định ngoài mẫu.

**Phản biện mạnh nhất:** C có thể truyền thêm nhiễu và làm lead yếu hơn. GF đã cho tín hiệu này. Nếu mở nguồn cố định gây hại nhưng mở đúng trạng thái cứu được nhiều câu, B có thể vượt C.

Vì vậy, phép thử quyết định là **lợi ích ròng của lựa chọn theo trạng thái so với chiến lược cố định tốt nhất và retry cùng ngân sách**. Trước khi chứng minh được điều đó, chưa nên xây kiến trúc phức tạp.