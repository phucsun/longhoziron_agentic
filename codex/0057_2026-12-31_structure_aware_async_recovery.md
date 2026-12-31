# #0057 · Suy luận phục hồi theo cấu trúc khi vị trí đọc ẩn

**Kết luận**
- **Độ khó đến từ đâu.** Không biết vị trí đọc đã đủ làm bài toán coNP-đầy đủ, ngay cả với δ=1, miền nhị phân, một write của agent và các hàm copy/NOT/AND/OR, hoặc chỉ OR/XOR có sẵn trong họ hàm của dự án. Codex tìm ra độc lập cùng ranh giới này. Bài toán khó chỉ khi đồng thời có trễ ≥ 1, hội tụ đường (một latch nhận ảnh hưởng của một latch khác theo hai đường) và hàm không đơn điệu. Bỏ một trong ba thì có thuật toán đa thức, chính xác.
- **Thuật toán.** Khi mọi giá trị factual có trong log, các lựa chọn vị trí đọc của các write khác nhau là độc lập khi đã biết θ. Vì vậy tập thế giới là một CSP trên đồ thị read-from, không phải trên lịch thực thi. Cách giải: lan truyền tập giá trị; chỉ phần còn bất định mới được khử biến, hoặc giao SAT khi chi phí khử dự đoán vượt ngân sách.
- **Kết quả.**
  - Trùng quyết định của bộ giải SAT #0056 trên 32.757 latch và trùng bộ vét cạn của Codex trên 14.409 ca.
  - Nhanh hơn SAT #0056 khoảng 1,4–9 lần (trung vị) trên bộ sinh. **Ablation hậu nghiệm:** lợi thế này đến từ lan truyền và việc chỉ giải vùng còn bất định; "lan truyền + SAT" nhanh ngang (ve57 0,2–54 ms, lan truyền + SAT 0,3–57 ms). Khử biến không đóng góp tốc độ.
  - Trên họ ca khó dựng từ phép quy thì chậm hơn SAT khoảng 2–16 lần.
  - Lớp hàm đơn điệu giải được bằng hai lượt min/max trên mọi DAG, không cần khử biến.
- **Kết quả bất lợi.** 99,9–100% quyết định có chứng nhận đến từ bước lan truyền cục bộ. Trên bộ sinh và trên cluster, suy luận chung gần như không thêm quyết định nào; vai trò của nó là chứng minh phần còn lại thật sự mơ hồ, và chịu được các cấu trúc mà lan truyền không xử lý được.
- **Phát hiện phụ:** viết lại độc lập làm lộ một lỗi an toàn tiềm ẩn của SAT #0056 khi hai đối số cùng đọc một level. Lỗi này không ảnh hưởng số liệu đã khóa.
- **Mức đóng góp.** Lý thuyết: có, gồm T2 siết chặt, T4, L1 và bản đồ độ phức tạp, nhưng độ khó coNP tự nó không mới và T4 gần công trình đã có. Thuật toán: chưa phải thuật toán mới. Reviewer mô phỏng (Codex lượt 4) cho 2/6 reject; tôi đồng ý với phần lớn lập luận.

API $0, không đụng cluster, chưa commit. Thư mục: `K = research/round_04/codex_recovery/async57/`. Chứng minh đầy đủ: [THEORY57.md](../research/round_04/codex_recovery/async57/THEORY57.md).

## 1. Research problem
Xác định hành động phục hồi an toàn, chi phí thấp, mà không liệt kê lịch thực thi, khi không biết controller đọc phiên bản nào.

Phạm vi trọng tâm và lý do:
- Cơ chế tất định hoặc θ trong tập hữu hạn, trễ bị chặn, lớp lịch R(δ,Λ) của #0056.
- Đây là phần #0056 có bằng chứng thật (đọc trễ quan sát trực tiếp) và có bài toán tính toán chưa giải.
- Hợp đồng cơ chế sai (#0054) không được mở rộng thêm vòng này.

## 2. Limitations of #0056
- T12 đúng kết luận nhưng chứng minh thiếu gadget hiện thực hóa các lựa chọn độc lập (Codex chỉ ra), và dùng δ = n+3, miền 3. Chưa rõ độ khó đến từ thời gian hay từ hàm.
- Bộ giải là gộp lớp + SAT, không có bảo đảm độ phức tạp nào, và không biết khi nào luật cửa sổ đơn giản là đủ.
- Chưa phân biệt các bài toán quyết định: kiểm, nhận dạng, tồn tại hành động, tối ưu, thích nghi.

## 3. Closest parent methods
| Phương pháp gốc | Bài toán của họ | Cơ chế | Bảo đảm | Áp dụng trực tiếp? | Ta lấy / đổi |
|---|---|---|---|---|---|
| Bucket elimination ([Dechter, AIJ 1999](https://arxiv.org/pdf/1302.3572)) | suy luận trên mô hình đồ thị | khử biến theo thứ tự, chi phí mũ theo độ rộng cảm sinh | chính xác, O(n·d^{w+1}) | cần biết đồ thị nhân tử; đồ thị theo lịch có độ rộng lớn | lấy nguyên thuật toán; đổi đồ thị: dùng DAG read-from + θ (L1), và chỉ khử vùng còn bất định |
| Consistent query answering dưới khóa chính ([Figueira et al., ICDT 2023](https://arxiv.org/pdf/2301.08482); Koutris–Wijsen) | truy vấn có đúng trên mọi repair | mỗi khối chọn một tuple; certainty coNP, dichotomy theo truy vấn | dichotomy cho truy vấn không tự join | không: truy vấn cố định, độ phức tạp theo dữ liệu | lấy mô hình thế giới dạng tích; T2 là bản cho mạch phản thực trong đầu vào |
| OR-databases ([Imielinski–van der Meyden–Vadaparty, JCSS 1995](https://dblp.org/rec/journals/jcss/ImielinskiMV95)) | truy vấn trên OR-object | phân lớp PTIME/coNP theo kiểu và mức đồng tham chiếu | dichotomy cú pháp | không trực tiếp | đồng tham chiếu ≈ hội tụ đường; chỉ đọc tóm tắt, chưa đọc chứng minh |
| Maximal causal model ([Huang–Meredith–Rosu, PLDI 2014](https://fsl.cs.illinois.edu/publications/huang-meredith-rosu-2014-pldi.pdf)) | race dự đoán từ một trace | mã hóa mọi trace khả thi bằng ràng buộc, giải SMT | đúng và lớn nhất | không: reads-from đã biết, câu hỏi là race | lấy ý "tập lớn nhất các lịch khả thi"; ta hỏi giá trị sau can thiệp |

Abstract interpretation ([Cousot–Cousot 1977](https://cs.nyu.edu/~pcousot/publications.www/CousotCousot-POPL-77-ACM-p238--252-1977.pdf)) là nền của lan truyền tập và cận lo/hi (Codex nêu).

## 4. Core scientific hypothesis
Độ khó của phục hồi dưới vị trí đọc ẩn không nằm ở số lịch thực thi mà ở **cấu trúc tương quan giữa các lựa chọn đọc**. Nếu đúng:
1. tập thế giới phân rã theo write;
2. chi phí chỉ phụ thuộc vùng còn bất định và cấu trúc của nó;
3. có các lớp đa thức xác định được bằng điều kiện kiểm được.

Phép thử có thể bác bỏ: L1 sai thì ve57 lệch bộ vét cạn; T4 sai thì có ca đơn điệu mà hai lượt min/max sai.

## 5. Proposed algorithm
```text
CERTIFY(log, cửa sổ, Θ, Λ, B):
 1 C_j ← các lớp đọc (giá trị factual, đặc tả phản thực) cho mỗi write             # L1
 2 Θ*_m ← θ khớp mọi write của m (tách theo cơ chế); rỗng ⇒ không có thế giới
 3 S_j ← lan truyền tập giá trị theo slot (cận trên đúng; chính xác trên rừng)
 4 |S_j| = 1 ⇒ chứng nhận; thay bằng hằng (cắt đồ thị)
 5 U ← latch còn |S_j| > 1; nhân tử R_j(y'_j, θ còn mơ hồ, cha thuộc U)
 6 mỗi thành phần liên thông của U:
     chi phí khử dự đoán ≤ B ⇒ bucket elimination trên nón của từng đích
     ngược lại ⇒ một CNF cho thành phần, hai lần gọi SAT gia tăng mỗi đích
 7 trả giá trị duy nhất hoặc "không chắc"
 Nhánh riêng: θ biết, mọi hàm đơn điệu ⇒ hai lượt lo/hi (T4), O(Σ|C_j|·a)
```
Ngân sách B chỉ chọn cách giải, không đổi kết quả (cả hai nhánh chính xác).

## 6. Architecture diagram
~~~mermaid
flowchart LR
 A[Log + cửa sổ đọc] --> B[Lớp đọc theo write<br/>L1: độc lập khi biết θ]
 B --> C[Θ* tách theo cơ chế]
 C --> D[Lan truyền tập<br/>cận trên đúng]
 D -->|một giá trị| E[Chứng nhận: giữ / sửa]
 D -->|nhiều giá trị| F[Vùng còn bất định<br/>chia thành phần]
 F -->|chi phí khử ≤ B| G[Bucket elimination]
 F -->|chi phí khử > B| H[SAT gia tăng trên thành phần]
 G --> I{Một giá trị?}
 H --> I
 I -->|có| E
 I -->|không| J[Mơ hồ thật: quan sát nếu quyết định được T8, nếu không thì từ chối]
~~~

## 7. Mathematical formulation
- Ngữ nghĩa phản thực: lớp lịch R(δ,Λ). Bảng sự kiện giữ, mất, tính lại, phát sinh, và write còn bay ở THEORY57 §1.
- Tách bốn thuộc tính: suy luận đúng, tồn tại hành động, thực thi đúng, ổn định. Mỗi giả định ngữ nghĩa có một phản ví dụ.
- **L1:** `Ω = ⋃_{θ∈∏Θ*_m} ∏_j C_j(θ) × ∏ Q`. Bỏ giả định "factual có đủ" thì tích bị phá; quan sát giá trị khôi phục lại tích.

## 8. Theoretical contribution and proof
Chứng minh đầy đủ ở THEORY57 §3–4. Tóm tắt:

| Kết quả | Phát biểu | Bỏ giả định thì | Liên hệ |
|---|---|---|---|
| L1 | thế giới = tích lớp đọc theo write, khi biết θ | thiếu giá trị factual: tích bị phá | mô hình repair / OR-object |
| T2 | coNP-đầy đủ với δ=1, D=2, một write agent, arity 2, {copy,NOT,AND,OR} hoặc {OR,XOR} | δ=0, rừng, hoặc đơn điệu: đa thức | thay T12. Độ khó coNP tự nó không mới (Codd tables, CQA); phần mới là hiện thực hóa chặt |
| T3 | chính xác, O(\|U\|·d^{w*+1}) theo độ rộng của vùng còn bất định | — | bucket elimination |
| T4 | hàm đơn điệu, θ biết: hai lượt lo/hi đúng trên mọi DAG; có một thế giới toàn cục đạt mọi cực trị | XOR(q1,q2) với hai latch độc lập: sai | gần với Campion và cộng sự (POPL 2024) về độ chính xác của abstract interpretation đơn điệu; chưa đọc để biết có bao trùm không |
| T5 | θ biết, độ sâu 1: lan truyền = chính xác = luật cửa sổ | θ chưa biết: 71 latch không chính xác | giải thích kết quả cluster của #0056 |
| T6 | chia sẻ θ ⊋ θ riêng; khử ⊋ lan truyền | — | — |
| T7 | đúng và đủ đối với R(δ,Λ) | lịch ngoài lớp | — |
| T8 | latch độc lập: chính sách quan sát tối ưu tách theo latch | có phụ thuộc: chưa giải | — |

Bảng độ phức tạp các bài toán quyết định (POSSIBLE, VERIFY, IDENTIFY, EXISTS-SAFE, OPT, thích nghi): THEORY57 §3.

## 9. Computational complexity
- Dựng lớp: `O(Σ_j a·(δ+1))`.
- Lan truyền: `O(Σ_j |C_j|·|Θ*_m|·D^a)`.
- Khử: `O(|U|·d^{w*+1})` trên vùng còn bất định.
- Nhánh đơn điệu: `O(Σ_j |C_j|·a)`.

Chi phí không phụ thuộc độ dài lịch hay độ dài trễ, trừ qua số lớp, vốn bị chặn bởi số phiên bản trong cửa sổ. Trường hợp xấu nhất: coNP-đầy đủ (T2), nên không có cận đa thức tổng quát nếu P ≠ NP.

## 10. Experimental validation
[Protocol khóa trước](../research/round_04/codex_recovery/async57/PROTOCOL57.md), sáu dự đoán P1–P6 đều đạt. Một sửa đổi sau khóa: lỗi đọc thống kê trong mã đo, không đụng solver; đã chạy lại toàn bộ decide và ghi trong protocol.

**Đúng.** Seed xác nhận:
- 107.780 ca và 615.047 latch: trùng SAT #0056.
- 14.409 ca: tập giá trị trùng bộ vét cạn của Codex.
- 11 điều kiện của #0056 (32.757 latch): 0 quyết định khác SAT. 0 sai trong chín điều kiện thuộc giả định. 1 sai khi trễ vượt cận khai báo (ngoài giả định). Ở `triggered` (chế độ trig): 0 sai.

**Thời gian** (ms, trung vị trên 6 ca mỗi cỡ, Python; "cap" là số lời gọi vượt 20 s):

| Lưới | Cỡ | ve57 | SAT #0056 (gộp lớp) | SAT không gộp | vét cạn | độ rộng vùng bất định |
|---|---|---:|---:|---:|---:|---:|
| số latch | 10 / 40 / 160 / 640 | 0,2 / 0,7 / 5,2 / 39,9 | 1,2 / 3,8 / 28,8 / 274,8 | 5,3 / 25 / 137 / — | 184 (cap 2) / — | ≤4 |
| trễ δ | 1 / 4 / 16 / 64 | 0,5 / 0,7 / 1,7 / 24,0 | 3,3 / 3,2 / 6,0 / 33,1 | 7,1 / 29 / 150 / — | 217 / 57 / cap / cap | ≤4 |
| số cơ chế | 1 / 4 / 8 | 1,5 / 1,0 / 1,4 | 7,6 / 5,7 / 9,0 | 43 / 31 / 38 | — | 3 |
| hội tụ (số latch được đọc lại) | 1 / 3 / 8 / 32 | 1,6 / 1,3 / 0,8 / 0,8 | 7,4 / 6,2 / 7,1 / 6,1 | 38 / 35 / 43 / 52 | — | ≤6 |
| số level | 0 / 4 / 8 | 0,5 / 1,5 / 2,0 | 3,2 / 8,9 / 11,6 | 21 / 45 / 58 | — | ≤3 |
| đơn điệu, 200 latch (lo/hi: 4,1 / 2,0) | pool 3 / 32 | 4,2 / 2,1 | 16,6 / 13,6 | — | — | ≤3 |
| **họ ca khó T2** | biến 4 / 6 / 8 / 10 / 12 | 47,5 / 26,4 / 22,6 / 25,5 / 34,1 | 3,0 / 5,3 / 8,1 / 11,8 / 16,7 | — | — | 11, sau đó giao SAT |
| họ ca khó, chỉ khử | biến 4 / 6 / 8 / 10 / 12 | 47 / 245 / 1.900 / cap 4/6 / cap 6/6 | | | | |

- Gộp lớp (#0056) là phần lớn của lợi ích so với SAT không gộp.
- Phần riêng của #0057 là chỉ xử lý vùng còn bất định, và vùng đó nhỏ (trung vị 1–19 latch trên 30–640).
- Bộ nhớ đỉnh dưới 160 MB (đo cho cả tiến trình, không tách theo solver).

**Ablation hậu nghiệm** (Codex lượt 4 yêu cầu; seed c57-a, 6 ca mỗi cỡ, đổi thứ tự gọi giữa các ca; `post/ablation_*.jsonl`):

| Lưới | ve57 | lan truyền + SAT | chỉ lan truyền | SAT #0056 |
|---|---|---|---|---|
| số latch 10 / 160 / 640 | 0,23 / 5,5 / 54 | 0,29 / 5,9 / 57 | 0,20 / 5,0 / 54 | 0,9 / 31 / 297 |
| trễ 1 / 16 / 64 | 0,39 / 2,4 / 21,6 | 0,40 / 2,6 / 22,5 | 0,34 / 2,0 / 19,4 | 2,5 / 6,5 / 29,5 |
| hội tụ 1 / 32 | 1,7 / 0,8 | 1,6 / 0,9 | 1,3 / 0,7 | 7,5 / 6,3 |

- Lan truyền + SAT ≈ ve57: phần nhanh là thu gọn về vùng còn bất định, không phải khử biến.
- Bỏ hẳn suy luận chung (chỉ lan truyền) thì mất 3 quyết định trên 120 instance.

**Kiểm thêm sau khóa (Codex lượt 3 chỉ ra bộ sinh không tạo đọc trùng).** Cho phép hai đối số cùng đọc một biến:
- ve57 trùng oracle ở 19.319/19.319 ca;
- **bộ giải SAT #0056 lệch ở 80 ca**: nó dùng chung một nút cho hai lần đọc cùng một level, nên chứng nhận thừa. Chẩn đoán trên 4.000 ca: 19 latch bị chứng nhận thừa, 1 sai so với sự thật.

Đây là lỗi an toàn tiềm ẩn của #0056. Nó không ảnh hưởng các số đã khóa (bộ sinh #0056 không tạo đọc trùng); tệp đã khóa không được sửa.

**Kiểm định lý bằng máy:**

| Định lý | Seed | Kết quả |
|---|---|---|
| T2, gadget copy/NOT/AND/OR | xác nhận | 2.234 ca, 524 UNSAT, 0 sai |
| T2, gadget OR/XOR của Codex | chạy sau khóa | 714 ca, 0 sai |
| T4, hàm đơn điệu | xác nhận | 0 sai trên 1,02 triệu latch |
| T4, bảng không đơn điệu | xác nhận | 3.263 sai trên 436 nghìn latch |
| T5 | xác nhận | 36.399/36.399 latch chính xác |

## 11. Ablation and failure analysis
- **Bỏ khử, chỉ lan truyền:** an toàn, nhưng mất 0–0,1% quyết định có chứng nhận trên decide, và 0,03% trên bộ sinh rộng. Đây là kết quả bất lợi chính. Nguyên nhân: bộ sinh hiếm khi tạo hội tụ đường với hàm không đơn điệu (T4, T6), và cluster chỉ có độ sâu 1 (T5).
- **Bỏ SAT dự phòng:** họ ca khó vượt 20 s từ 10 biến. Nguyên nhân: độ rộng của 3-SAT ngẫu nhiên tăng tuyến tính, nên khử biến về bản chất là hàm mũ. Đã sửa bằng giao thành phần cho SAT khi chi phí dự đoán vượt ngân sách.
- **Phiên bản đầu thất bại thế nào:** khử từng đích lặp lại công việc, nên họ ca khó chậm tới 800 ms dù đã có SAT dự phòng. Sửa: chia thành phần, một CNF cho mỗi thành phần, gọi SAT gia tăng. Hai lần sửa đều chỉ đổi thời gian; kết quả được kiểm lại trùng SAT.
- **Vẫn thua SAT trên họ ca khó** (2–16 lần): chi phí dựng nhân tử trong Python, và ở 4 biến ngân sách cho phép khử dù SAT nhanh hơn. Đây là giới hạn của bản cài, không phải của bảo đảm.
- **Ngoài giả định:** trễ vượt cận gây 1 sai; θ chưa biết làm hỏng T5 (71 latch).
- **Một lợi ích của việc viết lại độc lập:** khi kiểm L1 với đọc trùng, cài đặt mới làm lộ một lỗi an toàn của SAT #0056 mà bộ vét cạn xác nhận.

## 12. Comparison with strongest alternatives
| | Đúng | Bảo đảm | Thời gian (bộ sinh) | Thời gian (ca khó) |
|---|---|---|---|---|
| Luật cửa sổ / lan truyền | an toàn; chính xác khi θ biết và độ sâu 1 | đa thức | nhanh nhất | nhanh, nhưng từ chối thừa |
| SAT #0056 | chính xác | không có cận | chậm hơn 1,4–9 lần | nhanh nhất |
| ve57 | chính xác | đa thức trên rừng, độ rộng bị chặn, hoặc đơn điệu | nhanh | chậm hơn SAT |
| Lan truyền + SAT (hậu nghiệm) | chính xác | không có cận cho phần SAT | nhanh ngang ve57 | chưa đo |
| Đọc mọi latch (cluster) | chính xác khi đọc quyết định được | — | — | tốn mọi lượt đọc |
| Chờ lắng / trễ cố định / chạy lại | sai (bảng #0056) | — | — | — |

Original, Unified #0053 và Robust #0054 không xác định trên instance có vị trí đọc ẩn; #0054 tương ứng `immediate54` của #0056 (49 sai, giữ nguyên).

## 13. Practical applicability
Danh mục Kubernetes (chỉ đọc tài liệu, không chạy thử):

| Trường hợp | Loại | Đọc lại có đủ? | Cấu trúc | Nguồn |
|---|---|---|---|---|
| Biến môi trường từ ConfigMap/Secret | latch, copy | có (T10b) | độ sâu 1 ⇒ T5, T8 | [kubernetes.io](https://kubernetes.io/docs/tutorials/configuration/updating-configuration-via-a-configmap); cluster #0056 |
| ConfigMap gắn bằng `subPath` | latch, copy | có | độ sâu 1 | [Secrets Store CSI known limitations](https://secrets-store-csi-driver.sigs.k8s.io/known-limitations) |
| Quyết định lập lịch (`nodeName`), topology spread | latch, hàm nhiều-về-một của nhãn, taint, tài nguyên, pod khác | **không** (T10): nhìn `nodeName` không biết scheduler đã đọc phiên bản nào | pod sau đọc tài nguyên do pod trước chiếm ⇒ latch đọc latch, argmax không đơn điệu ⇒ có thể rơi vào lớp khó | [descheduler](https://sigs.k8s.io/descheduler): "decisions are influenced by its view … at that point of time"; [AWS](https://aws.amazon.com/blogs/containers/fix-pod-distribution-drift-in-amazon-eks-with-the-kubernetes-descheduler/) |
| PVC từ `volumeClaimTemplates` | hậu quả bền | có | độ sâu 1 | [kubernetes.io blog 1.27](https://kubernetes.io/blog/2023/05/04/kubernetes-1-27-statefulset-pvc-auto-deletion-beta/) |
| Khởi động lại một consumer | hành động | — | đọc lại *mọi* đầu vào, kể cả cập nhật hợp lệ sau đó ⇒ lệch đích phản thực (`rerun_touched` của #0056 sai 782) | mô phỏng #0056 |
| Write còn bay từ cache cũ | thực thi | — | T15 | Sieve (OSDI 2022) |

Cấu trúc mà T3/T4 khai thác có khả năng xuất hiện ở lập lịch, nhưng **chưa có bằng chứng đo**. Trường hợp đã đo (biến môi trường) chỉ cần luật cửa sổ.

## 14. Generalization and limitations
- Không cần Kubernetes: mô hình là hệ ghi-đọc với vị trí đọc ẩn bị chặn và cơ chế đã khai báo.
- L1 cần mọi giá trị factual có trong log. Thiếu thì phải quan sát (T8) hoặc chịu tương quan.
- R(δ,Λ) là xấp xỉ trên. Level chạy theo trigger, và latch bị can thiệp làm đổi lịch, nằm ngoài lớp.
- Chính sách quan sát khi có phụ thuộc: chưa giải. OPT tổng quát: chỉ có cận trên Σ₂P.
- Thời gian đo trên Python; không suy ra hiệu năng của bản cài tối ưu.
- Chưa nối runtime STRATUS; chưa có workload thật thuộc lớp khó.

## 15. Independent review
| Lượt | Nội dung | Điểm chính | Xử lý |
|---|---|---|---|
| 1 · giải độc lập (chưa xem thiết kế của Claude) | độ phức tạp, độ khó, lớp dễ, ngữ nghĩa | cùng ranh giới δ=1, một write agent, arity 2; gadget {OR,XOR} từ FAM; bảng độ phức tạp; phản ví dụ level theo trigger; lan truyền + bucket elimination là kỹ thuật chuẩn | gadget kiểm lại 714/714; bảng và phản ví dụ đưa vào THEORY57 |
| 2 · lý thuyết | L1, T2–T8, bảng, tính mới | L1 phải gộp (p,q) và nêu init của level; phản ví dụ T4 của Claude sai; T3 giữ tập đầu ra chứ không giữ tập thế giới; chỉ ghi "thuộc" FP^NP / Σ₂P; coNP không mới; T4 gần Campion và cộng sự POPL 2024 | sửa hết; số liệu không đổi |
| 3 · cài đặt | tiền xử lý dùng chung, lỗ kiểm thử, công bằng đo | không dùng chung tiền xử lý; bộ sinh không tạo đọc trùng; oracle không xử lý latch chưa chạy; đo end-to-end nhưng khác mã hóa; ve57 luôn chạy trước | kiểm đọc trùng → phát hiện lỗi #0056; ghi giới hạn đo |
| 4 · phản biện A* | cố bác bỏ đóng góp | 2/6 reject. SAT/CSP thay được phần suy luận; thiếu baseline SAT có cùng bước lan truyền; "δ=0 đa thức" chỉ đúng khi θ biết; cận T3 thiếu hệ số theo số đích; T4 cần đối chiếu Campion và cộng sự; không có workload thật thuộc lớp khó; Python, 6 ca mỗi cỡ | chạy ablation (xác nhận lợi thế đến từ lan truyền); sửa hai claim; giữ nguyên các giới hạn |

## 16. Core Methodological Contribution
- **Học được từ ablation:** trên mọi dữ liệu hiện có, phần có giá trị thực tế là thu gọn về vùng còn bất định nhờ L1; khử biến chỉ là một backend có bảo đảm.
- **Học được gì:** độ khó của phục hồi dưới vị trí đọc ẩn là độ khó của tương quan giữa các lựa chọn đọc, không phải của số lịch. Cần đồng thời trễ, hội tụ đường và hàm không đơn điệu.
- **Hạn chế kiến trúc được xử lý:** #0056 giải mọi ca bằng SAT trên toàn bộ log, không có cận và không biết khi nào luật đơn giản là đủ.
- **Cơ chế phát triển:** L1, chuyển bài toán sang CSP trên DAG read-from; giải theo vùng còn bất định; T4 cho lớp đơn điệu.
- **Khác công trình gần nhất:** bucket elimination, certainty coNP trên Codd tables/repair, và tính chính xác của phân tích đơn điệu đã có. Phần riêng: nhận ra bài toán phục hồi thuộc dạng đó (L1), hiện thực hóa độ khó rất chặt (T2), áp T4 cho mạch phản thực với lựa chọn đọc, và ánh xạ ra quyết định (T5, T8).
- **Khoa học hay engineering:** lý thuyết là chính. Thuật toán là tổ hợp kỹ thuật chuẩn.

## 17. A*-level scientific assessment
**Đánh giá của tôi: chưa đạt A*.** Tôi đồng ý với điểm reject của reviewer mô phỏng ở hiện trạng.

Lý do:
1. Không có thuật toán mới vượt solver nền.
2. Hai kết quả lý thuyết chính có tiền lệ gần (certainty coNP; tính chính xác của phân tích đơn điệu).
3. Chưa có workload thật thuộc lớp mà lý thuyết nhắm tới.

Phần đứng vững: L1, T2 ở mức rất chặt, T5/T8 giải thích kết quả cluster, và quy trình kiểm chứng độc lập (đã bắt được một lỗi an toàn của #0056).

**Trả lời trực tiếp**
- **Bỏ Kubernetes và STRATUS còn gì?** Mô hình hệ ghi-đọc với vị trí đọc ẩn; L1 (thế giới phân rã theo write khi factual có đủ); T2; T4; bảng độ phức tạp. Không có thuật toán tổng quát mới ngoài cách dựng CSP.
- **Thay solver bằng SAT có sẵn còn gì?** Ablation cho thấy chính là "lan truyền + SAT" và nó nhanh ngang. Còn lại: L1 làm cho lan truyền đúng và cho phép thu gọn về vùng còn bất định; các điều kiện khi nào lan truyền đã chính xác (T4, T5); T2 cho biết không thể tránh SAT trong trường hợp tổng quát.
- **Baseline đơn giản cùng accuracy thì có lợi thế gì?** Luật cửa sổ trùng ta ở θ biết và độ sâu 1 (T5): ở đó lợi thế duy nhất là *biết* nó chính xác. Khi θ chưa biết, luật cục bộ kém hơn (#0056: 239 so với 611 sửa đúng). Về độ phức tạp: bảo đảm đa thức trên rừng, độ rộng bị chặn hoặc đơn điệu, còn SAT không có cận.
- **Kết quả kỹ thuật đủ mạnh cho đóng góp chính:** ứng viên tốt nhất là cặp T2 + T4 thành một **dichotomy-kiểu**: khi θ đã biết, bài toán khó khi và chỉ khi có đồng thời hội tụ đường và hàm không đơn điệu. Hiện chưa phải "khi và chỉ khi": chưa chứng minh mọi lớp không đơn điệu có hội tụ đường đều khó, chưa có lớp unate tổng quát, và phải phân biệt với Campion và cộng sự. Nếu chứng minh được dichotomy theo họ hàm (giống Schaefer cho CSP), đó là một đóng góp lý thuyết thực chất.
- **Phản biện mạnh nhất:** "đây là certainty trên mô hình thế giới dạng tích; độ khó đã biết; thuật toán là SAT cộng lan truyền; không có workload thật thuộc lớp khó".

## Vòng tiếp theo đề xuất
**Câu hỏi:** khi θ đã biết, có dichotomy theo họ hàm không: lớp hàm nào cho bài toán đa thức trên mọi DAG, lớp nào coNP-đầy đủ? T2 và T4 là hai đầu mút đã có.

1. Đọc kỹ chứng minh của Campion và cộng sự (POPL 2024) và các dichotomy CSP (Schaefer; dichotomy có điều kiện cho certain answers) để biết phần nào đã có.
2. Thử chứng minh: mọi tập hàm đóng dưới hợp thành mà không unate-nhất-quán thì khó.
3. Kiểm offline trên mô hình lập lịch (latch đọc latch qua tài nguyên bị chiếm) để biết cấu trúc khó có xuất hiện không.

Hướng song song do Codex đề xuất: log thiếu giá trị factual (L1 mất tính tích). Đây là trường hợp của biến môi trường thật.

**Tái lập** (từ `K`): `sha256sum -c lock57b.sha256`; `exp57.py decide c57-0 40`; `check57.py k57-0 50`; `theory57.py mono y57-0 50`; `exp57.py scale c57-a 3 horizon`. `posthoc_dup.py`, `posthoc_ablation.py`, `gadget_codex.py` là hậu nghiệm.
