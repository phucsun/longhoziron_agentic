# THEORY59 — Bộ giải log thiếu, tham số chặt (#0059, đã tích hợp Codex lượt 1 của #0058)

Kế thừa THEORY58 (A1, Định lý D/H/S). Ký hiệu: CC = choice circuit; C (factual), C' (phản thực) dùng chung chỉ số phương án; obs : O → {0,1}.

## 1. Điều kiện cần và đủ cho L1 (Codex lượt 1, đã kiểm)

Đặt R = {c : ∃ giá trị ẩn u, mọi ràng buộc factual đúng}.

**L1 còn đúng ⇔ R = ∏_j π_j(R)**, nghĩa là R có dạng hình chữ nhật, tương đương với đóng dưới phép ghép chéo.
- Chiều ⇐ là định nghĩa của tích.
- Chiều ⇒: nếu L1 đúng thì R là tích, nên bằng tích các hình chiếu của nó.

Điều kiện k = 0 của #0058 là điều kiện đủ dễ kiểm của tính chất này, không phải điều kiện cần. Ví dụ: một nút ẩn chưa xác định có hai người đọc, nhưng cả hai người đọc không nhạy với giá trị của nó.

## 2. Định lý S′ — tách theo nút ẩn có lựa chọn

**Định nghĩa.**
- F = miền factual sau lan truyền tiến, giao với obs, rồi arc consistency tổng quát (AC) trên CSP factual. Mọi tập đều an toàn.
- Hc = tổ tiên ẩn của O.
- Z = {h ∈ Hc : |F(h)| > 1 và h *có lựa chọn*}, trong đó "có lựa chọn" nghĩa là tồn tại phép gán cha trong ∏F mà hai phương án của h cho giá trị khác nhau.
- k_c = |Z|.

**Định lý S′.** Với mỗi σ ∈ ∏_{h∈Z} F(h):
- mọi h ∈ Hc \ Z được xác định bởi cha theo thứ tự tô-pô;
- Ω_obs ∩ {y|_Z = σ} = ∏_j C̃_j(σ);
- IDENTIFY = ⋃_σ CC_SOLVE(C' cắt theo σ).

Chi phí O(2^{k_c}·(AC + T_CC)), trong đó:
- T_CC đa thức nếu F ⊆ M (lo/hi) hoặc F ⊆ L (Karr), hai điều kiện tách riêng;
- T_CC = 2^{O(w)}·poly trong trường hợp còn lại, với w là treewidth của CC đã cắt (theo đề xuất của Codex).

**Chứng minh.**
1. Nút h ∉ Z thuộc một trong hai loại:
   - |F(h)| = 1: giá trị cố định trên mọi thế giới, vì AC an toàn.
   - h không có lựa chọn: mọi phương án tính cùng một hàm trên ∏F, nên y_h là hàm của cha.
2. Theo quy nạp tô-pô, các giá trị factual trên O ∪ Hc được xác định bởi σ. Cha của nút trong O ∪ Hc đều thuộc O ∪ Hc.
3. Ràng buộc "phương án a cho đúng y_j" chỉ phụ thuộc vào c_j, nên tập thế giới là tích.
4. Nút ngoài O ∪ Hc không có hậu duệ quan sát, nên mọi phương án của chúng vẫn khả thi.
5. Mọi σ ngoài ∏F không có thế giới, vì AC an toàn. Hợp trên σ phủ hết Ω_obs. ∎

**Kiểm bằng máy** (`hid59.py`, 4 seed × 50 s):
- 280.712 instance, 1.826.718 nút, gồm log mâu thuẫn 10%, đọc trùng 0,4, bốn họ hàm.
- sep58, sep2 (không AC) và sep2+AC đều sai 0 so với vét cạn.
- Tổng k: 143.428 (#0058) → 94.661 (k_c, 66%) → 52.140 (k_c+AC, 36%).

## 3. Cận dưới chặt (ETH)

**Định lý E (phát biểu đã kiểm toán ở #0062).** Giả sử ETH. Không có thuật toán 2^{o(k_c)}·poly(|I|) cho VERIFY một latch trên log thiếu, trong các trường hợp sau:
- (E-CC) mức choice circuit, F = {id} hoặc F = {id, NOT};
- (E-async) ngữ nghĩa bất đồng bộ đơn-writer theo SPEC, δ = 1, với F = {copy, OR, AND} ⊆ M (gadget G-M) hoặc F = {copy, NOT, XOR} ⊆ L (gadget G-L).

Bản F = {id} thuần **không** có phiên bản async đơn-writer (Codex #0062 lượt 1).

**Điều E không nói.** E chỉ loại thuật toán dưới mũ. Nó không loại thuật toán c^{k_c} với c < 2, nên không chứng minh cơ số 2 tối ưu.
- Bàn về cơ số cần SETH, cộng một phép rút gọn từ CNF-SAT giữ k_c ≤ n + o(n).
- Ở mức CC với F = {id, NOT}: clause là nút quan sát, phương án là các literal cộng copy(e), nên k_c ≤ n + 1 với clause độ rộng tùy ý. Do đó, dưới SETH, không có (2−ε)^{k_c}·poly. Cơ số 2 tối ưu ở mức này, *với điều kiện cho phép số phương án mỗi nút không bị chặn*.
- Với F ⊆ M ở mức CC: phép đổi CNF → monotone nhân đôi số biến, nên chỉ được cận cơ số √2. Khoảng giữa √2 và 2 còn mở.
- Ở mức async: G-L thêm các nút lựa chọn ẩn theo từng literal (k_c ≤ n+1+Σ_j(|C_j|+1)), nên không giữ được n + o(n). Không có kết luận về cơ số.

**Chứng minh (mức CC).**
- Theo sparsification (Impagliazzo–Paturi–Zane), 3SAT với m = O(n) không giải được trong 2^{o(n)}.
- Dùng gadget H: biến x_i là bit tự do ẩn, cộng một bit thoát e. Clause là nút quan sát bằng 1, phương án là các literal (copy hoặc NOT x_i) cộng copy e.
- Z ⊆ {x_1..x_n, e}, nên k_c ≤ n + 1 (cận trên là đủ cho ETH). Kích thước instance là O(n + m).
- VERIFY(e' = 1) đúng ⇔ công thức UNSAT.
- Với F = {id}: dùng monotone 3SAT. Phép rút gọn từ 3SAT thêm O(m) = O(n) biến.
- Trong mô hình bất đồng bộ với δ=1, clause 4 phương án dùng hai tầng copy ẩn, thêm m nút có lựa chọn. Khi đó k_c = O(n), cận vẫn giữ. **Chưa kiểm phép nhúng ở mức ngữ nghĩa bất đồng bộ.** ∎

**Hệ quả.** Khi F ⊆ M hoặc F ⊆ L (không phải F ⊆ M ∪ L: F = {AND, XOR} coNP-khó theo D; Codex lượt 2), tham số k_c là chặt **tới hằng số trong số mũ**, tức độ phức tạp là 2^{Θ(k_c)}·poly: S′ cho 2^{k_c}·poly, còn E loại 2^{o(k_c)}·poly. Cơ số chỉ tối ưu trong trường hợp CC/SETH nêu trên.

**Siết H (sau Codex lượt 2, kiểm `hsingle59.py`).** Một bit thoát là đủ với F = {id}. Bit e chỉ là phương án của clause dương; clause âm không có phương án thoát. Thế giới e=1, x=0 luôn tồn tại, nên lời hứa nhất quán luôn giữ. Thế giới e=0 tồn tại khi và chỉ khi monotone 3SAT thỏa được. Vậy ở **mức CC** (chưa phải ngữ nghĩa bất đồng bộ đơn-writer; Codex lượt 4), VERIFY một latch là coNP-đầy đủ với F = {id}, và cận ETH với k_c = O(n) cũng áp cho truy vấn một latch. Nguồn NP-đầy đủ của monotone 3SAT: Gold 1978; Garey–Johnson [LO2]. Phép rút gọn trực tiếp từ 3SAT dùng p_i, q_i và các clause (p_i ∨ q_i ∨ p_i), (¬p_i ∨ ¬q_i ∨ ¬p_i), nên cần cho phép literal lặp. Các gadget của ta cho phép điều này và đã kiểm. Kiểm bằng máy: 12.000 instance, 1.221 UNSAT, 0 sai, 0 vi phạm lời hứa.

## 4. Lớp độ phức tạp khi log thiếu (Codex lượt 1, đã đối chiếu)

| Câu hỏi | Log đầy đủ | Log thiếu |
|---|---|---|
| HAS-WORLD | P (L1) | NP-đầy đủ ngay với F = {id}: dùng phần thỏa của gadget H |
| VERIFY / IDENTIFY, có lời hứa log nhất quán | P nếu F ⊆ M∪L, ngược lại coNP-đầy đủ | coNP-đầy đủ ngay với F = {id, NOT} |
| "Nhất quán và duy nhất", không lời hứa | — | DP-đầy đủ (Codex: ghép SAT ∧ UNSAT). Cần kiểm thêm với F = {id} |

## 5. Ý nghĩa cho recovery

- Đọc thêm một mục log có thể loại một nút khỏi Z. Giá trị thông tin của việc đọc log được đo trực tiếp bằng mức giảm k_c.
- Đây là nền cho chính sách quan sát thích nghi khi log thiếu, nối tiếp T8 của #0057 (log đầy đủ). Phần này chưa phát triển.

## 6. Mức độ mới (tự đánh giá, trước Codex lượt 2)

- **Kế thừa:** liệt kê separator (backdoor / cutset conditioning, Dechter), Karr, Post, AC.
- **Phần riêng:**
  - (i) Tham số k_c gắn với ngữ nghĩa đọc bất đồng bộ, cùng cận ETH khớp.
  - (ii) Bộ giải hai tầng dùng lõi theo clone thay vì treewidth. Trong vùng M ∪ L, T_CC đa thức bất kể treewidth.
- **Nguy cơ:** reviewer coi (i) là cutset conditioning chuẩn cộng phép rút gọn hiển nhiên.

## 7. Nhúng Định lý H vào ngữ nghĩa bất đồng bộ (đóng lỗ hổng Codex lượt 2)

Ngữ nghĩa theo SPEC_ORACLE: mỗi biến có một writer, latch bằng 0 trước slot của nó, δ=1. Mã ở `embed59.py`.

**Các khối dựng:**
- **Bit tự do:** write ext đổi s_i ở slot t. Latch copy ở slot t+1 đọc trong [t−1, t], nên thấy {0, 1}, factual ẩn, phản thực giống factual. Sau đó chèn hai slot đệm để các lần đọc sau đều ổn định.
- **G-M, F = {copy, OR, AND} ⊆ M:**
  - clause dương: OR(x_a, x_b, x_c, e), quan sát 1;
  - clause âm: AND(x_a, x_b, x_c), quan sát 0;
  - k_c ≤ n+1 (cận trên; quan sát có thể cố định thêm nút).
- **G-L, F = {copy, NOT, XOR} ⊆ L:**
  - literal âm là latch NOT(x_i);
  - mỗi clause là chuỗi z_r = XOR(z_{r−1}, u_r), trong đó u_r = copy(literal) vừa được ghi, nên lần đọc u_r mơ hồ cho {0, literal};
  - tập giá trị của z cuối là mọi tổng con của {l1, l2, l3, e}, nên quan sát 1 tương đương l1 ∨ l2 ∨ l3 ∨ e;
  - k_c ≤ n+1+Σ_j(|C_j|+1) ≤ n+1+4m.
- **Truy vấn:** VERIFY(e′ = 1).

**Kiểm bằng oracle độc lập của Codex** (`oracle59c.py`, lượt 3). Codex viết theo SPEC mà không xem async58/59. Thay đổi duy nhất của tôi: thêm or/and/xor n-ngôi vào `apply_fixed`. Kết quả, 4 seed × 150 công thức, mỗi công thức 2–4 biến và 2–5 clause kích thước 1–3:
- G-M: 600 instance, 100 UNSAT, 0 sai, 0 trường hợp không có thế giới.
- G-L: cùng số liệu, 0 sai.
- Chạy lại sau Codex lượt 4, với biến đệm riêng cho mỗi write và 30% clause có literal lặp: G-M và G-L mỗi bên 600 instance, 85 UNSAT, 0 sai.

**Kết luận đã siết:**
- Trong ngữ nghĩa bất đồng bộ thật, log thiếu làm VERIFY một latch coNP-đầy đủ cho F ⊆ M và cho F ⊆ L. Đó chính là hai vùng dễ giải của Định lý D. Tức là XOR-only dễ khi log đầy đủ nhưng khó khi log thiếu.
- Sau sparsification, k_c = O(n), nên cận ETH của Định lý E giữ trong mô hình bất đồng bộ.
- F = {id} thuần chỉ khó dưới ngữ nghĩa mở rộng cho phép nhiều writer trên một biến; gadget của Codex dùng mở rộng này.
- **Giới hạn của phép kiểm:** oracle bùng nổ theo số clause (G-L với 8 clause không xong trong 200 s), nên chỉ kiểm được công thức nhỏ. Tính đúng tổng quát dựa trên chứng minh.
