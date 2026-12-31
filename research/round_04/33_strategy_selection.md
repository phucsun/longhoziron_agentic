# 33 · Chọn chiến lược đọc: có bổ trợ không, còn bao nhiêu dư địa

26/12/2026. Trạng thái: **HOLD với chọn chiến lược thích nghi (B); REVISE với biểu diễn bằng chứng (C)**. Trace E2 ở 95–98/256 câu, chỉ phân tích CPU. Mọi số là thăm dò. E2, B1, P4, P5 không đổi.

## Kết luận
1. APR ("đọc thế nào") và chọn chiến lược ("khi nào, dùng cách nào") là hai thành phần của một bài toán. Nhưng B phụ thuộc A: phải có cách đọc thứ hai thắng trên một nhóm câu ổn định thì mới có gì để chọn.
2. Chưa có dữ liệu nào chứng minh các cách đọc bổ trợ nhau. Trace hiện có chỉ chứa một cách đọc.
3. Dư địa của khâu bằng chứng **chưa rõ, không phải "rất ít"** (bản đầu nói quá). Ở 100 câu, 8 câu F (bắt trả lời) sai mà G (đoạn vàng) đúng: 8% [4–15]. Nhưng G cũng làm hỏng một số câu F đúng, nên chênh lệch ròng chỉ vài điểm. G trả lời một lượt nên không phải trần.
4. Vì vậy việc nên làm trước là đo dư địa và chọn nơi đánh giá bằng quy tắc không phụ thuộc phương pháp, không phải xây bộ chọn.

## 1. PARSER đã thích nghi tới đâu

| Câu hỏi | Trả lời | Chứng cứ |
|---|---|---|
| Cách đọc có cố định không? | Có | prompt agent đọc cố định; đầu ra chỉ là một JSON hoặc "Unknown" |
| Truy vấn có đổi được cách đọc không? | Đổi được nội dung cần tìm; đổi dạng đầu ra thì chưa rõ | prompt ghi "Binary Output"; chưa thử "hãy liệt kê mọi…" qua truy vấn |
| Lead đã thích nghi ngầm chưa? | Có: tách nhỏ, đổi câu chữ, hỏi song song | prompt lead; Hình 6–9 |
| Hệ có biết vì sao không có bằng chứng không? | Không | mọi lý do đều thành "Unknown" hoặc bị loại |
| Trạng thái chưa dùng | nguồn, ứng viên bị bỏ, quan hệ còn thiếu, độ mới, ngân sách còn lại | code gom |

Thích nghi ngầm có ích: 114/200 đoạn vàng được trích ngay ở truy vấn đầu, thêm 66 đoạn từ truy vấn sau. Sau bộ lọc "unknown", chỉ 177/200 thực sự tới lead. Một phần của 66 là mắt xích kế tiếp, không phải nhờ đổi câu chữ. Vì vậy **đối chứng bắt buộc** cho mọi đề xuất là *đổi chỉ dẫn trong truy vấn, giữ nguyên agent đọc* (Codex).

Ý "đoán nguyên nhân từ sự im lặng" của Claude không được trace ủng hộ: 77/386 truy vấn rỗng, trong đó 41 có ít nhất một phản hồi không thuần "Unknown" bị loại, phần lớn có lẽ do lỗi unknown (chưa kiểm từng cái). Khi mọi tên đều có trong tài liệu, truy vấn kế tiếp thành công 26/41; khi không tên nào có, 10/19.

## 2. Bốn hướng, cùng một thước đo

| | Cơ chế nhắm tới | Tần suất trong E2 | PARSER sai trong nhóm đó | Prior work gần nhất |
|---|---|---|---|---|
| A. Liệt kê (APR) | ứng viên cùng tên bị giấu | 9/83 câu | 1/9 | AmbigDocs, RAMDocs |
| B. Đổi cách đọc | bế tắc ≥2 truy vấn | 20/95 câu | 9/20, lẫn với độ dài | Skill-RAG (preprint) |
| C. Gắn chủ thể | câu trích từ đoạn vàng không có tên chủ thể | 23/98 câu | 4/23 | DER-RAG (Findings EMNLP 2026) |
| D. Kết luận và dừng | có đủ mà không chốt | F cứu 9, làm hỏng 5 (Sub_EM) | – | HALT, TASR |

Chưa hướng nào thắng rõ. Điểm strict (khớp trọn từ) còn cho thứ tự khác: A 69, F 63, G 66, GF 62 trên 95 câu. F/G/GF trả lời một lượt, không suy luận dài, nên **G không phải trần**; so sánh chỉ mang tính định hướng. Hàm lấy đáp án của ta cũng dùng nhãn khi chọn giữa hai dạng đáp án, như code gốc, nên điểm chính thức hơi lạc quan.

## 3. Đo dư địa mà không ăn may
Chạy nhiều chiến lược rồi lấy cái đúng là được thử nhiều lần, chưa phải chọn đúng cách. Mô phỏng 3–5 chiến lược **giống hệt nhau**, mỗi cái đúng 0,78: oracle ngây thơ đạt 0,81–0,998. [Bài TMLR 12/2026](https://arxiv.org/abs/2607.03436) đã nêu đúng vấn đề này trong định tuyến model; ta kế thừa, không nhận là mới.

`H = E_i[max_a p_ia] − max_a E_i[p_ia]`, với `p_ia` là xác suất cách đọc a trả lời đúng câu i.

- **Chốt mốc cố định `a0` trên tập phát triển riêng**, rồi đo `H0 = E_i[max_a p_ia − p_ia0]`. Khi đó oracle ngây thơ lệch lên, oracle chọn chéo seed lệch xuống, **đúng về kỳ vọng**. Báo cả hai.
- `H0` gồm cả phần do mốc `a0` chọn kém: H0 dương chưa chứng minh có bổ trợ. Phải so thêm với cách cố định tốt nhất trên tập kiểm tra.
- Bản đầu lấy mốc tốt nhất trên cùng dữ liệu nên hai cận không bảo đảm. Phản ví dụ của Codex: H = 0,30 mà oracle ngây thơ chỉ 0,18; Claude chạy lại ra 0,181, và sau khi chốt mốc là 0,300.
- **Nhánh:** gốc; cố định tốt nhất (chọn trên tập phát triển); ngẫu nhiên; retry cùng cách với seed khác; heuristic; oracle theo câu. Retry được chọn bằng đúng quy trình như oracle. Mọi nhánh cùng trần token, tính cả lead và lịch sử.
- **Theo bước:** lưu cùng tiền tố tại lúc báo bế tắc, phân nhánh hành động, dùng chung chính sách phía sau và ngân sách còn lại. Đo điểm cuối. Không suy từ oracle theo câu sang theo bước, và không cộng lợi ích từng bước.

**Chi phí** (mô phỏng, 3 cách đọc, dư địa thật khoảng 2,4–2,8 điểm):

Khoảng dưới đây là phân vị mô phỏng của ước lượng chọn chéo (bản cũ, mốc chọn trên cùng dữ liệu), chỉ để ước tính cỡ mẫu.

| Câu × seed | Lượt chạy | Ước lượng chéo, khoảng 90% |
|---|---|---|
| 200 × 2 | 1.200 | −0,9 tới 5,4 |
| 200 × 4 | 2.400 | −0,2 tới 5,3 |
| 400 × 4 | 4.800 | 0,8 tới 4,9 |

4.800 lượt × khoảng 40 giây là chừng 53 giờ trên máy hiện tại. Không chạy trước khi qua cổng rẻ.

**Thứ tự lọc**
1. *CPU, trên B1:* đếm câu B1f sai mà G đúng. Đây là nhóm mà sửa bằng chứng có khả năng cứu.
2. *Nhỏ, một bước:* cùng tiền tố, 6 hành động (đọc tiếp bình thường, retry với seed khác, chỉ dẫn liệt kê trong truy vấn, APR, mở nguồn, bắt trả lời), 4 seed. Đo ma trận A đúng/B sai và ngược lại, có chọn chéo seed.
3. *Đầu–cuối:* chỉ khi cận dưới ở bước 2 > 0.

**Dừng B (quyết định về chi phí, không phải chứng minh H = 0):** cận trên CI95 của lợi ích chọn chéo < 3 điểm, hoặc heuristic nằm trong ±1 điểm của bộ chọn học được với chi phí thấp hơn.

## 4. Phương pháp có sẵn

| Bài | Trạng thái → quyết định | Mục tiêu | Giả định yếu | Có thể sửa |
|---|---|---|---|---|
| [Adaptive-RAG](https://aclanthology.org/2024.naacl-long.389) (NAACL 2024) | câu hỏi → 0, 1 hoặc nhiều bước | đúng và rẻ | độ khó biết trước từ câu hỏi | cập nhật theo bằng chứng đã đọc |
| [MBA-RAG](https://aclanthology.org/2025.coling-main.218) (COLING 2025) | câu hỏi → bandit chọn cách truy hồi | thưởng đúng, phạt số bước | mỗi câu một lựa chọn | quyết định giữa chừng |
| [FLARE](https://aclanthology.org/2023.emnlp-main.495/) (EMNLP 2023) | độ tự tin token → truy hồi | sinh đúng hơn | sai thì phải thiếu tự tin | tín hiệu ngoài model |
| [DRAGIN](https://aclanthology.org/2024.acl-long.702/) (ACL 2024) | entropy, attention → khi nào, tìm gì | như trên | cần nội bộ model | độ mới, xung đột nguồn |
| [SCOUT](https://arxiv.org/abs/2605.04496) (ICML 2026) | trạng thái bằng chứng có nguồn → tìm, quét, đọc | đủ bằng chứng, ít token | model tự chẩn đoán được chỗ thiếu | kiểm bằng tín hiệu tất định; đọc song song |
| [ReadAgent](https://proceedings.mlr.press/v235/lee24c.html) (ICML 2024) | gist → mở lại nguyên văn | đọc xa hơn | gist giữ được dấu vết | giữ mã nguồn và ứng viên |
| [Learning to Defer](https://proceedings.mlr.press/v119/mozannar20b) (ICML 2020) | đầu vào → tự làm hay chuyển | giảm rủi ro chung | biết chất lượng chuyên gia | nhãn từ nhánh ghép cặp |
| [Skill-RAG](https://arxiv.org/abs/2604.15771) (preprint) | trạng thái ẩn → chọn 1 trong 4 kỹ năng | cứu câu truy hồi hỏng | chẩn đoán đúng nguyên nhân | **gần trùng B**, là đối thủ bắt buộc |

Phản chứng mạnh cho B: [nghiên cứu chọn giao thức đa agent](https://arxiv.org/abs/2608.14927) (preprint) đoán được *khi nào sẽ sai* (AUROC 0,88) nhưng kém ở việc đoán *cách nào sẽ có lợi* (AUPRC 0,10–0,17). [Routing Plateau](https://arxiv.org/abs/2606.07587) (preprint) thấy 21 bộ định tuyến đều kẹt xa oracle. Vậy phần khó là "chọn cách nào", không phải "khi nào".

Mức đọc: PARSER, Adaptive-RAG, FLARE, DRAGIN đọc phần phương pháp (Codex đọc ba bài sau). Skill-RAG, DER-RAG, SCOUT đọc một phần. Còn lại chỉ abstract.

## 5. Đề xuất thuật toán

### P-1 · Thẻ nhận dạng cho ứng viên cạnh tranh (C + A)
Đã qua hai lần sửa. Bản 1 bỏ qua chunk im lặng. Bản 2 muốn hỏi "thuộc tính chia đều các giả thuyết nhất", nhưng phải biết sẵn giá trị thuộc tính mới chọn được (Codex lượt 21), và có thể loại nhầm ứng viên đúng. Bản 3 chỉ **thêm** thông tin, không loại gì.

```
 lead ─► q ─► agent đọc mọi chunk ─► câu trích ─► dò nguồn (không gọi model)
  ▲                                                   │
  │                              mỗi TÊN nhắc trong q │ tìm tiêu đề cùng khớp, ở mọi chunk
  │                                                   ▼
  └── câu trích + chủ thể  +  thẻ của ứng viên CHƯA được báo (tiêu đề đầy đủ + câu đầu đoạn)
```

```
đã_gửi = ∅
với mỗi truy vấn q:
  F = đọc song song(q)                                  # đã sửa lỗi unknown
  M = [gắn chủ thể vào f  với mỗi f ∈ F dò được nguồn; giữ nguyên f nếu không dò được]
  với mỗi tên m nhắc trong q:                           # nhóm theo từng tên, nên câu so sánh
     C_m = {đoạn có tiêu đề khớp m}                     #   hai người không bị coi là cạnh tranh
     nếu |C_m| ≥ 2:
        thêm tối đa k thẻ của các đoạn trong C_m chưa có ở F và chưa ở đã_gửi
        đã_gửi ∪= các thẻ vừa thêm
  gửi M cho lead                                        # lead tự chọn và tự hỏi tiếp
```
- **Dừng:** như B1f. Không dùng luật "hai truy vấn không có gì mới", vì lượt đó vẫn có thể mang nguồn xác nhận.
- **Chi phí:** không thêm lời gọi agent đọc; thêm token cho lead ở lượt có báo. Chưa đo số lượt lead tăng thêm.
- **Ca kiểm:** 2wiki-10937. Thẻ "Wild Geese (film): Wild Geese is a lost 1927 silent film drama directed by Phil Goldstone…" sẽ tới lead ngay lượt đầu. Lead có dùng đúng hay không thì chưa chạy.
- **Kế thừa:** gắn chủ thể (DER-RAG), không giấu ứng viên (APR). Bản này **đơn giản và mới rất hẹp**. Nên coi nó là đối thủ rẻ mà APR và mọi phương pháp phức tạp hơn phải thắng, chưa phải đóng góp chính.
- **Hỏng khi:** tài liệu không có tiêu đề; bí danh; thẻ nhiễu làm lead đổi một câu vốn đúng.
- **Lọc rẻ (P6, CPU, trên B1):** xem CRITERIA.md. Báo cả hai chiều: câu có thể cứu và câu B1f đúng nhưng vẫn bị báo.

**Hướng mở rộng có thể mạnh hơn, chưa đủ cơ sở:** giữ giả thuyết gắn nguồn qua nhiều bước và hỏi lại *chính tài liệu* để phân biệt, với ngân sách cố định. Gần nhất: chọn câu hỏi theo information gain trong tìm kiếm ảnh ([EMNLP 2021](https://aclanthology.org/2021.emnlp-main.44.pdf)), và câu hỏi làm rõ ý người dùng ([CAmbigNQ, Findings EMNLP 2023](https://aclanthology.org/2023.findings-emnlp.772/)). Hai bài do Codex tìm, Claude chưa đọc. Phải có cách lấy giá trị thuộc tính rẻ trước khi chọn câu hỏi.

### P-2 · Chọn theo lợi ích biên (hướng B, để dành)
`V(a,s) = P(đúng | s,a) − P(đúng | s, retry cùng chi phí) − λ·C(a)`. Chọn a có cận dưới của V lớn nhất; nếu ≤ 0 thì trả lời ngay. Mốc trừ là **retry**, không phải dừng, để không thưởng cho việc tính nhiều hơn. Mô hình là hồi quy nhỏ học từ nhánh phản thực, không thêm LLM. Tối đa hai can thiệp mỗi câu. Hỏng khi ít dữ liệu hoặc khi tín hiệu chỉ báo độ khó. Chỉ xây khi bước lọc 2 cho cận dưới > 0.

## 6. Nơi đánh giá: vấn đề phải giải trước
Nếu đo cho thấy ít câu còn cứu được bằng bằng chứng tốt hơn, khó thắng rõ trên hai tập này. Tăng độ dài chưa chắc giúp: bảng T7 của bài gốc cho PARSER gần phẳng từ 14K tới 896K.

**Quy tắc, chốt trước:** không loại tập nào vì khoảng cách nhỏ, vì làm vậy sẽ thiên về tập có lợi cho ta. Luôn báo HotpotQA, 2Wiki và mọi tập đã thử. Thay vào đó, phân tầng theo (đoạn vàng − B1f) đo trên phần phát triển, và giữ một tập kiểm tra độc lập không dùng để thiết kế. MuSiQue với model 4B đủ bằng chứng vẫn chỉ đúng 0,38, nên thêm bằng chứng có thể không đủ; chưa xác định được nguyên nhân (lead, nhãn hay cách trả lời).

## 7. So bốn hướng

| | Bằng chứng nhân quả | Dư địa trên tập này | Mới | Chi phí thử | Hạng |
|---|---|---|---|---|---|
| C (P-1) | có, ở bài khác | chưa rõ | rất hẹp | thấp | thử sớm, làm đối thủ rẻ |
| A (APR) | chờ P4 | chưa rõ | hẹp–trung bình | thấp, đã sẵn | P4 quyết định |
| D (dừng, kết luận) | F cứu nhiều nhất nhưng cũng hỏng, strict giảm | trung bình | thấp, nhiều bài | thấp | đối chứng bắt buộc |
| B (P-2) | chưa có | chưa đo | hẹp, Skill-RAG rất gần | cao | sau cùng |

Cột cuối là thứ tự thử theo chi phí, **không phải xếp hạng đóng góp**. Dữ liệu chưa đủ để xếp C trên A hay D. Chưa hướng nào đủ căn cứ để nói sẽ vượt baseline một cách thuyết phục.

## 8. Sau Codex lượt 19 (độc lập), 20 và 21 (phản biện)
- Nhận: "ít dư địa" là nói quá; cận trên của H sai; giả mã P-1 cũ sai; quy tắc chọn tập cũ thiên vị; P5a và P6 không thấy được cơ hội ở câu G sai.
- Lượt 21: cách tính H0 đạt; P-1 bản 2 có lỗi vòng tròn thông tin và loại nhầm, nên viết lại thành bản 3. Bản 3 chưa được Codex kiểm.
- P5a giữ nguyên ngưỡng đã khoá; khi báo sẽ ghi rõ đây là ngưỡng chi phí.
- Đánh giá phải khoá cách lấy đáp án không dùng nhãn, báo cạnh điểm chính thức.
- Quyết định: **HOLD với B, REVISE với P-1, chờ P4 cho A.**
