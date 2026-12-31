# Kết luận

**Tôi vẫn chọn PARSER làm parent thực nghiệm đầu tiên, nhưng chọn D làm hướng nghiên cứu, C làm trường hợp kiểm chứng đầu tiên.** SCOUT là parent thay thế đáng cân nhắc nhất nếu mục tiêu chính chuyển sang khả năng xử lý tài liệu cực dài trên phần cứng hạn chế.

Lý do độc lập với sunk cost và kết quả sơ bộ: PARSER giải quyết tốt sự phụ thuộc giữa thứ tự bằng chứng và thứ tự suy luận, nhưng phải trả chi phí bao phủ toàn bộ tài liệu nhiều lần. Đây là hạn chế tồn tại ngay cả khi accuracy đạt 100%.

## 1. PARSER thực sự tốn ở đâu?

**Dữ kiện.** PARSER §2.2, Algorithm 1, Appendix A, E.4. Mỗi truy vấn được gửi đến mọi chunk. Lead không đọc tài liệu gốc. Các truy vấn cùng vòng chạy song song. Trong quá trình huấn luyện 9B, số truy vấn/vòng tăng từ 1,06 lên 1,62.

**Suy diễn mở rộng Appendix A.** Đặt:

- \(L\) token, \(n\) chunk, \(c=L/n\).
- \(K\) vòng, \(q_t\) truy vấn/vòng, \(Q=\sum q_t\).
- \(u\) token truy vấn, \(r_i\) token phản hồi lần đọc \(i\).
- \(m\) ứng viên bằng chứng được chuyển tiếp, mỗi ứng viên dài \(b\), lead sinh \(h\) token.

Độ phức tạp phần attention, bỏ hằng số mô hình:

| Thành phần | Tổng công việc |
|---|---|
| Số lượt đọc | \(nQ\) |
| Prefill chunk, cache hoàn hảo | \(O(L^2/n)\) |
| Prefill chunk, không tái dùng | \(O(QL^2/n)\) |
| Prefill truy vấn mới | \(O(nQ(cu+u^2))\) |
| Decode reader | \(O(\sum_i[(c+u)r_i+r_i^2])\) |
| Lead, tái dùng lịch sử | \(O((mb+h)^2)\) |

Nếu mỗi chunk sinh \(a\) ứng viên, số ứng viên thô có thể tới \(anQ\). Nếu có thêm \(p\) giả thuyết cần truy vấn riêng, \(q_t\) có thể tăng theo \(p\). PARSER không có bảo đảm \(m,K,q_t\) bất biến theo \(L\).

Appendix A, Eq.5–8 dùng một phản hồi trung bình/chunk/vòng, chưa tách fan-out truy vấn, phương sai độ dài phản hồi và chi phí nạp observations vào lead. Chia thời gian reader cho \(n\) đòi hỏi đủ tài nguyên song song.

**KV cache.** Với attention chuẩn, dung lượng xấp xỉ \(2L\,N_{\rm layers}N_{\rm KVheads}d_{\rm head}s\) byte. Ví dụ 32 lớp, 8 KV head, head dimension 128, FP16 cần khoảng 109 GiB tại 896K token. Đây là ví dụ minh họa, không phải cấu hình hybrid Qwen3.5. Chia chunk giảm attention nhưng tổng KV thường vẫn tuyến tính theo \(L\). Cache eviction khiến prefill lặp lại. Nếu chia sẻ prefix được trong cùng vòng, số lần nạp có thể gần \(K\) thay vì \(Q\).

**Phần chi phối tùy chế độ.**

- Bảng 6, 896K: PARSER sinh 541+804 token, MemAgent 187.058. Tỷ lệ 0,4% chỉ là *decode lý thuyết*.
- Bảng 2, cùng độ dài: concurrency 1 đạt 78,22 so với 876,20 giây; concurrency 32 đạt 58,76 so với 74,96. PARSER dùng H100+3090, MemAgent một H100. Đây là thời gian amortized.
- Suy luận: tài liệu dài, thiếu cache thì ưu tiên giảm prefill; cache tốt thì xem bandwidth, số lượt gọi, reader chậm nhất và lead tuần tự. Chưa có profiling để khẳng định một bottleneck duy nhất. Với chunk cố định và \(Q\) cố định, tổng công việc reader vẫn tuyến tính theo \(L\).

## 2. So sánh parent

| Phương pháp, mức đọc | Cơ chế và giả định thừa kế | Hạn chế |
|---|---|---|
| **PARSER**, venue chưa xác minh. Đọc chọn lọc sâu §2–4, bảng 1–6, A, E.4 | QA nhiều bước, broadcast, trích cục bộ, lọc Unknown, lead ReAct giữ lịch sử, RL học truy vấn | Đọc lại toàn bộ, đồng bộ từng vòng, mất bằng chứng từng phần |
| **ExtAgents**, ACL 2026 main long. Đọc chọn lọc §3–4, bảng 4, Fig.5–6 | QA và tổng hợp dài. Seeking agents chấm relevance, chia sẻ top-k toàn cục, reasoning agent tăng dần tập evidence đến khi đủ | Đã tốn lượt đọc trước khi xếp hạng; truyền top-k tới \(n\) reader tốn \(O(nk)\) message mỗi bước; dễ loại cầu nối điểm thấp |
| **SCOUT**, venue chưa xác minh. Đọc chọn lọc Algorithm 1, §2–3, Limitations, E.4 | Tài liệu thưa bằng chứng. Grep/Scan/Read chủ động, tách lịch sử khỏi tri thức có nguồn, chẩn đoán khoảng trống, trả lời từ trạng thái tri thức | Phụ thuộc khả năng định vị, nhiều bước tuần tự, khám phá lại giữa các câu hỏi |
| **[Chain-of-Agents](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ee71a4b14ec26710b39ee6be113d7750-Abstract-Conference.html)**, NeurIPS 2024 main. Abstract và phần thuật toán chọn lọc | Worker đọc tuần tự toàn văn, truyền thông điệp tích lũy, manager tổng hợp | \(n\) bước phụ thuộc, mất thông tin do nén và thứ tự |
| **MemAgent**, venue chưa xác minh. Đọc chọn lọc phần memory overwrite và kết quả đối chiếu PARSER | RL học ghi đè bộ nhớ giới hạn sau từng chunk; quét một lần, trạng thái cố định | Tuyến tính nhưng decode nhiều, quên bằng chứng chưa biết giá trị |

SCOUT bảng 2 đạt 78,2%, bỏ trạng thái tri thức còn 70,5%; bảng 12 ghi 153,9 giây/câu. PARSER bảng 3 tăng reader 4B lên 9B chỉ tăng trung bình 84,57→84,77; bảng 4 xác nhận lợi ích chunking. Các benchmark khác nhau nên không suy ra thứ hạng trực tiếp.

**Riêng PARSER** là tích số broadcast × truy vấn thích nghi × lọc abstention. **Chung** là đánh giá relevance trước khi biết đủ quan hệ, nén mất thông tin, thiếu ước lượng giá trị biên của lần đọc tiếp theo.

## 3. Nguyên lý đáng theo đuổi

**Phân bổ đọc theo giá trị thông tin kỳ vọng trên chi phí**, lưu cả kết quả âm có điều kiện theo truy vấn, thực thể, quan hệ và nguồn.

1. Tránh đọc chunk ít triển vọng bằng tín hiệu rẻ.
2. Tái dùng kết quả cũ khi nhu cầu thông tin tương đương.
3. Giữ riêng trạng thái có bằng chứng nhưng chưa trả lời được.
4. Chuyển ngân sách tiết kiệm sang truy vấn cầu nối, đọc sâu hoặc kiểm chứng; mở rộng tìm kiếm khi thiếu bằng chứng.

Tiền lệ gồm ExtAgents xếp hạng sau đọc, SCOUT điều khiển bằng khoảng trống tri thức, [FLARE, EMNLP 2023 main](https://aclanthology.org/2023.emnlp-main.495/) dùng độ tin cậy token để kích hoạt retrieval (đọc abstract). Khoảng trống khả dĩ là dự đoán **giá trị biên trước đọc và tái sử dụng bằng chứng âm có điều kiện** xuyên kiến trúc. Tính mới vẫn cần khảo sát thêm.

`34_failure_decomposition.md` §1 ghi 131/1.656 phản hồi có trích nhưng Unknown, 784 Unknown không chứa đoạn vàng. Đây là tín hiệu cơ hội, chưa phải số lượt có thể bỏ an toàn.

## 4. Chấm hướng nghiên cứu

Điểm chủ quan 1–5, trọng số đều. E = SCOUT.

| Hướng | Ý nghĩa | Chỗ sửa | Dư địa | Mới | Benchmark | Máy nhỏ | Tổng quát | Top-tier | /40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A Trích | 3 | 4 | 3 | 2 | 5 | 5 | 4 | 2 | 28 |
| B Truyền | 4 | 5 | 3 | 3 | 5 | 5 | 4 | 3 | 32 |
| C Phân bổ PARSER | 5 | 5 | 5 | 3 | 5 | 5 | 3 | 4 | 35 |
| **D Đa kiến trúc** | 5 | 5 | 5 | 4 | 4 | 4 | 5 | 5 | **37** |
| E SCOUT | 5 | 4 | 4 | 3 | 4 | 3 | 4 | 4 | 31 |

Khả thi tính theo inference lượng tử hóa, replay và controller nhẹ trên Mac 24GB/5060 Ti 16GB. Huấn luyện lại toàn bộ PARSER vượt xa cấu hình này (E.4).

## 5. Một thí nghiệm quyết định

**Replay phản thực trên toàn bộ trace hiện có, không gọi LLM.** Giữ nguyên truy vấn, mô phỏng budget 25/50/75/100%, so sánh random, BM25, tái dùng truy vấn tương đương, kết hợp hai cơ chế và oracle. Cross-validation theo câu hỏi. Đồng thời bật/tắt phục hồi trích Unknown.

Đo recall bằng chứng vàng theo vòng, recall trên câu vốn đúng, tỷ lệ giữ nguyên observations, token prefill lạnh/nóng và lượt đọc tiết kiệm. Kiểm thủ công mẫu nhãn mơ hồ.

- Tiết kiệm ≥50%, giữ ≥98% evidence recall tương đối → **C**, phát triển thành D nếu tín hiệu không phụ thuộc PARSER.
- Oracle tốt nhưng selector yếu → **D**, tập trung dự đoán giá trị.
- Phục hồi trích tăng recall mạnh → **B**.
- Đã đọc đúng chunk nhưng không trích được → **A**.
- Lợi ích chủ yếu từ tránh quét ngay vòng đầu → **E**, điều tra SCOUT.

Replay chỉ xác lập dư địa và rủi ro. Chứng minh đường Pareto accuracy–chi phí cần chạy closed-loop sau đó. **Tôi ưu tiên D qua PARSER vì ngay cả câu đúng cũng cung cấp tín hiệu nghiên cứu, không bị giới hạn bởi số lỗi còn lại.**