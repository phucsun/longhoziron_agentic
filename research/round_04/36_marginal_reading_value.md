# 36 · Giá trị biên của một lượt đọc: SCOUT, đối thủ và thuật toán nháp
26/12/2026. Trạng thái: **REVISE**. Bản nháp cho strategic review; quyết định cuối chờ E2 → B1 → P4 → micro → P7 → P8. Mọi số E2 là thăm dò (138–141 câu, 14K, phát lại, truy vấn cố định).

## 1. Kết luận
1. Bạn đúng về P7: BM25 mạnh không đủ để kết luận C/D hết đóng góp. Tiêu chí khoá vẫn giữ và báo, diễn giải đã sửa.
2. Lịch sử có ích thật: bỏ đoạn đã gửi khỏi điểm BM25 tăng độ phủ đoạn vàng +5,1 điểm [2,7; 7,8] khi đọc một chunk mỗi truy vấn.
3. **Nhưng có đối thủ mạnh hơn mà PARSER và SCOUT đều không báo:** đưa thẳng 5 đoạn BM25 mỗi truy vấn, không gọi reader.
4. Vì vậy câu hỏi phương pháp đổi từ "đọc chunk nào" thành **"khi nào một lượt đọc cho thứ mà tra cứu rẻ không cho được"**.

| Cách lấy bằng chứng (E2) | Đoạn vàng | Đủ mọi đoạn | Token |
|---|---:|---:|---:|
| Reader đọc mọi chunk (PARSER) | 89% | 109/138 | 52.739 vào reader |
| Top-3 đoạn BM25, bỏ đã đưa | 94% | 120/138 | 1.493 vào lead |
| Top-5 đoạn BM25, bỏ đã đưa | 96% | 125/138 | 2.291 vào lead |
| Top-5, kho độn lên 800 đoạn (xáo trộn thứ tự, 144 câu) | 94% | 127/144 | 2.492 vào lead |

Cả câu, reader thêm được 3 đoạn vàng ngoài top-5; BM25 có 23 đoạn reader bỏ sót. Giới hạn: truy vấn do lead sinh ra khi đã được đọc hết; có đoạn trong ngữ cảnh chưa phải trả lời đúng; đoạn độn là của câu khác nên dễ loại. P8 kiểm phần này.

## 2. Vì sao U/C là công thức chưa đủ
Hai bản phân tích độc lập (Claude, Codex lượt 24) trùng ở bốn điểm:
- **Bổ trợ.** Hai đoạn chỉ có ích khi đi cùng nhau: U(A)=U(B)=0, U(A,B)=1. Không có tính lợi ích giảm dần nên bảo đảm của tham lam không áp dụng.
- **Bắc cầu.** Giá trị nằm ở truy vấn kế tiếp, không ở đáp án ngay.
- **Chi phí phụ thuộc trạng thái.** Chunk đã cache gần như miễn phí prefill, vẫn tốn sinh; chạy song song thì thời gian là max, không phải tổng.
- **Đối chứng.** Lợi ích phải tính so với hành động tốt nhất khác, gồm cả tra cứu, hỏi lại và dừng.

Dạng lý thuyết: Q(x,i) = E[V(x', B−C)], lợi ích biên = Q(x,i) − max Q của hành động khác. Không ước lượng được từ phát lại. Dạng đo được, với mỗi nhu cầu q ở trạng thái s:

> **Δ(i | q,s) = P(reader i trích được bằng chứng cần ∧ bằng chứng đó không có trong sổ và không có trong kết quả tra cứu)**
> đọc i khi v·Δ(i | q,s) > λ·C(i, cache)

Trên HQA/2Wiki, Δ đo được gần 0 (21/571 lượt trích vàng nằm ngoài top-5). Đây là lý do mọi bộ chọn chunk trông tốt ở đây.

## 3. Trùng lặp không đồng nghĩa vô ích
| Loại | Số lượt E2 | Xử lý hợp lý |
|---|---:|---|
| Đoạn nguồn mới | 333 | đọc hoặc tra |
| Lặp y nguyên câu và trả lời | 166 | trả từ sổ |
| Lặp câu, trả lời khác | 163 | trả nguyên đoạn từ sổ cho lead tự đọc |
| Cùng đoạn, câu khác | 33 | như trên |

12 lượt đọc lại cùng đoạn lần đầu lộ chuỗi đáp án: bằng chứng cũ có ích dưới nhu cầu mới. Phạt trùng lặp thuần sẽ mất chúng. Hỗ trợ độc lập từ nguồn khác chưa tách được trong dữ liệu này.

**Đoán trước được không?** Có, nhưng cần đúng mức đo. Codex dùng *số lần* chunk đã trích hay im lặng: đoán lặp tốt, đoán đoạn vàng mới gần như không hơn BM25 (log-loss 0,268 → 0,258). Claude dùng *nội dung đoạn chưa gửi*: AUC 0,80 → 0,95, một phần do vòng tròn định nghĩa; phát lại không rò rỉ còn +5,1 điểm. Tôi dùng con số sau.

Phép so theo đề nghị của Codex lượt 25 (cùng câu, cùng ngân sách 25%): phần dư hơn cách đếm lịch sử tốt nhất +3,0 điểm [0,7; 5,5], dù cách đếm được chọn hệ số tốt nhất ngay trên dữ liệu này. Vậy nội dung đoạn chưa gửi mang thêm thông tin so với số lần đếm.

Chi tiết quan trọng: cùng giữ 96% những gì đọc hết tìm được (85% trên mọi đoạn vàng), phần dư đọc 27% lượt thay vì 44%, nhưng số chunk khác nhau bằng nhau (16%). **Khi cache ấm, lịch sử tiết kiệm lượt gọi và token sinh, gần như không tiết kiệm prefill.** Đây là ước lượng từ số chunk khác nhau, chưa đo cache thật.

## 4. SCOUT đọc sâu (ICML 2026)
- **Bài toán:** POMDP, thông tin cần thiết thưa trong tài liệu. Không chunk, không chỉ mục.
- **Chọn gì để đọc:** LLM π(a | q, H, E) chọn Glob/Grep/Scan/Read. Phụ thuộc truy vấn và lịch sử qua ngữ cảnh. Không có ước lượng lợi ích, trùng lặp hay chi phí tường minh.
- **Trạng thái:** E gồm phát biểu có neo nguồn; Evaluate gọi cùng LLM để tìm chỗ thiếu; đáp án chỉ từ E.
- **Huấn luyện:** SFT trên trace Claude đúng, hoặc DAPO; kết quả chính dùng Claude-Sonnet-4.5.
- **Số:** LooGLE-v2 78,7% / 29,7K token; ∞Bench 85,6% / 21,4K; độ trễ 153,9 s. Bỏ E mất 7,7 điểm trên LooGLE-v2.
- **Mã nguồn:** repo công khai là bản viết lại trên Claude Agent SDK, không phải hệ chạy ra số trong bài. Prompt ra lệnh "luôn thử Grep trước, chỉ Read khi Grep thất bại"; chốt chặn đọc chỉ xét kích thước file, không xét đã đọc gì. Tức quy tắc "tra trước, đọc sau" **đã có**, dưới dạng heuristic.
- **Khi nào thất bại (suy luận, chưa thử):** từ khoá không trùng; bằng chứng dày; nhiều câu hỏi trên cùng tài liệu (tác giả tự nêu là không tái dùng); lịch sử dài làm LLM quên.
- **Lỗ hổng đối chứng:** Bảng 11 gọi là RAG nhưng không có BM25 hay dense đơn giản. PARSER để trống hàng Agentic RAG.

## 5. Công trình gần nhất
| Bài | Đã làm | Còn lại cho ta |
|---|---|---|
| ITER 2608.27912 (preprint) | Định nghĩa đúng "marginal gain theo lịch sử"; huấn luyện retriever với tài liệu đã đọc làm negative; ở 0,6B hơn LRAT, 6 backbone | Không so chi phí tra và đọc; đơn vị là tài liệu 512 token |
| Khử trùng Search-R1 (ACL 2026 SRW) | Thay tài liệu đã thấy bằng tài liệu kế; EM 0,464 → 0,478, số lượt tìm **tăng** 2,39 → 2,50 | Cảnh báo: bỏ trùng không tự tiết kiệm |
| HARR 2602.03645 (preprint, mới đọc abstract) | Đưa lịch sử vào trạng thái retriever, RL | Không có chi phí đọc |
| MMR (1998), Lin & Bilmes (2011) | Liên quan trừ trùng; submodular có ngân sách | Không bao được bổ trợ và bắc cầu |
| ExtAgents (ACL 2026) | Xếp hạng sau khi đọc | Đã trả chi phí đọc |
| BeamDR, IRCoT, Beam Retrieval | Truy hồi theo chuỗi bằng chứng đã có | Không có hành động đọc sâu |

Hệ quả: **"chọn theo lợi ích biên phụ thuộc lịch sử" không còn là đóng góp.** Phần còn trống theo rà soát hiện tại (chưa đầy đủ): ước lượng Δ, tức phần lượt đọc thêm được so với tra cứu, có tính chi phí.

## 6. Thuật toán nháp
```text
        truy vấn q
            |
     sổ nguồn (đã gửi) --khớp--> trả nguyên đoạn        chi phí ~0
            |
     tra chỉ mục (đoạn chưa gửi) --> đưa thẳng top-k    chi phí ~k đoạn
            |
     ước lượng Δ(i|q,s): tra có đang bỏ sót không?
            |  v·Δ > λ·C
     reader đọc chunk i, câu trích vào sổ               chi phí ~1 chunk
```
```text
đầu vào: chỉ mục đoạn I, sổ L=∅, ngân sách B
với mỗi truy vấn q của lead:
  s ← điểm(q, mọi đoạn);  R ← đoạn trong L có s ≥ α·max s
  N ← top-k đoạn ngoài L;  L ← L ∪ N
  với mỗi chunk i:  Δ_i ← g(khoảng điểm, từ của q không khớp ở đâu,
                          q giống truy vấn đã thất bại, phần chưa gửi của i)
  đọc các chunk theo v·Δ_i/C_i giảm dần khi v·Δ_i > λC_i và còn B
  trả R ∪ N ∪ câu trích;  cập nhật L, cache, B
```
- **Độ phức tạp:** lập chỉ mục O(token) một lần; mỗi truy vấn O(số đoạn) trên CPU; m lượt đọc thay vì n. Prefill O(m·c) khi lạnh.
- **Có thể cải thiện Pareto vì:** trả chi phí reader chỉ ở chỗ tra cứu bỏ sót. Nếu Δ≈0 mọi nơi, thuật toán suy biến về RAG đơn giản và không có đóng góp.
- **Kế thừa:** lead và reader của PARSER, sổ neo nguồn của SCOUT, bỏ trùng, BM25. **Có thể là đóng góp:** chỉ hàm g và quy tắc λ. **Chưa có bằng chứng** g học được: E2 chỉ có 3 đoạn dương tính.
- **Hỏng khi:** g không thấy được lỗi tra cứu; bằng chứng phải gom khắp tài liệu; lead không biết mình thiếu gì.

## 6b. Cập nhật 26/12: đo từng phần của thuật toán
**Hai kiểu tra cứu hụt, cần hai cách xử lý khác nhau**
| | Hụt gần (HQA/2Wiki) | Hụt hẳn (NoLiMa) |
|---|---|---|
| Top-5 theo truy vấn | sót 27/593 truy vấn có bằng chứng | sót 100% (câu hỏi gốc) |
| Bằng chứng nằm ở đâu | phần lớn trong top-20 | hạng trung vị ~325/740 |
| Cách rẻ nhất | lấy thêm đoạn | mở rộng từ khoá hoặc đọc: P9 phân xử |

**Tín hiệu báo hụt:** khoảng cách (điểm 1 − điểm 6)/điểm 1, AUC 0,80 [0,70; 0,90]; Codex viết lại độc lập ra 0,803. Thăm dò, đã thử 5 đặc trưng cùng lúc. Nếu tính cả truy vấn mà reader cũng không tìm ra, AUC chỉ còn 0,61.

**Nhưng reader vẫn không đáng gọi ở đây.** Gắn cờ 25% truy vấn: lấy tới top-20 vớt 20/21 lượt với ~2.300 token; đọc mọi chunk vớt 21/21 với ~13.000 token.

**Thuật toán sửa lại** (thay sơ đồ mục 6): thang hành động từ rẻ tới đắt, chỉ leo khi tín hiệu báo hụt.
```text
sổ nguồn → tra top-5 → [khoảng cách thấp] lấy tới top-20
         → [vẫn thiếu hoặc từ khoá không khớp] mở rộng từ khoá, tra lại
         → [vẫn thiếu] reader đọc chunk theo thứ tự ưu tiên
```
**Tiền lệ phải trích:** Self-Route (EMNLP 2024 Industry, 2407.16833): mô hình tự báo "không trả lời được" rồi mới đọc toàn văn. Adaptive-k (2506.08479): chọn số đoạn theo phân bố điểm. Dự đoán chất lượng truy vấn (QPP) cho RAG (2601.14546). Vậy "leo thang khi tra hụt" **không mới**; phần còn có thể mới là chọn đúng loại hành động theo kiểu hụt, có tính chi phí.

**P9** (`supporting/p9/`, ~350 lượt gọi, xếp cuối hàng đợi): trên NoLiMa, tra có mở rộng từ khoá so với đọc. Nếu tra vẫn đủ, không còn chỗ nào đã biết mà lượt đọc là cần thiết cho câu hỏi tìm bằng chứng.

**Ràng buộc mới:** mọi số "reader phủ 88–89%" đo ở presence_penalty 1,5 và temperature 0, khác bài gốc; chờ phép thử độ nhạy (`supporting/sensitivity/`).

## 7. Trả lời 11 câu (bản trước P7/P8)
1. *Hiện chọn dựa gì:* PARSER đọc hết; ExtAgents xếp sau khi đọc; SCOUT để LLM chọn; ITER dùng embedding có lịch sử.
2. *Thông tin chưa dùng:* đoạn nào đã gửi, truy vấn nào đã thất bại, trạng thái cache, độ tin của tra cứu.
3. *Thiết kế giới hạn:* mọi truy vấn phải qua reader, reader không nhớ gì.
4. *BM25 thất bại khi:* một lần theo câu hỏi gốc, bắc cầu chỉ 49–55% ở top-5; có truy vấn lặp thì còn 92%. Diễn đạt lệch từ: chưa đo.
5. *SCOUT thất bại khi:* mục 4, là suy luận.
6. *History-aware còn thiếu:* chi phí đọc và lựa chọn tái dùng thay vì đọc lại.
7–10. Mục 6.
11. *Bác bỏ rẻ nhất:* P8, và phép đo Δ trên CPU ở tập lệch từ.

## 8. C, D và thí nghiệm
- **Truy vấn cố định:** mọi số phát lại không cho biết lead sẽ hỏi gì khi nhận bằng chứng khác.
- **C → D** là hai giai đoạn. Chưa được nói tổng quát: SCOUT có thao tác Read tương ứng, nhưng cùng cơ chế thất bại thì chưa kiểm.
- **P7:** giữ nguyên, thêm `p7_supp.py`, `norag.py`, `gain_read.py`.
- **P8 (khép kín, tiêu chí khoá trong CRITERIA.md):** B1 so với R5 (không reader) và RA (đọc phần dư + sổ). Tập xác nhận 116 câu chưa xem. Đã sửa trước khi chạy theo Codex lượt 25: R5 đúng 5 đoạn, chấm thêm bằng thẻ answer. Kết luận chỉ áp dụng cho hỗn hợp đã thử; 116 câu là yếu (sai số khoảng ±8 điểm).
- **Dữ liệu cho C/D:** cần nơi Δ>0. Ứng viên NoLiMa (ICML 2025; **qua cổng**: top-5 sót 100%) được làm để câu hỏi và bằng chứng ít trùng từ; dữ liệu theo Adobe Research License, đã đọc: cho phép nghiên cứu phi thương mại; đây là kim đơn, không đa bước. Codex đề xuất QuALITY (câu hỏi diễn giải trên truyện dài); cần người đánh dấu đoạn chứng cứ.
- **Cổng trước khi dùng GPU:** trên tập mới, top-5 bỏ sót ≥20% bằng chứng. Không đạt thì không chạy reader ở đó.

## 9. Điều kiện dừng
R5 không kém B1 → ngừng phát triển C trên HQA/2Wiki. Không tìm được tập công khai có Δ đáng kể mà reader 4B đọc được → REJECT C/D.
