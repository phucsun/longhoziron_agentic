# #0057 — Ngữ nghĩa, độ phức tạp, thuật toán

Ký hiệu như [async56/THEORY.md](../async56/THEORY.md). Log có thứ tự `e_1..e_T`. Write `j` của cơ chế `m` đọc mỗi biến `r` ở vị trí ẩn `ρ_j(r) ∈ W_j(r)`. Mọi giá trị factual có trong log, trừ khi nói khác. `D` là miền, `a` là arity, `θ_m ∈ Θ_m` dùng chung cho mọi write của `m`.

## 1. Ngữ nghĩa phản thực

Can thiệp `do(bỏ A)`, với `A` là tập write của agent. Lớp lịch **R(δ, Λ)** gồm:

| Loại sự kiện | Trong phản thực |
|---|---|
| Write của agent | biến mất |
| Write ngoại sinh (giá trị, thời điểm) | giữ nguyên: ngoại sinh, không phản ứng với can thiệp |
| Latch: thời điểm ghi, vị trí đọc `ρ_j` | giữ nguyên *vị trí*: thời điểm là ngoại sinh. **Không** giữ số phiên bản |
| Latch: giá trị | tính lại: `y'_j = f_m(θ_m, s'[ρ_j(r)](r))` |
| Latch chỉ chạy vì một write của agent (`trig`) | biến mất, giá trị phản thực bằng 0 |
| Level: giá trị mỗi lần một latch đọc nó | tính lại theo lịch riêng: bất kỳ `f(θ, s'[q](·))` với `q ∈ [p−Λ−δ, p]`, độc lập từng lần đọc |
| Level: các write | có thể biến mất (no-op trong phản thực) hoặc phát sinh mới (no-op ở factual) |
| Write còn bay lúc phục hồi | không thuộc phản thực; là rủi ro thực thi (mục 6) |

**Bốn thuộc tính, tách riêng:**
1. *Suy luận đúng:* tập đầu ra chứa `y'` thật.
2. *Tồn tại hành động:* có hành động đúng trong mọi thế giới.
3. *Thực thi đúng:* hành động được ghi mà không bị đè.
4. *Ổn định:* trạng thái sau khi lắng vẫn là trạng thái đích.

Thuộc tính 1 không kéo theo 3; 3 không kéo theo 4.

**Phản ví dụ cho từng giả định** (một phần do Codex lượt 1):
- *Giữ phiên bản thay vì vị trí:* x: 0 → agent 1 → ext 1; latch đọc phiên bản "1 của agent". Phiên bản đó không tồn tại trong phản thực.
- *Lịch level không đổi:* level chỉ chạy khi có write vào x. Bỏ write của agent thì nó không chạy (Codex). R(δ,Λ) giả định level chạy định kỳ (cận Λ), không theo trigger. Level chạy theo trigger nằm ngoài lớp; latch theo trigger được xử lý bằng `trig`.
- *Lịch phản thực bằng lịch factual:* #0056: 33 quyết định sai.
- *Ổn định ⇒ đúng:* latch chép x=1; nguồn được sửa về 0; hệ ổn định mãi với latch = 1 (Codex).
- *Write còn bay:* T15 của #0056 (drain nón nhân quả).

## 2. Bổ đề độc lập thời gian (L1)

**L1.** Trong R(δ,Λ), khi mọi giá trị factual có trong log, tập thế giới là
`Ω = ⋃_{θ ∈ ∏_m Θ*_m} ∏_j C̃_j(θ)`, trong đó:
- `Θ*_m = {θ : init của mọi level thuộc m khớp, và mọi write của m, latch lẫn level, có ít nhất một lớp đọc khớp}`. Tập này tách được theo cơ chế.
- `C̃_j(θ)` là lựa chọn *cục bộ* của write `j`: với mỗi đối số, một vị trí `p`; nếu đối số là level, thêm các thời điểm `q ∈ [p−Λ−δ, p]` của chính lần đọc đó. Bộ lựa chọn phải khớp `y_j`.
- `q` phụ thuộc `p` (Codex lượt 2), nên phải gộp `(p, q)` vào cùng một lựa chọn cục bộ, không tách thành một thừa số riêng.

*Chứng minh.* Ràng buộc factual của `j` chỉ chứa `θ_{m(j)}` và vị trí của `j`: mọi giá trị nó đọc đều có trong log. Giá trị phản thực là hàm tất định của các lựa chọn. Lựa chọn `q` của mỗi lần đọc level độc lập với mọi lần đọc khác khi đã biết `p` và θ, theo định nghĩa của R. Điều này đúng cả khi hai đối số của cùng một write đọc cùng một level. ∎

*Lỗi tiềm ẩn ở #0056 (tìm thấy khi kiểm điều này).* `solve56.py` dùng chung một nút cho hai đối số cùng đọc một level, nên buộc hai lần đọc thấy cùng giá trị. Kết quả là nó chứng nhận thừa. Trên các ca có đọc trùng: 19 latch bị chứng nhận thừa, 1 sai so với sự thật; ve57 trùng oracle ở cả 19.319 ca. Bộ sinh của #0056 không tạo đọc trùng, nên các số đã khóa của #0056 không đổi. Tệp đã khóa không được sửa.

*Hệ quả.* Kiểm tra có tồn tại thế giới là đa thức: thử từng θ của từng cơ chế. Số lớp ≤ (số phiên bản trong cửa sổ + 1)^a, không phụ thuộc độ dài trễ hay độ dài log.

*Bỏ giả định "factual có đủ".* Nếu `y_k` không có trong log (biến môi trường của pod), lựa chọn của `k` quyết định giá trị factual mà write sau đó đọc. Ràng buộc factual của write sau đó gắn hai lựa chọn với nhau, nên tích bị phá. Quan sát `y_k` khôi phục lại tích.

*Liên hệ.* Cấu trúc "mỗi khối chọn một phương án, các khối độc lập" chính là mô hình repair dưới khóa chính trong consistent query answering, và mô hình OR-object. Bài toán "giá trị phản thực duy nhất" là câu hỏi *certainty* trên mô hình đó. Điểm khác: ở đó truy vấn cố định (độ phức tạp theo dữ liệu); ở đây mạch phản thực là một phần của đầu vào.

## 3. Độ phức tạp các bài toán quyết định

Đầu vào: log, cửa sổ, hàm cho bằng bảng `D^a` (hoặc mạch đánh giá đa thức), `Θ_m` liệt kê.

| Bài toán | Độ phức tạp | Ghi chú |
|---|---|---|
| POSSIBLE(j, v): có thế giới nào cho `y'_j = v` | NP-đầy đủ | chứng cứ: một thế giới |
| VERIFY(j, a): hành động `a` đúng trong mọi thế giới | coNP-đầy đủ | T2 với a = "giữ 0" |
| IDENTIFY(j): `y'_j` duy nhất | coNP-đầy đủ | không có thế giới thì L1 phát hiện trong thời gian đa thức, nên không cần lớp DP. Quy ước: log không có thế giới nào ⇒ báo log mâu thuẫn, không hành động (tránh VERIFY đúng một cách rỗng) |
| EXISTS-SAFE với hành động {giữ, ghi lại tùy ý} | = IDENTIFY | |
| EXISTS-SAFE với tập hành động hữu hạn `A_j` | coNP-đầy đủ | hợp của \|A_j\| câu hỏi VERIFY |
| OPT, không thích nghi, chi phí cộng được, hành động độc lập | thuộc FP^NP (n·\|A\| lần gọi coNP); cận dưới chưa chứng minh | chọn hành động rẻ nhất đã chứng nhận cho từng latch |
| OPT với vị từ an toàn tổng quát | bản ngưỡng thuộc Σ₂P; bản hàm thuộc FP^Σ₂P | tính đầy đủ chưa chứng minh |
| Chính sách thích nghi, latch độc lập (T8) | đa thức sau khi có tập | |
| Chính sách thích nghi tổng quát | mở trong mô hình tĩnh này | mô hình trò chơi quan sát một phần là PSPACE-đầy đủ (Codex dẫn Chatterjee và cộng sự); chưa chứng minh áp dụng được |

**T2 (độ khó chặt).** IDENTIFY và VERIFY là coNP-đầy đủ ngay cả khi:
- δ = 1, `D = 2`, đúng một write của agent;
- không có level, lịch cố định, θ đã biết, arity ≤ 2;
- hàm lấy từ {copy, NOT, AND, OR}, hoặc chỉ {OR, XOR} (hai cấu hình của `max`, `match` trong FAM; gadget của Codex).

*Chứng minh (gadget copy/NOT/AND/OR).*
- s0 = 1; agent ghi 0 ở slot 1. Từ đó s0 có factual 0, phản thực 1.
- Với mỗi i: `q_i` = copy(s0) ở slot `a`, nên factual 0, phản thực 1 chắc chắn. `r_i` = copy(q_i) ở slot `a+1`, cửa sổ {a−1, a}: đọc trước khi `q_i` ghi cho (0, 0); đọc sau cho (0, 1). Factual luôn 0, nên log không loại vị trí nào và `r'_i ∈ {0,1}` tự do. Các `r_i` độc lập theo L1.
- Các cổng cách nhau 3 slot, nên mọi vị trí trong cửa sổ đều sau khi cổng cha đã ghi: không có lựa chọn.
- Cổng tính `w = r_0 ∧ φ(r_1..r_n)`. Khi đó `w' = 0` luôn đạt được (r'_0 = 0); `w' = 1` đạt được ⇔ φ thỏa được.
- Vậy IDENTIFY(w) ⇔ φ không thỏa được, và VERIFY(w, giữ 0) cũng vậy.
- Thuộc coNP: chứng cứ là hai thế giới, mỗi thế giới là một lớp cho mỗi lần đọc và θ, kích thước đa thức. ∎

Gadget {OR, XOR}: [gadget_codex.py](gadget_codex.py).
*Kiểm bằng máy:* 2.234 ca gadget copy/NOT/AND/OR (seed xác nhận) và 714 ca gadget OR/XOR (sau khóa). Cả hai bộ giải đều 0 sai.

*Ranh giới* (chỉ khi θ đã biết; khi θ chưa biết thì vẫn khó ngay cả với δ = 0, theo T2 của #0054). Mỗi điều kiện sau làm bài toán đa thức:
- δ = 0: không còn bất định thời gian;
- không latch nào đọc latch theo hai đường (T3, w = 1);
- mọi hàm đơn điệu (T4).

Vậy độ khó cần đồng thời ba thứ: trễ ≥ 1, hội tụ đường, và hàm không đơn điệu. Không cần miền lớn, trễ lớn hay nhiều write của agent.

*So với #0056 T12.* T12 dùng δ = n+3 và miền 3. T2 hạ xuống δ = 1, miền 2. Codex lượt 1 cũng chỉ ra chứng minh T12 thiếu một gadget hiện thực hóa các lựa chọn độc lập; L1 cung cấp phần đó.

## 4. Thuật toán và các lớp dễ

**T3 (chính xác theo cấu trúc; giữ tập đầu ra, không giữ tập thế giới).** Gọi `U` = các latch mà lan truyền tập chưa chứng nhận, `G_U` = đồ thị nguyên thủy của các nhân tử `R_j` (j ∈ U), gồm biến latch còn bất định và các `θ_m` có |Θ*_m| > 1. Với `w*` là độ rộng cảm sinh của `G_U` theo thứ tự khử, CERTIFY tính đúng tập phản thực trong thời gian:
- `O(Σ_j |C_j|·∏|Θ*|·D^a)` cho lan truyền;
- cộng `O(|U| · d^{w*+1})` cho khử *một* đích, với `d = max(D, |Θ*_m|)`. Bản cài khử riêng nón của từng đích nên tốn tới `O(|U|² · d^{w*+1})`; truyền thông điệp trên cây kết nối sẽ cho mọi đích trong `O(|U| · d^{w*+1})`, nhưng chưa cài.

*Chứng minh.* L1 biến Ω thành nghiệm của một CSP mà nhân tử là `R_j(y'_j, θ, cha)`. Chiếu trên `y'_j` là tập cần tìm. Bucket elimination chính xác cho phép chiếu với chi phí như trên (Dechter 1999). Lan truyền tập là cận trên đúng; một nút có tập một phần tử (tính qua mọi θ chấp nhận được) bằng hằng đó trong mọi thế giới. Thay bằng hằng giữ nguyên *tập đầu ra phản thực* (phép chiếu), dù có thể xóa các nhân chứng chỉ khác nhau về vị trí đọc (Codex). Chi phí đầy đủ còn có số nhân tử và chi phí dựng bảng, với kích thước bảng ∏|Θ*| trên các θ trong scope của nhân tử. Lan truyền cũng nhân |Θ*| của cơ chế trong scope, nên có thể mũ theo số cơ chế mà một latch phụ thuộc. ∎

*Phần kế thừa:* bucket elimination. *Phần riêng:* đồ thị cần khử là DAG read-from cộng θ, không phải lịch; và chỉ phần còn bất định sau lan truyền.

**T4 (đơn điệu, mọi DAG).** Giả sử θ đã biết (khi θ chưa biết: tính cho từng gán θ toàn cục rồi hợp lại, vì cực trị riêng từng nút có thể không đồng thời đạt được qua các θ khác nhau), `D` có thứ tự toàn phần, mọi hàm (kể cả level) đơn điệu không giảm theo từng đối số. Tính theo thứ tự slot:
- `hi_j = max_{c ∈ C_j} f(c, hi)`
- `lo_j = min_{c ∈ C_j} f(c, lo)`

trong đó đối số là hằng, hoặc `hi/lo` của latch cha, hoặc max/min của tập level. Khi đó `hi_j = max Ω(y'_j)` và `lo_j = min Ω(y'_j)`, nên `y'_j` duy nhất ⇔ `lo_j = hi_j`. Thời gian `O(Σ_j |C_j| a)`, không phụ thuộc độ rộng cây.

*Chứng minh.*
- (≤) Với mọi thế giới, quy nạp theo slot: mỗi đầu vào ≤ hi của nó, và f đơn điệu.
- (đạt được) Dựng thế giới W*: mỗi latch chọn lớp đạt max khi các cha ở hi. Quy nạp: mọi latch trong W* đều bằng hi *đồng thời*, nên một thế giới toàn cục đạt mọi max cùng lúc. Tương tự cho min. ∎

*Hệ quả (unate có dấu nhất quán).* Nếu mỗi hàm đơn điệu hoặc nghịch biến theo từng đối số, và có phép gán dấu σ cho các latch sao cho mọi cạnh q→j có dấu σ(q)σ(j), thì đổi biến đưa về T4.

*Phản ví dụ khi bỏ đơn điệu* (bản đầu sai; Codex sửa). `q1`, `q2` là hai latch tự do độc lập trong {0,1}; `g = XOR(q1, q2)`. Lượt lo cho XOR(0,0)=0, lượt hi cho XOR(1,1)=0, nên kết luận "duy nhất 0", nhưng thế giới (0,1) cho 1. Kiểm bằng máy:
- hàm đơn điệu: 0 sai trên 1,02 triệu latch;
- bảng không đơn điệu: 3.263 sai trên 436 nghìn latch.

*Ý nghĩa.* Đơn điệu là một đảo dễ *không* nằm trong lớp treewidth bị chặn.

**T5 (tương đương với luật cửa sổ).** θ đã biết, không latch nào đọc latch (độ sâu 1): lan truyền tập chính xác, và CERTIFY trùng luật cửa sổ "giữ nếu mọi vị trí cho giá trị cũ, sửa nếu mọi vị trí cho cùng một giá trị khác, không thì mơ hồ". Đây là lý do `window_then_look` của #0056 không thua bộ giải nào trên cluster.
*Kiểm:* 36.399/36.399 latch chính xác. θ chưa biết, cùng độ sâu: 71 latch không chính xác, 5 latch đổi kết luận.

**T6 (tách biệt).**
- (a) Chia sẻ θ ⊋ θ riêng từng write: #0056 sửa 611 so với 239.
- (b) Khử ⊋ lan truyền: `g = XOR(q, q)` đọc cùng latch `q` (tự do) hai lần sau khi `q` đã ghi. Lan truyền lấy tích {0,1}×{0,1} nên cho {0,1}; mọi thế giới cho 0. Tần suất trên bộ sinh #0056: 0,03% latch đổi kết luận; trên tập decide xác nhận, 0–0,1% quyết định có chứng nhận đến từ bước khử.

**T7 (đúng và đủ).** Hai lần gọi SAT đủ cho câu hỏi "duy nhất?"; muốn có cả tập thì phải gọi lặp. CERTIFY trả `a` ⇔ mọi thế giới trong R(δ,Λ) cho `y'_j = a`. Khi khử vượt ngân sách, SAT trên vùng còn bất định cho cùng tập. Ngân sách chỉ đổi thời gian, không đổi kết quả.

**T8 (chính sách quan sát, latch độc lập).**
- *Giả định:* θ đã biết, độ sâu 1, một số latch có giá trị factual không trong log nhưng đọc được với chi phí `c_o`. Hành động: giữ (0), khởi động lại (`c_r`, cho giá trị tính lại từ nguồn đã sửa), ghi lại nếu được phép.
- *Kết quả:* tập thế giới là tích theo latch, quan sát latch k chỉ lọc khối k. Với chi phí cộng được và không có ngân sách chung, chính sách tối ưu theo trường hợp xấu nhất tách theo từng latch và tính được trong `O(Σ_k |C_k|)`. Theo kỳ vọng thì cũng vậy, nhưng chỉ khi có một phân phối dạng tích trên các lựa chọn; mô hình không tự cung cấp phân phối này.
- Với mỗi latch k: hoặc dùng hành động đã chứng nhận, hoặc (nếu quan sát quyết định được, theo T10b của #0056) quan sát rồi hành động.
- `window_then_look` là chính sách này khi khởi động lại thừa bị coi là không chấp nhận được.
- *Bỏ độc lập:* quan sát latch cha có thể giải quyết nhiều latch con, nên tối ưu không còn tách được. Độ phức tạp: chưa chứng minh.

## 5. Pseudocode
```text
CERTIFY(log, cửa sổ, Θ, Λ, B):
 1 với mỗi write j: C_j ← các bộ lớp (giá trị factual, đặc tả phản thực) trong cửa sổ      # L1
 2 Θ*_m ← θ khớp mọi write của m; Θ*_m = ∅ ⇒ không có thế giới
 3 S_j ← lan truyền tập theo thứ tự slot (cận trên đúng)                                    # T3, T5
 4 |S_j| = 1 ⇒ chứng nhận, thay bằng hằng
 5 U ← {j : |S_j| > 1}; R_j ← nhân tử trên (y'_j, θ còn mơ hồ, cha thuộc U)
 6 với mỗi thành phần liên thông H của U:
       nếu chi phí khử dự đoán ≤ B: khử bucket trên nón của từng đích                       # T3
       ngược lại: một CNF cho H, hai lần gọi SAT gia tăng cho mỗi đích                       # T7
 7 trả giá trị duy nhất hoặc "không chắc"
 (θ biết, mọi hàm đơn điệu: thay 3–6 bằng hai lượt lo/hi)                                   # T4
```

## 6. Thực thi và ổn định
T15 của #0056 (drain hoặc fence toàn bộ write còn bay trong nón bị nhiễm, sửa theo thứ tự topo) và T9 (khi nào chờ là đủ) giữ nguyên. #0057 không thêm kết quả về thực thi.

## 7. Liên hệ và tính mới (sau Codex lượt 2)
- Certain fact trên Codd table đã là coNP-đầy đủ (Abiteboul–Kanellakis–Grahne 1991); CQA dưới repair cũng có lớp coNP-đầy đủ. Vì vậy **độ khó coNP tự nó không mới**. Phần còn lại là hiện thực hóa rất chặt: trễ 1, một can thiệp, hai cổng có sẵn trong FAM.
- T4 gần với kết quả về độ chính xác của abstract interpretation cho chương trình đơn điệu trên miền interval (Campion và cộng sự, POPL 2024). Chưa đọc để xác định bài đó có bao trùm ngữ nghĩa lựa chọn lớp ở đây hay không.
- T3 là bucket elimination; phần đặc thù là cách dựng CSP (L1).
- T8 là tính tách của tối ưu trên tích, không mới.
