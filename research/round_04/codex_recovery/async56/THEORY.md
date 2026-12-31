# #0056 — Formulation, thuật toán, định lý

## 1. Mô hình
Log cho thứ tự write e_1..e_T và giá trị từng write. `s[p]` là trạng thái factual sau vị trí p, `s'[p]` là trạng thái phản thực khi bỏ write của agent. Write j của cơ chế m đọc mỗi biến r ở một vị trí riêng:

    y_j = f_m(θ_m, (s[ρ_j(r)](r))_r),    lo_j(r) ≤ ρ_j(r) ≤ hi_j(r)

Cửa sổ [lo,hi] đến từ happens-before (binding → đọc → Running), CAS (tự đọc của object bị ghim tại phiên bản trước), hoặc cận trễ δ. Cửa sổ là giả định phải kiểm được; nếu không có thì lo = 0.

Bốn loại bất định, mỗi loại một nhóm biến:
| Loại | Biến | Dùng chung? | Thu hẹp bằng |
|---|---|---|---|
| Cơ chế | θ_m | mọi write của cùng cơ chế | mọi write trong log |
| Thời gian | ρ_j(r) | không; riêng từng lần đọc | nonce, CAS, HB, log của write j |
| Nguồn gốc (provenance) | write nào sinh giá trị này (κ của #0054) | riêng từng write | managedFields, audit |
| Ngoại sinh | write ext, thời điểm kích hoạt, u | chung hai thế giới | quan sát trực tiếp; nếu không thấy thì ⊥ |

Ba loại writer: **level** (chạy lại mãi, mỗi lần đọc lại từ đầu), **latch** (đọc một lần, giữ kết quả), **literal** (ngoài, giữ nguyên trong phản thực).

**Lịch phản thực.** Giữ *vị trí* đọc của latch: vị trí là thời điểm ngoại sinh. Không giữ *phiên bản*: phiên bản đọc được có thể chính là write bị bỏ. Hai lớp lịch:
- *Cố định*: mọi writer có cùng thời điểm ghi và vị trí đọc ở hai thế giới. Sai khi level controller bỏ write no-op hoặc sinh write mới do giá trị thay đổi.
- *Robust* (mặc định): mỗi lần một latch đọc biến level v tại p có thể thấy bất kỳ f(θ, s'[q](·)) với q ∈ [p−Λ−δ, p], độc lập từng lần đọc. Λ là cận thời gian đồng bộ lại. Đây là xấp xỉ trên: chứa cả vài lịch không thực hiện được.
Ngoài phạm vi cả hai: thời điểm của latch bị đổi bởi chính can thiệp (hàng đợi, tải). Latch chỉ được kích hoạt bởi write của agent cần ngữ nghĩa kích hoạt riêng (`trig`).

## 2. Thuật toán
```
CERTIFY(log, windows, Θ, Λ):
  for mỗi write j theo thứ tự, mỗi biến r nó đọc:
     lớp(j,r) ← gộp mọi p ∈ window theo khóa ( s[p](r), nút phản thực của r tại p )
       nút = hằng (nguồn) | write latch gần nhất | level: tập giá trị nguồn mà nó có thể đã thấy
  biến SAT: one-hot θ_m (dùng chung), one-hot lớp(j,r), one-hot y'_j
  mệnh đề: lớp ∧ θ mâu thuẫn y_j → cấm;  lớp ∧ θ ∧ đầu vào phản thực → y'_j = f(θ, ·)
  for mỗi latch j: lấy một mô hình, giá trị a; hỏi SAT(y'_j ≠ a)
     UNSAT → chứng nhận: a = y_j thì GIỮ, a ≠ y_j thì SỬA thành a
     SAT   → KHÔNG CHẮC: đọc latch nếu một lần đọc phân biệt được (T10b), nếu không thì từ chối
RECOVER: khôi phục nguồn → chờ level đồng bộ → sửa latch đã chứng nhận bằng CAS → chờ lại
```
θ biết trước và không latch nào cấp giá trị theo hai đường: thay SAT bằng lan truyền tập giá trị (T13c).

## 3. Định lý
Ký hiệu W_j(r) là cửa sổ, K(p) = (s[p](r), s'[p](r)).

**T8 (khi nào đọc-ngay-trước hợp lệ).** Giả sử j−1 nằm trong cửa sổ. Nếu với mọi lần đọc (j,r), K(p) hằng trên W_j(r) với mọi thế giới tương thích, thì tập phản thực của mô hình vị trí ẩn bằng tập của mô hình ρ = j−1.
*Chứng minh.* Ràng buộc factual và phương trình phản thực của j chỉ phụ thuộc ρ qua K; K hằng nên thay ρ bất kỳ bằng j−1 không đổi phương trình nào. ∎
*Bỏ giả định.* Nguồn 0, agent ghi 1, ext ghi 1, latch chép 1. Đọc-ngay-trước chứng nhận y'=1. Đọc trước ext một bước cho y'=0. Log hoàn toàn khớp với đọc-ngay-trước, nên không có tín hiệu cảnh báo nào.

**T9 (khi nào chờ là đủ).** Giả sử: (i) mọi biến hạ nguồn của nguồn bị agent ghi là level, f tất định; (ii) đồ thị phụ thuộc không chu trình; (iii) mọi writer còn tiếp tục đọc và mọi lần đọc sau một lúc nào đó thấy phiên bản mới nhất; (iv) nguồn sau khôi phục bằng nguồn phản thực, ngoại sinh hữu hạn và như nhau ở hai thế giới. Khi đó trạng thái cuối bằng trạng thái cuối phản thực, với mọi lịch.
*Chứng minh.* Quy nạp theo thứ tự topo: nguồn bằng nhau theo (iv). Nếu mọi cha đã ổn định ở giá trị chung, theo (iii) lần tính tiếp theo cho f(θ, giá trị chung), và mọi lần sau cũng vậy. ∎
*Hệ quả.* Dưới (i)–(iv), phương pháp ở đây không hơn "khôi phục nguồn rồi chờ".
*Bỏ giả định.* (i) latch: pod giữ env cũ. (ii) a←b, b←a giữ mãi bit cũ dù nguồn đã sửa. (iii) "không có write trong 3 giây" không suy ra mọi controller đã đọc lại; cần im lặng lâu hơn Λ+δ. (iv) autoscaler phản ứng với tải do lỗi gây ra.

**T10 (khi nào chờ mãi vẫn không đủ).** Tồn tại hai thế giới cùng log, cùng f đã biết, cùng trạng thái vật lý ở mọi thời điểm sau đó, nhưng phản thực khác nhau.
*Chứng minh.* Nguồn 2 → ext 0 → agent 1; f(2)=f(1)=A, f(0)=B; latch ghi A. Đọc phiên bản 2 cho y'=A. Đọc phiên bản 1 cho y'=B. Trạng thái giống nhau nên mọi quan sát về sau giống nhau. ∎ Không thuật toán nào chỉ nhận log và trạng thái mà đúng ở cả hai.

**T10b (khi nào một lần nhìn là đủ).** θ biết trước, log không có giá trị của latch, các giá trị phản thực của cha đã xác định. Đọc latch sẽ xác định y' với mọi kết quả đọc khi và chỉ khi không có hai lựa chọn lớp *khả thi* c, c' (còn lại sau mọi bằng chứng khác) với f(c)=f(c') mà f'(c)≠f'(c').
*Chứng minh.* Kết quả đọc y giữ lại đúng các c có f(c)=y; y' duy nhất với mọi y chính là điều kiện nêu trên. ∎ Đặc biệt đủ khi giá trị chép là duy nhất cho từng phiên bản. Đây là lý do `window_then_look` không sai trong thí nghiệm thật.

**T11 (race factual và race phản thực là hai thứ khác nhau).** Nếu với mọi thế giới tương thích, s' của mọi biến latch j đọc hằng trên cửa sổ và bằng cùng một c ở mọi thế giới và f(θ,c) như nhau với mọi θ tương thích, thì y'_j xác định, kể cả khi ρ_j không xác định và cửa sổ factual có race. Ngược lại, cửa sổ factual không có race không suy ra y' xác định.
*Chứng minh.* Chiều thuận: thế c vào phương trình. Chiều ngược: phản ví dụ của T8 với cửa sổ chỉ chứa hai vị trí quanh write ext; factual luôn là 1, phản thực là 0 hoặc 1. ∎
*Ý nghĩa.* Dò race trên log, kể cả dò chính xác, vừa từ chối thừa vừa bỏ sót.

**T12 (vị trí đọc ẩn tự nó đã khó).** Xét log có ít nhất một thế giới tương thích. Quyết định "y'_j duy nhất" là coNP-đầy đủ dù mọi f đã biết, không có level controller, lịch cố định, một write của agent, arity ≤ 2. "Đã biết" nghĩa là θ cố định, hàm cho bằng bảng, ngoại sinh có đủ trong log. Cũng với đầu vào đó, nếu vị trí đọc biết trước thì tính tiến một lượt là xong, thời gian tuyến tính.
*Chứng minh.* Thuộc coNP: hai gán (lớp, y') làm chứng cho hai giá trị khác nhau. Khó: với CNF φ trên n biến, tạo n+1 latch z_0..z_n như ở T10, mã A=0, B=1, đều đọc sau write agent với cửa sổ chứa cả ba phiên bản. Log không ràng buộc chung giữa các latch nên (z'_0..z'_n) nhận mọi bộ bit. Các latch cổng tính w = z_0 ∧ φ(z_1..z_n), mỗi cổng đọc cha tại cửa sổ nằm hẳn sau khi cha được ghi. w'=0 luôn đạt được (z'_0=0), w'=1 đạt được khi và chỉ khi φ thỏa được. Vậy w' duy nhất ⇔ φ không thỏa được. Biết vị trí: tính tiến một lượt. ∎
*Khác #0054.* Ở đó độ khó đến từ cơ chế và nguồn gốc chưa biết; ở đây các thứ đó đều đã biết.

**T13 (gộp lớp và các ca dễ).** (a) Thay vị trí bằng lớp không đổi tập nghiệm; với biến nguồn hoặc latch, số lớp của một cửa sổ ≤ 1 + số write của biến đó trong cửa sổ, không phụ thuộc độ dài cửa sổ. (b) Lịch cố định, không có level: quy tuyến tính theo tổng số lớp-tổ hợp về #0054, mỗi phiên bản là một biến, mỗi tổ hợp phiên bản là một ứng viên nguồn gốc. (c) θ biết trước, ngoại sinh có đủ trong log, và với mọi latch, tập tổ tiên latch của các đối số rời nhau: lan truyền tập giá trị cho đúng tập phản thực, thời gian O(n·K^a·D^a) với a là arity, K số lớp. Bỏ giả định ngoại sinh đầy đủ: u ẩn dùng chung, latch tính u⊕u luôn 0 nhưng tích hai tập {0,1} cho thêm 1 (Codex). Bỏ tính rời nhau: kết quả là tập chứa, chứng nhận vẫn đúng nhưng có thể từ chối thừa. (d) θ chưa biết: chạy (c) cho từng tổ hợp θ, nhân thêm ∏|Θ_m|.
*Chứng minh.* (a) như T8, theo từng lớp. (c) θ biết và mọi giá trị factual có trong log nên log ràng buộc vị trí của từng latch riêng rẽ; các lựa chọn độc lập. Tổ tiên rời nhau nên giá trị phản thực của các đối số độc lập, tập tích là chính xác; quy nạp theo slot. ∎

**T14 (đúng và đủ).** Với lớp lịch đã chọn, CERTIFY trả a ⇔ mọi thế giới tương thích cho y'_j = a. Nếu lịch thật nằm trong lớp thì không commit sai. Đủ chỉ là đủ đối với *lớp lịch*: lớp robust chứa cả lịch không thực hiện được nên có thể từ chối thừa so với hệ thật. Cache đơn điệu không được đưa vào (chỉ làm tập nhỏ hơn): vẫn đúng, có thể thừa từ chối.

**T15 (điều kiện để bản sửa không bị ghi đè).** CAS trên object đích chỉ chặn writer có phiên bản cũ của chính object đó. Nó không chặn trường hợp: writer đọc nguồn x=sai; recovery sửa x, rồi sửa y; writer đọc phiên bản mới của y và CAS thành công với giá trị tính từ x=sai. Với level, lần đồng bộ sau tự chữa. Với latch thì không. Đủ để an toàn: khôi phục nguồn trước, rồi chỉ sửa latch khi mọi *write* (không chỉ lần đọc) còn bay trong nón nhân quả bị nhiễm đã commit hoặc bị hủy (drain), gồm cả write đọc giá trị trung gian tính từ nguồn sai, và sửa theo thứ tự topo; hoặc writer phải kiểm phiên bản/epoch của toàn bộ read-set lúc commit (fence).
*Chứng minh.* Sau drain, mọi write còn lại đọc nguồn sau khi khôi phục và đọc biến trung gian sau khi nó được sửa; quy nạp theo thứ tự topo, giá trị của nó không phụ thuộc write sai. ∎ Codex siết điều kiện này hai lần: từ "đọc xong" thành "ghi xong", rồi từ nguồn trực tiếp thành cả nón. Chưa cài fence. Trong phần live, pod được thay bằng pod mới có cửa sổ nằm hẳn sau khi khôi phục, nên không gặp ca này.

## 4. Kế thừa và khác biệt
| Nền | Lấy gì | Chưa cho cái cần |
|---|---|---|
| Lamport, consistent cut, snapshot | thứ tự một phần, cửa sổ | cắt nhất quán không đủ: một reader đọc nhiều object qua các watch riêng, không phải một cut |
| Predictive race detection (Huang–Meredith–Rosu) | tập lớn nhất các trace khả thi; lớp không dùng chung cơ chế ≈ `window_local` | reads-from đã có trong trace; hỏi race, không hỏi giá trị sau can thiệp |
| Kiểm causal/serializability (Biswas–Enea, Elle) | giá trị duy nhất cho reads-from | kiểm một lịch sử có hợp lệ, không có can thiệp |
| Aire, database recovery | bỏ write xấu rồi dựng lại | chạy lại hoặc đã biết phụ thuộc |
| Anvil (ESR), self-stabilization | T9 | chỉ nói phần hội tụ, không nói latch |
| Sieve | stale read là nguyên nhân lỗi thật | kiểm thử, không phục hồi |
| Partial-order reduction | gộp lịch tương đương | khóa gộp ở đây phải chứa cả giá trị phản thực: hai lịch tương đương ở factual có thể khác ở phản thực |
T8, T9, T13a,b và T14 là áp dụng trực tiếp ý đã có. T10b là tiêu chuẩn tiền ảnh quen thuộc; T12 dùng gadget chuẩn, phần đáng giữ là *chỉ* vị trí đọc ẩn đã đủ gây khó. T11 và khóa gộp hai thế giới là hai ý dùng được để thiết kế. Tính mới của cả nhóm chưa được xác lập.
