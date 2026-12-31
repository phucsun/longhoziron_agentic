# THEORY58 — Phân loại và log factual thiếu (#0058, bản nháp Claude, chờ Codex)

Kế thừa mô hình #0056/#0057 (THEORY57.md). Ký hiệu: latch j, lựa chọn đọc ẩn c_j (vị trí đọc, dùng chung giữa chạy factual và phản thực), θ đã biết trừ khi ghi khác.

## A1. Bài toán hình thức

**Choice circuit (CC).** Nút 1..n theo thứ tự tô-pô. Nút j có tập phương án A_j. Mỗi phương án a = (f_a, args_a), trong đó args_a là hằng 0/1 hoặc nút trước j, cho phép lặp. Mỗi vector lựa chọn c ∈ ∏ A_j cho một lần chạy y(c).

**Rút gọn L1 (#0057).** Khi log factual đầy đủ và θ đã biết, tập thế giới nhất quán là tích ∏_j C̃_j. Phản thực trên Ω vì vậy chính là một CC có phương án bị cắt theo từng nút. Ngược lại, T2 nhúng được CC vào mô hình bất đồng bộ (δ=1).

**Log thiếu.** Cho CC factual C, CC phản thực C' với cùng chỉ số phương án, và quan sát obs : O → {0,1}. Ta có Ω_obs = {c : y(c)|_O = obs}.

Năm câu hỏi, sắp theo độ mạnh:
- **VERIFY(t, v):** ∀c ∈ Ω_obs, y'_t(c) = v.
- **IDENTIFY(t):** tính {y'_t(c) : c ∈ Ω_obs}, hoặc quyết định tập này có một phần tử.
- **COMMON-SAFE(a):** tồn tại hành động a sao cho ∀c ∈ Ω_obs, Safe(a, y'(c)).
- **OPT:** chọn a tốt nhất theo trường hợp xấu nhất trên Ω_obs.
- **ADAPTIVE:** chính sách quan sát rồi hành động. T8 của #0057 cho trường hợp log đầy đủ. Log thiếu: còn mở.

Phân biệt bốn loại nhận dạng:
- **State:** y'_t xác định.
- **Mechanism:** θ xác định.
- **Action:** Safe(a, ·) đúng trên mọi thế giới, có thể đúng ngay cả khi state không xác định.
- **Policy.**

Mỗi loại kéo theo loại sau nó, chiều ngược lại không đúng: T13 của #0056 đã chỉ ra hành động an toàn chung có thể tồn tại khi state chưa xác định.

## A2. Dichotomy cho log đầy đủ (Định lý D)

**Định lý D.** Xét F là tập hữu hạn hàm Boolean, cho phép hằng 0/1 và đọc trùng, θ đã biết, log đầy đủ.
- Nếu F ⊆ M (đơn điệu): IDENTIFY ∈ P, giải bằng hai lượt lo/hi (T4).
- Nếu F ⊆ L (affine trên GF(2)): IDENTIFY ∈ P, giải bằng bao affine Karr. Chi phí O(n·|A|·n²) phép bit trên vector n bit.
- Các trường hợp còn lại: VERIFY coNP-đầy đủ, kể cả khi δ=1.

**Chứng minh, chiều affine.**
1. Mỗi phương án là ánh xạ affine g_a trên vector trạng thái.
2. Gọi S_j là tập vector đạt được sau nút j. Khi đó S_j = ⋃_a g_a(S_{j−1}). Vì g_a affine, aff(g_a(S)) = g_a(aff S). Suy ra aff(S_j) = aff(⋃_a g_a(aff S_{j−1})), và bao này tính được từ một điểm gốc b cùng một cơ sở.
3. Cách cập nhật: mỗi vector cơ sở v được mở rộng theo phần tuyến tính của từng phương án. Thêm hướng e_j nếu hai phương án cho giá trị khác nhau tại b.
4. Tọa độ j là hàm affine, nên hằng trên S khi và chỉ khi hằng trên aff(S). Vì vậy kết quả chính xác, không chỉ an toàn.

Đây là trường hợp GF(2) của độ chính xác Karr / Müller-Olm–Seidl (POPL 2004) cho chương trình affine có nhánh không tất định. Lựa chọn trước hay sau khi ghi sinh ra bộ chọn c·q, tức là tích, nhưng không phá phép chứng minh: ta không cần phép chọn là affine, chỉ cần từng nhánh là affine.

**Chiều khó.**
- Theo lưới Post, các clone chứa cả hai hằng gồm I, N, E, V, L, M, BF. Hai clone tối đại khác BF là M và L. Vậy F ⊄ M và F ⊄ L kéo theo [F ∪ {0,1}] = BF.
- Do đó NAND biểu diễn được bằng một mạch con kích thước hằng số dùng hằng và đọc trùng.
- Một nút có hai phương án "hằng 0 / hằng 1" là một bit tự do.
- Kiểm tính hằng của một mạch NAND trên các bit tự do là TAUT, nên coNP-khó.
- Nhúng ngược vào mô hình bất đồng bộ: dùng kỹ thuật cách 3 slot của T2.
- **Cần kiểm:** gadget nhúng cho mọi F, không chỉ hai họ của T2.

**Vị trí so với công trình trước.**
- Chiều khó là bản Boolean của Müller-Olm–Rüthing (ESOP 2001: constant propagation trên chương trình không vòng là coNP-hard).
- Việc độ phức tạp chỉ phụ thuộc vào clone là chuẩn trong bài toán mạch (Reith–Wagner).
- Định lý D vì vậy là **hệ quả gọn của công cụ có sẵn áp vào mô hình của ta, không phải đóng góp mới đáng kể**.
- Phần không tầm thường còn lại là cầu nối L1 cùng phép nhúng T2: hai bước này đưa bài toán recovery bất đồng bộ về CC.

**Còn mở.**
- θ chưa biết: θ là lựa chọn toàn cục, không phải cục bộ; khi đó T4 sai, max θ=(0,0,0).
- Miền hữu hạn không Boolean.
- Fan-in không bị chặn với họ vô hạn.

**Kiểm bằng máy** (`dich58.py`, 4 seed × 45 s):
- Karr sai 0 trên 245.818 nút affine. Lan truyền tập giá trị sai về tính duy nhất ở 11.920 nút trong số đó.
- lo/hi sai 0 trên 242.807 nút đơn điệu.
- Lan truyền sai ở cả họ không thuộc M∪L ({AND,OR,XOR}, {MAJ,XOR}, NAND).

## B1. Log thiếu: L1 đổ vỡ

**Ví dụ tối thiểu.**
- Bit ẩn x có hai phương án, hằng 0 và hằng 1. Hai nút quan sát z1 = copy x, z2 = copy x, quan sát z1 = 1.
- Lựa chọn của x bị buộc, nhưng chỉ qua giá trị ẩn của x, nên các lựa chọn không còn tách thành tích: (c_x, c_{z1}) chỉ đúng một tổ hợp.
- Tổng quát: một latch ẩn h có từ hai người đọc trở lên, hoặc có một người đọc quan sát được và h có tổ tiên lựa chọn, sẽ ghép các lựa chọn với nhau.

**Định lý H (độ khó của log thiếu).**
- Với F = {id}, tức clone tầm thường gồm copy, fan-in 1, δ=1: quyết định "(y'_e, y'_f) ≠ (0,1) trên mọi c ∈ Ω_obs" là coNP-đầy đủ.
- Với F = {id, NOT} ⊆ M∪L∪N: VERIFY một latch là coNP-đầy đủ.

**Chứng minh.**
- Rút gọn từ monotone 3SAT, trong đó mỗi clause toàn dương hoặc toàn âm.
- Biến x_i là bit tự do ẩn. Thêm hai bit thoát e, f.
- Clause dương là nút copy với phương án {x_a, x_b, x_c, e}, quan sát 1. Clause âm có phương án {x_a, x_b, x_c, f}, quan sát 0.
- Khi đó (e,f)=(0,1) xảy ra được khi và chỉ khi công thức SAT.
- Có NOT thì dùng 3SAT thường với một bit thoát.
- Hiện thực trong mô hình bất đồng bộ: "chọn giữa các cha khác nhau" chính là đọc một biến ở nhiều phiên bản, mỗi phiên bản do một latch khác ghi. Với δ=1, clause 4 phương án dùng hai tầng copy ẩn.

**Kiểm bằng máy** (`hid58.py hard`): 16.197 instance, trong đó 1.625 UNSAT (lõi chuồng bồ câu trên 5 biến), sai 0.

**Ý nghĩa.**
- Toàn bộ vùng tractable của Định lý D, kể cả clone tầm thường, sụp đổ khi log thiếu.
- Tính tractable đến từ **tính đầy đủ của log**, không đến từ họ hàm.
- Đây là giới hạn khoa học chặt cho điều kiện B. Nó cũng là lý do một thuật toán log thiếu phải được tham số hóa theo cấu trúc ẩn, không theo họ hàm.

**Mức độ mới.** Suy luận trạng thái ẩn khó là điều đã biết, ví dụ suy luận trên mạng Bayes và Codd tables. Phần riêng ở đây là: độ khó xuất hiện ngay với clone {id} trong mô hình đọc bất đồng bộ, và ranh giới đúng nằm ở log đầy đủ hay thiếu.

## B2–B3. Thuật toán tách theo trạng thái ẩn bị ràng buộc (Định lý S)

**Định nghĩa.**
- Hc = các nút ẩn là tổ tiên (theo cạnh đọc factual) của một nút quan sát.
- k = |{h ∈ Hc : |Fwd(h)| > 1}|, với Fwd là lan truyền tập giá trị factual (an toàn).

**Định lý S.**
1. Với mỗi phép gán σ cho Hc lấy trong ∏ Fwd(h), tập Ω_obs ∩ {y|_Hc = σ} là tích ∏_j C̃_j(σ).
   - Nút trong O ∪ Hc giữ các phương án cho đúng giá trị đã biết, tính từ cha đã biết. Cha của chúng cũng thuộc O ∪ Hc, theo định nghĩa tổ tiên.
   - Nút ngoài O ∪ Hc giữ mọi phương án. Không quan sát nào phụ thuộc vào chúng.
2. Vì vậy IDENTIFY = ⋃_σ IDENTIFY_CC(C' cắt theo σ). Chi phí O(2^k · T_CC(n)), trong đó T_CC là chi phí của Định lý D: đa thức với F ⊆ M hoặc F ⊆ L.
3. Hệ quả:
   - k = 0 (mọi nút ẩn bị ràng buộc đều được xác định về factual, hoặc nút ẩn chỉ là "lá" không ai quan sát phía sau): L1 vẫn đúng.
   - Ví dụ k8s: env của pod là lá, nên vẫn thuộc trường hợp k = 0.

**Kiểm bằng máy** (`hid58.py sep`, 3 seed × 45 s): 522.198 nút thuộc ba họ, nhân lõi karr / lo-hi / vét cạn, sai 0. Phản thực bỏ qua quan sát mất tính duy nhất ở 147.609 nút.

**Giới hạn đã biết của Định lý S.**
- Tham số k thô: liệt kê 2^k.
- Nên thay bằng khử biến trên đồ thị cặp (y_h, y'_h, c), chi phí theo treewidth của Hc. Liệt kê là trường hợp suy biến của cách này.
- Câu hỏi #0059: có tham số mịn hơn hay không, ví dụ số nút ẩn có từ hai người đọc độc lập. Có cận dưới ETH tương ứng hay không: gadget của Định lý H cho k = số biến SAT, nên 2^{o(k)} là không thể dưới ETH. Cần viết chặt.

## Kết luận tạm cho #0058

- **Thuật toán trung tâm đề xuất:** khử cặp factual–phản thực trên cấu trúc ẩn bị ràng buộc, với lõi CC chọn theo clone (Karr / lo-hi / ve57).
- **Giới hạn chặt:** Định lý H, cộng cận ETH dự kiến.
- **Phần tự đánh giá là chưa mới:** Định lý D.
