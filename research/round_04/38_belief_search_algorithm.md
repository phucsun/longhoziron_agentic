# 38 · Thuật toán tìm bằng chứng theo xác suất: kiểm lý thuyết và kiểm trên log
Bản tạm trước P7, P8, độ nhạy, P9, X1, X2. **Quyết định tạm: REVISE.** Bảng số ở mục 4 là thăm dò trên câu 0–140 của E2. **Phần xác nhận (câu 140–256) đã chạy 26/12/2026**; kết quả, phân tích thất bại và quyết định mới nhất ở [tài liệu 39](39_belief_failure_analysis.md). Chỗ nào hai tài liệu khác nhau thì theo 39.

## 1. Kết luận
1. **Bản nháp là một thuật toán cổ điển.** Với một đoạn cần tìm, nó là tìm kiếm Bayes có bỏ sót: luôn mở ô có xác suất × độ nhạy / chi phí cao nhất ([Chew 1967](https://projecteuclid.org/euclid.aoms/1177698965); [Ross 1968](https://ntrs.nasa.gov/api/citations/19690005771/downloads/19690005771.pdf)). Trọng số "cách xếp hạng nào đúng" không đổi được quyết định đọc nào.
2. **Giả định đáng ngờ nhất là "mục tiêu đứng yên".** Bản nháp giữ belief về vị trí của *một* bằng chứng, còn agent đổi thứ nó cần sau mỗi lần tìm thấy.
3. **Mang bằng chứng âm sang truy vấn mới chưa cho thấy lợi ích** khi chọn chunk, và cũng không gây hại nếu mô hình hoá đúng: mọi bản Bayes ra thứ tự gần như trùng với quên hẳn. Luật thô "chunk đã đọc thì thôi" mới có hại rõ. Sổ các đoạn đã trích (bằng chứng dương) thì giảm 0,13 chunk phải đọc.
4. **Phần còn lại là một chính sách đơn giản** (mục 6): chấm chunk theo truy vấn hiện tại, bỏ đoạn đã có, đọc tới ngưỡng. Nó chưa đủ mới để gọi là đóng góp thuật toán.

## 2. Đặc tả bản nháp như bài toán quyết định tuần tự
| Thành phần | Nội dung | Loại |
|---|---|---|
| Biến ẩn | L: đoạn chứa bằng chứng đang cần, hoặc ∅; G: reader có đọc ra được mắt xích này không | giả định |
| Quan sát được | truy vấn, điểm tra cứu, câu trích hoặc Unknown của từng chunk, token | dữ liệu |
| Trạng thái | (truy vấn, posterior trên L, sổ, **các lượt đã đọc**, ngân sách). Bản nháp thiếu lịch sử đọc | giả định |
| Prior | đường cong hạng → trúng | học từ dữ liệu |
| Trọng số w_m của từng cách xếp hạng | chỉ dùng để tạo prior ban đầu | thừa về mặt quyết định (mục 3) |
| Mô hình quan sát | P(báo dương \| đoạn có) = a, P(báo dương \| không có) = f | giả định dạng, học tham số |
| Chuyển trạng thái | L cố định trong một nhu cầu. Khi nhu cầu đổi cần một phân phối mới; **bản nháp không nói** | lỗ hổng |
| Cập nhật | Bayes | hệ quả toán |
| Hành động | đọc một tập đoạn, mở rộng truy vấn, dừng | giả định |
| Hàm chọn | v·d·π(A) − λ·token(A) | lợi ích một bước: hệ quả; dùng nó làm chính sách: heuristic |
| Mục tiêu | E[đúng cuối cùng] − λ·E[token] | giả định |
| Dừng | mọi lợi ròng một bước ≤ 0 | heuristic, có phản ví dụ (mục 5) |
| Độ phức tạp | O(số đoạn) mỗi lượt, ngoài phí LLM | hệ quả |

## 3. Công thức đúng và kiểm chứng
Một nhu cầu; lượt r đọc tập A_r, độ nhạy a_r, dương giả f_r, báo dương ở tập Y_r:
```
P(L=j, G=1 | quan sát) ∝ π0(j)·g·  Π_r Π_{i∈A_r} [p_i nếu i∈Y_r, 1−p_i nếu không],  p_i = a_r nếu i=j, f_r nếu i≠j
P(L=j, G=0 | quan sát) ∝ π0(j)·(1−g)·(như trên với mọi p_i = f_r)
```
**Exact khi** chỉ một đoạn cần, L cố định, và các báo cáo độc lập khi biết (L, G). **Chỉ là xấp xỉ khi** nhiều đoạn cùng chứa bằng chứng, reader phụ thuộc chunk đi kèm, hoặc hai mắt xích phụ thuộc nhau.

- **w_m thừa.** Với likelihood không phụ thuộc m khi biết L: Σ_m w_m p_m(j) ℓ_j / Z = π(j) ℓ_j / Z. Ngoại lệ: hành động "mở rộng truy vấn" có kết quả phụ thuộc m. Claude và Codex suy ra riêng.
- **Hụt không đổi thứ tự** các đoạn chưa đọc, khi độ nhạy như nhau. Cập nhật khi đó chỉ phục vụ việc *dừng*.
- **Đọc lại không độc lập.** 7 lần hụt cùng một đoạn (g=0,7, a=0,4): xác suất đúng là 0,324. Coi các lần độc lập thì còn 0,131, tức tự tin loại quá mức. Gọi lại y hệt ở reader tất định không phải quan sát mới.
- **Quan sát có xác suất 0:** trả "mô hình sai", không chia cho 0, không lén thêm nhiễu.

| Kiểm | Kết quả |
|---|---|
| Dạng đóng so với bản liệt kê do Codex viết riêng từ đặc tả | 2 × 6.000 quỹ đạo dài 0–8 lượt, sai số ≤ 1e-14; gồm tham số 0 và 1, đọc lặp, dương mâu thuẫn, 2.542 quỹ đạo xác suất 0 ở seed 0 |
| Đổi thứ tự lượt đọc | không đổi kết quả |
| Bản nháp ≡ Bayes trên phân phối biên | 2 × 2.000 quỹ đạo |
| Lỗi cũ (chỉ cập nhật w) | test bắt được |
| 20.000 lượt đọc | không tràn số |

Codex lượt 39 chạy lại test ở seed 0 và 1, đều đạt. Test này kiểm công thức, không kiểm giả định có khớp reader thật không.

## 4. Giả định nào hỏng trên log
Log E2 có đầu ra reader cho **mọi** chunk ở mọi vòng, nên biết kết cục của cả chunk mà chính sách sẽ bỏ. 140 câu HotpotQA/2Wiki, 14K token, 3–5 chunk/câu.

**Reader không hoàn hảo, và độ nhạy phụ thuộc truy vấn:**
| Đoạn còn thiếu đang nằm trong chunk | P(trích được) |
|---|---|
| Tất cả | 50% [43; 57], n=523 |
| Truy vấn nêu tên đoạn / không nêu | 79% / 23% |
| Hạng BM25 của đoạn: 1 / 2–5 / 6–20 / trên 20 | 86% / 47% / 7% / 2% |
| Trả về chữ khác Unknown ở chunk không có đoạn vàng | 11,6% (biến khác với "trích được", không ghép thẳng thành cặp a, f) |

**Đọc lại thành công có liên hệ với việc truy vấn đổi.** Đoạn ở hạng 1: 88% ở vòng đầu, 84% ở các vòng sau dù trước đó luôn hụt. Khi truy vấn vừa nêu được tên đoạn: 74%. Khi truy vấn gần như không đổi: 10% [0; 29], chỉ 19 lượt. **Cập nhật: khác biệt này không lặp lại rõ trên tập xác nhận** (C8: 35/61 so với 21/41, chênh sau khi trừ mức do điểm BM25 là +0,07 [−0,11; 0,23]; chênh thô +0,06), nên không dựa vào nó. Đây là quan sát, không phải thí nghiệm: câu còn hụt ở vòng sau vốn khó hơn, và truy vấn sau do kết quả trước sinh ra. Muốn nói nhân quả phải đọc cùng chunk, cùng trạng thái, với truy vấn cũ và mới, có lặp.

**Mang belief qua truy vấn mới có giúp không?** Bản Bayes khớp riêng ba thứ ngoài mẫu: tiên nghiệm, độ nhạy, và tỉ số khả dĩ của "im lặng / có tin" ở các vòng trước *đối với đoạn đang cần bây giờ*. Hệ số giữ lại κ được học (κ = 0 là quên hẳn). Sổ chỉ gồm những gì lead thật sự nhận.
| Thứ tự đọc, 95 vòng (85 câu) có thể trúng ở vòng ≥ 2 | Số chunk tới khi trúng | So với quên lịch sử |
|---|---|---|
| **Quên lịch sử, có sổ** | **1,12** | — |
| Bayes, κ học được (0,25; −0,5; 0,25; 0; 0,25 ở 5 fold) | 1,12 | 0,00 |
| Bayes, κ học được × độ giống truy vấn | 1,13 | +0,01 [0,00; 0,03] |
| Bayes, giữ nguyên lịch sử (κ = 1) | 1,11 | −0,01 [−0,05; 0,02] |
| Không sổ | 1,24 | +0,13 [0,07; 0,19] |
| Chunk từng im lặng xếp cuối | 1,58 | +0,46 [0,34; 0,60] |

- Xét mọi vòng còn thiếu (193), đích là "chunk chứa đoạn thiếu": κ học được +0,03 [0,00; 0,09]; κ = 1 là +0,02 [−0,06; 0,11]. Không bản nào hơn quên hẳn.
- **Quyết định dừng**, 551 vòng gồm cả vòng đã đủ bằng chứng: lịch sử thêm +0,018 [0,003; 0,034] AUC trên nền 0,924. Nhưng ở cùng ngưỡng 0,1, dùng lịch sử giữ 95,5% số vòng trúng với 1,31 chunk, so với 98,7% với 1,40 chunk khi không dùng. Lợi ích nhỏ và chưa chuyển thành đường đánh đổi tốt hơn.
- **Đối chứng dương:** trên dữ liệu giả có mục tiêu đứng yên, phép đo thấy belief giảm 1,25 chunk; khi mục tiêu đổi ngẫu nhiên, lợi ích gần 0 (0,03 chunk). Phép đo không mù với lợi ích của belief.
- *Hai bản trước của phép này sai* và làm belief trông có hại: bản 1 dùng P(trích được) thay cho độ nhạy và phạt cả chunk đã trả tin (Codex lượt 39); bản 2 khớp tỉ số khả dĩ theo mục tiêu cũ (Codex lượt 40). Giữ ở `supporting/belief/v1/`, `v2/`.

**Bốn đại lượng phải tách:** bằng chứng *có mặt* (cố định theo văn bản); *tra tới được* (theo truy vấn); *hữu ích* (theo điều đã biết); *reader nhận ra* (theo truy vấn và cách đọc). Bản nháp gộp cả bốn vào một xác suất. Chỉ đại lượng đầu còn nguyên khi truy vấn đổi.

| Tình huống | Làm gì với belief |
|---|---|
| Đã trích được đoạn | giữ; không cần đọc lại đoạn đó |
| Hụt, nhu cầu không đổi | giữ bằng chứng âm; không đọc lại y hệt |
| Hụt, nhu cầu đổi | khởi tạo lại theo truy vấn mới, cho phép đọc lại. Mang theo chưa thấy lợi |
| Nhu cầu đổi một phần | giảm trọng số theo độ giống truy vấn: bằng khởi tạo lại trên log |

## 5. Prior và greedy
**Điểm BM25 không phải xác suất.** Kho 2Wiki cắt lồng nhau, 60 câu, truy vấn là câu hỏi gốc:
| Số đoạn trong kho | Phủ top-5 / top-20 | Softmax gán cho hạng 1 | Thật | Softmax gán ngoài top-20 | Thật |
|---|---|---|---|---|---|
| 50 | 81% / 96% | 92% | 41% | 0,1% | 3% |
| 200 | 76% / 81% | 93% | 40% | 0,1% | 14% |
| 800 | 63% / 76% | 90% | 38% | 0,1% | 20% |

"Thật" = khối lượng vàng, chia đều cho các đoạn vàng của câu, trung bình theo câu.

- Softmax BM25 ở nhiệt độ 1, chưa hiệu chuẩn, tự tin quá mức và gần như không đổi khi kho lớn lên. Chia điểm cho tổng thì sai theo chiều ngược lại. Hậu quả lên quy tắc dừng chưa đo.
- Đường cong hạng → trúng phụ thuộc cỡ kho và loại câu hỏi (top-5 ở kho 800: so sánh 92%, nối cầu + so sánh 54%; 9–20 câu mỗi loại). Khớp ở 14K rồi dùng ở 112K là không hợp lệ nếu không hiệu chuẩn lại.
- **Prior sai thì phục hồi chậm:** hụt chỉ chuẩn hoá lại, không đảo thứ tự, nên thuật toán đi hết danh sách sai. Chỉ truy vấn mới hoặc nguồn xếp hạng khác mới cứu được. Đoạn ngoài tập ứng viên phải nằm trong ∅.

**Greedy theo độ phủ đủ tốt; greedy theo xác suất thành công thì không.** Bài toán nhỏ 4 đoạn, 2 mắt xích phụ thuộc nhau, 4 lượt đọc; tối ưu tính bằng quy hoạch động; 18 cấu hình × 25 bài:
| Chính sách | Kém tối ưu (điểm % thành công, trung bình từng cấu hình) |
|---|---|
| Greedy: tăng số mắt xích tìm được | 0,1–2,4 (tệ nhất ở một bài: 15,9) |
| Nhìn trước 2 bước | 0,0–1,9 |
| Bayes trong nhu cầu hiện tại, xoá bằng chứng âm khi nhu cầu đổi | 0,1–6,1 |
| Chỉ xếp hạng theo nhu cầu, không dùng bằng chứng âm nào | 0,4–33,2 |
| Greedy: tăng xác suất trả lời đúng ngay (hoà thì theo độ phủ) | 0,1–11,6 |
| Danh sách cố định | 1,9–44,2 |
| Ngẫu nhiên | 11,4–68,8 |

- Bản "chỉ xếp hạng theo nhu cầu" thua tới 33 điểm do ba việc gộp lại: bỏ bằng chứng âm trong cùng nhu cầu, ép đọc đoạn ít đọc trước, và bỏ qua mắt xích 2 nếu thấy trước. Không quy riêng cho việc nào.
- **Xoá khi nhu cầu đổi thì gần như miễn phí nếu reader không nhận ra thứ chưa cần** (mất thêm 0 điểm so với greedy giữ đủ), và mất thêm 2,4 điểm khi nó thường nhận ra trước (dx = 0,8). Trên log, truy vấn không nêu tên đoạn vẫn trích được 23%.
- Lý do greedy theo "đúng ngay" kém: "đúng khi đủ cả hai" có tính bổ sung, đoạn đầu một mình cho lợi ích 0, nên không thoả điều kiện lợi ích giảm dần của [adaptive submodularity](https://arxiv.org/abs/1003.3967). Bảo đảm 1−1/e vì thế không áp dụng cho mục tiêu đó.
- Phản ví dụ cho cả greedy theo độ phủ: cần {1,2} (0,4), {3,4} (0,3) hoặc {3,5} (0,3), hai lượt đọc. Greedy chọn 3 và đạt 0,3; tối ưu 0,4.
- Phản ví dụ cho quy tắc dừng: hai vị trí đều nhau, giá 0,6 một lượt, thưởng 1. Lợi một bước là −0,1 nên greedy dừng, nhưng đọc tới khi trúng được +0,1.
- Trên log thật, 138/140 câu có ít nhất một đoạn vàng trong top-5 BM25 của truy vấn đầu, nên cầu nối ít khi bị bỏ. Trên hai tập này chưa thấy bằng chứng cần nhìn trước nhiều bước.

## 6. Thuật toán sửa đổi: "tìm theo nhu cầu"
**Gốc:** tìm kiếm Bayes có bỏ sót. **Sửa:** thay một belief xuyên suốt bằng belief gắn với nhu cầu hiện tại, cộng một sổ bằng chứng dương xuyên suốt.
```
S ← ∅ (đoạn đã trích, giữ suốt);  R ← ∅ (chunk đã đọc dưới nhu cầu HIỆN TẠI)
mỗi khi agent ra truy vấn q:
    nếu nhu cầu đổi: R ← ∅                           # bằng chứng âm hết hạn
    u(c) = σ(α + β · điểm BM25 cao nhất của đoạn trong c chưa thuộc S, chia cho điểm cao nhất toàn kho)
    đọc các c ∉ R theo u giảm dần, chừng nào   v·u(c) > λ·token(c)
    thêm đoạn trích được vào S, chunk đã đọc vào R
    không còn c nào đạt ngưỡng: báo "không thấy dưới truy vấn này", trả về cho agent đổi truy vấn
```
- u(c) là P(trích được), học trực tiếp: nó gộp prior và độ nhạy, nên không cần tách hai thứ mà log không tách được.
- "Nhu cầu đổi" hiện là luật tay (độ giống truy vấn). Chưa kiểm.
- **Độ phức tạp:** O(n log n) theo số đoạn mỗi truy vấn; không thêm lượt LLM.
- **Trên log (0–140), mọi vòng:** ngưỡng 0,1 đọc 1,40 chunk/vòng, giữ 98,7% số vòng trúng; luôn đọc 2 chunk giữ 97,8%. Tỉ lệ chunk 0,70 [0,61; 0,80], chênh giữ +0,9 [−1,7; +3,3] điểm. Ngưỡng chọn sau khi xem dữ liệu, nên phải chờ phần xác nhận.
- Đây là kết cục một bước dưới truy vấn đã ghi, chưa phải độ đúng của vòng khép kín.

## 7. Đối thủ gần nhất
| Bài | Bài toán và giả định | Kế thừa | Điều nó chưa làm (theo phần đã đọc) |
|---|---|---|---|
| Chew 1967; Ross 1968 | Một vật đứng yên, biết độ nhạy, các lần nhìn độc lập; tối ưu là a·p/c lớn nhất hoặc dừng | quy tắc chọn | mục tiêu đổi theo điều đã tìm thấy |
| [Klein 1968](https://ntrs.nasa.gov/api/citations/19680014458/downloads/19680014458.pdf) | Vật di chuyển, mô hình Markov | belief cho mục tiêu đổi không mới | chuyển động do nội dung tìm được gây ra |
| [Kress và cộng sự 2008](https://link.springer.com/doi/10.1007/s00186-007-0197-2) (chỉ đọc abstract) | Có dương giả | mô hình f > 0 | — |
| [Assaf & Zamir 1985](https://projecteuclid.org/journals/annals-of-statistics/volume-13/issue-3/Optimal-Sequential-Search-A-Bayesian-Approach/10.1214/aos/1176349665.full) (chỉ đọc abstract) | Tìm tuần tự kiểu Bayes | — | — |
| [Gold Panning](https://arxiv.org/abs/2510.09770) (arXiv) | **Belief Bayes trên từng tài liệu với TPR/FPR của LLM**, xếp lại tài liệu rồi hỏi lại | cập nhật với reader không hoàn hảo: **không còn mới** | một truy vấn cố định; độ nhạy theo vị trí, không theo truy vấn |
| [CGDP](https://arxiv.org/abs/2605.07042) (arXiv) | **Tìm kiếm của agent là POMDP**; belief là danh sách mệnh đề, cổng dừng khi lặp | khung POMDP: **không còn mới** | không có xác suất vị trí; dừng bằng heuristic |
| [BeliefRAG](https://arxiv.org/abs/2609.39139) (arXiv) | Belief về độ đủ của bằng chứng, cộng xác suất "tra thêm có đổi được không" | dừng theo giá trị | không có vị trí hay đọc lại |
| [MemReread](https://arxiv.org/abs/2605.10268) (arXiv) | **Đã nêu hiện tượng:** bằng chứng chỉ hữu ích sau khi biết mắt xích sau; đọc lại theo câu hỏi con. Bản Flash chỉ đọc 1/8 chunk theo BM25, độ đúng 2Wiki TB 53,1 so với 58,4 khi đọc hết | đọc lại khi nhu cầu đổi: **không còn mới** | tỉ lệ đọc cố định; không đo bằng chứng âm còn giá trị bao lâu |
| Adaptive-k, Stop-RAG, SCOUT, ITER | xem tài liệu 36, 37 | cắt thích nghi, dừng | |

**Phần còn có thể là đóng góp** (chưa thấy trong các bài đã đọc, chưa phải "chưa ai làm"): đo xem bằng chứng âm còn giá trị bao lâu khi nhu cầu đổi, và một belief tự học mức giữ lại (κ) thay vì giữ hết hoặc quên hết. Hiện đây là **quan sát thăm dò trên log cố định**. Nếu κ không giúp ở kho lớn thì khởi tạo lại là đủ và không có thuật toán mới nào ở đây.

## 8. Đánh giá chất lượng và chi phí cùng lúc
Giữ ngưỡng giảm 20% token cho mục tiêu hiệu quả. Không dùng nó làm lý do duy nhất để bỏ hướng.
| Kết quả vòng khép kín so với mốc mạnh nhất | Đọc là |
|---|---|
| Đúng hơn, cận dưới > 0, ở cùng token | có giá trị, dù tiết kiệm < 20% |
| Độ đúng không kém quá 2 điểm (cận dưới) và token giảm ≥ 20% | có giá trị về hiệu quả |
| Token giảm 30% nhưng độ đúng giảm, cận trên < 0 | không phải thành công; chỉ là một điểm khác trên đường đánh đổi |
| Còn lại | chưa kết luận |

Báo kèm: phủ bằng chứng ở cùng ngân sách, thời gian CPU, và đường đánh đổi ở ít nhất 4 mức ngân sách. **Mốc bắt buộc:** đưa thẳng top-k đoạn BM25 không qua reader; đọc cố định k chunk; Adaptive-k; tỉ lệ cố định 1/8 kiểu MemReread-Flash.

## 9. Phép thử bác bỏ, theo thứ tự
1. **Xác nhận trên câu 140–256** ([tiêu chí khoá](supporting/belief/CRITERIA.md), bản phụ lục viết trước khi mở tập này); **đã xong**: thứ tự đọc không có lợi đáng kể, dừng chưa kết luận, sổ có lợi, "im lặng xếp cuối" có hại.
2. **Log 112K của P7:** cùng phân tích, khoảng 28 chunk mỗi câu. Xét chạm trần trước; chạm trần hoặc thiếu vòng trúng thì HOLD. (Câu cũ "không có lợi thì bỏ hẳn" đã rút lại, xem tài liệu 39.)
3. **P8:** nếu đưa thẳng đoạn BM25 không kém reader thì trên HotpotQA/2Wiki, tại cấu hình này, không còn chỗ để đánh giá lợi ích của chính sách đọc chunk, kể cả mục 6.
4. **P9, X2:** NoLiMa, nơi truy vấn không trùng từ với bằng chứng, nên prior BM25 sai từ gốc.
5. **X1:** độ nhạy của reader có đổi thứ hạng khi bỏ penalty không.

## 10. Giới hạn
- "Trích được" là khớp mảnh từ 5 từ trở lên với đoạn vàng, không phải hiểu đúng. Chưa đo trường hợp trích đúng nhưng hiểu sai.
- So vòng đầu với vòng sau không ngẫu nhiên: các vòng sau là câu khó hơn.
- Phép xếp chunk đo thứ tự đọc, không đo độ đúng.
- Kho 3–5 chunk khiến lợi ích tối đa của mọi chính sách rất nhỏ. Một reader, một cấu hình (penalty 1,5).
