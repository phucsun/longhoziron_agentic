# Tài liệu phương pháp chính

## #0061–#0062 · Xác nhận có kiểm soát và strategic review · kết thúc goal #0058–#0062

[#0061](../../codex/0061_2026-12-31_controlled_confirmation.md) · [#0062](../../codex/0062_2026-12-31_consolidation_strategic_review.md) · [THEORY62](codex_recovery/async62/THEORY62.md).

- **#0061, khóa trước.** IHS bằng tối ưu trên 247/247 instance. SAT nhanh hơn SCR trên 199/199, kể cả chế độ nhiều truy vấn. Track C: 0 lần đọc mơ hồ ở thang RPC.
- **P1:** k_c không đơn điệu theo log giá trị.
- **P2:** log provenance không bao giờ làm tăng k_c hay giảm thông tin.
- **P3:** bất biến "ghi provenance mọi lần đọc mơ hồ" giữ k_c = 0 cho mọi truy vấn tương lai.
- **P4 (đã sửa):** chỉ tồn tại họ instance không có tỷ số cạnh tranh hữu hạn.
- **E (đã kiểm toán):** 2^{Θ(k_c)}. ETH không cho cơ số 2. Dưới SETH, cơ số 2 tối ưu chỉ ở mức CC với F = {id, NOT}.
- **Phương pháp hiện hành:** SAT làm bộ giải; IHS cho chọn log; bất biến provenance là nguyên lý kiến trúc *đề xuất, chưa kiểm trên workload thật*.


## #0060 · Chứng nhận cấp hành động và chọn log (log thiếu)

[THEORY60](codex_recovery/async60/THEORY60.md) · [báo cáo #0060](../../codex/0060_2026-12-31_action_level_recovery.md).

- COMMON-SAFE: một lệnh gọi SAT là đủ và chính xác. SCR (nới lỏng tách nút + CEGAR) đúng nhưng chậm hơn SAT, nên giả thuyết SCR bị bác.
- MINLOG (đọc thêm log nào để nhãn an toàn được quyết định) ∈ Σ₂P. IHS chính xác và tối ưu, 0 sai trên khoảng 330 nghìn instance. Khoảng 25% instance không quyết định được bằng log thụ động.


## #0059 · Bộ giải log thiếu với tham số chặt · phương pháp hiện hành cho log thiếu

Lý thuyết: [THEORY59.md](codex_recovery/async59/THEORY59.md). Báo cáo: [#0059](../../codex/0059_2026-12-31_tight_incomplete_log_recovery.md). Chưa nối runtime.

- **S′:** liệt kê Z (nút ẩn bị ràng buộc, có lựa chọn, sau AC), rồi giải lõi theo clone. Chi phí O(2^{k_c}·poly) khi F ⊆ M hoặc F ⊆ L (hai điều kiện tách riêng).
- **E:** dưới ETH, không có 2^{o(k_c)}·poly. Vậy k_c chặt tới hằng số trong số mũ, nhưng **không** chứng minh cơ số 2 tối ưu. Cơ số 2 chỉ tối ưu dưới SETH ở mức CC với F = {id, NOT} (xem kiểm toán #0062).
- **L1 ⇔ quan hệ lựa chọn có dạng chữ nhật** (Codex).
- **H nhúng theo SPEC:** log thiếu làm VERIFY coNP-đầy đủ với {copy, OR, AND} và với {copy, NOT, XOR}. Đã kiểm bằng oracle độc lập của Codex, 0 sai.


## #0058 · Log factual thiếu và phân loại theo clone · bổ sung cho #0057 (chưa phản biện Codex)

Lý thuyết: [THEORY58.md](codex_recovery/async58/THEORY58.md). Báo cáo: [#0058](../../codex/0058_2026-12-31_incomplete_trace_recovery.md). Chưa nối runtime.

- **Định lý D (log đầy đủ, θ biết):** F ⊆ M → lo/hi; F ⊆ L → bao affine Karr trên GF(2); ngoài ra coNP-đầy đủ. Hệ quả của Post + Karr/Müller-Olm–Seidl + Müller-Olm–Rüthing; không nhận mới.
- **Định lý H (log thiếu):** coNP-đầy đủ ngay với F = {id}, fan-in 1, δ=1. Tính dễ giải đến từ log đầy đủ.
- **Định lý S:** liệt kê giá trị factual của Hc (ẩn, bị ràng buộc, chưa xác định; k nút) khôi phục tích L1; IDENTIFY = ⋃_σ CC_SOLVE. Chi phí O(2^k·T_CC). L1 = trường hợp k=0.
- Kiểm bằng máy mức choice circuit: 0 sai (Karr 245k nút, lo/hi 243k, S 588k, gadget H 16k instance). Chưa kiểm trong ngữ nghĩa bất đồng bộ đầy đủ.


## #0057 · Suy luận theo cấu trúc khi vị trí đọc ẩn · phương pháp hiện hành

Thay bộ giải của #0056 (mục dưới), giữ nguyên ngữ nghĩa R(δ,Λ). Cài ở `codex_recovery/async57/ve57.py`. Chứng minh: [THEORY57.md](codex_recovery/async57/THEORY57.md). Số liệu: [báo cáo #0057](../../codex/0057_2026-12-31_structure_aware_async_recovery.md). **Chưa nối runtime STRATUS.**

**Giả định được thay.** "Phải giải toàn bộ log bằng SAT" → nhờ L1, các lựa chọn đọc độc lập theo write khi đã biết θ và factual có đủ. Bài toán thành CSP trên DAG read-from, và chỉ vùng còn bất định sau lan truyền là cần giải chung.

```text
CERTIFY(log, cửa sổ, Θ, Λ, B):
 1 lớp đọc cục bộ C̃_j (gộp vị trí đọc và thời điểm level)        # L1
 2 Θ*_m tách theo cơ chế (gồm init và write của level)
 3 lan truyền tập; một giá trị ⇒ chứng nhận và thay bằng hằng
 4 mỗi thành phần còn bất định: khử biến nếu chi phí dự đoán ≤ B, nếu không thì SAT gia tăng
 (θ biết, mọi hàm đơn điệu: hai lượt lo/hi)                        # T4
```

**Kết quả hình thức:**
- L1: phân rã theo write.
- T2: coNP-đầy đủ với δ=1, D=2, một write agent, arity 2.
- T3: chính xác, chi phí mũ theo độ rộng của vùng còn bất định.
- T4: đơn điệu ⇒ đa thức trên mọi DAG.
- T5: θ biết, độ sâu 1 ⇒ luật cửa sổ là chính xác.
- T6: các phép tách biệt.
- T7: đúng và đủ đối với R(δ,Λ).
- T8: chính sách quan sát tách theo latch khi các latch độc lập.

**Khi nào nó thất bại:** factual thiếu trong log (L1 mất tính tích); lịch ngoài R(δ,Λ); vùng còn bất định rộng (về với SAT).
**Khi nào nó thừa:** θ biết và độ sâu 1 (luật cửa sổ đã đủ).
**Kết quả bất lợi:** lợi thế tốc độ đến từ lan truyền; khử biến không thêm gì trên dữ liệu hiện có.

> **Lỗi tiềm ẩn của #0056** (tìm thấy ở #0057): `solve56.py` không an toàn khi hai đối số của một write cùng đọc một level (dùng chung một nút). Bộ sinh #0056 không tạo trường hợp này, nên số đã khóa không đổi.

## #0056 · Phục hồi có chứng nhận khi vị trí đọc ẩn · nền của #0057

Mở rộng #0054 (mục dưới) bằng thời điểm đọc. Cài ở `codex_recovery/async56/solve56.py`. **Chưa nối vào runtime STRATUS.** Chứng minh đầy đủ: [THEORY.md](codex_recovery/async56/THEORY.md). Số liệu: [báo cáo #0056](../../codex/0056_2026-12-31_asynchronous_recovery.md).

**Giả định được thay.** "Mỗi lần ghi đọc trạng thái ngay trước nó" → `y_j = f_m(θ_m, (s[ρ_j(r)](r))_r)`, với `ρ_j(r)` ẩn, riêng từng biến, nằm trong cửa sổ kiểm được.

**Bất định:** cơ chế `θ` (dùng chung) · thời gian `ρ` (riêng từng lần đọc) · nguồn gốc `κ` (từ #0054) · ngoại sinh (chung hai thế giới).

**Loại writer:** điều hòa liên tục · latch (đọc một lần, giữ mãi) · giá trị từ ngoài.

**Lịch phản thực:** latch giữ *vị trí* đọc, không giữ số phiên bản. Controller điều hòa được có lịch ghi riêng, đồng bộ lại trong cận `Λ`.

```text
RECOVER(log, cửa sổ, Θ, Λ)
 1  gộp vị trí đọc theo khóa (giá trị thật, nút phản thực)
 2  mã hóa: θ dùng chung, một lớp cho mỗi lần đọc, mỗi latch một giá trị phản thực
 3  với mỗi latch: mọi thế giới tương thích cho cùng giá trị a?
       có  → giữ nếu a = giá trị cũ, ngược lại sửa thành a
       không → đọc latch nếu một lần đọc phân biệt được, nếu không thì từ chối
 4  khôi phục nguồn → chờ writer điều hòa → chờ/chặn mọi lần ghi còn bay trong phần bị nhiễm → sửa latch theo thứ tự topo
```
Bước 4 mới cài một phần: phần live thay pod sau khi khôi phục nguồn; chưa có chặn lần ghi còn bay.

**Kết quả hình thức:** T8 đọc-ngay-trước hợp lệ khi nào · T9 chờ đủ khi nào · T10 khi chờ mãi vẫn không đủ · T11 hành động xác định dù vị trí đọc không xác định · T12 coNP-đầy đủ chỉ do vị trí đọc ẩn · T13 gộp lớp và ca dễ · T14 đúng/đủ theo lớp lịch · T15 điều kiện ghi bản sửa.

**Khi nào nó thất bại:** trễ vượt cận; latch được kích hoạt bởi chính lần ghi sai (cần chế độ `trig`); can thiệp làm đổi lịch của latch. **Khi nào nó thừa:** không có latch, hoặc đọc mọi latch là rẻ.

**Dự đoán có thể bác bỏ tiếp theo:** tồn tại latch thật có hàm nhiều-về-một, nơi đọc mọi latch vẫn sai còn phương pháp này từ chối đúng chỗ.

## #0054 · Phục hồi có chứng nhận khi hợp đồng cơ chế có thể sai · nền của #0056

> **Giới hạn phát hiện ở [#0055](../../codex/0055_2026-12-31_native_controller_reads.md):** mô hình dưới đây giả định mỗi lần ghi đọc trạng thái ngay trước nó. Trên log controller thật, giả định này chỉ khớp 56% lần ghi `Deployment.status`. T1 không áp dụng khi controller đọc trễ. Đã sửa ở #0056, mục trên.

Cài ở `codex_recovery/graph54/solve.py` và `active54.py`. Unified #0053 (không sensor) là trường hợp `b=0` trên đồ thị rừng. **Chưa nối vào runtime STRATUS; mọi số liệu dưới đây là mô phỏng.**

### Bài toán

**Đầu vào.** Trạng thái `s⁰` trước khi agent ghi; biến `a` agent ghi sai; `n` lần ghi có thứ tự sau đó. Lần ghi `j` đổi `v_j` thành giá trị đã ghi lại `y_j`, có tập ứng viên `K_j` gồm các cặp (cơ chế `m`, các biến đọc). `|K_j|>1` khi thiếu provenance; `m=∅` là literal. Kèm các bản ghi `(m,x,y)` cũ hơn.

**Hợp đồng.** `y_j = f_m(θ_m, x_j, u_j)`; `θ_m∈Θ_m` hữu hạn, chưa biết, **dùng chung** cho mọi lần ghi của `m`; `u_j` riêng từng lần ghi, giữ nguyên trong phản thực. Cơ chế có thể được khai báo *tất định* (không có `u`).

**Hợp đồng có thể sai.** Thêm `θ_m=⊥`: `m` là hàm bất kỳ của đầu vào khai báo (và `u`). Sai lệch bị log bác bỏ gọi là *đã phát hiện* và không tính vào ngân sách. `b` = số sai lệch *chưa phát hiện* muốn chịu được. (Biến thể `k` trong thí nghiệm tính tổng cả hai loại.)

**Thế giới** `ω=(θ,κ,u)` giải thích toàn bộ log. Phát lại không có write của agent cho `x'_j, y'_j`: `x'_j` đọc đúng trạng thái do các write trước tạo ra trong cùng `ω`, với cùng `κ`. `M_c(v)=min{cost(ω): s'_c(ω)=v}`.

**Đầu ra.** Ghi `v` vào `c` khi `{v': M_c(v')≤b}={v}`, ngược lại từ chối.

### Kiến trúc

~~~mermaid
flowchart LR
 A[Log có thứ tự] --> B[Khử u, lọc θ, phát hiện hợp đồng bị bác]
 B --> C[Tiền lệ: đầu vào đã có đầu ra trong log]
 C --> D[Cận dưới chi phí, lan truyền xuôi, cắt hằng số]
 D --> F[Phần còn lại: khử biến min-plus hoặc SAT]
 F -->|một giá trị| G[Ghi]
 F -->|nhiều giá trị| H{Có write tất định, đầu vào phản thực đã chắc?}
 H -->|có, được phép chạy thử| P[Chạy m trên x' ở nơi cô lập]
 P -->|thêm tiền lệ| C
 H -->|không| R[Từ chối]
~~~

```text
RECOVER(log, contract, b, probes_allowed)
 1  Θ_m ← {θ : mọi write quy rõ (m,x,y) có u với f_m(θ,x,u)=y};  Θ_m=∅ ⇒ ⊥ miễn phí
 2  Pre_m ← {x↦y} của mọi write quy rõ, nếu m tất định;  hai y cho một x ⇒ từ chối toàn bộ
 3  R_j(θ,x') = {f_m(θ,x',u) : f_m(θ,x_j,u)=y_j};  R_j(⊥,x') = {y_j} nếu x'=x_j; {Pre_m(x')} nếu có; còn lại mọi giá trị
 4  for j=1..n:  L_j(v) = min_{κ,x',θ} ⊕_p L_p(x'_p) ⊕ c_m(θ),  v∈R_j(θ,x')
        ⊕ là + khi tập cơ chế thượng nguồn rời nhau, max khi giao nhau;  bỏ v có L_j(v)>b
        còn một giá trị ⇒ thay bằng hằng số, quên thượng nguồn
 5  for each c: trên các tổ tiên không hằng số, tính {v : M(v)≤b} bằng khử biến hoặc hai lần gọi SAT
 6  mọi c có một giá trị ⇒ ghi.  Nếu không và được chạy thử:
        chọn write đầu tiên chưa chắc, quy rõ, tất định, mọi đầu vào phản thực đã chắc
        y' ← chạy m trên x' ở nơi cô lập;  thêm (m,x',y') vào log;  quay lại 1
 7  c còn nhiều giá trị ⇒ từ chối
```

### Kết quả hình thức

**T0 · Khử cục bộ.** Khi mọi giá trị factual đã ghi lại, `u_j` chỉ xuất hiện trong hai phương trình của write `j`; chiếu nó đi cho đúng `R_j`. Phía factual rời khỏi đồ thị, trừ write mơ hồ không ứng viên nào luôn giải thích được: nó để lại một ràng buộc chung trên các `θ` ứng viên, luôn được giữ.

**T1 · Đúng.** Nếu log đầy đủ, đầu vào khai báo đủ và số sai lệch chưa phát hiện ≤ b, mọi giá trị ghi là đúng. *Lý do:* thế giới thật nằm trong tập xét. **Chặt có điều kiện:** nếu log nhất quán và tập thế giới chính xác, từ chối nghĩa là có hai thế giới trong ngân sách cho hai kết quả, nên không phương pháp tất định nào dùng cùng thông tin đúng ở cả hai. Bản nhanh nới lỏng tập này (đầu vào chưa thấy của ⊥ nhận giá trị độc lập), nên an toàn nhưng có thể từ chối thừa. Bản `tight` thêm ràng buộc hàm và chính xác khi log không có write mơ hồ.

**T2 · Độ khó.** Với hàm cho bằng bảng hoặc mạch đánh giá được trong thời gian đa thức và log nhất quán, quyết định `c` xác định được là coNP-đầy đủ, kể cả `b=0`, miền nhị phân, mỗi hàm đọc ≤2 biến. *Thu về* UNSAT: agent đổi `x` 1→0; `y_i=x∧θ_i` đều ghi 0; các cổng đã biết tính `z=x∧w∧φ(y)`, `w=x∧θ_0`. Khi đó `z'=θ_0∧φ(θ)` luôn 0 khi và chỉ khi `φ` không thỏa được. Không áp cho riêng năm họ hàm của mô phỏng. Độ khó của truy vấn phản thực nói chung đã biết.

**T3 · Khi nào quy tắc cục bộ đủ.** (i) `L_j≤M_j` trên mọi đồ thị, nên quy tắc cục bộ không ghi sai trong ngân sách. (ii) Nếu đồ thị nhân tử còn lại, **tính cả các ràng buộc mơ hồ chung**, là rừng thì `L=M`. *Lý do:* bỏ nhân tử `j`, các cha và `θ_m` ở các thành phần rời nhau, giá cộng được. Đây là min-sum trên cây; phần thêm là ⊕ theo tập cơ chế. *Phản ví dụ khi có chu trình:* `x:1→0`, `p=x∧θ`, `q=x∧θ`, `z=p⊕q`; suy luận chung cho `z'=0`, cục bộ phải từ chối.

**T4 · Cắt an toàn.** Thay write có một giá trị bằng hằng số không đổi `{v:M_c(v)≤b}`, nếu giữ mọi ràng buộc mơ hồ. Lượt xuôi `O(n·|Θ|·D^{r+1})`; phần còn lại `O(|G|·q^{w+1})`, `q=max(D,|Θ|+1)`, `w` là bề rộng đồ thị đã cắt.

**T5 · Không phát minh giá trị.** Giả sử write cuối `j` của `c` có writer `m` cố định trong mọi thế giới, và có thế giới dùng `⊥` cho `m` với giá ≤ b (chẳng hạn hợp đồng đúng và `b≥1`). Khi đó mọi giá trị chứng nhận được là `y_j`, hoặc một đầu ra `m` đã từng cho trong log nếu `m` tất định. *Lý do:* cho `m` trả `w≠v` ở mọi đầu vào chưa thấy; log vẫn được giải thích; đầu ra của `j` là một giá trị đã ghi hoặc `w`. ∎

**T7 · Chạy thử là đủ, và gần như là cần.** Một lần chạy `m` tất định trên `x'` chính là một tiền lệ mới.
(i) *Đủ:* nếu mọi write trong nón quy rõ và tất định, bước 6 dừng sau không quá số đầu vào phản thực khác nhau chưa có trong log, và mọi tọa độ được chứng nhận **với mọi `b`**. *Lý do:* write đầu tiên chưa chắc luôn có đầu vào đã chắc; sau khi chạy nó thành hằng số.
(ii) *Cần:* lấy một thế giới khả thi `ω` có thể đổi `θ_m` thành ⊥ mà giá vẫn ≤ b. Nếu trong `ω` đầu vào `x'_j` chưa có trong log và không write nào của `m` ở thượng nguồn `j` gặp đầu vào chưa thấy, thì `y'_j` nhận được mọi giá trị. Vậy không phương pháp nào chứng nhận `y'_j` mà không quan sát thêm `m`. *Lý do:* đổi `f_m` chỉ ở các đầu vào chưa thấy không đổi thượng nguồn của `j`.
Đây là cận cho `y'_j`, không phải cho tọa độ cuối: nếu sau đó có write đặt `c:=0` thì `c` vẫn xác định được mà không cần chạy `m`.
*Hệ quả, chỉ so với chạy lại có ghi nhớ:* khi `b≥1`, lượt chạy tiết kiệm được là ở những write mà hạ nguồn **hấp thụ** giá trị. Kiểm bằng can thiệp: 83/83 lượt được bỏ qua là như vậy.

### Điều kiện thất bại
- **Đọc ẩn:** ⊥ không bao phủ; T1 mất. Chỉ phát hiện được khi cùng đầu vào khai báo cho hai đầu ra.
- **Thiếu write trong log:** ngoài phạm vi, adapter phải từ chối.
- **Sai lệch vượt `b`:** không bảo đảm.
- **Cơ chế có ngoại sinh:** không có tiền lệ, không chạy thử được; với `b≥1` chỉ giữ được giá trị cũ.
- **Chạy thử** cần cơ chế chạy được cô lập, không tác dụng phụ, và cho kết quả như ngoài thật.

### Số liệu xác nhận

8 seed độc lập, khóa trước. Báo cáo: [#0054](../../codex/0054_2026-12-31_deep_algorithmic_research.md).

| 2.000 ca mỗi điều kiện; % tọa độ được ghi / số ghi sai | Hợp đồng đúng | Sai tham số | Nhánh lạ | Lịch sử cũ | Đọc ẩn |
|---|---:|---:|---:|---:|---:|
| Owner | 100 / 664 | 100 / 602 | 100 / 691 | 100 / 609 | 100 / 522 |
| Đồng thuận kiểu Huang (`b=0`, từ chối khi log bác hợp đồng) | 86,1 / 0 | 28,1 / 5 | 15,7 / 12 | 34,6 / 2 | 16,6 / 3 |
| `refuted_only` (`b=0`, chỉ bỏ hợp đồng đã bị bác) | 86,7 / 0 | 78,0 / 5 | 73,5 / 12 | 79,7 / 2 | 59,0 / 18 |
| `radius_k1` (tổng ngân sách 1) | 35,3 / 0 | 62,9 / 0 | 64,0 / 0 | 58,7 / 0 | 49,0 / 14 |
| `reserve_1` (`b=1`) | 35,3 / 0 | 33,0 / 0 | 28,0 / 0 | 31,0 / 0 | 24,7 / 4 |

## #0053 · Unified trong runtime STRATUS · bản đang chạy trong runtime

**Định nghĩa.** Unified là phát lại có thứ tự trên twin, đặt trong quy tắc quyết định Direct24 nguyên bản (`causal24.core.decide/learn/compatible`). Cài ở `codex_recovery/runtime53/bridge.py`, nối vào STRATUS qua `runtime.py`. Không có solver mới.

1. Audit kube-apiserver → chuỗi write theo UID/resourceVersion và danh tính writer. Log thiếu hoặc không khớp trạng thái sống thì từ chối.
2. Mỗi thế giới gồm một cặp `(a,u)` phù hợp lịch sử, và một cách đọc (literal hoặc response) cho writer không rõ danh tính.
3. Phát lại cả chuỗi không có write của agent, cùng `u`. Response tính lại từ `x` của twin **tại thời điểm event**: `y = offset + min(cap, a·code(x)+u)`.
4. Ghi khi mọi thế giới đồng thuận trên tọa độ agent phải ghi. Nếu chưa, đọc `u` một lần khi việc đó có thể tạo đồng thuận. Ngược lại từ chối.
5. Patch có `test` UID/resourceVersion, tối đa 5 lần lập kế hoạch, đọc lại rồi mới bỏ receipt.

**Bảo đảm có điều kiện.** Nếu cơ chế thật nằm trong họ khai báo, log đầy đủ và guard thấy mọi write chen giữa, action được chứng nhận trùng phản thực. Ngoài điều kiện đó không có bảo đảm; trường hợp họ cơ chế sai **chưa được thử**.

**Vai trò từng phần** (8.000 lần rút, 1 generator, mô tả): lịch sử write cho ABA; tính lại cho nội sinh và race; đồng thuận và từ chối cho 0 ghi sai; mô hình writer mơ hồ cho 783 ca coverage, không đổi số ghi sai; action projection chỉ 46 ca; predicate chỉ có tác dụng ở nhóm phụ.

**Điều đã biết là không cần:** trên tám nhóm khóa, Owner + Direct24 + một quy tắc kiểm thử cách đọc (`test_reading`, hậu nghiệm) trùng hoàn toàn với Unified. Dạng tổng quát chỉ có lý do tồn tại khi có predicate hoặc nhiều response nối nhau, và điều sau chưa được chứng minh.

Kết quả và phản biện: [#0053](../../codex/0053_2026-12-31_unified_runtime_confirmation.md).

## #0052 · Unified Counterfactual Recovery · bản trước, giữ làm lịch sử

> Bảng kết quả #0052 bên dưới superseded ở các hàng Checked, Owner, Owner + dependency-aware; xem #0053 mục 2.1.

**Đây là đặc tả thuật toán Paper 1 đang được đánh giá.** Unified đã được chạy
trong controlled panel; nó chưa được nối vào runtime STRATUS. Các mục C16 và v5
phía dưới là lịch sử nền, không mô tả đầy đủ kiến trúc hiện hành.

### Câu hỏi và giả định

Sau khi bỏ một ghi của agent khỏi lịch sử, làm sao phục hồi phần trạng thái có
thể xác định mà vẫn giữ cập nhật ngoài và các hậu quả của chúng? Ta xét một tập
thế giới hữu hạn phù hợp với cùng event log và cùng mechanism contract công
khai. Mỗi thế giới dùng chung ngoại sinh `u_j` giữa factual và counterfactual;
writer phụ thuộc trạng thái được chạy lại trên trạng thái twin. Không cung cấp
cho Unified slope, shock, danh tính writer ẩn hoặc target thật. Baseline nhận
cùng trạng thái, trace, hợp đồng, query và patch rights.

Với thế giới `w`, lịch sử factual là `s_{j+1}=g_j^w(s_j,u_j)`. Bỏ hành động
agent `a`, ta tính `s'_{j+1}=g_j^w(s'_j,u_j)` theo cùng thứ tự và cùng ngoại
sinh. `T_w=s'_n` là counterfactual target. Nếu controller được khai báo chắc
chắn sẽ tính lại output sau patch, action consensus chỉ xét projection lên
các tọa độ phương pháp có thể tác động. Nếu hậu quả còn tồn tại, output phải
được tính lại hoặc giữ bất định. Không suy ra tự hội tụ từ im lặng trong log.

### Thuật toán

1. Ghép committed events theo object identity, actor contract và thứ tự phiên
   bản; từ chối event thiếu provenance, duplicate, gap hoặc UID khác.
2. Dựng các cơ chế hữu hạn phù hợp với lịch sử và cùng contract công khai.
   Với hàm `y=min(4,a*x+u)`, Direct24 lọc cặp `(a,u)` bằng các hàng quan sát
   lịch sử. Mỗi trace giữ ngoại sinh chung trong replay.
3. Phát lại theo thứ tự trên twin bỏ ghi agent. Literal write và predicate
   được replay; endogenous output được tính bằng cơ chế trên twin hiện tại.
4. Nếu nhiều target/action còn lại, chỉ mua một observation khi ít nhất một
   kết quả có thể làm action projection thành singleton. Nếu không đủ để chứng
   nhận cùng một action, abstain.
5. Tạo sparse patch. Adapter Kubernetes thêm JSON Patch `test` UID và
   resourceVersion; stale plan được đọc lại và tính lại tối đa một lần. Sau
   commit phải đọc lại UID/spec và xác nhận hậu điều kiện trước khi bỏ ActionStack.

Thiếu provenance hoặc mechanism support không trở thành bằng chứng “không có
thay đổi”; đó là lý do từ chối. Không dùng ground-truth mechanism hay quyền
đặc biệt của Unified.

### Phần tái sử dụng và giới hạn claim

- **Kế thừa:** STRATUS ActionStack/rollback; `pre49/semantic.py` cho event-order
  replay; `causal24/core.py` Direct24 compatible-world filter và one-read
  consensus; `effect23`/C16 cho counterfactual target/action projection;
  `pre50` cho UID/RV, stale retry và readback adapter.
- **Không giữ:** Exact DRD không phải phần cần thiết trong functional slice.
  Direct24 trùng Unified 10/10 ở endogenous stratum. Paper không nhận ưu thế
  solver mới ở đó.
- **Điều kiện:** deterministic finite mechanism family, quan sát đủ để tạo
  transition order, shared exogenous variables và contract đúng. Ngoài family,
  khi audit suffix không hoàn chỉnh, hoặc dưới mechanism uncertainty không
  bị loại bằng query, method có thể từ chối hoặc sai nếu contract bị vi phạm.

### #0052 independent confirmation

Fresh seed 52053: 80 case × 8 method, tám strata, 640 paired decisions. Protocol,
generator, runner, scorer và inputs/oracle/sensor được khóa trước chấm; runner
không đọc oracle. Unified đạt 77/80 exact, harm 0, coverage 77/80, preservation
78/80, 18 sensor reads, 69 guarded patch fields, 260 modeled operations và
median 21.574 µs Python CPU. Semantic #0051 đạt 68/80, harm 0, coverage 70/80,
preservation 76/80; Three-way 56/80; Owner 50/80; Direct24 42/80 overall.

Unified hơn Semantic +9 exact trong panel này, nhưng chưa có interval/population
claim. Trên endogenous stratum Unified và Direct24 cùng 10/10; khác biệt tổng
thể không chứng minh lợi thế solver. Direct24 là baseline đủ cho isolated
single-output finite response. Lợi ích còn lại trong panel đến từ ordered
event handling, safe action projection/controller condition và một-read
disambiguation; chưa có ablation đầy đủ để phân rã nhân quả của +9 điểm.
Missing-provenance stratum vẫn kém Owner: 7/10 so với 8/10, dù Unified không
gây harm và từ chối 3 ca.

### Runtime evidence và phần còn mở

Trên `stratus51`, AIOpsLab native evaluator được gọi trong cặp Original/Unified
mock rehearsal; cả hai báo `success=true`. STRATUS orchestration, NL2Kubectl,
ActionStack, rollback/recovery, retry, UID/RV guards, readback và terminal
record chạy thật. Mỗi arm có 10 request HTTP 500 khi fault còn hiệu lực; 10
request gửi ngay sau recovery cũng trả 500, còn probe ổn định sau đó trả 3/3
HTTP 200. Native evaluator chỉ xác nhận targetPort và pod health; không coi
điều đó là workload-success. Driver được script và inference backend là mock.
Unified rehearsal dùng ResponseComplete test fixture lấy từ write/readback,
không phải kube-apiserver audit feed. Runtime STRATUS vẫn gọi
`pre50/integration.py`/`WriteHistoryRecovery`: nó replay literal/predicate và
giữ guard/readback, nhưng **không gọi Direct24 để tái tính endogenous RHS**.
Unified causal recomputation hiện được kiểm chứng trong
`unified52_final/run.py`, chưa được nối vào runtime adapter. Vì vậy đây là
orchestration rehearsal, chưa phải xác nhận runtime audit provenance hoặc
endogenous mechanism bridge.

**Paper 1 hiện có thể bảo vệ claim hẹp:** trong finite declared family và
fresh 80-case panel này, Unified có correctness cao hơn các baseline tested
overall mà không ghi hại; trên endogenous single-response slice, Direct24 đủ
và hòa. Chưa đủ cơ sở cho claim generalization rộng, production safety, hoặc
submission-ready IJCAI 2027. Paid experiments vẫn NO-GO.

> **29/12/2026 · [#0020](#unified20).** Đã thử lịch sử trên kind. Quy tắc đơn giản vẫn ngang bộ học. Hai khóa trong cùng tiến trình có thể khiến đích không đạt được bằng restart. [Bàn giao](../../HANDOVER.md).

> **Cập nhật 28/12/2026 · [C5–C9](#codex-c5-c9).** C4 vẫn là mốc. C6 tìm được nhân chứng cho 25/27 lần gọi sai trên DEV nhưng không vượt C4 về gỡ, không vượt S về định vị ở phép kiểm chuyển bộ sinh h0. [Báo cáo và kiểm thử](codex_recovery/feasible/README.md).

> **28/12/2026.** Xem [vòng Codex C1–C4](#codex-c1-c4) và [báo cáo thực nghiệm](codex_recovery/README.md). Các mục 1–10 bên dưới lưu lập luận ngày 27/12. EXEC-27 đã triển khai và khóa 32 cơ chế theo CRITERIA_EXEC27.md, chưa có phán quyết.

**Bài toán:** Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics. **Parent:** STRATUS (NeurIPS 2025).
**Phiên bản:** v5 đang phát triển, 27/12/2026. Mọi số ở mục 6 phần "phát triển" là trên cơ chế đã xem, chưa phải xác nhận.

**Đích cố định.** Nhật ký D gồm trạng thái đầu s0, chuỗi sự kiện E và các ghi quan sát được. Bên ghi khác agent chạy theo cơ chế h* chưa biết. R_h(0) là trạng thái cuối khi chạy lại E với cơ chế h và bỏ mọi ghi của agent. Cần đưa hệ về R_{h*}(0), hoặc nói rõ phần nào chưa xác định được.

## 1. Current method and remaining limitations
| Bản | Biểu diễn bất định | Giới hạn chính |
|---|---|---|
| EXEC-17 | một chương trình LLM + khoảng ngưỡng, sửa từng ô | ghép ô thành trạng thái không tồn tại |
| EXEC-23 | thêm chọn thời điểm bù theo thành phần | chọn thời điểm đã hết dư địa (0,1 điểm) |
| EXEC-26 (khoá, trượt H4 và H6) | mẫu cơ chế + ngoại lệ tuỳ ý, luật trội | 98% hư hại còn lại ở nhóm "chưa biết" |
| v5a (ghép) | LLM khai không gian luật có lỗ, máy giữ chính xác mọi luật khớp | LLM neo vào dạng sai; đắt |
| v5b (đề xuất, chưa chạy) | một chương trình khớp + đối thủ có chủ đích | xem mục 9 |

## 2. Root-cause analysis (mười câu hỏi về EXEC-26)
1. **Vì sao đa số hơn trội?** Luật trội cho mọi giả thuyết, kể cả giả thuyết hiếm, quyền phủ quyết. Trong 10 nhóm đa số đúng mà trội sai, 9 nhóm có đáp án đúng bị ràng buộc này loại. Chiều ngược lại có 1 nhóm.
2. **Đa số khai thác gì?** Tần suất trong mẫu. Trên 153 nhóm chưa nhất trí và không có ⊤, kết quả đông nhất chiếm trung bình 90% phiếu, và đa số trùng chương trình LLM gốc ở 88% nhóm. Chưa tách được phần nào là tần suất, phần nào là thiên lệch của LLM và bộ sinh mẫu.
3. **Sáu ca vi phạm:** các cơ chế khớp với nhóm lỗi đều tự vi phạm bất biến. Ngoại lệ gán từng trường riêng nên tạo ra ghi không mạch lạc. Ghép nhóm không phải nguyên nhân đủ.
4. **Nhạy thứ tự mẫu:** chỉ hàng "một nghiệm" nhạy, vì nó lấy mẫu đầu tiên. Trội và đa số không đổi khi đảo mẫu. Vì vậy H3 phụ thuộc đối chứng này và không vững.
5. **Biểu diễn làm mất thông tin?** Có. Một ⊤ trong một mẫu phủ quyết cả nhóm. 1.531/1.561 ô còn lại thuộc nhóm có ⊤.
6. **Quyết định từng nhóm mất phụ thuộc toàn cục?** Về nguyên lý có, vì tham số luật dùng chung. Có nhân chứng chung trong mẫu cho mọi nhóm đã sửa ở 87/240 ca (đa số 88/240). Đây là cận dưới; tác hại chưa đo được.
7. **Thông tin hay thuật toán?** Kiểm toàn tập, với họ luật rộng có từ vựng đặc quyền: 97,2% hư hại EXEC-26 xác định được (EXEC-15: 92,3%; EXEC-23: 90,0%), 0 ô sửa sai trong cả 720 ca của ba bộ. Vậy phần lớn không phải giới hạn thông tin *khi biết từ vựng luật*.
8. **Xây được cơ chế tốt hơn không?** Được, và bằng cách đơn giản hơn dự tính: xem 9.
9. **Vượt đa số cả lý thuyết lẫn thực nghiệm?** Khi đủ bằng chứng, một chương trình được sửa cho khớp *vết hiện tại* đã gần chạm trần, nên thắng đa số EXEC-26 không còn là mốc có ý nghĩa.
10. **Hợp nhất EXEC-17/23/26?** Mục 8.

**Nguyên nhân bị bỏ sót từ EXEC-15 đến 26:** LLM có vòng phản hồi trên nhật ký *lịch sử*, nhưng mâu thuẫn với *vết hiện tại* không bao giờ được đưa lại cho nó. Dạng luật chưa lộ trong lịch sử vì thế không thể sửa. Trên cùng 6 cơ chế phát triển: chỉ thấy lịch sử 59,5%; sau khi sửa ở vết 0, chấm trên các vết sau 88,1%. Mức 99,6% còn nhờ tích luỹ qua 20 vết. Chưa có phép thử sửa độc lập từng vết trên EXEC-26, nên chưa quy được bao nhiêu phần khoảng cách của EXEC-26 cho vòng này.

## 3. Proposed architectural improvement
Hai loại "không biết" cần hai cơ chế khác nhau; EXEC-26 gộp chung vào ⊤.
- **Thiếu luật:** không giả thuyết nào khớp D. Lỗi tự lộ. Trả mâu thuẫn về nơi sinh giả thuyết.
- **Khớp mà sai:** nhiều giả thuyết khớp D nhưng cho R(0) khác nhau. Lỗi không tự lộ. Cần chủ động tìm **đối thủ**: cơ chế khác vẫn khớp D nhưng đổi quyết định sửa.

v5b (đã sửa theo Codex 98):
1. Tìm một chương trình h0, sửa tới khi khớp D.
2. Với quyết định sửa của h0, tìm **cơ chế đơn giản nhất khớp D mà cho trạng thái phục hồi cuối khác**. Khác ở một lần gọi trung gian là chưa đủ, vì khác biệt đó có thể bị ghi đè.
3. So độ phức tạp hai phía. Nếu đối thủ đơn giản hơn thì đổi quyết định. Nếu gần bằng nhau thì chưa sửa và nêu câu hỏi phân biệt. Nếu mọi đối thủ đều phức tạp hơn nhiều thì sửa.

## 4. Why the improvement should work
Lấy thêm mẫu LLM tìm giả thuyết *hay gặp*. Lỗi im lặng lại đến từ thiên lệch chung, nên các mẫu cùng sai. Đối thủ được tìm theo tiêu chí ngược: phải khác ở đúng chỗ quyết định. Đây là giả thuyết, chưa được kiểm.

## 5. Mathematical formulation and algorithm
H: các chương trình; V(D) = {h ∈ H : h khớp mọi quan sát của D}. Ô k được *xác định* nếu R_h(0)_k giống nhau với mọi h ∈ V(D).
- Nếu h* ∈ H thì sửa ô xác định không bao giờ sai. Hiển nhiên, không nhận là đóng góp.
- Nếu H không giới hạn, luôn dựng được đối thủ bằng một ngoại lệ tại đầu vào chưa thấy, nên không ô nào phụ thuộc đầu vào mới được xác định. Vì vậy cần giá mô tả.
- **Chi phí của từng đáp án** (Codex 98): C_k(a) = min { L(h) : h khớp D, R_h(0)_k = a }, với L là độ dài mã theo một ngôn ngữ cố định trước thí nghiệm, tính cả hằng số, điều kiện và ngoại lệ. Khoảng cách Δ_k giữa hai đáp án rẻ nhất xếp hạng độ tin; báo cả đường rủi ro theo độ phủ thay vì chọn một ngưỡng.
- Hết ngân sách tìm kiếm thì báo "chưa biết", không báo "đã xác định".
- Quyết định khi có trọng số: chọn trạng thái khả thi z* = argmin_{z ∈ {R_h(0)}} Σ_h p(h|D)·H(z, R_h(0)) (Codex 96), nên z* luôn do một cơ chế duy nhất sinh ra.

Máy suy luận chính xác (`supporting/stratus/ghep/may.py`): lỗ là miền giá trị; so sánh tách miền; phép tính giữ ký hiệu; chạy lại tách thế giới khi đầu ra bất đồng.

## 6. Experimental evidence
**Kiểm mã.** 180 phép so với vét cạn, 0 lệch. Thư viện viết tay đúng họ (oracle): 144/144 ca chứa sự thật. Codex 97 tìm 4 lỗi trong máy và 5 lỗi giao thức hoặc đối xứng; đã sửa, bốn lỗi máy có kiểm hồi quy. Các số dưới đây dùng máy đã sửa.

**A. Đủ bằng chứng (phát triển, 6 cơ chế, 120 vết, nối tiếp; mỗi vết tối đa 2 vòng sửa cho cả hai bên).**
| | Gỡ hư hại | Phá (% hư hại gốc) | Đúng trọn | Token ra |
|---|---|---|---|---|
| Một chương trình, sửa dần theo vết | **99,6 [99,2; 99,9]** | 0,1 | 117/120 | 38.940 |
| v5a ghép, trạng thái ít rủi ro nhất | 82,9 [55,6; 96,0] | 0,1 | 88/120 | 166.935 |
| v5a ghép, chỉ sửa ô nhất trí | 81,6 [54,7; 95,0] | 0,0 | 82/120 | (cùng trên) |

Token trên chưa gồm lần viết đầu. v5a ra kết quả ở 96 ca, cả 96 chứa sự thật. Nhưng trên chính 96 ca đó chương trình đơn sai 0 ô, v5a sai 12 (ít rủi ro nhất) và 28 (nhất trí). **v5a thua.** Prompt hai bên khác nhau, nên chưa tách được phần do biểu diễn và phần do cách hỏi.

Chương trình gốc chỉ thấy lịch sử: 59,5%. Sau khi sửa ở vết 0, chấm trên các vết sau: 88,1%.

**B. Ít bằng chứng (phát triển, 12 cơ chế, 1 vết mỗi cơ chế, 3 chương trình độc lập).**
| Bằng chứng | Khớp nhật ký | Khớp mà vẫn sai | Gỡ TB | Ca có bản sai | trong đó cả ba cùng một đáp án sai |
|---|---|---|---|---|---|
| Vết hiện tại, không lịch sử | 36/36 | **15** | 90,7% | 5/12 | **3** |
| Chỉ phần sau khi agent ghi | 35/36 | **24** | 75,3% | 9/12 | **4** |

**C. Bất định thật (oracle đúng họ luật, 360 ca).** Rút ngẫu nhiên một cơ chế khớp: sai ở 7% ca (có lịch sử), 15% (chỉ vết hiện tại), 72% (chỉ sau khi agent ghi; chỉ 171/360 ca tính được, nên con số có thể lệch). Không so trực tiếp được với B vì khác tập ca.

**C2. Lỗi im lặng ở bảng B đến từ đâu?** (oracle đúng họ luật, trên đúng các vết của B; Codex 98 và Claude tính độc lập, trùng nhau)
| Bằng chứng | Ô sai của bản khớp nhật ký | Đáp án sai mà mọi luật khớp trong họ đều loại | Đáp án sai vẫn khả thi |
|---|---|---|---|
| Vết hiện tại | 42 | **36** | 6 |
| Sau khi agent ghi | 111 | **78** | 33 |

Vậy phần lớn ô sai không phải do thiếu dữ liệu, *xét trong họ luật này*. LLM chọn dạng luật khớp nhật ký nhưng ngoài họ. Ở cơ chế 1307, oracle chỉ còn một đáp án mà cả ba bản vẫn cùng sai. Chưa chứng minh được thiên lệch của LLM là nguyên nhân duy nhất.

**D. Rút một dạng luật khỏi họ (oracle).** 2.822/3.200 lần tập nghiệm rỗng, tức là tự lộ. Trong 378 lần còn nghiệm, 16 lần sửa sai.

## 7. Comparison with previous versions
EXEC-26 đã khoá: 45,7%, đa số 46,3%, một chương trình 57,0%. **Không so ngang với bảng A:** khác cơ chế, vết và lượng thông tin LLM được xem. Kết luận khoá giữ nguyên.

## 8. What has been retained, modified and removed
- **Giữ:** đích cố định R(0) và chạy lại (EXEC-17/23); nguyên tắc chỉ sửa khi mọi giả thuyết trụ được đồng ý; trạng thái cuối phải do một cơ chế sinh ra.
- **Sửa:** vết hiện tại quay lại nơi sinh giả thuyết; "không biết" tách làm hai loại.
- **Bỏ:** ngoại lệ gán từng trường; luật trội; chọn thời điểm bù; yêu cầu LLM khai cả không gian từ đầu (v5a, trừ khi có bằng chứng mới).

## 9. Remaining scientific challenges
1. **Trên môi trường thử hiện tại, khi đủ bằng chứng, hầu như hết dư địa** (0,4%). Đây là tính chất của môi trường nhỏ này, không phải của bài toán.
2. **Phản ví dụ mạnh nhất cho v5b:** luật thật có ngoại lệ hiếm chưa lộ, còn luật sai đơn giản hơn và khớp trọn D. Ưu tiên đơn giản sẽ chọn sai; khi đó chỉ quan sát thêm mới giải được.
3. Đối thủ có thể gây báo động giả, làm mất lợi ích ở những ca vốn đúng.
4. Chưa có môi trường ngoài họ luật tự viết: trạng thái ẩn, luật đổi theo thời gian, hậu quả ra ngoài.
5. Tính mới chưa xác lập. Phần nền đã có: program sketching và CEGIS, version space algebra, Hypothesis Search, minimum Bayes risk. Gần nhất với bước đối thủ là đầu vào phân biệt trong [Jha và cộng sự, ICSE 2010](https://people.eecs.berkeley.edu/~sseshia/pubdir/icse10-TR.pdf) (Codex nêu, chưa đọc kỹ). Phần có thể khác: chọn theo hậu quả lên trạng thái phục hồi cuối, không theo đầu ra từng lần gọi.

## 10. Next concrete method-development iteration
**EXEC-27.** Phát triển trên 1300–1311 ở chế độ B, rồi khoá tiêu chí, rồi mới sinh 12 cơ chế mới.
- **Đối thủ mạnh nhất:** K chương trình độc lập, cùng tổng token, chỉ sửa phần đồng thuận. Thêm: K chương trình được yêu cầu "hãy đa dạng" nhưng không cho biết chỗ quyết định, để tách lợi ích của việc nhắm đích. Thêm hai đối chứng: tìm đối thủ khác ở lần gọi trung gian so với khác ở trạng thái cuối; sửa độc lập từng vết so với tích luỹ qua vết.
- **Phân tầng khoá trước bằng oracle:** ô xác định, ô mơ hồ, ca không tính được. Đo riêng khả năng phát hiện lỗi đồng thuận sai trên ô xác định.
- **Đo:** lỗi im lặng, hư hại gỡ được, ô đúng bị phá, báo động giả, và số câu hỏi cần để xử lý phần còn lại.
- **Bác bỏ v5b nếu:** với cùng token, lỗi im lặng không giảm so với K chương trình độc lập; hoặc mức giảm chỉ đến từ từ chối nhiều hơn (so ở cùng độ phủ).

## Core Methodological Contribution
**Chưa có đóng góp phương pháp được xác nhận.** Điều học được: lỗi phục hồi gồm loại tự lộ, xử lý được bằng vòng phản hồi đơn giản, và loại im lặng, mà lấy thêm mẫu có thể không phát hiện vì các mẫu cùng sai. Cơ chế nhắm vào loại thứ hai mới ở mức thiết kế.

<a id="codex-c1-c4"></a>
## 11. Codex C1–C4 · 28/12/2026 · DEV, không đổi EXEC-27

**Câu hỏi.** Nếu cố định chương trình h0 và không gọi thêm LLM, có thể xác định sự kiện đáng kiểm tra bằng ảnh hưởng lên trạng thái phản thực cuối không? Mọi số gỡ ở mục này dùng môi trường giả lập có thể chạy bên ghi thật b=1,2,3 lần, lịch chốt trước. Không phải hiệu quả tự sửa khi không có quyền hỏi.

**C1.** Với mỗi cơ chế h trong kho, giữ cùng h làm đích R_h và bên trả lời ở các id thuộc Q, còn lại chạy h0. Tìm Q tối thiểu tổng khoảng cách Hamming tới các R_h. Cách này giữ tương tác qua trạng thái. Trên DIV đạt 85,56% so với bất đồng 86,98% và giá trị từng lần hỏi 84,92%. Ở 1309, id 37 giúp gỡ bốn ô thật mà không mô hình nào dự đoán có lợi. Giới hạn ở chất lượng kho.

**C2.** Ép một điều kiện tĩnh luôn đúng hoặc luôn sai, kiểm toàn bộ nhật ký và yêu cầu đổi đích. Chỉ 7/178 biến thể đạt hai điều kiện. Gỡ 81,90%, thua chứng thực 88,55%.

**C3.** Đảo riêng một lần thực thi If/IfExp, chạy phần còn lại qua h0, ghi tập Δ các ô cuối thay đổi. Chọn lịch phủ nhiều ô có ít bằng chứng. Gỡ 86,31%. Việc cộng khả năng gây ảnh hưởng từ nhiều nhánh loại trừ nhau có thể đánh giá quá cao nơi dễ bị tác động.

**C4.** Với mỗi id i, S_i là số lần chứng thực nhỏ nhất theo đầu dò cũ. P_i = max_j |Δ_j|/(1+n_j), j là một lần thực thi điều kiện tại i, n_j đếm số lần gọi thật có cùng site và kết quả. Lấy b id theo S tăng rồi P giảm, phá hòa chung. Đây là nghiệm tối ưu của tổng P trong các lịch có vector chứng thực đã sắp nhỏ nhất từ điển. Tối ưu đại lượng thay thế không bảo đảm sửa đúng. Đầu dò không được xem là cơ chế thật. Dạng không trọng số cho cùng số lỗi theo seed và ngân sách trên DEV sau.

| Kiểm tra | Chứng thực | Chứng thực rồi sớm | C4 | C4 trừ sớm, điểm và CI 95% |
|---|---:|---:|---:|---|
| Sau khi agent ghi, 12 cơ chế | 88,55 | 90,29 | 91,50 | +1,21 [−0,78; 3,69] |
| Cả vết, cùng cơ chế | 95,98 | 98,23 | 98,23 | 0 |
| Hoàn tác một phần, 72 ca phụ thuộc | 88,68 | 90,43 | 91,79 | +1,36 [−0,73; 3,88] |

**Kết luận.** Cả bốn vòng không đạt tiêu chí vượt đối chứng đã đặt. C4 thắng sớm ở 3, hòa 8, thua 1 cơ chế trên sau. Chỉ 8/240 vết chuyển giao khớp h0 cũ. Không có bằng chứng tổng quát độc lập. Cơ chế đảo điều kiện kế thừa Zhang, Gupta và Gupta (ICSE 2006). Phần đang đánh giá là dùng ảnh hưởng cuối chưa có nhãn để chọn nơi hỏi dưới ràng buộc chứng thực. Xem [phân rã TGTA, công thức, đối chứng, nguồn và giới hạn](codex_recovery/README.md). Câu hỏi tiếp theo là cách ràng buộc thay đổi cơ chế khả thi xuyên nhiều vết, đặc biệt khi lỗi ở phép tính hoặc thiếu nhánh.

<a id="codex-c5-c9"></a>
## 12. C5–C9 · Ảnh hưởng dưới ràng buộc quan sát

**C4, chẩn đoán thăm dò.** S hòa ở biên 23/36, P phân biệt 20/36, chỉ 5/36 khác lỗi so với chọn sớm. 1305 thắng 2 ô và 1309 thua 2 ở b=1. Tại 1309, P(48)=2,5 lớn hơn P(37)=0,67 nhưng lợi ích thật 2 so 4. Bỏ bốn seed h0 đúng chỉ để chẩn đoán cho hiệu +1,71 [−0,97; 5,43]. Toàn bộ 0,11 điểm lợi của tổng ảnh hưởng đến từ 1310, b=3. Không thay kết luận khóa.

**Biểu diễn.** Mỗi cơ chế h phải giải thích tất cả ghi factual trên prefix quan sát. R_h là đích theo h. Y_h(Q) dùng h ở Q còn lại h0. Phân biệt A là khối lượng h khác ghi, B là độ lệch cuối kỳ vọng khi hỏi một lần, C là kỳ vọng H(h0 cuối,R_h) − H(Y_h(Q),R_h). Với một id, |C| ≤ B, C có thể âm. Thực tế 27 lần khác ghi, 24 lần đổi đích khi thay một lần, 16 lần có lợi, 7 có hại, 4 hòa. Hỏi thật chỉ trong mô phỏng.

### C5 · Tích các hàm bên ghi
Tách DIV theo writer và lấy tích các hàm khớp, mỗi thế giới cố định suốt vết. Tối ưu C trên lịch tĩnh bằng quỹ đạo ghép. Ba seed có thêm trạng thái cuối nhưng không đổi lịch ở 12/12. Gỡ 85,56%, bằng C1 DIV. Thiếu hàm ngoài kho.

### C6 · Tổng hợp nhánh có ràng buộc
Thư viện 12 h0 DEV. Với từng donor f, một writer và điểm u khác h0, chọn hội tối thiểu tối đa hai literal từ đầu dò hai hàm, đúng ở u và sai ở mọi quan sát f mâu thuẫn. Dùng f nếu hội đúng, ngược lại h0. Kiểm toàn bộ nhật ký. Khác F2 ở việc chuyển cả giao dịch và khai thác chữ ký cặp hàm; không nhận tính mới của học luật có điều kiện. Tăng từ 8/27 lần sai được phát hiện ở C5 lên 25/27, đồng thời có 48/256 báo động giả. C6 gỡ 89,85%, hơn donor không guard 7,37 [0,61; 13,23], kém C4 1,66 điểm [−7,39; 3,59] theo hiệu C6 trừ C4. Không hỏi, medoid C6 chỉ gỡ 66,23% so h0 75,50%. Risk75 DEV 1,13% nhưng không chuyển thành thắng S ở kiểm tra mới.

### C7 · Quyết định sau khi nhận câu trả lời
Chia thế giới theo transcript, tối thiểu Hamming trong lớp giữa trạng thái lai và các đích. Không tăng rủi ro trong kho, có thể tăng lỗi thật. Gỡ 83,84%, kém C6 6,00 điểm. Ngoài kho 16,6/36 trung bình qua phá hòa. Giữ phép phân lớp cho chẩn đoán.

### C8 · Chính sách thích nghi
Bellman trên (thời gian, trạng thái lai, thế giới cùng transcript, ngân sách). Dừng hỏi khi hết giả thuyết. Lỗi trong kho 24,36 → 21,64. Gỡ thật 84,77%, tĩnh cùng dừng 85,21%, tĩnh đủ lượt 89,85%. Chỉ dùng 58/72 lượt. Không kết luận thích nghi vô ích ngoài kho này.

### C9 · Lập lại kế hoạch trên hậu tố
Sau mỗi câu trả lời, neo lại cả hai quỹ đạo tại trạng thái hiện tại, giữ các h khớp nhật ký gốc. Dùng 72/72, gỡ 89,18%, thua C6 0,66 điểm do 1306 ở b=3. Trạng thái neo có thể sai. Không thay C4.

### Giới hạn và kiểm chuyển giao
Trên 232/240 vết không khớp, 1.222 lỗi đầu ra ngay cả khi cấp prefix thật. C4 stress gỡ 58,59%, C3 60,23%. Không còn ứng viên C6 cũ trên cả 12 seed sau hai vết bổ sung. Biết họ luật, thêm 0/1/2/5 vết cho xác suất khớp vết mới trung bình 17,98/40,55/65,50/82,78%. Trần 94,70% chỉ cho lịch truy vấn và h0 cố định trên DEV, hỏi hết gỡ 100%.

Đã khóa phép thử C6 rủi ro 75% trên 64 luật mới, h0 rút từ họ luật đã biết. Một vết, C6 2,55%, S 2,51%, hiệu +0,03 [−1,59; 1,63] tính trước làm tròn. Không đạt. Không coi đây là kiểm chứng trên h0 LLM. Tiếp theo tập trung vào không gian cơ chế giữ được nghiệm qua nhiều vết và dự báo đúng phản hồi ngoài vết. Xem [thuật toán, sơ đồ, độ phức tạp, ablation, giới hạn và nguồn](codex_recovery/feasible/README.md).

## C10 và C11 · DEV đa vết
Trong codex_recovery/multitrace, C10 học cây giao dịch theo bản ghi với giá trị tuyệt đối. C11 tổng hợp biểu thức số rồi phủ tham lam và phân nhánh theo nhãn. Cùng 120 lượt nối tiếp, sai 836 và 205 ô trên 1246 so với 5 của chương trình sửa dần. Khớp factual chưa giải quyết được việc gán nhãn đồng nhất cho các điểm có nhiều biểu thức đúng. Xem nhật ký 0006.

## 28/12/2026 · C12 và kiểm toán STRATUS
C12 trì hoãn chọn biểu thức đến khi vùng có nhân chứng chung. Trên 24 cơ chế mới ở 5 vết giảm lỗi 42 → 12 trên 294 so với C11. Chuỗi DEV vẫn thua sửa dần 60 so với 5. [Nhật ký](../../codex/0006_2026-12-28_da-vet.md).
[Audit STRATUS](../../codex/0007_2026-12-28_stratus.md) xác định EXEC và C chưa đối đầu hệ gốc. Chạy component offline ghi nhận payload cũ và báo thành công dù apply bị từ chối. Chưa xác nhận mất cập nhật trên Kubernetes. Tách sửa lỗi khỏi thuật toán và benchmark mở rộng.

## C13–C16 · Khi nào cần phục hồi hậu quả ngoài đối tượng gốc?

### 1. Hiện trạng và giới hạn
STRATUS giữ diagnosis, mitigation, LLM, prompt, validation, retry. Đơn vị undo là action trong stack. A1–A3 giúp giải thích đích checkpoint. Các thay đổi độc lập và controller có ký ức khiến đích bỏ action khác checkpoint. [Kiểm toán cũ](../../codex/0007_2026-12-28_stratus.md). [Mã và dữ liệu](codex_recovery/parent13/). Đây là nghiên cứu cơ chế, chưa tái lập điểm paper.

### 2. Nguyên nhân và bằng chứng ngoài simulator
L1 không có tác nhân khác, lỗi exit code là engineering. L2 ghi trường độc lập, field diff đã đủ nếu biết đúng tập ghi và không có hậu quả khác. L3 ghi đè cùng trường đòi hỏi phát hiện ABA, khi live bằng post vẫn có thể có lần ghi hợp lệ mới. Ghi có phụ thuộc phải phân loại theo L4–L5 dù cùng trường. L4 một controller, L5 nhiều controller liên tiếp. Sau undo cần phân biệt cạnh sẽ tự hội tụ trong hạn với đầu ra tồn tại lâu hơn. Đó là giả định mới ngoài undo A2, không phải phản ví dụ cho định lý gốc.

Đọc [Deployment sync](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go#L301), [ReplicaSet](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/replicaset/replica_set.go#L629), [HPA](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/podautoscaler/horizontal.go#L1003) và [StatefulPodControl](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/statefulset/stateful_pod_control.go#L140). Deployment scale ReplicaSet, ReplicaSet điều chỉnh Pod. HPA lưu lịch sử recommendation nên hai trạng thái hiện tại giống nhau có thể có tương lai khác. StatefulSet có thể tạo PVC khi scale, mặc định [giữ PVC khi giảm replica](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention). PVC còn lại không tự động là thiệt hại, không xóa volume theo suy luận này.

[AIOpsLab](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/orchestrator/problems/scale_pod/scale_pod_social_net.py) dùng [inject_virtual](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/generators/fault/inject_virtual.py#L49) scale Deployment về 0 và kiểm desired/available về 1. Đường L5 có sẵn, nhưng lỗi được inject trước agent khác hậu quả do agent tạo. Chưa ghim fork xlab. [ITBench](https://github.com/itbench-hub/ITBench-Scenarios/tree/main/sre) dùng Ansible. [Bản dữ liệu công khai Scenario 38](https://huggingface.co/datasets/ArtificialAnalysis/ITBench-AA) mô tả HPA sai cấu hình. Chưa xác minh mã injector chi tiết hoặc nó thuộc 18 task paper. Chưa có tần suất L1–L5 trong các lượt rollback thật.

### 3. Kiến trúc thay đổi
~~~mermaid
flowchart LR
 subgraph Parent
 M[Mitigation] --> S[ActionStack] --> U[Undo agent] --> R[RollbackTool pop] --> X[Apply hoặc delete]
 end
 subgraph Proposed
 N[Mitigation] --> T[Stack và nhật ký phiên bản] --> V[Undo agent] --> W[RollbackTool peek]
 W --> H[Miền phản thực theo writer]
 H --> P[Chỉ sửa phần nhận dạng được]
 P --> Q[Kiểm phiên bản và xác minh hội tụ]
 Q --> Z[Xác nhận hoặc giữ node]
 end
~~~
Mỗi node giữ UID, RV, before/after patch qua GET và phản hồi API. Lấy live từ GET, thứ tự theo watch trên từng resource, liên kết theo ownerReferences và audit nếu có. managedFields là tín hiệu sở hữu, chưa đủ để xác định writer cuối hoặc biết đã đọc gì. Cần instrumentation controller hay replay cô lập để kiểm tra input, nhánh và cơ chế tự hội tụ. Không so sánh RV giữa tài nguyên. Nếu log đứt, tránh chứng nhận. Không giả định UID, provenance hoàn hảo, tín hiệu ngoài u hoặc thời gian hội tụ luôn quan sát được. Prototype hiện nhận chúng qua fixture. Chỉ áp dụng trên ConfigMap cục bộ.

### 4. Core Methodological Contribution
[RETRO, OSDI 2010](https://www.usenix.org/legacy/events/osdi10/tech/full_papers/Kim.pdf) cung cấp ý tưởng đồ thị hành động và replay chọn lọc. Ở đây xét tập writer có thể phù hợp dữ liệu và cả hành vi tự điều chỉnh sau rollback. Đọc A chỉ tạo cạnh tiềm năng. Cần sửa B khi giá trị cuối khác đích sau khi đã tính cả hội tụ, quyền ghi và ràng buộc. Một writer max(A,u) có đọc A nhưng khi u đủ cao tác động bằng 0. Khi A=3,u=3,B=3, copy(A) và trả u đều đúng. Nếu bỏ action đưa A về 1, hai đích là 1 và 3. Không thể chọn một giá trị B tĩnh bảo đảm cả hai. Nếu controller tự tính lại thì sửa A có thể đúng ở cả hai thế giới. Đây là phân biệt disagreement, impact và utility của can thiệp. Chưa nhận tính mới cho selective replay hay version space.

### 5. Hình thức hóa và thuật toán
Trên chuỗi writer riêng biệt, H_j={f | f(x,u)=y với mọi quan sát j}. Cho h trong tích H_j, đích T_h là replay bỏ action nhưng giữ đầu vào ngoài. E_h(p) là tập ô sai so T_h sau patch p và một lượt reconcile theo thứ tự topo. g là sửa gốc có kiểm quyền.
- C13 áp giá trị chung của mọi T_h lên từng trường, kể cả trường sắp hội tụ.
- C14 duyệt tập con patch chung nhỏ nhất sao cho mọi E_h rỗng. Nếu không có thì giữ toàn bộ. Mất lợi ích khi chỉ một trường chưa rõ.
- C15 yêu cầu E_h(p) ⊆ E_h(g) với mọi h. Tối thiểu hóa lần lượt max |E_h|, tổng |E_h|, số ghi. Tổng phụ thuộc số cách biểu diễn. Tìm kiếm O(2^d d ∏|H_j|).
- C16 (project) đặt V0 là singleton giá trị gốc sau g. Tính Vj={f(x,u_j) với x thuộc V trước, f thuộc H_j}. Bỏ qua ghi nếu cạnh tự reconcile. Nếu cạnh tồn lưu và Vj singleton thì sửa về giá trị ấy. Nếu đa trị giữ nguyên và đánh dấu chưa hoàn thành. Nếu H rỗng dừng. O(Σ |H_j| |V trước|) sau lọc. Quy nạp trên chuỗi cho tập giá trị chính xác khi chọn writer độc lập, u cố định. Nếu mọi cạnh tồn lưu có đích xác định, từng cạnh tự hội tụ sẽ nhận đúng input và cho đúng output. Không mở rộng bảo đảm sang DAG có phụ thuộc chung, vòng lặp, writer lặp hoặc nhiều trường cần giao dịch. So sánh C15 và C16 là kiểm tra hữu hạn, chưa phải định lý tương đương chung.

### 6. Thực nghiệm
A chưa chạy. B offline dùng stack, rollback tool và generator gốc với stub từ probe, snapshot giả lập và kubectl 1.34.1 patch --local cho nhánh mới. 8 ca × 4 nhánh. Khi từ chối, original pop và báo thành công, Checked giữ node. Khi RV cũ, JSON Patch test chặn ghi. L5 ở fixture cho payload cũ (1,0,0,0), three-way (1,3,3,1), C16 (1,1,1,1). Một ConfigMap, không xác nhận kết quả apply thật. Checked chỉ hỗ trợ đường YAML một đối tượng. Chưa có multi-object commit hay kiểm health thật.

C gồm 1208 dòng có cặp lặp. Mỗi chế độ lịch sử có L1 một, L2 một, L3 hai, L4 24, L5 576. L4/L5 có cả đối chứng không có hiệu ứng. Mỗi cạnh chọn copy, trả u, max, u từ 1 đến 4 và cờ tự hội tụ. Tất cả L4–5 có thêm D hợp lệ trên root. Do đó snapshot toàn root luôn mất D và từ chối khi RV thay đổi luôn bỏ sót sửa gốc. Đây là stress test, không dùng kết quả đó để tuyên bố vượt STRATUS. Với 0 ví dụ bổ sung:

| Cách | Đúng /600 | Ô sai | Phá ô đúng | Vi phạm cạnh trước hội tụ | Ghi hạ nguồn |
|---|---:|---:|---:|---:|---:|
| Snapshot mô phỏng |0|858|600|150|0|
| Version nghiêm |0|1044|0|0|0|
| Field, three-way, ownership hoặc conflict |414|258|0|150|0|
| Một writer khớp đầu tiên |471|170|118|123|656|
| C13 |489|147|0|93|186|
| C14 |405|396|0|129|78|
| C15 và C16 |489|147|0|168|93|

Invariant ở đây chỉ là số phương trình cạnh active chưa thỏa trước reconcile. Sau một sweep bằng 0 theo thiết kế. D được giữ ở 600/600 trừ snapshot. C16 phải chấp nhận nhiều bất nhất tạm thời hơn C13. L3 three-way đúng 1/2, owner 2/2 nhờ thông tin writer lý tưởng. C16 trung bình 2,1 µs, C15 13,17 µs trong lần chạy này, không gồm cluster. Không có LLM hay retry tác vụ, task success, token và retry thực chưa đo.

### 7. So sánh và phản ví dụ
C16 so three-way trên toàn cạnh tự hội tụ cùng đạt 156/156. Mọi cạnh tồn lưu 108/156 so 78/156. Hỗn hợp 225/288 so 180/288. C16 xác nhận 405/600 và đúng thêm 84 ca chưa chứng nhận. Hai ví dụ đối chiếu (1,3),(3,1) phân biệt hoàn toàn ba luật nên 600/600 là điều kiện thuận lợi nhân tạo, lookup chỉ đạt 435/600. Thêm min và hằng 1..4 vào miền, C16 giảm về 414/600 với một vết, 522/600 khi thêm hai ví dụ. Khi writer đầu thực ra luôn trả 3, miền hẹp xác nhận sai 46/200 rồi 62/200. Miền rộng 0 xác nhận sai trên tập này, nhưng sửa gốc cũng đủ. Không coi kết quả trên là xác nhận độc lập. [Bảng stress](codex_recovery/parent13/stress.txt).

### 8. Giữ và bỏ
Giữ replay, phân biệt ảnh hưởng và khả năng sửa, counterexample khả thi, yêu cầu consistency. Không đưa C4/C6 vào runtime hay chuyển chương trình DEV sang Kubernetes. 5/1246 của baseline sửa dần là trên schema khác. Chỉ dùng làm world model sau kiểm tra factual trên controller thật. Không có đường gọi luật thật từ recovery.py.

### 9. Thách thức còn lại
Mất lợi thế khi nới miền là bottleneck nhận dạng. Cả phiên bản hẹp và rộng vẫn biết sẵn cấu trúc đường, lịch hoạt động và nhận được input exogenous. Cần phân biệt hội tụ chậm với hậu quả không tự đảo. Thêm bằng chứng có thể tăng tự tin sai ngoài họ. Cần từ chối chứng nhận nếu không xác lập điều kiện mô hình. Không dùng patch tùy ý với PVC/Pod do controller quản lý.

### 10. Vòng tiếp
Đo trace thụ động trước, từ root patch đến ổn định trên AIOpsLab scale và target-port, ghi nhận UID, actor, gap và thời gian. So với sửa root + chờ đúng cùng deadline. Chỉ đi sâu nếu còn sai lệch hợp lệ cần khắc phục. Trên replay cô lập, chọn cặp history khiến hai writer khớp factual bất đồng về hành động sửa tối thiểu. Chấm trên cơ chế chưa xem, không dùng EXEC-27.
## C16 · Nhận dạng hành động phục hồi dưới bất định về hội tụ

### 1. Phương pháp hiện tại và giới hạn
Mục tiêu tiếp tục STRATUS, xét tối thiểu hóa số trường agent phải can thiệp để đạt trạng thái không có hành động lỗi, dưới hạn quan sát xác định trước. Không đồng nhất điều này với số request, health hay thành công trên benchmark. [Mã và raw output](codex_recovery/c16_decision/). Mọi thí nghiệm ở đây đều là mô phỏng hoặc thành phần offline. C16 gốc nhận cờ active chính xác. Vòng này bỏ cờ này khỏi bộ chọn bằng chứng. Không sửa EXEC-27.

### 2. Phân rã nguyên nhân
[paired.py](codex_recovery/c16_decision/paired.py) tái tạo 1.208 dòng, lấy 600 L4–5 không ví dụ bổ sung. Mỗi phương pháp có cùng bốn mốc gồm can thiệp đầu, một lượt topo, sửa bổ sung, lượt topo cuối. Wait dùng root repair, chờ một lượt, rồi áp mọi giá trị xác định từ C13 còn khác live. Không đếm ghi nếu giá trị không đổi. Đơn vị là một trường, mỗi lần sửa tính riêng. Invariant là phương trình của cạnh active, không phải kiểm tra sức khỏe Kubernetes.

| Phương pháp | Đúng cuối | Ghi trực tiếp | Tổng ghi | Ô sai tại 4 mốc | Vi phạm tại 4 mốc | Hoàn tất bền vững lần đầu ở từng mốc |
|---|---:|---:|---:|---|---|---|
| Sửa gốc |414|600|786|444/258/258/258|150/0/0/0|300/114/0/0|
| C13 + gốc + chờ + sửa còn lại |489|702|897|444/258/156/147|150/0/9/0|300/114/66/9|
| C13 |489|786|897|258/147/147/147|93/0/0/0|414/75/0/0|
| C15, C16 |489|693|897|351/147/147/147|168/0/0/0|348/141/0/0|

Thời điểm là pha logic, chưa có độ trễ giây. C16 đạt trạng thái đúng bền vững sớm hơn wait ở một số ca, tiết kiệm 9 lần ghi trực tiếp, chuyển việc sang controller. C13 chủ động còn hoàn tất sớm hơn C16. Tổng ghi bằng nhau giữa ba cách. Với hai ví dụ, wait/C16 cùng đúng 600, ghi trực tiếp 858/822, tổng cùng 1044. Xem [paired.txt](codex_recovery/c16_decision/paired.txt).

Gốc + chờ → C13 + chờ đo lợi ích của suy luận phản thực **có điều kiện theo miền hẹp** (+75). C13 → C16 đo lợi ích từ bỏ can thiệp tự hội tụ (−93 lần ghi trực tiếp, 0 ca đúng thêm). Global consistency C15 không tăng số ca đúng ở chuỗi này. Nới miền làm mất 75 ca lợi thế ở một vết. Không cộng các hiệu ứng thành đóng góp độc lập. Chưa chứng minh C16 có năng lực phục hồi cuối vượt wait trên chuỗi cũ.

### 3. Kiến trúc cải tiến
~~~mermaid
flowchart LR
 A[ActionStack và quan sát factual] --> B[Tập thế giới phù hợp]
 B --> C[Replay chung tham số]
 C --> D[Miền kế hoạch phục hồi]
 D --> E{Đủ chứng cứ}
 E -->|Chưa| F[Chọn lịch sử làm rõ quyết định]
 F --> B
 E -->|Có| G[Patch có điều kiện]
 G --> H[Đợi xác minh độc lập trước khi pop]
 E -->|Hết ngân sách| I[Giữ node]
~~~
Giữ agent chẩn đoán, mitigation, prompt và retry. C16 áp dụng trên đường, graph.py là bộ giải tham chiếu riêng cho DAG nhỏ. Chưa tích hợp graph.py vào vòng truy vấn hay controller thật.

### 4. Core Methodological Contribution
Kế thừa [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html) về miền quyết định giao nhau và [Zhang et al., ICML 2022](https://proceedings.mlr.press/v162/zhang22ab) về phản thực chỉ nhận dạng một phần. Thay việc tìm một thế giới đúng duy nhất bằng tìm patch chung với điều kiện hội tụ được định nghĩa rõ. Không kế thừa bảo đảm xấp xỉ của các bài đó.

Gọi H là các thế giới phù hợp, T_h là đích phản thực, F_h(p) là trạng thái sau can thiệp và lịch điều chỉnh, P_h là tập patch có F_h(p)=T_h. Tách bốn câu hỏi:
- Nhận dạng mô hình khi còn một cơ chế trong miền. Chỉ số model ở đây còn yêu cầu cả thời điểm phản ứng.
- Nhận dạng trạng thái khi mọi T_h giống nhau.
- Nhận dạng hành động đủ khi giao các P_h khác rỗng. Hành động tối thiểu chung theo từng thế giới mạnh hơn, cần giao của các tập argmin số ghi khác rỗng. Trong chuỗi này mỗi h có một patch tối thiểu, chỉ số exact.
- Nhận dạng sự cần thiết khi tập vị trí bắt buộc can thiệp đồng nhất (need). Biết phải sửa B nhưng B có thể là 1 hoặc 2 thì chưa có giá trị chung. Ngược lại, nếu B sẽ tự điều chỉnh ở mọi h, sửa gốc là đủ ngay khi T_h(B) khác nhau. Nếu B tự sửa ở một thế giới và tồn lưu ở thế giới khác, ghi B có thể đủ cho cả hai nhưng thừa ở một thế giới.

### 5. Lý thuyết và thuật toán
**Điều kiện đủ C15 = C16.** Chuỗi hữu hạn, mỗi nút có một cha, writer xác định, độc lập giữa nút, H là tích khác rỗng của các miền cục bộ, cùng tín hiệu ngoài và hàm ở factual, replay và settle. Biết trước nút nào ghi đè hoàn toàn theo thứ tự topo và nút nào giữ nguyên. Đích tính theo replay. Chỉ cho phép patch các giá trị đích chung khác live như C15. Mỗi ghi có chi phí dương. Tách chuỗi thành các đoạn bắt đầu bằng gốc hoặc nút tồn lưu, sau đó là các nút tự hội tụ. Sau một sweep ghi trực tiếp lên nút tự hội tụ không đổi kết quả, luôn tốn thêm. Với đầu đoạn có đích chung khác live, sửa nó đưa cả đoạn về đúng đích trong từng thế giới bằng quy nạp. Không ảnh hưởng đoạn kế tiếp. Bỏ sửa làm sai ít nhất đầu đoạn trong mọi thế giới, nên bị trội nghiêm ngặt. Đầu đoạn có đích không chung không được ghi theo lớp patch này. Vậy C16 đạt điều kiện không tăng tập lỗi của C15 và tối ưu bộ ba mục tiêu của C15. Độc lập bảo đảm propagation cục bộ cho đúng miền vì mọi lựa chọn tiền tố có thể ghép với mọi hàm tiếp theo. Lập luận còn áp dụng cho rừng phân nhánh không nhập lại, không buộc chung chi phí. Không suy rộng từ việc trùng 1.208 ca.

**Phản ví dụ và sửa biểu diễn.** [graph.py](codex_recovery/c16_decision/graph.py) giữ một định danh thế giới chung khi tính mọi nút, tối ưu trên tập lỗi sau settle. B=C=h khi bỏ action, với h là bit ẩn. D=B XOR C luôn 0. Tích hai biên B,C sinh thêm D=1 giả. Ví dụ thứ hai, factual A=B=C=1, D=B XOR C=0. B tồn lưu có đích h, C tồn lưu có đích 0. Chỉ sửa C làm D=1, phá D vốn đúng nếu h=0. Solver loại patch này theo ràng buộc C15. Đường có writer dùng chung tham số cũng phải giữ ràng buộc chung. Với vòng lặp x←1−x không có điểm cố định nhị phân, quy nạp topo không còn đúng. Với trạng thái ẩn y←max(y,x), trả x về cũ không xóa ký ức. Cần đưa bộ nhớ và lịch vào thế giới, trải theo thời gian hữu hạn hoặc chứng minh hội tụ riêng. Chưa triển khai solver vòng lặp tổng quát.

**C16 với thời gian chưa biết.** Mỗi h gồm hàm f_j và thời điểm d_j trong {1,2,quá hạn}, điều chỉnh theo thứ tự topo tại hạn 2. Tại vị trí j lấy tập yêu cầu W_j={T_h(j) với h còn phù hợp và d_j quá hạn}. Nếu rỗng để controller sửa. Nếu singleton sửa khi khác live. Nếu có hai giá trị, không có patch tĩnh chung tại vị trí đó. Điều kiện cần do giá trị tồn lưu không bị ghi đè, đủ do quy nạp topo. Như vậy khi có chứng nhận, số ghi là nhỏ nhất trong các patch chung. Khi không có, mô phỏng chấm cả sửa từng phần, adapter thực nghiệm giữ node và từ chối ghi. Không được chuyển recovery rate mô phỏng thành success của adapter. Nếu không tin lịch sử phản ánh độ trễ hiện tại, cho phép mọi cạnh quá hạn. W_j trở thành toàn bộ miền đích. Chi phí tăng nhưng tránh lấy lịch cũ làm bảo đảm.

**Lấy bằng chứng.** Hai điểm (1,3),(3,1) của C13–16 được gắn cố định cho từng writer trong parent13/experiment.py. Không dùng nhãn từng cơ chế để chọn, nhưng biết họ và dùng chính hàm thật sinh kết quả. Hai cặp phân biệt copy, trả u và max. Thí nghiệm mới có sáu bản ghi quá khứ khả dụng. Biết chỉ mục writer, x trước, z sau, u và thời gian t. Một lần đọc trả một số f(x,u) hoặc f(z,u) tùy thời gian, không trả loại controller. Tất cả cùng trần 0/1/2 lần đọc, có thể dừng sớm. Recent dùng cuối thứ tự archive ngẫu nhiên, diverse dùng khoảng cách Hamming, model tối đa entropy câu trả lời, necessity giảm số loại patch tối thiểu, oracle xem hết sáu nhãn rồi chọn tập con ưu tiên chứng nhận. Oracle này là trần chứng nhận, không tối ưu recovery thực. C4 yêu cầu trace predicate chương trình, C6 yêu cầu mã donor và replay kiểu cũ, không có giao diện tương đương nên không gắn tên hai baseline đó cho proxy.

decision.py chia H theo câu trả lời khả thi. Tổn thất lá là bộ ba tổng số thế giới còn lỗi, tổng ô sai, số ghi nhân |H| của patch quy tắc trên. V(H,b)=min theo thứ tự từ điển giữa dừng và min_q Σ_y V(H_qy,b−1). Dừng sớm khi đã bảo đảm đúng, không truy vấn thêm để giảm ghi. Trọng số đều trên mô hình hữu hạn, nhạy việc đếm lặp. Dynamic programming tối ưu lựa chọn truy vấn cho quy tắc lá và điều kiện dừng này, không chứng minh tối ưu mọi chiến lược. robust.py đổi tổn thất lá thành |H| nếu chưa xác định được đích và 0 nếu xác định, cho phép trễ bất kỳ ở lượt hiện tại. Quy mô xấu nhất tăng theo số thế giới và số cây truy vấn, chỉ phù hợp tập nhỏ. Không dùng ground truth để chọn q. Sim cung cấp nhãn cho bản ghi sau khi q đã được chọn.

### 6. Bằng chứng thực nghiệm
[protocol.md](codex_recovery/c16_decision/protocol.md), [scores.txt](codex_recovery/c16_decision/scores.txt), [verify.txt](codex_recovery/c16_decision/verify.txt). 360 episode mới cùng họ 8 hàm, khác phân phối DEV, tối đa hai cạnh. Không so trực tiếp với 600 ca cũ. Dữ liệu cũ mở rộng miền và ẩn thời gian, 563/600 đúng với decision b=2.

| Bộ chọn | Đúng b=1 | Đúng b=2 | Chứng nhận b=2 | Tổng lượt đọc b=2 |
|---|---:|---:|---:|---:|
| Không hỏi |324|324|174|0|
| Ngẫu nhiên |341|347|297|720|
| Gần nhất |334|341|297|720|
| Đa dạng |339|346|308|720|
| Entropy mô hình |343|351|331|499|
| Theo tập hành động tối thiểu |346|352|337|526|
| Theo kết quả phục hồi |348|355|328|253|
| Oracle archive |347|355|345|xem hết 2160 nhãn|

Decision b=2 nhận dạng 5 mô hình, 282 trạng thái, 306 patch tối thiểu theo từng thế giới và 306 tập vị trí. 46 ca chứng nhận được patch chung khi chưa xác định trạng thái. 22 chứng nhận chưa xác định patch tối thiểu theo từng thế giới. Dùng 0/1/2 lượt ở 190/87/83 ca. So model thắng 4 thua 0, p ghép cặp hai phía 0,125 ở mức episode, chưa đủ bằng chứng vượt. Đây là các cấu hình lặp lại hữu hạn, không suy rộng ra quần thể controller. Duyệt mọi patch trên giá trị 1..4 kiểm tra 960 lá được policy b=2 ghé qua, xác nhận khả thi và chi phí tối thiểu khi có chứng nhận.

### 7. Thử thách lịch phản ứng và vòng cải tiến
Khi mọi controller hiện tại quá hạn, 53/328 xác nhận trước đó sai ở 360 ca. [Khóa phép kiểm tiếp](codex_recovery/c16_decision/confirm.md) rồi chạy 480 seed mới cùng họ. Mỗi cặp dùng cùng archive, so lịch ổn định với lịch trễ toàn bộ.

| Bộ chọn và giả định | Đúng ổn định | Đúng trễ | Chứng nhận | Xác nhận sai khi trễ | Ghi trực tiếp | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| Random theo lịch cũ |462|371|387|56|524|960|
| Entropy theo lịch cũ |465|369|432|84|529|688|
| Decision theo lịch cũ |474|370|441|91|531|348|
| Decision cũ + bảo vệ lịch |474|426|373|0|594|348|
| Robust chọn theo hạn |472|462|438|0|631|413|
| Entropy + bảo vệ, bổ sung |465|449|411|0|611|688|
| Random + bảo vệ, bổ sung |462|411|353|0|567|960|

Tách hiệu ứng. Loại xác nhận sai trong phép thử này đến từ giả định cho phép mọi cạnh trễ. Đổi logic truy vấn trên cùng lớp bảo vệ tăng 36 ca đúng khi trễ so giữ nguyên truy vấn, thêm 37 ghi, 65 đọc, mất 2 ca ổn định. So entropy có bảo vệ, tăng 13 ca khi trễ. Hai hàng cuối exploratory sau khóa. Không giải quyết misspecification hàm ngoài miền. Tất cả kết quả mô phỏng cho phép patch từng phần và ghi trên trường giả định có quyền.

### 8. Tích hợp và phạm vi giữ lại
[adapter.py](codex_recovery/c16_decision/adapter.py) tái sử dụng lớp RollbackTool, ActionStack và adapter offline, mock CrewAI, JSON Patch bằng kubectl --local trên ConfigMap, 12 ca × 2 phiên bản. 11 pending validation, 11 conflict, 2 unresolved. Không pop khi chưa có xác minh ngoài. Chưa chạy Kubernetes. git ls-remote chưa phân giải được github.com, Docker socket từ chối, kubectl chưa có context. Không dùng API trả phí.

### 9. Bất định không thể loại bỏ từ một prefix
Với bất kỳ cửa sổ hữu hạn, writer sẽ đổi ngay sau cửa sổ và writer không bao giờ đổi có thể cùng lịch quan sát. Không suy ra persistence bằng timeout. Cần deadline nghiệp vụ, sự kiện xác nhận hoặc cận trễ có bảo đảm. [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#progress-deadline-seconds) có điều kiện tiến độ, chưa bảo đảm hội tụ. [HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#stabilization-window) lưu lịch đề xuất. [StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention) có chính sách giữ PVC. Không suy ra quyền xóa PVC. GET/watch, observedGeneration, status, audit log và metric lịch sử có thể cấp một phần quan sát. Không tự có graph, chính xác đầu vào đã đọc, u, số lần xử lý, chi phí đồng nhất, archive cân bằng hay hàm ổn định. Đây là những thông tin giả định cần kiểm tra.

### 10. Vòng tiếp
Giữ C16. So mô hình giới hạn độ trễ có bằng chứng với bảo vệ toàn bộ trên trace Kubernetes không đầy đủ. Kiểm định khả năng viết tối thiểu theo từng UID và tính hợp lệ trung gian, đặc biệt ở chỗ nhập nhánh. Tách đánh giá policy sửa một phần và adapter chỉ nhận patch được chứng nhận. Không mở rộng tuyên bố ra STRATUS end-to-end.

## 0010 · Củng cố và kiểm chứng C16 Robust

### 1. Hiện trạng
[Bản thảo tiếng Anh](PAPER_DRAFT.md) là tài liệu cho bài nghiên cứu. [Mốc đóng băng và cách tái lập](codex_recovery/validation16/README.md) bảo tồn toàn bộ code, dữ liệu #0009 và source liên quan. Chạy lại trong bản sao, diff khớp. Không thay đổi tiêu chí khóa. Tiêu chí chính cũ là số episode xác nhận sai khi trễ toàn bộ so với decision2. Các phân tích bổ sung sau khi đã xem dữ liệu là exploratory.

### 2. Nguyên nhân
Mọi ca thắng trước Entropy có bảo vệ khi trễ đều cần thêm trường ghi. 9 ca thêm 1, 4 ca thêm 2. Trong 18 ca cả hai sai có 3 ca Robust ghi thêm 1. 449 ca cùng đúng có số ghi bằng nhau. Ví dụ seed 960018 live (4,4,4), gốc 1, hai max với u=(3,1), đích (1,3,3). Entropy đọc 1,4 chỉ sửa gốc. Robust đọc 5,1 xác định cả hai hậu quả. Khi lịch ổn định 7 thắng, 465 cùng đúng, 8 cùng sai, 0 thua. Thêm bằng chứng cho phép biết thêm vị trí nên ghi, cũng làm tăng chi phí. Không tiếp tục dùng 50% giảm ghi làm claim chính.

### 3. Kiến trúc thống nhất
Joint propagation giữ cùng định danh thế giới qua từng writer, xuất T_h. Recovery Action Identifiability xét giao các tập patch hợp lệ và chi phí. Decision-directed acquisition chọn bản ghi làm giảm số thế giới chưa thể ra quyết định, lặp lại bước suy luận. Đầu ra là patch, chứng nhận có điều kiện và quyết định từ chối. Chi tiết module, sơ đồ, pseudocode, giả định và độ phức tạp trong PAPER_DRAFT §§6–10. Bộ chọn đóng băng liệt kê thế giới, uniform theo assignment, không tối ưu trực tiếp chi phí ghi.

### 4. Core Methodological Contribution
Phân biệt hành động đủ chung, hành động chung rẻ nhất và một hành động tối ưu riêng cho mọi thế giới. Tập đích có thể đa trị khi các cạnh chắc chắn hội tụ. Với Robust cho phép mọi cạnh cùng trễ, mỗi trường cần giá trị chung, nên nhận dạng patch tĩnh đầy đủ tương đương nhận dạng vector đích trong mô hình này. Không dùng 46 ca của phiên bản tin lịch hội tụ để khẳng định Robust vẫn nhận dạng được hành động khi đích mơ hồ. Nhận dạng mô hình đầy đủ vẫn không cần thiết. Kế thừa decision regions, counterfactual replay và variable elimination. Chuyển đổi đã làm nằm ở ràng buộc theo lịch controller và cách chọn bằng chứng theo miền hành động. Tính mới tổng quát còn mở.

### 5. Thuật toán và lý thuyết
Định lý đường độc lập C15–C16 giữ nguyên với chi phí cộng dương, tập patch unanimous, miền tích, lịch topo ghi đè đã biết. Với DAG, [factors.py](codex_recovery/validation16/factors.py) biểu diễn quan hệ hữu hạn, dùng chung biến tham số. Mỗi bước nối mọi bảng chứa biến bị loại rồi chiếu bỏ biến đó, tương đương tồn tại một giá trị mở rộng chung. Suy ra miền đầu ra chính xác bằng quy nạp. 720 kiểm tra biên khớp vét cạn, chuỗi 36 bit dùng chung từng cặp XOR có 2^36 assignment, bảng trung gian lớn nhất 4 dòng. Đây là ví dụ độ rộng nhỏ, không chứng minh khả năng mở rộng tổng quát. Chưa thay solver đóng băng. Trường hợp hành động liên kết phải giữ biến hành động và constraint chung. Không suy ra từ singleton từng trường rằng mọi ràng buộc hệ thống đều thỏa.

### 6. Kiểm chứng thống kê
[Thống kê](codex_recovery/validation16/stats.txt) và [tỷ lệ](codex_recovery/validation16/rates.txt). 480 seed cũ, không phải holdout mới. Chứng nhận sai khi tất cả trễ giảm 91/480 → 0/480 so decision2, chênh 18,96 điểm, CI cụm 95% [9,47,28,89]. Tỷ lệ sai trong chứng nhận tương ứng 91/441 và 0/438. Cận trên Clopper–Pearson hai phía theo episode của 0/438 là 0,84%, giả định độc lập. Không bảo đảm ngoài miền.

So Entropy có bảo vệ, chênh ổn định +1,46 điểm [0,52,2,71], trễ +2,71 [1,30,4,44], coverage +5,63 [3,47,8,51]. Bootstrap cặp 20.000 lần trên 71 cụm tuple hàm theo thứ tự. Kiểm định đổi dấu theo cụm p tương ứng 0,015625, 0,000977 và xấp xỉ 0,000001. Cụm theo cả thời gian 217, chênh trễ [1,30,4,38]. Không hiệu chỉnh nhiều so sánh. Exact McNemar theo episode trễ p=0,000244. Mức ý nghĩa phụ thuộc giả định đổi dấu giữa các cụm.

### 7. So sánh công bằng
[Kết quả ngân sách](codex_recovery/validation16/matched.txt). Khi ép đủ hai đọc, bù truy vấn dư bằng entropy hoặc bản ghi chưa đọc, Robust/Entropy/EC² đúng trễ 462/449/460. EC² là đối chứng chuyển từ cắt cạnh giữa các lớp đích. Robust so EC² thắng 2 hòa 478 thua 0, p cụm 0,5. Cùng trần hai ghi mỗi ca, cắt theo gốc rồi thứ tự topo, đạt 445/437/445. Cùng tổng 611 ghi và 480 gốc bắt buộc, cấp gói nguyên nhỏ trước đạt kỳ vọng 452/449/453. Cấp trường ngẫu nhiên, Robust 442,95 và Entropy 449. Ở tổng 531, cấp gói nhỏ trước, Robust 381,82 và decision2 370 khi trễ, nhưng 448,21 và 474 khi ổn định. Các can thiệp cắt patch không bảo toàn chứng nhận. Đo riêng số ô sai giữa/cuối và số ghi ở bảng paper. Trên 411 ca cùng chứng nhận, cả hai đúng 411/411, cùng 533 ghi. 27 ca tăng coverage là khác biệt chính. Không có bằng chứng vượt đối chứng mạnh ở mọi ngân sách.

### 8. Transfer và thành phần giữ lại
Giữ Original STRATUS và Checked trong parent13/component.py, ba-way và wait trong các thí nghiệm trước, không trộn kết quả component với điểm 480. Root và three-way trùng ở panel không ghi đè gốc. [wait.txt](codex_recovery/validation16/wait.txt) có thêm đối chứng C13 chờ dùng cùng thông tin đã chọn, một lượt topo trước sửa còn lại. [strict.jsonl](codex_recovery/validation16/strict.jsonl) chạy điều kiện từ chối như adapter, 4 phương pháp × 2 lịch × 480. Robust đúng 438 thay vì 472/462, từ chối 42, ghi 578. Entropy đúng 411 thay vì 465/449, từ chối 69, ghi 533. Partial được định nghĩa giảm Hamming so không sửa ở cùng lịch mà chưa hết lỗi. Robust có 8/480 ổn định và 18/480 trễ, Entropy 15 và 31. Khi strict, trường gốc sai không thay nên từ chối không được tính là đúng. Chưa xác minh health trên cluster.

| Đầu vào | Nguồn hoặc tình trạng |
|---|---|
| UID, resourceVersion, live và patch response | GET/API với RBAC phù hợp, cần kiểm phiên bản trước ghi |
| Trạng thái trước agent, sự kiện | Tự ghi trước lệnh, watch, audit nếu bật, có thể thiếu |
| Writer cuối và quyền sở hữu | managedFields, audit và ownerReferences chỉ là manh mối |
| Quan hệ đọc và tham số chung | Phải suy luận hoặc instrument, simulator cấp sẵn đường |
| Tín hiệu u, bộ nhớ, archive đầy đủ | Có thể lấy một phần qua metrics/log, giả định đặc quyền ở đây |
| Cận trễ có bảo đảm | Hợp đồng hệ thống nếu có. Không suy ra từ một prefix im lặng |
| Đích phản thực và luật thật | Không quan sát trực tiếp, chỉ scorer được dùng |
| Ghi tùy ý lên mọi trường | Không thực tế với status, tài nguyên do controller quản lý hoặc dữ liệu không thể đảo |

### 9. Sai mô hình
[stress.txt](codex_recovery/validation16/stress.txt) ghi 240 seed mới ghép cặp mỗi điều kiện. Chứng nhận sai/tổng chứng nhận lần lượt là cơ sở 0/207, thiếu nhánh 110/204, nhầm cha 49/206, shared writer 0/202, bộ nhớ 23/199, luật lạ 212/215, trễ 0/207, archive rút còn hai mục 0/161. Thiếu live chặn ở giao diện cả 240. Không cấp equality shared cho phương pháp, khi cấp chẩn đoán có 217 chứng nhận. Wrapper mới từ chối câu trả lời ngoài miền. Probe bổ sung ở record chưa dùng bắt được 26/110 lỗi nhánh, 23/49 nhầm cha, 6/23 memory, 112/212 luật lạ nhưng đánh dấu cả 67 chứng nhận đúng trong ca memory. [Chỉ dùng ngân sách dư](codex_recovery/validation16/reserve.txt) còn 93/171, 31/188, 19/136, 103/106 sai tương ứng. Bác bỏ việc coi kiểm tra tương thích đơn thuần là đủ. Không đưa probe vào phương pháp đóng băng.

### 10. Bước xác nhận còn thiếu
Kiểm tra trên cụm cô lập với HOME, Docker context, kubeconfig và thông tin xác thực riêng. Hiện Docker desktop-linux không cho kết nối, thiếu kind, kubectl không có context, git ls-remote không phân giải github.com. Chưa chạy AIOpsLab/ITBench hoặc tính task success, chi phí token, độ trễ thật. Ưu tiên đối chứng EC², protected entropy và C13 + wait ở ngân sách ghi đã khóa trước trên trace thật. Không dùng lại panel này để xác nhận claim mới.

## 0011 · Kiểm chứng C16 Robust với đối chứng miền hành động

### 1. Hiện trạng
[Thư mục và hướng dẫn](codex_recovery/validation11/README.md). Docker context desktop-linux từ chối socket, thiếu kind, kubectl chưa có current-context, git ls-remote không phân giải github.com. Đã tạo cluster.sh, smoke.py và test_smoke.py. Chỉ nạp code rollback từ bản sao và chạy kiểm tra hợp đồng transport offline. Không phát sinh mẫu Kubernetes. Không tính tỷ lệ mất cập nhật hoặc tự hội tụ khi chưa có mẫu. Trong snapshot, crew.py:291–315 đặt undo đầu lượt mitigation. NL2Kubectl sinh inverse trước khi thực hiện và đẩy stack sau thao tác thành công. Việc gọi tool do agent, retry còn phụ thuộc validation và submit trong agent/base.py. Chưa quan sát kích hoạt thật. C16 không thay trực tiếp được khi không có đầu vào và validator.

### 2. Vấn đề cần tách
Điểm 480 cũ trộn mục tiêu, trần ngân sách và số lượt thực dùng. Vòng này khóa trước bench.py và protocol.md, 960 seed 980000–980959 cùng họ. Không thay kết luận cũ. Cùng lớp 8 hàm, tín hiệu, archive 6 dòng, trì hoãn tùy ý, cùng quyền dừng, cùng quy tắc chứng nhận. Giá trị thực tế của từng lần đọc/ghi chưa biết. Đơn vị ghi là trường đổi. Confidence về tần suất ngoài họ không suy ra từ đây.

### 3. Cơ chế và thông tin
H → replay chung writer → patch bắt buộc cho mỗi thế giới → miền quyết định khả thi dưới trần w → truy vấn b lần → patch hoặc từ chối. w nằm ngay trong hàm terminal, trước khi chọn câu hỏi. Khi w=3 so với mã đóng băng ở cả b=0,1,2, patch, certificate và thứ tự truy vấn khớp ở mọi episode. Không cấp ground truth cho policy. Bằng chứng là giá trị lịch sử, khác lời gọi counterfactual oracle. Strict giữ nguyên khi chưa có chứng nhận. Partial tối đa số trường sai có đích chung sửa được dưới trần, phá hòa theo thứ tự topo. Không gán chứng nhận cho kết quả partial.

### 4. Core Methodological Contribution
Với mọi controller có thể trễ đồng thời, static patch bắt buộc ghi đúng toàn bộ đích khác live. Hai thế giới có patch tối thiểu khác nhau không thể dùng cùng một patch tĩnh, giả sử không có conditional writes. Miền hành động vì thế trở thành các lớp rời. [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.pdf) nêu trường hợp HEC với k=2 tương ứng EC². Kết quả bằng nhau khi w=3 là tất yếu, không phải bằng chứng C16 vượt HEC cho miền chồng lấn. Nếu reviewer kết hợp inference chuẩn, DRD hữu hạn và giả định lịch này thì tái tạo được quy tắc ra quyết định. C16 Robust đóng băng không cần variable elimination cho đường ngắn. Đóng góp khả dĩ là điều kiện khi nào có thể bỏ qua một phụ thuộc, cùng đo lường thực tế. Chưa chứng minh thuật toán lõi mới.

### 5. Formulation, giới hạn và contingent policy
Đặt R_p={h : F_h(p)=T_h, cost(p)≤w}. Một action chung tồn tại iff có p với H⊆R_p. Với hữu hạn và chi phí hữu hạn, lấy min trên p thỏa. Tổng quát hơn khi biết hợp đồng hội tụ, bỏ qua yêu cầu giá trị của các nút sẽ ghi đè hoàn toàn, dùng W_j như mục 0010. Có thể tồn tại giao các action đúng dù đích khác nhau. Shared parameters cần giữ chung assignment, projection biên độc lập có thể sinh thế giới giả. Exact VE phụ thuộc bề rộng cảm sinh. Tìm cây b lượt có chi phí tăng theo số trạng thái niềm tin, không scale mặc định. Bộ dừng chung dùng kiểm tra tồn tại một nhánh quan sát còn có thể đạt chứng nhận. Phân bổ động C16 tối đa số thế giới nhận patch dưới ngân sách. DRD chính xác xét phép thử ở mỗi nhánh với cùng mục tiêu và dùng số đọc kỳ vọng để phá hòa.

Với contingent policy và quan sát o, cần một continuation chung đúng cho từng H_o, gồm chi phí phần đã làm. Nếu có một observation im lặng tương thích với tất cả thế giới bất đồng và tất cả vẫn có thể trễ thì không bảo đảm đúng mọi nhánh. Sau sửa gốc giả định được phép, quan sát thêm nút thứ nhất ở tick 1, rồi xem xét mọi trường còn lại có thể trễ, 88 ca chưa chứng nhận có 46 ca tồn tại nhánh có ích, 10 ca xác định đích theo lịch mô phỏng ổn định, 0 bảo đảm mọi nhánh. Đây là phân tích sau phép thử, không so trực tiếp với strict. Chưa có lý do thay đổi kiến trúc.

### 6. Kết quả
[Thống kê](codex_recovery/validation11/summary.txt), [Pareto](codex_recovery/validation11/pareto.csv). Strict, b=2, w=3. C16 872/960, EC² và HEC rời 851, entropy 823, greedy tối đa chứng nhận một bước 860. So EC², 21 thắng, 939 hòa, 0 thua, chênh +2,19 điểm, CI cụm 95% [1,31 đến 3,33], p=0,00000763. 72 cụm tuple hàm, sign-flip ghép cặp và bootstrap cụm 20.000 lần seed 11. Trọng số episode, giả định đổi dấu theo cụm. Không tính theo sample độc lập trong cụm. C16 dùng 830 đọc, 1.132 ghi strict, EC² dùng 685 và 1.093. EC² chỉ dừng tự nhiên dùng 710 đọc, cùng 851 đúng. Không ca xác nhận sai trong lớp này do kiểm tra bằng miền chứa cơ chế thật. Không ngoại suy. Cùng trần không đồng nghĩa cùng chi phí đã dùng.

### 7. Đối chứng mạnh nhất
[region.txt](codex_recovery/validation11/region.txt) là phép đối chiếu bổ sung sau khi có số chính. DRD chính xác xác nhận đúng cùng tập với C16 ở cả w=1,2,3, lần lượt 637/846/872. Chi phí đọc 539/655/669 so với 736/820/830. Ở w=3 cùng 1.132 ghi, nhưng bớt 161 lượt đọc (19,4%). Trung bình pha logic trên ca nhận 1,61 so 1,77. Không tính network. CPU trung vị theo more.txt có thể tăng. C16 không chiếm ưu thế Pareto so bộ này trên chi phí quan sát và can thiệp. Không gán kết quả cho novelty của DP.
 
### 8. Tách strict và partial
Ở b=2,w=3, partial C16 đúng 942 ổn định, 912 trễ, 1.239 ghi trực tiếp, 1.280 tổng ghi ổn định. EC² 935/899, 1.221/1.271. Lỗi ngay sau patch và cuối ổn định lần lượt 61→20 và 79→29. Strict 168→168 và 207→207. Sửa gốc rồi đợi đạt 851/668. C13+wait cùng evidence C16 đạt 939/912, ghi 1.058 trực tiếp khi ổn định. Sửa sau thời gian quan sát tại hạn, không cấp sweep thứ hai. Các kết quả wait không phải strict. Không có token LLM, chưa đo latency thật.

### 9. Misspecification và giả định liên quan
Kiểm 409 ca hai cạnh đã được C16 xác nhận. Cho phép thay tùy ý một ô bảng writer đầu, giữ nguyên dữ liệu factual/đã hỏi, cấu trúc, tín hiệu và writer thứ hai trong từng thế giới. Nếu thay ở input ngoài tuyến factual và replay thì không ảnh hưởng do quy nạp. Với mỗi giả thuyết h, sai lệch δ không đổi quyết định đủ khi F_{h+δ}(p)=T_{h+δ}. Cần kiểm cả hai vế, không chỉ một nhánh đổi. Với chuỗi topo có hợp đồng hội tụ, đủ và cần là mọi vị trí tồn lưu sau patch khớp đích dưới mọi δ đang xét. Khi nút đầu hội tụ và nút sau tồn lưu, điều kiện chính xác là ảnh qua hàm thứ hai của mọi giá trị thay thế khả thi vẫn bằng yêu cầu cũ. Trong 393 ca tồn tại thay đổi đích thứ nhất, 191 không thể phá patch trong hợp đồng này và 202 có phản ví dụ. Nếu cả hai hội tụ, 0 phản ví dụ. Nếu nút đầu tồn lưu thì cả 393 có phản ví dụ, kể cả lịch trễ toàn bộ. 16 ca còn lại không thay được đích bằng can thiệp đã định. [counter.jsonl](codex_recovery/validation11/counter.jsonl). Không cung cấp loại hội tụ thật cho agent. Mask là điều kiện chẩn đoán. Không bảo vệ thay đổi bộ nhớ hay sai cạnh. Không dùng đây như tỷ lệ lỗi thực.

### 10. Tiếp theo
Chạy kịch bản độc lập với LLM trên kind riêng khi có quyền. Xác minh trên trace có tồn tại tín hiệu phản hồi làm hẹp tập quyết định trước deadline và giữ nguyên đánh giá strict, DRD, EC². Chỉ sau đó chạy agent gốc AIOpsLab và ITBench. Không tự động ghi lên tài nguyên người dùng.

## 0012 · Khi sai mô hình nhưng quyết định vẫn đúng

### 1. Hiện trạng
Giữ STRATUS, C16 Robust và Exact DRD. [Mã, protocol và kết quả](codex_recovery/ident12/README.md). Đây là phép kiểm sau khi sửa gốc đã được cho phép, khác strict trước khi đụng gốc ở 0011. Không xếp chung hai tỷ lệ. Chưa chạy Kubernetes thật. Docker từ chối socket, kind chưa có, Kubernetes chưa có context, GitHub không phân giải từ shell. Đã kiểm lại checksum đóng băng. Không thay đổi EXEC-27.

### 2. Nguyên nhân
Gồm A gốc, B=F(A), C=G(A,B) với ngữ cảnh ngoài cố định. Khi mọi writer có thể trễ, không thể bỏ qua hai đích khác nhau bằng patch tĩnh. Không thay giả định đó bằng dự báo lạc quan. Tách dự đoán hội tụ trong tương lai khỏi bằng chứng một phản ứng đúng thế hệ đã hoàn thành. Một lần phản ứng sau sửa gốc chỉ thay thế replay của B nếu F ổn định, đủ đầu vào, không có ký ức liên quan, không xen ghi khác và chính đầu vào đó cũng xảy ra nếu agent chưa từng sai.

### 3. Luồng quyết định
~~~mermaid
flowchart LR
 A[Undo và sửa gốc đã được phép] --> B[Đọc phiên bản và phản ứng thực hiện]
 B --> C{Đủ bằng chứng B}
 C -->|Chưa| D[Tìm bản ghi F đúng ngữ cảnh]
 C -->|Có| E[Ràng buộc B phản thực]
 D --> E
 E --> F[Tìm G ở cặp A và B cần thiết]
 F --> G[DRD kiểm patch chung và quyền ghi]
 G --> H[Kiểm tra lại phiên bản hoặc từ chối]
~~~
Nhánh thiếu bản ghi dừng nếu không còn đường xác định. Prototype không gửi patch thật. Giao dịch trên nhiều resource cần validation độc lập. Không coi hai patch khác UID là một giao dịch nguyên tử.

### 4. Core Methodological Contribution
Phát hiện khoa học là ranh giới hiệu lực cục bộ. Với mọi thế giới và sai lệch được chấp nhận, chỉ cần kiểm các giá trị đích có thể ảnh hưởng trường tồn lưu hoặc invariant chung, nếu các writer còn lại chắc chắn tái tính đúng theo thứ tự. Không cần đúng toàn bộ bảng hàm. Khi tất cả có thể cùng trễ, mọi trường cần đích chung. Quan sát đã xảy ra có thể xác định một trong các đích, không hồi sinh lợi thế action identifiability so với state identifiability của static patch. Đóng góp là định vị chứng cứ và phản ví dụ cho giả định, chưa có thuật toán vượt Exact DRD.

### 5. Điều kiện và thuật toán
Gọi H(D) là tập completion của các bảng phù hợp lịch sử D. Patch đủ khi với mọi h thuộc H(D), F_h(p)=T_h và các ràng buộc ghi đều thỏa. Một sai lệch không liên quan nếu giữ nguyên điều kiện này. Tại nút tồn lưu đầu tiên có hai completion cho hai đích khác nhau, không còn patch tĩnh chung. Nếu biết nút giữa sẽ tính lại và nút cuối giữ nguyên, chỉ cần toàn bộ ảnh G của các B khả thi trùng với giá trị cuối cần giữ, không nhất thiết B trùng. Chưa cấp hợp đồng tương lai đó cho policy.

Thử lớp không tham số với mọi bảng F trên ba giá trị và mọi G trên cặp ba giá trị. Có 3^12 bảng ghép trước lọc. Không cần liệt kê. Khi F(a) chưa được chứng kiến, cần bản ghi F(a), sau đó mới cần G(a,F(a)). Với miền bảng tùy ý, nếu thiếu một trong hai giá trị có thể thay một ô chưa quan sát giữ mọi log còn lại, nên không có chứng nhận tĩnh. Nếu đủ và được phép, ghi đúng các mismatch với live là tối thiểu. Tính đủ dùng quy nạp trên hai nút, điều kiện cần dùng completion đối lập. Điều kiện này không tổng quát cho tập hàm có ràng buộc khác. Chi phí tra cứu O(|D|) để lập chỉ mục, tối đa hai lookup sau đó. DRD tham chiếu rút về 3×3^3=81 khả năng trước bằng chứng hoàn thành, vì các hàng G ngoài gốc mục tiêu độc lập. Không sử dụng ground truth để chọn câu hỏi.

### 6. Bằng chứng
DEV 240 seed. Sai cha: từ 106 chứng nhận sai trong 192 xuống 0/157 khi cho phép chọn một trong hai cha. Khi G thật sự dùng đồng thời hai cha, còn 68 sai trong 176. Sau phân rã, khóa protocol kiểm tra mới 480 seed 1020000–1020479 trên mỗi điều kiện. Mỗi lần cho đọc tối đa hai bản ghi trong sáu bản ghi, cùng ảnh chụp live, không cho phép tiên tri lịch tương lai. Tín hiệu done trong simulator là đặc quyền thay cho bằng chứng chuyển tiếp, chưa được xác minh trên cluster.

| Hai đầu vào | Chứng nhận | Sai trong đó | Đúng cuối /480 | Lỗi cuối | Ghi | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| DRD với một cha chưa biết |372|133|276|221|228|635|
| Đọc hai bản ghi cuối, đủ ngữ cảnh |50|0|212|307|24|960|
| Khớp ngữ cảnh, bỏ tín hiệu chuyển tiếp |145|0|272|233|98|427|
| Một lần đọc |151|0|257|262|69|151|
| Cấm ghi trường B |177|0|274|245|86|285|
| Khớp đủ ngữ cảnh |207|0|304|201|130|315|
| DRD cùng miền và thông tin |207|0|304|201|130|315|

Đúng cuối gồm ca từ chối nhưng đã đúng. 207 ca chứng nhận bao gồm patch rỗng. 97 ca đúng thêm không phải thành công đã được chứng nhận. Tra cứu và DRD trùng action trên từng episode, 8.640 kiểm tra bổ sung qua quyền ghi và ngân sách. Đây là kiểm tra lớp mô hình, không phải tỷ lệ lỗi Kubernetes.

### 7. Ablation và thất bại
62 ca chứng nhận thêm khi có bằng chứng B, 0 mất. Lợi thế này biến mất khi toàn bộ phản ứng trễ, cùng 145 chứng nhận. Lịch sử DEV có 139/240 phản ứng trước hạn, panel chuẩn có 314/480, shift 0/480. Không dùng tần suất để cấp chứng nhận từng ca. Khi G thật sự là hàm một đầu vào B, DRD lớp biết đúng cha chứng nhận 397 ca (xem new.txt để đối chiếu theo dòng table), lớp rộng phải trả chi phí coverage. Khi bộ nhớ ẩn thay đổi đích C bằng phép quay giá trị nhưng mọi quan sát và câu trả lời không đổi, 207/207 chứng nhận khớp ngữ cảnh đều sai. Đây là cặp môi trường không thể phân biệt, không phải tần suất tự nhiên.

### 8. STRATUS và những phần giữ lại
Giữ Undo, stack, kiểm UID/RV của vòng trước. witness.py kiểm UID, generation, observedGeneration, đủ replica mới, available, ready, ownerReferences và Pod Ready. Quan sát Deployment trước/sau cùng resourceVersion giúp phát hiện xen thay đổi, không chứng minh snapshot nguyên tử hoặc không có state ẩn. [Mã DeploymentComplete](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/util/deployment_util.go#L687) và [sync](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go#L473) cho thấy cần đọc nhiều trường cùng nhau. Không ghi đè field do controller quản lý trong ablation owned. Trên cluster chỉ có kế hoạch thu bằng chứng, chưa nối tự động.

### 9. Điều kiện thất bại
Mất phiên bản, ngữ cảnh khác, trạng thái controller ẩn, sự kiện đã phát ra, tác động không thể đảo hoặc thiếu dependency đều có thể làm chứng cứ không hợp lệ. Khi biết thiếu thông tin phải giữ node. Lịch sử có thể mô tả cận số lần hoàn thành trong cửa sổ theo từng UID, không nhận dạng tương lai khi phân phối đổi. Cần kiểm bất biến trên tập thế giới chung. Chỉ commit cả nhóm nếu đích và quyền ghi cùng hợp lệ. Chưa giải quyết atomicity qua nhiều resource.

### 10. Bước tiếp
Chạy cluster.sh trong môi trường có quyền, kiểm bằng chứng generation đối chiếu rollout và thời điểm controller, ghi gap/timeout. So trực tiếp Exact DRD với cùng record, cùng cap và phép từ chối. Không tiếp tục bổ sung scoring. Chỉ cân nhắc lợi thế tính toán qua benchmark độ phức tạp, không tuyên bố chất lượng cao hơn bộ giải tối ưu cùng thông tin.

## 0013 · Học biểu diễn môi trường trước Exact DRD

### 1. Hiện trạng
Chính thức dùng Exact DRD từ ../ident12/worlds.py làm solver chung, kế thừa [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.html). [Hướng dẫn và artifact](codex_recovery/representation13/README.md). Giữ bài toán, snapshot C16 Robust, các protocol cũ và EXEC-27. Mục tiêu mới là tự xây lớp ngữ cảnh mà agent có thể tái sử dụng khi cần ước lượng kết quả của việc bỏ hành động sai.

### 2. Phân rã 273 ca
[Danh sách từng ca](codex_recovery/representation13/refusals.jsonl). Có 222 thiếu riêng G(a,F(a)), 25 thiếu riêng F(a), 26 thiếu cả hai. Khi thiếu F, việc xác định G có mặt ở đầu vào đúng chỉ dùng nhãn để chẩn đoán sau thực nghiệm. Đã duyệt mọi đích khả thi sau khi mở cả sáu câu trả lời. Cả 273 vẫn đa trị trong lớp bảng tùy ý. Không có ca nào do DRD bỏ lỡ trong giới hạn hai lượt. Chỉ 97 trong 273 ca từ chối đã tình cờ đúng.

Nếu biết G(a,b)=h((a+b) mod 3) nhưng chưa biết h, 190/222 ca thiếu G có thể dùng bằng chứng tương đương. Còn 32 thiếu G ngay cả trong lớp đó, cộng 51 thiếu F thành 83. Đây là phân rã có điều kiện, không khẳng định thiếu thông tin tuyệt đối trước mọi giả định. Hồi cứu học phân hoạch từ DEV cùng họ lấy lại đúng 190 ca, 397/480 chứng nhận. Không có công thức modulo trong learner. Khi áp sang họ tables khác thì sai 198/397. Kết quả hồi cứu không phải xác nhận mới.

### 3. Kiến trúc
~~~mermaid
flowchart LR
 A[Log theo writer và thời điểm] --> B[Tìm tập cột giải thích biến thiên]
 B --> C[Đồ thị xung đột ngữ cảnh]
 C --> D[Tất cả phân hoạch tương thích]
 D --> E[Replay chung cho đích và bằng chứng]
 E --> F[Exact DRD giữ nguyên]
 F --> G[Patch chung hoặc giữ node]
~~~
Thông tin cũ được cấp sẵn gồm A đã đúng, vị trí B,C, bộ đối số của F,G, tín hiệu done không lỗi và nhóm DEV cùng họ. Thử nghiệm mới không cấp danh sách cha thật, phân hoạch hoặc đáp án phản thực cho planner. Vẫn cấp thứ tự và ID writer, giá trị quan sát, ranh giới nhóm cùng cấu trúc, chỉ mục archive, khả năng thiếu ít nhất một phép ghi sau deadline và giả định không bỏ sót cột. Mỗi writer dùng tối đa hai cột, tối đa ba lớp ngữ cảnh, dữ liệu ba giá trị. Đây là inductive bias mạnh, không phải khám phá cấu trúc hoàn toàn tự do. Cột lag là giá trị đại diện được sinh, không phải chuỗi thời gian thật. Các tập lựa chọn gồm toàn bộ cột trước mỗi writer, không chỉ các cột dùng thật.

### 4. Core Methodological Contribution
Tách cấu trúc dùng chung khỏi tham số từng môi trường. Hai đầu ra khác nhau trong một cơ chế là bằng chứng hai ngữ cảnh phải phân biệt. Đầu ra bằng nhau chưa chứng minh hai ngữ cảnh tương đương. Tích lũy ràng buộc qua các cơ chế có cùng phân hoạch nhưng khác bảng tham số, sau đó giữ chung assignment khi dự báo đích và câu trả lời. Kế thừa ý tưởng đồ thị bất tương thích từ [Heule và Verwer](https://www.cs.cmu.edu/~mheule/publications/DFA_ICGI.pdf). Không nhận novelty cho tô màu hay DRD. Đóng góp đang kiểm là dùng phân hoạch chung để chuyển bằng chứng cho quyết định phục hồi và giữ bất định về tập cha. Khi chuyển khác nhóm, sharing có thể gây sai mạnh.

### 5. Công thức và thuật toán
Giả định writer j trong môi trường e có dạng y=θ_ej(π_j(x_S)). Tìm tất cả S có 1–2 biến thỏa việc hai dòng cùng môi trường có y khác phải khác ít nhất một cột trong S. Nối cạnh giữa x_S và x'_S khi y khác trong cùng nhóm. Giữ mọi phép tô màu chính tắc ≤3 màu. Khóa màu bằng log đích, mỗi màu chưa biết có một giá trị dùng chung qua các xuất hiện. Với một miền không rỗng, hai ô được gộp an toàn theo giả định nếu không tồn tại tô màu hợp lệ tách chúng. Khi mọi assignment trong miền cho cùng patch thì kiểm quyền và cap. Nếu lớp thật không thuộc miền, chứng nhận không còn bảo đảm. Conditional prior đều trên cấu trúc hợp lệ và giá trị chưa quan sát, không hiệu chuẩn xác suất. Giới hạn tính toán với d cột, p cha và L dòng có O(Σ C(d,i), i≤p) tập cột, so cặp O(L²p) mỗi tập, tìm phân hoạch có thể lên tới K^(3^p) trước pruning, replay tăng theo số tổ hợp assignment. Không có tuyên bố scale.

### 6. Kết quả
[Khóa trước](codex_recovery/representation13/lock.md), [số liệu](codex_recovery/representation13/fresh.txt). 300 seed mới, mỗi seed có 3 writer gồm writer môi trường biến đổi tiếp trạng thái gốc. Mỗi writer dùng 6 log nguồn ×14 tuple và 3 tuple đích, tối đa 2 lượt đọc chung, 3 trường ghi. Mọi phương pháp cùng Exact DRD, cùng trần nhưng lượng đọc thực tế có thể khác.

| Biểu diễn ổn định | Chứng nhận | Sai trong đó | Đúng cuối | Ô sai | Ghi | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| Tất cả cột, bảng thô |0|0|169|170|0|0|
| Học cha, chưa gộp ngữ cảnh |122|0|187|150|20|20|
| Bỏ lag |69|0|196|135|35|17|
| Phân hoạch đầu tiên |227|4|246|72|101|41|
| Tất cả phân hoạch hợp lệ |231|0|250|68|102|46|
| Oracle biết cấu trúc |236|0|252|65|105|46|

Endpoint khóa là chứng nhận đúng so học cha, 109 thắng, 191 hòa, 0 thua, +36,33 điểm, McNemar exact hai phía khoảng 3,08 × 10^-33 ở seed độc lập cùng họ. Không chứng minh hiệu quả hơn theo chi phí. Trong 131 ca ban đầu có hư hại, đúng có chứng nhận 81 so 18. 150/231 chứng nhận của lớp học chung là không cần sửa. 169/300 episode gốc đã đúng. Tập cha duy nhất đúng 892/900, 900/900 chứa tập thật trong các ứng viên. Trong 217/300 episode có dùng lag, không suy ra đã giải quyết trạng thái ẩn.

### 7. Ảnh hưởng tới quyết định
[Kiểm tra](codex_recovery/representation13/verify.txt) trên 231 episode đã chứng nhận, can thiệp từng cột ngoài/lag xuyên cả factual và phản thực với cùng bảng. Trong 924 cặp cột–episode, 668 có quan hệ cấu trúc khả thi, 506 trong số đó không thể đổi patch. Còn 162 có thể đổi, gồm 105 có phép đổi bắt buộc đổi patch qua mọi mô hình, 57 chưa xác định. Chấm độc lập bằng tham số thật cho 142 thực sự đổi, không bỏ sót trên nhóm này. Đây là chẩn đoán sau lựa chọn, chưa dùng nhãn trong policy.

### 8. Không giả định sửa gốc đúng
Chỉ xóa hành động lỗi ở đầu rồi tính lại writer gốc môi trường. Nếu ghi đè bằng giá trị trước action thì sai đích ô gốc ở 202/300, giữ live sai 55/300. Nhận dạng được riêng đích gốc 278/300, commit cả kế hoạch 231, trong đó có 35/55 ca cần ghi gốc. Che giá trị trước action và chỉ biết nó khác giá trị lỗi, gốc còn xác định được ở 222, full patch còn 147/300. Không sửa một phần khi phần còn lại không rõ. Đây là giả lập, không chứng minh quyền ghi cluster.

### 9. Thất bại và refinement
Drift đổi phân hoạch writer cuối, giữ tập cha. Lớp chuyển giao có 19/164 xác nhận sai. Cho phép một writer bất kỳ có bảng tùy ý trên scope học được, giữ nguyên các writer còn lại và dùng hợp các miền trước DRD. Giảm còn 0/162 sai, 40/136 ca có thiệt hại được phục hồi đúng so 17 của scope. Trong 85 ca lớp cũ mâu thuẫn hoặc rỗng, hợp miền vẫn chứng nhận 59. Với môi trường ổn định, số chứng nhận giảm còn 122. Không thể dùng kiểm tra consistency đơn thuần vì một số trường hợp drift vẫn khớp factual. Khi thay đổi bộ nhớ ẩn phá đích cuối nhưng không đổi dữ liệu quan sát thì lớp gốc sai 231/231 và hợp miền sai 122/122. Không bảo đảm khi thiếu biến hoặc cơ chế thật ngoài miền.

### 10. Transfer
Đã kiểm lại 91 file upstream snapshot, loader RollbackTool, contract test và 9 fixture Kubernetes offline. Docker socket bị từ chối, thiếu kind, kubectl không có context, shell không phân giải github.com. Không có episode thật. Bước kiểm chứng là đối chiếu trường có thể thu từ GET/watch với các cột cần cho chứng nhận ở controller thực, đặc biệt version, lag, nhóm môi trường cùng cơ chế và phân biệt root overwrite hợp lệ. Không cho agent receipt ẩn.

# Codex #0014 — Khi nào được phép liên kết giả thuyết của nhiều writer?

## 1. Executive summary

**Xác nhận có điều kiện, chỉ trên simulator.** Khi một cụm writer cùng quay lại cơ chế đã gặp, giữ mối liên hệ giữa chúng tăng 8,33 điểm phần trăm chứng nhận đúng so với phối hợp độc lập. **Thăm dò.** Dùng cùng giả định trong triển khai xen kẽ gây 46 chứng nhận sai. **Chưa kiểm chứng.** Chưa biết có thể thu đủ bằng chứng để áp dụng trong STRATUS. Chưa đạt điều kiện trả tiền API.

## 2. Current architecture

C16 Robust giữ một kế hoạch chung cho các thế giới tương thích. Nhánh thực nghiệm này xét patch tĩnh sau một lượt writer, deadline không cho dựa vào tự hội tụ. Vì vậy xác định hành động tương đương xác định đích. Không xem đây là minh chứng lợi thế action identifiability so với state identifiability. Exact DRD giữ nguyên mã từ ident12. [DRD của Javdani và cộng sự](https://proceedings.mlr.press/v33/javdani14.html) là nền tảng xác định vùng quyết định. DP hữu hạn trong dự án tối ưu xác suất chứng nhận rồi giảm số đọc kỳ vọng theo trọng số nội bộ.

## 3. Root-cause analysis

Đọc lại fresh.jsonl, generate.py, learn.py và dựng lại dữ liệu cục bộ bằng diagnostic.py. Trong 300 ca drift #0013, trục phụ thuộc giữ nguyên nhưng đẳng thức giữa đầu vào của writer cuối thay đổi. 85 ca bác bỏ toàn bộ kho cuối chỉ bằng ba hàng, 51 ca còn khớp nhưng từ chối, 145 chứng nhận đúng, 19 sai một ô. 8/19 patch rỗng, 7 ghi một ô, 1 ghi hai, 3 ghi ba. Ba ca ban đầu đúng bị làm sai. Có thể kiểm tra mọi writer mà không biết vị trí drift. Khớp lịch sử không bảo đảm đẳng thức trên nhánh phản thực.

Hidden #0013 đổi duy nhất ô đích cuối mà giữ nguyên toàn bộ đáp án có thể hỏi. Cả 231 chứng nhận sai do thiết kế cặp không phân biệt được. Với hai thế giới cùng transcript cho mọi chính sách hỏi và tập patch đúng rời nhau, mọi quyết định chắc chắn đúng phải từ chối. Tăng chiều lịch sử chỉ hữu ích nếu trạng thái ẩn để lại dấu vết, chẳng hạn cửa sổ recommendation có thể dựng lại từ đầu. Probe chỉ hữu ích nếu tách được cặp còn xung đột và có quyền thử an toàn. Không có dấu vết như vậy trong test này.

Trên normal, 186/300 ca có đúng một cấu trúc mỗi writer. All so với first thắng 5, hòa 294, thua 1 về trạng thái cuối, ghi 102 so với 101. 246 lên 250 ca đúng không tách nhân quả chi phí. Tác dụng lớn hơn là tránh 4 chứng nhận sai. Không dùng nhóm này để khóa tiêu chí mới.

## 4. Proposed methodological improvement

Học từ hai cửa sổ không có nhãn họ, mỗi cửa sổ 100 hàng mỗi writer. Định danh writer và biên thời gian vẫn biết trước. Tìm mọi tập cột nhỏ nhất giải thích đầu ra trong một cửa sổ. Học quan hệ bằng nhau từ phản hồi quan sát. Chỉ chuyển quan hệ này sang môi trường đích, học lại giá trị từng lớp. Nếu cùng lớp ở nguồn nhưng bị tách ở đích, giả định thất bại. Hàm signature không khóa hai trục hay ba lớp, khóa miền đáp án đích ba giá trị trong conditional. Kiểm thử ba trục bốn lớp chỉ ở tầng học.

Giả thuyết là đồng bộ phiên bản loại được tổ hợp giả tạo làm đổi patch. DEV affine 40 ca mỗi chế độ. Recur joint 33 đúng so với independent 26. Mixed joint sai 6/26 chứng nhận. Vì thế sửa trực tiếp bằng cách chỉ buộc đồng phiên bản trong nhóm có bằng chứng. Nếu chỉ biết mỗi writer thuộc thư viện thì dùng nhóm đơn. Nếu không xác thực được phạm vi hoặc trạng thái, adapter từ chối. Nhãn nhóm trong test là đặc quyền, chưa học từ Kubernetes. Không giả sử biết tên phiên bản đang hoạt động.

## 5. Mathematical formulation and algorithm

Với log L của writer j trong cửa sổ e, tìm S nhỏ nhất sao cho mọi cặp khác đầu ra khác ít nhất một cột thuộc S. Đặt π trên khóa x_S bằng nhãn phản hồi đã quan sát, mỗi khóa khuyết một lớp riêng. Ở đích y_j = θ_j(π_{j,e}(x_S)), θ chưa biết, có thể nhiều lớp chung đáp án. Với phân nhóm P, miền khả thi là hợp trên mọi ánh xạ z từ nhóm sang cửa sổ của tích các giả thuyết j thuộc cửa sổ z(P(j)) khớp dữ liệu hiện tại. Hai nhóm khác nhau vẫn có thể chọn cùng cửa sổ.

~~~text
fit every epoch and writer independently
for every assignment of epochs to attested blocks
    filter each writer by current logged responses
    replay jointly with a single assignment per context for target and queries
    accumulate (target, answers) and multiplicities
Exact DRD reads at most b indexed labels
execute only a common authorized patch within cap, else abstain
~~~

Nếu thế giới thật thuộc miền và replay đúng, mỗi câu trả lời giữ lại nó, nên patch chung đúng. Sai mô hình vẫn vô hại nếu thế giới thêm vào chấp nhận cùng patch. Phản ví dụ quyết định là một thế giới khớp transcript nhưng bác bỏ patch. DRD chỉ cần tách các thế giới không chung hành động. Nếu tất cả hoán vị trễ được phép, không thể dùng metadata để suy ra hội tụ. Miền rỗng phải từ chối. Các nhánh trùng được cộng trọng số, không diễn giải thành xác suất đã hiệu chuẩn.

Chi phí học xấu nhất O(E J 2^d n d), E cửa sổ, J writer, d cột, n hàng. Có E^|P| gán, mỗi gán tối đa tích số cấu trúc từng writer nhân 3^(J+Q) cho Q đáp án truy vấn và đường đích. Bộ nhớ bảng tỷ lệ số chữ ký phân biệt nhân độ dài chữ ký, thêm cache DP. Với M chữ ký, b lượt đọc, tối đa tổng (3Q)^i với i từ 0 tới b trạng thái cây trước memoization, mỗi trạng thái quét vùng và bitset chia nhánh. Không có bằng chứng mở rộng tốt cho nhiều nhóm độc lập.

## 6. Architecture comparison

~~~mermaid
flowchart LR
 H[Attributed history] --> O[Single epoch #0013]
 H --> E[Epoch response equivalences]
 E --> I[Independent product]
 E --> B[Union of products by evidenced groups]
 O --> R[Joint replay and query responses]
 I --> R
 B --> R
 R --> D[Exact DRD]
 D --> A[Common patch or abstain]
~~~

Giữ backbone, ActionStack, replay, ngân sách và solver. Thay ràng buộc cấu trúc trước replay. Không thêm prompt. Không còn cần nhãn họ cho từng log nhưng cần các cửa sổ ổn định. Nhánh độc lập và joint có cùng dữ liệu gốc. Block dùng thêm chứng cứ đồng phiên bản, independent có thể bỏ qua nó. Không quy phần tăng từ thông tin này cho solver.

## 7. Experimental results

[Protocol](codex_recovery/transfer14/protocol.md), [raw](codex_recovery/transfer14/held.jsonl), [bảng](codex_recovery/transfer14/held.txt). DEV tuyến tính modulo 3. Xác nhận 60 thư viện mới phi affine, 4 episode mỗi thư viện mỗi chế độ. Thư viện phục vụ học tại chỗ, chưa phải tổng quát sang cơ chế chưa thấy. Cùng 9 hàng hiện tại, 5 chỉ mục hỏi, b=2, cap=3. Đọc chỉ tính nhãn bổ sung, ghi tính ô đổi. Lỗi chứng nhận có mẫu số là số chứng nhận. Hại là đổi sai ít nhất một ô vốn đúng. Cột cuối đúng kể cả từ chối tình cờ đúng.

|Chế độ / biểu diễn|Chứng nhận|Sai|Hại|Sửa ca hỏng|Đọc / ghi|Đúng cuối /240|
|---|---:|---:|---:|---:|---:|---:|
|Mới nhất / #0013|194|0|0|80/117|49 / 95|203|
|Mới nhất / joint|188|0|0|76/117|81 / 90|199|
|Quay lại / chỉ trục|50|0|0|10/105|49 / 10|145|
|Quay lại / first hoặc #0013 mới nhất|51|27|13|1/105|13 / 18|127|
|Quay lại / #0013 gộp|0|0|0|0/105|0 / 0|135|
|Quay lại / độc lập|175|0|0|62/105|105 / 75|197|
|Quay lại / joint|195|0|0|71/105|81 / 85|206|
|Quay lại / oracle đích|240|0|0|105/105|0 / 128|240|
|Xen kẽ / joint|160|46|15|29/106|74 / 59|151|
|Xen kẽ / độc lập|171|0|0|67/106|105 / 81|201|
|Xen kẽ / block có nhãn|179|0|0|69/106|100 / 84|203|
|Hoàn toàn mới / joint|93|45|17|5/105|40 / 31|128|
|Hidden / joint|188|188|10|0/231|81 / 90|1|

Chỉ tiêu chính đạt trên recur, chênh chứng nhận đúng joint trừ độc lập là +8,33 điểm, bootstrap cặp 5.000 lần theo 60 thư viện, KTC 95% [+5,00, +12,08], thắng/hòa/thua 20/220/0. Chênh đúng cuối +9/240 là chỉ tiêu khác. Không kết luận rủi ro bằng 0. Fit gộp các nhánh 0,625 ms/thư viện, biên dịch cộng giải recur joint 0,072 ms/ca so với 0,115 ms độc lập. RSS đỉnh tiến trình khoảng 31,3 MB, không tách từng nhánh.

## 8. Ablation study

Recur, số chứng nhận đúng và chi phí đọc/ghi. Không hỏi, joint 143 (0/47), độc lập 103 (0/33). Cap một ô, joint 182 (79/58), độc lập 163 (103/50). Joint cap một đạt 193 đúng cuối, thấp hơn 197 của độc lập cap ba dù hơn về chứng nhận. Đường chi phí cho thấy trội về chứng nhận tại một điểm, không trội trên mọi mục tiêu. Các đường dùng trần trước khi giải. Trên 360 cửa sổ-writer, phân hoạch học bằng signature và infer #0013 tương đương hoàn toàn. Ghép #0013 theo cùng nhóm tái tạo biểu diễn trên panel này. Không có cải thiện riêng đã chứng minh cho bộ học khóa.

## 9. Generalization and robustness

**Thăm dò**, [bridge](codex_recovery/transfer14/bridge.txt) dùng lại 240 ca recur với root X bị ghi sai, ABC tồn lưu, D đổi độc lập trong 120 ca. Nạp source gốc qua stub, chặn apply rồi mô phỏng ghi toàn bộ data theo payload. Cùng tối đa một giao dịch, bốn ô thay đổi, hai nhãn. Mọi ca hỏng X. Đúng cuối / giữ D / ca gây hại / ô ghi lần lượt là original và checked 8/0/227/850, root wait và three-way 135/120/0/240, version 0/120/0/0, joint 195/120/0/280. Joint thực hiện 195 giao dịch, 81 đọc bổ sung, từ chối 45. Không vi phạm miền XABC. Version từ chối do revision luôn đổi, không có lỗi exit trong panel. So sánh chỉ có nghĩa với ngữ nghĩa ghi giả lập và lịch sử được cung cấp, không đại diện server-side apply.

[Stress vận hành](codex_recovery/transfer14/workload.txt) độc lập, 500 lịch cho mỗi n=2,8,24, mỗi lịch 10n tick, worker chọn ngẫu nhiên, follower nhớ một bước, đỉnh không thể đảo, thiếu quan sát, từ chối quyền, cập nhật ngoài. Cột là đúng cuối, giữ cập nhật, đỉnh sai, root đúng nhưng follower sai, ô ghi, tổng khoảng cách Hamming. n=8 root wait 59/500, strict 0/500 vì không xác thực được thư viện, oracle chép đích tại thời điểm sửa dưới ràng buộc 211/500, không phải tối ưu động. Đây là stress lấy cảm hứng vận hành, chưa có workload hiệu chỉnh từ trace thật. Không đo suy luận DRD với 24 writer. Không có invariant nghiệp vụ được xác nhận.

## 10. Remaining limitations

Kiểm toán độc lập về cách tính, cùng người thực hiện. check.py đối chiếu 300 bài nhỏ bằng liệt kê chính sách, audit14.py kiểm 1.200 episode bằng miền tham số tương thích, 720 ca support, 240 cặp ẩn. Kiểm tương thích không chứng minh duy nhất ground truth. Solver chỉ nhận belief, live và callback, oracle tách khỏi learner. Block nhận nhãn từ generator. Đã thử stale RV và quyền ghi rỗng, chưa có mutation suite đầy đủ. Kết quả cũ không đổi. Chi phí thu thập 600 hàng, attribution, thay đổi ngữ nghĩa trong cửa sổ và ngẫu nhiên nội tại chưa giải quyết. Không gán lợi thế chung khi môi trường ổn định hoặc hoàn toàn mới.

## 11. STRATUS integration readiness

|Thông tin simulator|Nguồn thực và phần còn thiếu|
|---|---|
|Writer ID, đồng phiên bản|Audit principal, ownerReferences, managedFields, deployment digest và log reconcile là ứng viên. Không chứng minh ai đọc gì hay cùng luật. Nhãn block hiện đặc quyền.|
|Thứ tự, ranh giới cửa sổ|ActionStack chỉ ghi hành động agent. Cần join audit, watch, UID/RV và epoch triển khai. Không mặc định có tổng thứ tự giữa tài nguyên.|
|Cột phụ thuộc, root|Schema, diff, snapshot trước/sau hành động, metric và trace. Hiện tập cột ứng viên đầy đủ và giá trị trước lỗi được cung cấp.|
|Họ và nhóm lịch sử|Thư viện và hai cửa sổ đồng bộ là giả định. Cần chứng thực cấu hình, rollout và tính ổn định trong cửa sổ.|
|Lag, trạng thái ẩn|Lịch sử telemetry có thể thiếu. Cột lag trong panel chính chỉ là biến ngẫu nhiên. Bộ nhớ controller có thể không xuất ra ngoài.|
|Trường ghi được, tác dụng tồn lưu|RBAC, admission dry-run, UID/RV, kiểm tra readback. Cần quyền từng trường và định nghĩa tác dụng không đảo được.|
|Hội tụ|generation, observedGeneration, ready, tỷ lệ replica, event và deadline. Không chứng minh hội tụ tương lai.|
|Chuyển trạng thái, câu trả lời, đích|Hàng đầy đủ và nhãn truy vấn đúng là đặc quyền nếu thiếu trace. Đích chỉ cho scorer và oracle, cần paired replay cô lập, không có trong production.|

Đã đọc lại RollbackTool, đường tạo rollback, agent wrappers và usage stats bản lưu. Kiểm 91 checksum. [AIOpsLab](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/generators/fault/inject_virtual.py) scale 0/1, [Deployment](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go) đồng bộ ReplicaSet, [HPA](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/podautoscaler/horizontal.go) lưu recommendation và sự kiện. [ITBench](https://github.com/itbench-hub/ITBench/blob/main/scenarios/sre/docs/faults.md) có lỗi HPA và scale về 0, không tải được YAML tác vụ, chỉ kiểm mô tả và wrapper. Không coi lỗi inject là bằng chứng về tần suất. Docker socket bị từ chối, thiếu kind, kubectl chưa có context, DNS GitHub lỗi trong shell, Ollama loopback chưa hoạt động. Chưa chạy STRATUS end-to-end.

## 12. API pilot readiness

**Chưa đạt.** [Runbook](codex_recovery/transfer14/pilot.md) và [cấu hình tắt](codex_recovery/transfer14/pilot.json). [OpenAI GPT-4o](https://developers.openai.com/api/docs/models/gpt-4o) tại lúc tra cứu hiển thị 2,50 USD đầu vào và 10 USD đầu ra mỗi triệu token văn bản. Không tính chiết khấu cache. Scripted dùng 0 token LLM, chưa có usage agent thật. Kịch bản trần 4 lượt, mỗi lượt 6.000 vào, 800 ra, tối đa 0,092 USD/episode. 5/10/20 USD chứa 54/108/217 episode ở trần hoặc 27/54/108 cặp. Chỉ là dự toán, chưa có gateway ép trần. Không chi tiền. Phải định giá lại trước khi chạy.

## 13. Core Methodological Contribution

Miền quyết định thay đổi khi thay tích độc lập bằng hợp các tích có ràng buộc phiên bản. Kế thừa DRD và joint propagation. Giá trị khoa học hiện tại là xác định khi nào ràng buộc này loại được phản ví dụ giả và khi nào nó loại nhầm thế giới thật. Chưa chứng minh tính mới của phép phân rã, chưa có bộ học tự chứng thực phiên bản, chưa vượt STRATUS thật.

## 14. Next research iteration

Dừng mở rộng simulator. Ưu tiên smoke trên kind riêng, xác minh giả định dùng cho từng quyết định từ trace, đối chiếu checked và three-way. Nếu chưa xác định được nhóm nhưng có chứng cứ bao phủ thì giữ tích độc lập. Nếu chưa chứng thực được phạm vi thì từ chối. Chỉ cân nhắc API sau năm cổng thực tế trong runbook.

## #0017 · 28/12/2026 · Kiểm chứng thành phần rollback trên kind

[Thiết kế](codex_recovery/pilot17/design.md) · [Bảng](codex_recovery/pilot17/scores.txt) · [Giới hạn](../../codex/0017_2026-12-28_kind.md). Giữ C16 Robust và Exact DRD. Thử trên Kubernetes v1.38.0 với mã snapshot STRATUS, transport thật và lớp bao agent thay bằng stub. Chưa chạy benchmark.

1. **Lỗi thực thi.** Khi đọc được mà patch bị RBAC từ chối, bản gốc báo thành công và mất node 5/5. Checked bắt lỗi và giữ node 5/5.
2. **Sai đích.** Với snapshot (old,old), sau agent (bad,old), live (bad,legitimate), đích bỏ hành động là (old,legitimate). Original và Checked đều apply thành công nhưng trả B về old 5/5. Thêm last-applied ngay lúc tạo vẫn mất B 5/5. Three-way và sửa A trực tiếp đủ trên L2. Đây là hạn chế của khôi phục snapshot trong phép thử này.
3. **Thiếu trạng thái tiêu thụ.** Gọi X là A trên ConfigMap và Z là A trong môi trường của container còn chạy. Ở hai lịch tạo Pod trước/sau Three-way, sau sửa đều quan sát X=old, B=legitimate, Ready. Z=bad ở 5/5 lịch tạo trước và Z=old ở 5/5 lịch tạo sau. Đối chứng bỏ hành động sai cho Z=old 5/5. UID Pod, container ID ổn định trong mỗi cặp đọc, không restart. Đây là quan sát hữu hạn sau ít nhất 5 giây.

Nếu mục tiêu chứa Z và mọi kế hoạch được phép chỉ sửa ConfigMap, với một thế giới còn tương thích trong đó Z giữ giá trị sai tới hạn dưới mọi kế hoạch đó, giao các tập kế hoạch đạt đích là rỗng. Thêm truy vấn không tạo ra quyền can thiệp. Phân biệt ca này với thiếu thông tin về Z. Thí nghiệm cho thấy các thao tác đã thử không đủ, chưa chứng minh mọi thao tác đều vô hiệu. Cùng X, B và Ready không đủ để chứng nhận Z. Không suy ra toàn bộ telemetry bất khả phân biệt.

Adapter #0014 thiếu lịch sử có chứng thực, từ chối cả 15 ca L1/L2/C trước solver. Thử transport riêng với plan chỉ sửa A, stale và RBAC đều giữ stack. Không coi đây là thành công phục hồi. Chưa đạt cổng pilot. Bước kế là kiểm tra bằng chứng về lần nạp cấu hình theo UID container và miền hành động được phép đối với consumer, so với đối chứng sửa gốc rồi tái tạo consumer trong tài nguyên thử mới. Phải tính cả gián đoạn và chi phí can thiệp. Không bật attested từ nhãn image.

## #0018 · Cold-start bằng bằng chứng về lần nạp và miền hành động

[Code và tái lập](codex_recovery/live18/README.md) · [Kế hoạch](codex_recovery/live18/protocol.md) · [Can thiệp](codex_recovery/live18/intervention.md) · [Báo cáo](../../codex/0018_2026-12-28_cold-start.md).

### 1. Chẩn đoán và hợp đồng quan sát

15/15 ca #0017 gọi propose với attested=False và toàn bộ đối số lịch sử, D, pre, context, Q, callback, labels bằng None. Guard chạy trước observe, trước học và trước solver. 5 L1 có thay đổi A duy nhất, 5 L2 và 5 C còn có B độc lập. C có thêm bằng chứng A sai trong Pod. Đây là lỗi nối dữ liệu và sai phạm vi của biểu diễn. Kể cả ép attested, adapter đòi ba writer, XABC số nguyên, lịch sử và truy vấn có nhãn. Kubernetes không tự cung cấp các biến đó. Việc từ chối của guard đúng với điều kiện đầu vào.

Đường cold-start dùng một giả thuyết hẹp hơn về môi trường. Nguồn có UID ổn định, lần ghi có ảnh trước và sau, không ABA hay writer ẩn trên cùng khóa, danh sách consumer đầy đủ trong fixture, ánh xạ trực tiếp mỗi consumer tới một khóa. Biết hợp đồng nạp và thao tác của ứng dụng. Consumer khởi đầu đồng bộ. Thao tác bên ngoài theo lịch cố định, kết thúc trước quyết định trừ phép thử stale. Không giả định thứ tự toàn cục của resourceVersion. Không chuyển giả thuyết sang workload khác chỉ vì image trùng nhau.

### 2. Từ phụ thuộc tới tác động và nghĩa vụ phục hồi

Gọi b,p,l là source trước, sau lệnh sai và khi quyết định. Với W={k:b_k khác p_k}, khôi phục b trên W khi l còn bằng p, giữ khóa đã đúng và mọi khóa ngoài W. Nếu l trên W khác cả b và p, từ chối trong phạm vi này. Cần lịch sử riêng để suy ra nội dung khi consumer nạp trước lần ghi thay thế.

Quan hệ cấu trúc xác định khóa k_i. Tập thời điểm nạp khả dĩ L_i và khoảng phơi nhiễm I quyết định có thể bị tác động hay không. Nếu L_i không giao I và trạng thái không có đường ảnh hưởng khác, loại consumer khỏi tập can thiệp. Container ID liên tục đủ cho đầu vào chỉ nạp lúc khởi động, không đủ cho cache có reload. Không đồng nhất timestamp Ready với thời điểm đọc. Với consumer giữ giá trị, tại mỗi thế giới w có Z_i(w)=X_k(t_i) và Z_i^0(w)=X_k^0(t_i) khi bỏ lệnh sai nhưng giữ lịch ngoại sinh. Tác động thực là Z_i khác Z_i^0, không suy ra từ cạnh phụ thuộc. Biến đã nạp được đọc trực tiếp nếu còn hai giả thuyết. Với khóa độc lập và consumer startup liên tục, đích là giá trị đã nạp trước đó, có thể khác nguồn mới nhất. Suy từ b cần tiền đề đồng bộ ban đầu.

### 3. Miền hành động, thuật toán và giới hạn

Mỗi thế giới có tập kế hoạch hợp lệ R_T(w) thỏa trạng thái nguồn, giá trị tiêu thụ, quyền và sức khỏe tại hạn T. C16 Robust yêu cầu một hành động dùng chung. Trong lớp trực tiếp, tách theo consumer, thứ tự ưu tiên cục bộ là giữ nguyên nếu đã đúng, theo dõi nếu có cơ chế tự cập nhật, reload nếu khả dụng, cuối cùng recreate nếu được phép. Chặn khi không có thao tác hợp lệ. Wait là kế hoạch có điều kiện và cần xác minh, không bảo đảm chắc chắn hội tụ. Không tối ưu độ trễ hay xác suất gián đoạn.

~~~text
check scope and identity, derive authorized source diff
classify each reader by key, possible load interval, update contract
for each binary assignment of still-ambiguous latched effects:
    encode componentwise least authorized intervention and predicted reads
Exact DRD on action signatures, at most two targeted reads
if unsupported observation, permissions, or no common signature: abstain
guard source and Deployment writes by UID/RV, refresh or replace as planned
verify source, owners, incarnation, readiness and consumed values before pop
~~~

Dùng nguyên hàm drd của ident12, mã hóa 0/1/2/3 là giữ/reload/recreate/bị chặn. Chi phí O(m 2^m) cho m đầu đọc độc lập trước DP. Với m lớn hơn ngân sách, từ chối sớm trong mô hình tích đầy đủ này. Nếu mỗi bit có thể đổi hành động tối thiểu và chỉ truy vấn riêng bit đó mới phân biệt được, mọi cây quyết định chính xác phải đọc cả m bit. Đây là cận cho nhận dạng kế hoạch tối thiểu, không phải cận cho mọi kế hoạch đủ. Một kế hoạch dư như reload tất cả cache có thể dùng ít đọc hơn. Không chứng minh lợi thế tìm kiếm của DRD hoặc tính tối ưu trên các vùng chồng lấn.

### 4. Bằng chứng và phạm vi

[Điểm từng ca](codex_recovery/live18/metrics.csv). L1/L2/C đạt 15/15 trên lần chạy mới. Đổi giả định từ tuổi container sang kỳ nạp sửa được 5/5 ca cache nạp lại trong cùng tiến trình. Ở nhóm không nạp lại, tránh 5 reload dư so với refresh vô điều kiện, đổi bằng chi phí truy vấn. Các thế giới quan sát đồng nhất có lịch nạp ẩn khác nhau vẫn có thể không nhận dạng được. Với nhiều tài nguyên, xác minh cuối không bảo đảm tính nguyên tử hoặc an toàn của mọi trạng thái trung gian. Chưa xử lý chuyển đổi phi đồng nhất, nhiều replica, mất dấu vết, ngoại sinh phụ thuộc hành động và quyền thay đổi giữa kiểm tra và ghi.

## #0019 · Kiểm toán tính cần thiết của kiến trúc

[Báo cáo](../../codex/0019_2026-12-29_architecture.md) · [Mã và trace](codex_recovery/audit19/README.md). Phân biệt kiến trúc nghiên cứu với đường chạy. Trong #0018, DRD nhận tích nhị phân của các hiệu ứng chưa đọc. Không có bộ học #0013, cửa sổ writer hoặc bind của #0014 trong đường chạy. Suy luận trực tiếp là đối chứng bắt buộc cho mọi đánh giá tiếp theo.

### Điều kiện tương đương

Cho m consumer còn mơ hồ, y thuộc {0,1}^m. Chữ ký tối thiểu ở tọa độ i là 0 khi y_i=0 và một mã khác 0 khi y_i=1, kể cả mã bị chặn. Miền chứa mọi gán, câu hỏi i chỉ cho biết y_i. Hai gán khác nhau ở đúng một bit buộc hai chữ ký khác nhau. Mọi cây xác định toàn bộ chữ ký phải hỏi đủ m bit trên mỗi đường. Với m không vượt ngân sách, hỏi trực tiếp rồi ánh xạ hành động cho cùng kết quả. Với m vượt ngân sách, #0018 từ chối trước khi gọi solver. Đây là lập luận cho chữ ký chuẩn mà chương trình yêu cầu. Nếu chỉ cần từ chối sớm vì thiếu quyền hoặc chấp nhận một kế hoạch dư thì không có cận này. DRD không tối ưu chi phí hành động trong đường chạy này.

### Thống nhất các nguồn bằng chứng

Đặt W0 là miền phản ứng thỏa receipt, binding, khoảng nạp và quyền đã quan sát. Miền lịch sử H là hợp các tích theo phép gán phiên bản cho nhóm writer như #0014. Chỉ khi có bằng chứng bao phủ, tương thích ngữ nghĩa và phạm vi nhóm thì dùng W0 giao H trên cùng biến quan sát. Nếu chỉ biết từng writer được bao phủ, bỏ ràng buộc nhóm. Nếu chưa có chứng thực, giữ W0, dùng H để xếp ưu tiên đo trong thí nghiệm thăm dò. Nếu miền giao có chứng thực rỗng, từ chối và báo mâu thuẫn. Mỗi thế giới ánh xạ sang tập kế hoạch thỏa đích, quyền và hạn. Dùng quy tắc trực tiếp khi các bit độc lập và action tách được. Xem xét giải theo vùng khi truy vấn có thể tách nhiều hiệu ứng, ràng buộc chung hoặc kế hoạch hợp lệ chồng lấn. Cần thực nghiệm chứng minh lợi ích trước khi coi bộ giải phức tạp là cần thiết.

[Shadow replay](codex_recovery/audit19/history.txt) dùng 35 trả lời thực của nhánh proposed trong data #0018 và 15 trả lời mới. Cache liên tục có cùng đầu vào quan sát nhưng hai phản ứng 5/5. Chọn phản ứng đầu sai 3/15 trên tập mới. Loại khóa mâu thuẫn khỏi học xác định, coi chúng chưa biết. Chín dự đoán còn lại đều đúng nhưng mô hình chỉ học khóa rỗng, trùng bộ nhớ theo loại. Nhánh thăm dò thu hẹp số bit chưa rõ từ 15 xuống 6, nhánh thật giữ đủ 15. Không có chứng cứ đồng phiên bản hay lợi thế riêng của học liên kết.

### Lựa chọn kế hoạch có deadline

Sau ablation, giữ phương án trực tiếp cho biến giữ trạng thái và mở hai cách đạt đích ở consumer tự cập nhật. Từ dữ liệu phát triển #0018, ước lượng trễ theo lớp còn chờ hoặc không còn chờ. Với tập kế hoạch khả dụng A, chọn argmin trên a trong A của 5R(a)+L(a)+dR(a)+0,1Q(a) với max thời gian đã quan sát trong lớp(a) không quá D. R là số restart, L số reload, d là trung bình giây-consumer gián đoạn trên một restart, Q số lần đọc chủ động. Từ chối nếu tập khả thi rỗng. Các hệ số là lựa chọn thăm dò. Q được giữ cố định để tách quyết định hội tụ. Đây là so sánh theo vỏ thời gian thực nghiệm, không phải bảo đảm rủi ro hay thời gian thực. Một follower khiến cơ chế tương đương một ngưỡng giữa hai phương án. [Hai khối thử](codex_recovery/audit19/costs.txt) ghi nhận 90,22 giây vượt cực đại hiệu chỉnh 87,38 dù vẫn kịp hạn 115. Cần kiểm định tiếp khả năng dự báo ngoài mẫu và giá trị của truy vấn trước khi mở rộng.

<a id="unified20"></a>

## #0020 · 29/12/2026 · Unified Learned Counterfactual Recovery

[Protocol gốc](codex_recovery/unified20/protocol.md) · [Kiểm toán](codex_recovery/unified20/audit.txt) · [Số đo](codex_recovery/unified20/results.txt) · [Can thiệp tiếp theo](codex_recovery/unified20/more.txt) · [Nhật ký](../../codex/0020_2026-12-29_unified.md)

### 1. Current method and remaining limitations

Giữ STRATUS, bài toán phản thực, C16 Robust và Exact DRD làm mốc. #0013 học phân hoạch đầu vào, #0014 liên kết giả thuyết writer khi có bằng chứng cùng phiên bản. #0018 dùng miền cold-start, #0019 cho thấy Direct đạt cùng quyết định trên tích độc lập. #0020 thực sự gọi `signature` và `key` trên 35 quan sát trước can thiệp của #0018. Planner mới thay hàm quyết định trong runtime tích hợp. Chưa gọi `bind`, `belief` hoặc DRD trên đường này. Chưa có chứng cứ cho phép đồng nhất phiên bản giữa nhiều dịch vụ.

### 2. Root-cause analysis

Tách bốn nguyên nhân. Lỗi import và trần CrewAI thuộc bản cài đặt. Năm trace thiếu thuộc thiết kế đo bị gián đoạn. Về biểu diễn, một container mới so với lần kiểm kê cũ có thể đã nạp trước hoặc sau lệnh sai. Cả hai có cùng ngữ cảnh quan sát x và nguồn live. Về hành động, sửa một trường có thể buộc nạp lại mọi trường của cùng tiến trình. Quan sát đầy đủ trạng thái cũng không bảo đảm có cách sửa.

### 3. Proposed architectural improvement

Tách miền hành động khả thi khỏi chi phí chọn hành động. Dùng hợp đồng cold-start để suy ra các kế hoạch đủ trong mọi thế giới còn tương thích. Khi một thao tác dư vẫn đạt đích, lịch sử có thể ưu tiên thao tác đó thay vì đọc trước. Không dùng xác suất thấp để bỏ qua một sửa chữa còn có thể cần thiết. Kiểm tra sau hành động trước khi pop. Nhánh DEV tiếp tục chuyển từ khóa bị ghi sang toàn bộ tập giá trị bị cùng một thao tác nạp lại.

### 4. Why the improvement should work

Cận một truy vấn mỗi bit của #0019 giả định cần nhận dạng kế hoạch tối thiểu. Khi reload một cache đang đúng vẫn bảo toàn mục tiêu, việc quyết định có cần đọc là bài toán chi phí. Khi restart có thể làm sai một trường độc lập, phải kiểm khả thi trước. Trên nguồn khép kín, container startup quan sát được trước ghi và còn nguyên danh tính loại trừ lần nạp đầu do ghi sai. Điều này không áp dụng cho cache reload. Hai Pod CoreDNS trên node dùng cùng nguồn volume nhưng khác tiến trình. Đây chỉ là động cơ khảo sát. [Tài liệu ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/) phân biệt môi trường startup và volume. [Mã kubelet](https://github.com/kubernetes/kubernetes/blob/master/pkg/kubelet/kubelet_pods.go) giúp định vị bước dựng môi trường. Không dùng URL nhánh động làm chứng thực revision hay tính đồng bộ liên Pod.

### 5. Mathematical formulation and algorithm

**Lịch sử và lựa chọn.** Đặt x = (kiểu nạp, cùng incarnation, live còn bằng post) và y = 1 nếu giá trị trước sửa bằng post trên khóa đã đổi. Học mọi phép chiếu S có số cột nhỏ nhất phân biệt các tập đáp án đã quan sát. Với mỗi S, gộp số đếm n₀,n₁ trong lớp x_S. Dùng q(x) = max_S (n₀+1)/(n₀+n₁+2). Ngữ cảnh đầy đủ chưa thấy hoặc có xung đột quay về hỏi trong Full. Với một thao tác chung u, nếu tất cả giá trị đều đúng thì thao tác dư. Xác suất giao không vượt xác suất biên nhỏ nhất. Dùng minᵢ q(xᵢ) làm ước lượng thận trọng theo quan hệ đó, không có bảo đảm thống kê cho q. Nếu phí dư nhân ước lượng nhỏ hơn 0,10, thực hiện thao tác đủ mà không thăm dò. Phí restart 1 và reload 0,5 là sở thích đã khóa. Học khóa tốn tới O(2^d d N) cho N hàng và d cột. Phân nhóm vết theo đơn vị hành động cần biết phạm vi thao tác.

**Miền đúng.** Gọi W là thế giới còn phù hợp, R(w) là hành động đạt đích trong w. Một thao tác được chọn trước quan sát phải thuộc giao R(w). Mô hình hẹp ban đầu giả định restart an toàn ngoài khóa thay đổi. Với footprint F gồm các biến startup của cùng tiến trình, J là tập khóa agent ghi, b là nguồn trước ghi, l là nguồn live, z là vector đã nạp. Giả định ánh xạ trực tiếp, không ABA, không có writer khác trên J, lịch ngoại sinh cố định, sửa nguồn xong mới tái tạo. Khi đó

- Nguồn đích T lấy b trên J và l ngoài J.
- Đích tiêu thụ hᵢ lấy bᵢ khi i thuộc J, còn lại giữ zᵢ.
- Giữ đạt đích khi z = h. Tái tạo đạt đích khi T chiếu lên F bằng h và được cấp quyền. Phải xác minh incarnation mới thực sự nạp T.
- Nếu cả hai sai, không có kế hoạch đạt đích trong lớp chỉ gồm sửa nguồn, giữ hoặc tái tạo trực tiếp từ nguồn đã sửa. Một chuỗi restart sau đó vẫn chỉ nạp T nếu nguồn ổn định. Không kết luận về override, phiên bản trung gian hay reload riêng trường.

[DEV](codex_recovery/unified20/footprint20.py) kiểm giao bằng liệt kê hai kết quả trong O(|F|), sau một quan sát vector. Khi có cập nhật độc lập trong F, ước lượng học chỉ được ghi để chẩn đoán. Direct tương đương kiểm điều kiện ngoài J trước restart. Phép đo này không phải kết quả của một bộ học joint mới. Một giá trị đúng do ngẫu nhiên không đủ chứng thực nếu W còn nhiều thế giới.

### 6. Experimental evidence

**Đợt chính bị gián đoạn.** Lần khởi động đầu sai import. Lần sau lưu 67 lượt, thiếu năm lượt đã khởi chạy, nối thêm đúng 18 lượt chưa chạy. Có 85/90 bản ghi gồm chín control. Không đạt yêu cầu bằng chứng 9/9 Full. Không thay tiêu chí hay nội suy lượt thiếu. Replay 116/116 quyết định không phải control trên hai panel chính và shift khớp patch, plan và trace. Cặp được ghép theo tình huống, block và vai trò, sau khi quyết định.

|Bảy cặp chung|Đúng|Probe|Lệnh quyết định đến xác minh|Restart / reload|Giây-consumer không Ready|Trễ trung vị (s)|
|---|---:|---:|---:|---:|---:|---:|
|Direct|7|11|120|7 / 2|17,61|4,543|
|Full|7|4|113|7 / 2|16,99|4,103|
|Static|7|4|113|7 / 2|17,03|4,245|
|Lookup|7|4|113|7 / 2|18,00|4,804|
|Uncertain|7|4|113|7 / 2|16,85|4,147|
|Point|7|0|111|7 / 4|17,82|4,463|

Cùng 43 lệnh xác minh mỗi nhánh trên bảy cặp. Không quan sát hại, mất cập nhật ngoài, từ chối hoặc chứng nhận sai trên mẫu này. Tổng probe giảm 63,6%, tổng lệnh giảm 5,8% so với Direct. Không suy ra cải thiện trễ ổn định. Nhánh đầy đủ số lượt Direct dùng 15/9 ca, Lookup và Uncertain mỗi nhánh 6/9 ca. Điểm chính nằm ở điều kiện cho phép sửa dư. Khóa học chỉ còn continuity. Gộp 20 startup env mới và 5 cache mới đều dương cho q = 1/27. Cache liên tục chia 5–5 nên phải hỏi. Static và Lookup cùng lựa chọn, Point reload dư ở quiet.

**Can thiệp thời gian, 44 namespace.** Ba lượt khởi động trong khoảng giữa kiểm kê và lần ghi rồi một lượt sau ghi. Bốn mục tiêu đều đạt cho từng nhánh. Direct dùng 4 probe và 1 restart. Full dùng 0 và 4, ba lần dư. Online dùng 3 và 2, một lần dư ở 411. Phát hiện lần đầu ở 412, sau một lần bỏ sót. Từ 413 khóa đổi từ continuity sang kiểu nạp cùng continuity. 414 có audit và mâu thuẫn cũ, chưa đo được khả năng nhận ra cơ chế cũ quay lại. Phí probe cộng can thiệp dư tương ứng 0,4 / 3 / 1,3. Xác minh sau sửa không cho biết thao tác vừa rồi có cần thiết.

**Hai khóa cùng tiến trình, 39 namespace.** Trước kiểm kê, giữa kiểm kê và ghi, sau ghi. Direct 4 lệnh đọc 4 giá trị, dừng khi thấy sai lần đầu 3/3, Shared 2/4, Read-all 6/6. Cả bốn chỉ restart một lần. Full 0/0 nhưng restart hai lần. Kiểm kê sát trước ghi cộng Shared còn một lần đọc, cộng Full còn 0. Cả hai tránh restart dư nhưng tốn thêm ba lệnh kiểm kê. Tính cả chúng được 39 và 38 lệnh, so với Shared 37. Chưa đo Static cùng mốc trực tiếp. Trong lịch này nó cũng sẽ chọn như Full. Không suy ra lợi ích liên dịch vụ.

**Hai khóa khác nghĩa vụ, 18 namespace DEV.** [Thiết kế](codex_recovery/unified20/footprint.md). Lịch trước lỗi, giữa lỗi và B hợp lệ, sau cả hai. Đối chứng giữa cho đích (A cũ, B cũ) trong process dù nguồn đích (A cũ, B mới). Giữ để lại A sai. Restart sửa A nhưng làm sai B. Root-only đúng 1/3. Direct chỉ xét A đúng 2/3, gây một sai lệch B. Từ chối mọi xung đột đúng 0/3. Direct xét đủ footprint và phép kiểm miền cùng đúng 2/3, từ chối trước ghi ở ca giữa, giữ stack và không sửa nguồn trong ca đó. Phải đo hại theo từng binding vì cả vector vốn đã sai. Kết luận về tính không đạt được phụ thuộc lớp hành động đã nêu.

### 7. Comparison with previous versions

#0019 chỉ có ước tính shadow. #0020 thực sự thay đổi số đọc trong runtime, chưa chứng minh lợi ích riêng so với Static, Lookup hay Direct đọc vector. Các mốc Original, Checked, Three-way, Restart-all, Dependency, Temporal và Read-all ở [#0019](codex_recovery/audit19/tally.txt) thuộc panel khác. Không ghép chéo để tính hiệu ứng. Kết quả simulator #0013–14 giữ nguyên phạm vi.

### 8. What has been retained, modified and removed

Giữ snapshot upstream, stack, chứng cứ UID/RV, kiểm quyền, đọc lại và quyền từ chối. Thay vai trò của lịch sử bằng ước lượng phí hành động dư. Bỏ giả định một đơn vị can thiệp luôn trùng một trường. Không loại DRD khỏi bài toán tổng quát. Không đổi EXEC-27, protocol cũ hay dữ liệu xác nhận.

### 9. Remaining scientific challenges

Mẫu do chính sách hỏi lựa chọn, các cặp chia sẻ lịch, một node và BusyBox. Dùng tên hoặc khóa mới chưa chứng minh chuyển sang workload mới. Đo Ready không đo lưu lượng. Không có bảo đảm nguyên tử. [Pilot local](codex_recovery/unified20/more.txt) trên stack nạp sẵn, có hạn chế công cụ. CrewAI 0.95.0 vượt trần cấu hình. Khi áp trần cứng 4, Direct và Full đạt trạng thái nhưng không nhánh nào hoàn tất đủ ba task. Chưa có benchmark chính thức.

### 10. Next concrete method-development iteration

Kiểm tra phạm vi action trên [KafkaQueueProblems](https://github.com/microsoft/AIOpsLab/blob/576c3f080c7ae2459a972afd4a2f8d5f01828430/aiopslab/orchestrator/problems/kafka_queue_problems/kafka_queue_problems.py). Phân biệt revision JSON trong ConfigMap, revision mà flagd phục vụ và thời điểm consumer nhận. So sánh Direct với diff theo đường dẫn JSON và cùng quyền đọc vector. Giữ bài chính thức nguyên trạng, tách extension có cập nhật đồng thời. Nếu không nhận dạng revision đã dùng, báo thiếu bằng chứng. Cần panel mới và khóa trước khi xác nhận, không bù năm lượt mất.

### Core Methodological Contribution

Phân biệt ba câu hỏi có thể kiểm riêng. Có thao tác chung đạt đích không, có đáng đọc trước khi sửa không, và bằng chứng nào cho phép chia sẻ một quyết định. Kết quả rõ nhất là tiêu chuẩn khả thi theo mọi binding cùng bị restart và phản ví dụ khi bỏ qua binding độc lập. Điều kiện có thể thực hiện bằng quy tắc tuyến tính. Chưa chứng minh thuật toán học mới vượt đối chứng mạnh.


## #0022 · Đánh giá chính thức AIOpsLab, pilot có trần

Giữ nguyên kiến trúc. Đơn vị phân tích là episode do Orchestrator khởi tạo, gồm cả rollout, retry và submit. Không cung cấp lỗi hoặc stack. Chỉ nhận điểm từ problem.eval, đối chiếu với start_problem. Phân biệt điều kiện dịch vụ được sửa trước cleanup với VALID_SUBMISSION. Một rollback chỉ kích hoạt recovery khi stack có phần tử ngay trước lời gọi thật. Thao tác patch đầu tiên sửa fault là mitigation. Nếu không có activation, conditional success và harmful recovery theo activation không xác định. Không có writer độc lập được chứng minh thì preservation không xác định. Thời gian cổng sai không phải downtime.

[Protocol vận hành và sai lệch](codex_recovery/official21/checkpoint.md). Bản có trần giới hạn riêng từng executor, ghi trạng thái hết vòng để giữ validation và retry chuẩn. Không sửa evaluator. Báo riêng token phiên AIOpsLab và token model gồm các lời gọi nội bộ. Không gộp các pilot lỗi runtime. Một task thành công khi không kích hoạt recovery chưa phân biệt được Direct, Checked và Full.

### #0022 · Phân biệt thiếu ghi nhận và thiếu khôi phục

Ở TargetPort-2, snapshot có resources rỗng không loại bỏ hai trường memory do kubectl-set hoặc kubectl-patch quản lý. Trên cùng text-service, snapshot có giá trị cụ thể khôi phục được giá trị ngay trước ba thay đổi kế tiếp nhưng vẫn chứa dư lượng của thay đổi đầu. Kiểm tra hậu nghiệm theo trường, không đổi tiêu chí benchmark. TargetPort-3 có restart không tạo bản ghi vì cờ dry-run không hỗ trợ. Phải tách số biến đổi quan sát được, số bản ghi hành động và số lần thực sự rollback. Chưa có đối chứng nhân quả về ảnh hưởng đến success.

### #0022 · Kiểm thử trực tiếp đường dẫn khôi phục trên Kubernetes

Giữ các bước nhận lệnh, server dry-run và điều kiện ghi stack của STRATUS. Adapter Ours đưa UID, spec trước ghi, post đã đối chiếu với dry-run và live vào policy.root qua learner20.choose. Giá trị thiếu được phân biệt với null. Những đường dẫn không thay đổi nằm ngoài tập ghi. Trước khi pop, yêu cầu JSON Patch qua điều kiện resourceVersion và kiểm lại spec. Không có quyền suy diễn lại revision consumer từ riêng spec nên số consumer contract ở đây bằng 0.

Kết quả tách ba điều kiện. Phải ghi nhận hành động, xác minh được receipt, rồi mới có thể đảo tác động theo từng trường. Khi dry-run của set resources không có metadata.creationTimestamp của Pod template trong khi GET có null, Ours gốc từ chối. Chỉ so sánh sau khi chuẩn hóa trường thời gian chỉ đọc trong đối chứng đã tách biệt. Khi đó cả hai giá trị memory được gỡ mà không mất scale hoặc sessionAffinity. Cả hai vẫn để lọt restart ở bước ghi nhận. Gỡ config không phục hồi danh tính Pod lịch sử. Xem [protocol](codex_recovery/official21/scripted22.md). Đây là chẩn đoán về biểu diễn và thực thi. Không xác lập lợi ích riêng của học, Exact DRD hay khả năng tổng quát.

## #0023 · Nhận diện hiệu ứng ghi trước khi suy luận phục hồi

### Phạm vi và câu hỏi

Chỉ xét một giao dịch chưa commit của agent. Trạng thái đích giữ mọi phép gán độc lập từ writer ngoài và bỏ các tác động của giao dịch agent. Trigger một bit không phân biệt hành động tốt và xấu tùy ý của cùng agent. Đơn vị khôi phục là trường trên đối tượng cố định UID. Tiêu chí kiểm tra cả hai spec, không tuyên bố đảo ngược Pod đã chết hay side effect bên ngoài. STRATUS vẫn là parent. Không đổi protocol E2E và không dùng tín hiệu chẩn đoán.

### Tại sao ba ảnh có thể không đủ

Gọi B, P, L là giá trị trước, sau ghi của agent và tại thời điểm phục hồi. Trong cả O1 và O2, replicas có ba ảnh (1, 2, 2). O1 không có ghi khác trên trường, nên đích là 1. O2 có controller ngoài gán 3 rồi 2, nên đích là 2. Các spec của Deployment tại cả ba mốc khớp trong dữ liệu. Một hàm xác định chỉ nhận ba giá trị này phải cho cùng đáp án ở cả hai lịch. Không thể luôn đúng. Mệnh đề giới hạn đầu vào ở giá trị trường hoặc spec, không bao hàm toàn bộ metadata, lịch sử, đồng hồ hay danh tính writer. Chỉ biết revision thay đổi cũng chưa chỉ rõ trường nào bị ghi.

### Giao dịch và trạng thái đối chứng

[effects.py](codex_recovery/effect23/effects.py) duy trì trạng thái thực F và đối chứng C bắt đầu bằng cùng inventory. Một sự kiện gồm UID, phiên bản, định danh sự kiện, bit nguồn ghi là chính agent và spec sau commit. Bộ thu độc lập loại dry-run, cập nhật status và thao tác không thành công. Lấy hiệu ứng từ thay đổi quan sát được dù bộ lập kế hoạch không biết cú pháp lệnh. Các lệnh chỉ đọc không có thay đổi spec. Quy tắc replay là

    F₀ = C₀ = B
    Dₜ = diff(Fₜ₋₁, Fₜ)
    Cₜ = Cₜ₋₁                         nếu agent ghi
    Cₜ = apply(Cₜ₋₁, Dₜ)              nếu writer khác ghi

Khi nhận trigger, kiểm tra UID và so F cuối với live. Ánh xạ chênh lệch giữa C và live qua learner20.choose(full) và policy.root ở bước biên dịch. JSON Patch dùng điều kiện UID và resourceVersion, sau đó đọc xác minh toàn bộ spec. Không có reader contract trong thiết lập này nên quyết định học không tham gia. Kiểm tra sau ghi chỉ chứng minh thực thi kế hoạch, chưa chứng minh C đúng. Đây là khác biệt giữa lỗi suy luận và lỗi thực thi. Không có atomicity giữa hai tài nguyên.

### Điều kiện đúng và baseline tối giản

Với miền trường ổn định, nhật ký đầy đủ đúng thứ tự trên từng UID và phép gán ngoài độc lập ở các trường thay đổi, quy nạp theo sự kiện cho thấy C tại từng trường là giá trị ghi ngoài cuối cùng hoặc B nếu không có. Đó cũng là kết quả của xử lý ngược, chặn trường sau khi gặp lần ghi ngoài gần nhất. Vì vậy Owner là đối chứng bắt buộc. Hòa với Owner không chứng minh cần một mô hình phức tạp hơn. Quy nạp không áp dụng cho writer tính giá trị từ hành động sai, phép ghi cùng giá trị không thể thấy qua diff, thiếu vòng cập nhật trung gian, field path không ổn định hoặc lịch sử chưa biết bị mất. Không thể dùng equality cuối để chứng minh log đầy đủ.

### Danh tính cấu trúc

Khi writer ngoài thêm phần tử vào danh sách, xem toàn bộ danh sách là một giá trị có thể đưa cả thay đổi sai vào đối chứng. [keyed.py](codex_recovery/effect23/keyed.py) sử dụng khai báo list-map của API server, chuyển mỗi phần tử thành ánh xạ theo bộ khóa mà schema chỉ định và giữ thứ tự live khi trả về JSON. Schema cấp danh tính, lịch sử cấp nguồn ghi. Cả hai là giả định kiểm chứng được. Mảng không có khai báo phù hợp vẫn áp dụng quy tắc cũ. Chưa xác định ngữ nghĩa thứ tự, phụ thuộc giữa biến môi trường, tái tạo phần tử bị xóa hoặc cấu trúc không tương thích. Không tuyên bố phát minh ra danh tính phần tử theo schema.

[Protocol và kiểm tra lại](codex_recovery/effect23/README.md). Kết quả DEV đứng riêng với benchmark. Cần phân biệt định danh được phép ghi, phục hồi trường, hội tụ của đối tượng và khả năng đảo ngược hậu quả đã lan truyền.

### Kết quả DEV và quyết định giữ baseline

[Scripted](codex_recovery/effect23/runs_scripted_summary.csv) ghi nhận Ours, Owner và Three-way đều đúng 4/4. [Oracle](codex_recovery/effect23/runs_oracle_summary.csv) ghi nhận Ours và Owner đúng 6/6, Three-way 4/6, Direct 2/6. [Bổ sung S3](codex_recovery/effect23/structure_scripted_summary.csv) và [O4](codex_recovery/effect23/structure_oracle_summary.csv) cho thấy giới hạn replay khi danh sách bị gộp nguyên khối. Ours và Owner không khóa đều đạt 0/2 trên từng lịch, thêm khóa đạt 2/2 trên từng lịch. Hai cách suy luận có cùng đích trên 36/36 đối tượng khi phát lại cùng bằng chứng, kể cả lúc sai. Giữ Owner có khóa làm baseline bắt buộc cho lần so sánh tới. Không suy ra cần học từ dữ liệu này.

## #0024 · Causal Counterfactual Recovery Beyond Ownership

Counterfactual Recovery for Long-Horizon AI Agents under Concurrent External Interventions.
At ordered event t, unknown mechanism m produces endogenous response
R_t=g_m(S_t,A_t,E_t,U_t) and S_{t+1}=F_m(S_t,A_t,E_t,R_t,U_t).
History H contains actions, partial emissions O_t=h_m(S_t,R_t,V_t) and evidence acquired.
E denotes external commitments fixed independently of the agent. An adaptive external
writer belongs in g. Intervene by replacing the pending transaction's actions with
no-ops, sharing initial state, event schedule, E, latent shocks U and sensing noise V,
recomputing responses at each step. Other policies responding to observations must
also be recomputed. Compare protected projection P after the last scheduled response
and instantaneous recovery at T, before any further response. Schedule changes and
delayed side effects fall outside the current adapter.

For each history group retain m iff some shared shock explains every observation in
that group. Intersect over groups with independent shocks. At test retain pairs (m,u)
consistent with the whole factual sequence. Propagate each through the intervention.
Attribution concerns which response changes under intervention, even for the same writer.
State identification requires a singleton target. Action identification requires a
common successful plan across compatible worlds, given their feasible safe plan sets.
A known target may still be unwritable. Conversely a relative operation can work across
different unknown targets. Minimize evidence plus edit cost among certified policies
subject to zero new errors on correct protected coordinates. Empty support is model
failure. The implemented restricted solver uses absolute atomic edits, a single
optional shock read when some branch resolves ambiguity, and abstention. It does
not optimize the general objective. Positive per-key cost favors omitting no-ops.

**Proposition.** With nonempty support containing the true world, correct intervention
semantics and independent writable coordinates, editing only unanimous targets is
sound and inclusion-maximal among edits guaranteed correct individually.
The true trajectory remains compatible at every step by induction on factual events.
Shared shocks and deterministic transitions then generate its correct alternate trajectory
by induction. An agreed edit therefore matches truth. For any disputed coordinate two
compatible worlds require different absolute values, defeating every fixed assignment.
This does not cover coupled constraints or guarantee completion. With y=min(4,a x+u),
observing x=2,y=3 permits (a,u)=(0,3),(1,1). At x=1 targets are 3 and 2.
Even observing u=2 at x=2,y=4 leaves a=1 and 2 indistinguishable with targets 3 and 4.
A sufficient probe must separate conflicting actions, not merely reveal the shock.

[DEV implementation](codex_recovery/causal24/README.md) enumerates finite mechanisms
in O(|M||U|N) time for N rows including training, O(|M||U|) auxiliary space.
Only the final response matters in this overwrite process. The adapter assumes ordered
records, independent tag, stable shock within each episode and no write after the last
read. Version-space reasoning follows #0013–14. Neither Exact DRD nor VE is executed.

## #0025 · Robust learning for counterfactual recovery under distribution shift

### Formulation

Use the coupled intervention, protected state and comparison time of §0024. At trigger,
world w includes transition mechanism, current hidden shocks and completion of partial
history. V contains all declared worlds explaining the current observations. A(w)
contains feasible safe plans that recover the protected projection under the intervention.
For an absolute edit the plan here sets x to its recorded preimage, sets y to the
recomputed response and keeps tag. Sensors are passive deterministic maps of w.
Histories D from earlier episodes induce strictly positive weights π, never support.
The adapter estimates weights proportional to one plus the number of historical
telemetry pairs matching each response function, uniform within latent loads before
conditioning. This is a preference score, not a calibrated drift posterior.

For a budget-B tree T, let r_T(w) be its indicator of certification and c_T(w)
the number of queries. A leaf can certify only on nonempty V with nonempty
intersection of A(w). Require that same plan to be executable at the observed
resource version. For the finite adapter all decision regions are disjoint target
classes. The uniform reference U maximizes total r then minimizes total c.
Guard maximizes (Eπ r, −Eπ c) lexicographically subject to r_T≥r_U and
c_T≤c_U+1 pointwise. Unconstrained Learned removes those two inequalities.
Current observations always filter V, also when a sensor returns an unexpected value.
Empty support abstains. U is feasible whenever the same budget and sensors are used.

```
V ← current compatible mechanism–shock pairs
π ← normalize positive historical weights on V
Trees(V,B,Q):
    if V empty return abstain
    if plans intersect return a shared feasible plan
    include abstain
    for each informative q in Q if B>0
        partition V by sensor q
        combine one child from Trees(cell,B−1,Q minus q) per outcome
U ← uniform lexicographic optimum
T ← weighted optimum among trees preserving U's leaves of success per world
     with at most one extra read per world
follow T using factual sensors, abstain on unrepresented branch
commit only certified plan, read back protected state
```

### Guarantees and limits

**Support invariant.** Assume the true current process belongs to the finite class,
the factual record and deterministic sensors are faithful, exogenous coupling is
correct, queries do not change the process, and no intervening write invalidates the plan.
Then the true world survives each partition by induction, irrespective of history.
Every certified plan succeeds. For any history-induced distribution, Guard recovers
every in-class case recovered by U. This also covers arbitrary reweighting or switching
between episodes. It excludes within-episode changes absent from the class.

**Coverage rigidity.** Any tree dominating U pointwise in r must have exactly the
same success vector, since one strict gain with no loss contradicts optimality of
U under full-support uniform mass. Consequently the constrained problem is purely
cost selection. At B=1 a nontrivial optimal tree either makes one read everywhere
or makes none. There is no strict cost gain. The same obstruction holds for a
single available sensor. Across arbitrary distributions, a uniform expected cost
improvement would require pointwise savings by considering point masses, contradicting
U's secondary objective. A learned policy that strictly improves somewhere must
cost more elsewhere unless the reference was suboptimal.

**Cost transfer.** Conditional on the initial information let Δ=c_U−c_T and
δ=Eπ Δ≥0. If true conditional P has TV distance ε from π, then
E_P Δ ≥ max(−1, δ−(max Δ−min Δ)ε) ≥ max(−1, δ−(B+1)ε).
Indeed the signed mass moved is ε and moving it from maximal to minimal saving
loses at most its range times ε. Strict improvement requires positive margin above
the uncertainty penalty for this sufficient test. At B=2 the range is at most
two because a nonconstant useful tree needs the first read. This is a sensitivity
bound, not a measured guarantee of calibration. It adapts standard bounded-loss
prior sensitivity to paired recovery costs. No distributional claim covers a
missing mechanism.

**Two unit-cost sensors.** For full budget, define F as worlds decidable using all
sensors. With strictly positive weights every optimum certifies exactly F since
reading all attains F. For first query q, each outcome cell either has one target,
has no member of F, or requires the remaining query to retain F. Thus expected
cost for ambiguous root and nonempty F equals 1 plus mass of cells of the last
kind. Choose the query minimizing that mass. A pure or completely unresolved root
costs zero. This proves the simple frequency rule exact and the +1 constraint
vacuous here. Example with three worlds of targets 0,1,0 and sensor pairs 00,01,11
has two orders saving a read on opposite endpoints. Prior mass on the endpoint
missed by uniform tie-breaking favors reversing the order. Reversed deployment
mass reverses that gain without affecting safety. At one read the same example
forces a trade between endpoints. With one query left and a fixed baseline certificate
set, picking the largest frequency alone may sacrifice a baseline success.

**Information limit.** Worlds with identical complete sensor signatures cannot be
separated by any adaptive tree, by induction on each query. A guaranteed action
exists on a signature iff feasible plan sets intersect. Identification of all
latent variables is unnecessary. With x=4, u=0, ceil(x/2) and max(0,x−2)
both produce raw 2 and observed 2, yet give 1 versus 0 at reference 1.
Even full evidence leaves no common exact edit. At x=2 and u=0 the undeclared
floor(x/2) and declared ceil(x/2) agree factually but disagree at reference 1.
A silent wrong certificate is possible even with all measurements. A conservative
envelope can trade coverage for safety, but does not detect which world is true.

Tree enumeration combines Cartesian products of outcome branches and may grow
exponentially in the number of decision nodes. The two-sensor rule can use linear
time and space in |V| via hashed outcome and joint signatures. The measured
simple implementation uses pairwise comparisons, O(|V|²). [Code and protocol](codex_recovery/robust25/README.md).

### Relation to prior work

- [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html) already separate decision regions from hypothesis identification. [Golovin et al., NeurIPS 2010](https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html) study cost-sensitive Bayesian equivalence-class determination. Prior-guided tests with logical stopping are established. Our enumeration does not implement HEC or EC².
- [Cuong et al.](https://yenan.github.io/pub/cuong2016robustness.pdf) analyze sensitivity to prior error. [Tang et al., AISTATS 2026](https://proceedings.mlr.press/v300/tang26d.html) study model misspecification. We distinguish reweighting fixed support from losing the true coupled world. [Foster et al., ICML 2021](https://proceedings.mlr.press/v139/foster21a.html) amortize adaptive experimental design. We solve a small decision problem online.
- [Learning-Augmented Query Policies](https://arxiv.org/abs/2011.07385) studies predictions for costly queries. [SPIBB, ICML 2019](https://proceedings.mlr.press/v97/laroche19a.html) protects behavior relative to a baseline in offline RL. Here the reference constrains certification on each compatible world, with no learned value function.
- [Sagawa et al., ICLR 2020](https://openreview.net/references/pdf?id=bWO5RqfDE) address worst-group performance. Here group minima are diagnostics. No group-DRO optimizer is trained. [von Kügelgen et al., NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/97fe251c25b6f99a2a23b330a75b11d4-Abstract-Conference.html) investigate identification of causal representations. We declare variables and candidate functions and test a weaker action-level requirement.

The candidate contribution is the recovery-specific comparison of feasible counterfactual
actions, baseline coverage rigidity and cost sensitivity. No claim of priority for
the general separation of learning and certification, the finite search, or the TV inequality.

## #0026 · Counterfactual Action Identifiability through Transferable Historical Evidence

### What must transfer?

Retain §0024's paired intervention and §0025's evidence rule. A source trajectory and
a target trajectory may share some *coordinates of their mechanisms*. Their entire
transition laws, workloads and posterior probabilities need not agree. A reliable
link is a structural assertion supplied by the environment contract, e.g. an
immutable response component actually invoked by the interpreter, with complete
input semantics. Similar outputs alone never imply that assertion. Separate
unlinked components with fresh variables. If only a distributional preference is
credible, use history for ranking queries. With no such basis, use uniform ranking.
A missing dependency or hidden mutable state defeats identity by revision alone.

Let W be the current worlds compatible with observations, E a collection of possible
link assignments, and D the source records. For each e, existentially quantify source
parameters and disturbances consistent with D and e. Keep the union V of compatible
current worlds across e. For plan a let R(a) be worlds where it is feasible, preserves
legitimate changes and reaches the protected counterfactual projection at T. A
certificate requires nonempty V contained in R(a). If E allows an unrestricted
unlinking with an independently consistent past, V=W. In fact any w can be joined
with that past. Thus historical observations alone cannot remove even a single
conflicting action under arbitrary switching. This is why membership in a recurrent
family must be justified externally.

Assume a true joint explanation is in the class and valid links only restrict W.
For fixed current observations any certified plan before restriction is still valid
afterward. Coverage increases exactly at cases where every plan had a counterexample
in W but at least one feasible plan has no counterexample in V. This statement is
about available information. Reallocating a bounded query budget can change which
observations are obtained. For two exhaustive sensors, positive weights and full
budget the rule of §0025 retains every identifiable case. No guarantee applies to a
missing mechanism, incorrect provenance, unmodeled action constraints or an update
between observation and execution.

### An implementable projection for compositional responses

Represent stable components by integer potentials. A historical raw effect corrected
for measured disturbance supplies a difference interval L ≤ z_j−z_i ≤ U. A row
linking two revisions constrains their joint effect. There is no requirement to have
seen their current combination. Repeated rows share nodes only under the provenance
contract. Coordinates, coefficient signs and disturbance bounds are declared.
The learned representation is a feasible relation between response values fitted
from multiple factual invocations. It is set-valued and does not discover the
causal variables.

For the adapter, z_(p,x) is the response of revision p at input x in [0,4] and z_b
is the negative offset of budget revision b in [−2,0]. A historical record has
raw = z_(p,x)−z_b + d + η, measured d and 0 ≤ η ≤ e. It contributes the interval
[raw−d−e,raw−d]. Sources can have different d. The current episode has base load
u ∈ {0,1,2,3}, factual f=z_(p,x)−z_b, counterfactual r=z_(p,1)−z_b and
y_t=min(5,f+u+(t mod 3)). The accumulator adds y_t at each step starting at zero.
Replace the single agent write with a no-op, share the component revisions, u,
time schedule and independent tag, and recompute y and total using r in place of f.
Compare x, final y, total and tag at the last step after an instantaneous repair.
A single guarded absolute write is the available full intervention. Previous
consumption and irreversible effects are outside this model.

**Exact projection.** Encode an interval by edges i→j of weight U and j→i of weight
−L. Let d be all-pairs shortest distances, with bounds to a common origin. A negative
cycle means inconsistent evidence. Otherwise retain exactly the pairs (r,f) whose
three differences r, f, f−r satisfy the six directed distances between b, (p,1)
and (p,x). Necessity follows by summing inequalities. For sufficiency fix retained
node values a=(0,r,f). Extend to every node v by min_i(a_i+d(i,v)) over retained i.
Pairwise constraints give the prescribed values on retained nodes. Triangle
inequalities verify each edge. Translate the common origin to zero, preserving
all differences. Integrality follows from integer distances. Thus projection loses
no relevant world, even when individual potentials are not identifiable.

For instance, a historical source at another budget b' can identify
z_(p,1)−z_(p,x) by subtracting two adjusted rows. Adding the current raw response
recovers the new raw target even if neither offset is known. More generally directed
paths witness upper and lower bounds. If these bounds leave multiple pairs but
all yield the same clipped response and total, the intervention is still known.
If two distinct required absolute targets remain on an identical observation
signature, no exact deterministic edit exists and randomization cannot guarantee
success in both. A known but unwritable target is a separate feasibility failure.

```
create distinct nodes for effects without a verified link
correct each source record for measured load and bound residual uncertainty
close the difference constraints; reject inconsistent support
project onto the reference, factual and context nodes
enumerate only projected pairs and current latent demand
retain pairs producing the observed factual sequence
group by required feasible edit, use the two-sensor policy of §0025
intersect with actual answers, abstain on empty or conflicting support
apply common edit under the observed version and verify protected fields
```

Closure costs O(n³) time and O(n²) space for n potential nodes, followed by
O(|pairs|·|loads|·h) rollout work before query selection. The raw parameter table
can grow exponentially in n. The implementation recomputes closure per episode.
Historical logging and issuer integrity are not free.

### Exploratory refinement after lock, separate from confirmation

When a reliable bound k on the number of invalid **source blocks** is available,
form the union of projections after deleting any k blocks, always retaining the
current constraints. If at most k are invalid, one branch deletes them all. Since
deletion only weakens constraints, exactly k covers all smaller deletion sets.
A plan survives iff no conflicting world can satisfy the hard constraints and all
but k blocks, provided the union is nonempty. Equivalently the smallest number of
blocks a conflicting hard-compatible world must violate exceeds k. This is a
plan-specific robustness margin. Repeated copies within one source do not increase
it. Complexity multiplies by binomial(n_sources,k). If k is unknown and every
source can be unlinked, the impossibility above returns. No k was estimated or
chosen from confirmation. [DEV enumeration](codex_recovery/transfer26/robust_dev.py)
tests one copied wrong block and independent valid blocks.

### What we inherit from the literature

- [Pearl and Bareinboim on external validity](https://bpb-us-w2.wpmucdn.com/u.osu.edu/dist/7/36891/files/2017/07/PearlBareinboimStatSci2014ExternalValidityDoCalculus-10csxyf.pdf) make differences between populations explicit. [Correa et al., ICML 2022](https://proceedings.mlr.press/v162/correa22a.html) give graphical conditions for transporting counterfactual distributions. Here the query is the feasible edit for one partially observed trace. Our restricted additive solver is not a replacement for their identification algorithm.
- [Peters et al.](https://rss.onlinelibrary.wiley.com/doi/10.1111/rssb.12167) and [Rojas-Carulla et al., JMLR](https://www.jmlr.org/papers/v19/16-432.html) motivate invariant conditional mechanisms across environments. Finite agreement cannot establish structural sharing in our setting. A revision contract supplies that assumption.
- [Bing et al., CLeaR 2024](https://proceedings.mlr.press/v236/bing24a.html) study identification of causal representations from interventions. Our coordinates are supplied, so learning response constraints is a weaker result. [Bayesian active causal discovery](https://proceedings.mlr.press/v267/wang25bp.html) motivates collecting evidence about competing mechanisms. The live controller only reads existing information and cannot run new interventions.
- [Learning-Augmented Query Policies](https://arxiv.org/abs/2011.07385) motivates keeping predictions separate from validity. [SelectiveNet](https://proceedings.mlr.press/v97/geifman19a.html) motivates joint risk and coverage reporting. The weighted mode is an uncalibrated diagnostic. [Manski and Tetenov](https://cemmap.ac.uk/wp-content/legacy/resources/files/manski09_4.pdf) discuss treatment choice under uncertainty and regret. A hard requirement of a common safe action here differs from minimizing expected or worst-case regret.
- [Dechter, Meiri and Pearl, Artificial Intelligence 1991](https://cse.unl.edu/~choueiry/Documents/DechterMeiri-AIJ.pdf) provide the classical difference-constraint machinery. The recovery-specific adaptation projects shared effects onto a coupled factual/counterfactual contrast, then checks action invariance. No priority claim for shortest paths, transportability or selective prediction.

[Protocol, archive and evaluation](codex_recovery/transfer26/README.md)

## #0027 · Robust and transferable counterfactual recovery

### Consolidated method

1. **Counterfactual recovery formulation.** Keep external intents, their ordering
and shared exogenous inputs fixed. Replace the offending transaction by a no-op.
Recompute endogenous acceptance, downstream state and all consequences up to a
declared comparison time. Compare protected observations after repair. Capture
feasibility, cost, and harm separately from correctness.
2. **Transferable mechanism representation.** Encode only justified relationships
between effects in different invocations. A stable component key licenses reuse
only if all relevant inputs and state dependencies are accounted for. Distinct
timestamps of a mutable quantity are distinct variables even on the same object.
Include anchors, difference bounds and any undisputed causal updates. Project
to sufficient response contrasts. Current admissible plans depend on the set
of compatible effects, not on a belief that the most frequent model is true.
3. **Uncertainty-aware recovery planning.** Seek a common feasible plan. If static
edits disagree, allow a feedback policy whose intermediate actions are authorized,
safe on every branch and generate reliable observations. Use direct rules when
the mechanism implies them. Otherwise choose evidence via uniform or frequency
stopping, or abstain. A conditional plan needs a verified transition contract.
Execute with version guards and verify the final protected state.

### What uncertain history can and cannot certify

For fixed current evidence and action a, treat a historical block as decision
relevant only if admitting versus unlinking it changes the set of counterexamples
to a. Group observations by potential shared failures before reasoning about
provenance. If arbitrary sources may be wrong, include the world where every
unverified link is dropped. Assuming such a world has no further joint restrictions,
no number of repeated uncertain measurements can establish a missing constraint.
This follows by attaching the same arbitrary history to each currently compatible
world. If all these worlds admit the same plan, source truth need not be identified.
Otherwise an independent measurement, a defensible link contract or abstention
is necessary. There is no inferred corruption budget in #0027. In #0026 removing
constraints can only enlarge the set of possible edits' targets, so robustness to
bad sources alone cannot resolve a missing response under structural drift.

### Native admission as a test of this formulation

A ResourceQuota controller tracks usage. Native admission checks a new request
against the enforced hard limit. See the [quota documentation](https://kubernetes.io/docs/concepts/policy/resource-quotas/),
[API status fields](https://kubernetes.io/docs/reference/kubernetes-api/core/resource-quota-v1/)
and [admission implementation](https://raw.githubusercontent.com/kubernetes/kubernetes/master/staging/src/k8s.io/apiserver/pkg/admission/plugin/resourcequota/controller.go).
The implementation link describes upstream code. The archived v1.32.2 responses
are the evidence for the tested build. The quota status controller and synchronous
admission plugin play different roles. No local code decides the observed HTTP verdict.

Assume sequential unit CREATEs, unique names, a single effective cap, no deletes
or competing count changes during the request sequence and recovery, and rejected
creates without protected side effects. A cached usage before a gap is untrusted
even if quota UID is unchanged. Let H be the old cap, L<H the mistaken cap, n
the unknown usage at sequence start, 0≤n≤H, and m the number of requests. For
each receipt b_t in {0,1}, impose n_(t+1)−n_t=b_t and respectively n_t<L for
acceptance or n_t≥L for quota denial. A contemporaneous used value anchors the
count. In this monotone process the last rejection records terminal usage because
no subsequent request can succeed. These are #0026 difference constraints over
time instead of across additive components. The compiler, unit law, rejection
semantics and authorization to retry come from the adapter. There is no learned
controller equation or verified constancy across the gap.

**Feedback identifiability.** The no-error prefix is k=min(m,H−n) and factual
prefix a=min(m,max(0,L−n)). Every admitted intent remains admitted counterfactually.
After restoring H, at most k−a further creates can succeed. Try the next authorized
rejected requests in order, stopping on the first quota denial or after
max_possible(k)−a attempts. For every compatible n the first k−a succeed, and
any additional attempt is denied without changing protected state. Hence the same
feedback plan is valid across worlds with distinct k, whereas a common exact
forecast of k does not exist. Even a fixed overlong list may produce the right
state through rejection. This is not a proof of necessity of adaptive actions.
An external consumer of a denial, billing for rejected work, an intervening
writer, non-unit requests or lack of replay permission can invalidate this result.

**Reduction.** If any denial occurs, final used≥L. With only codes and at least
one success, used=L. With all denials, used=L is still possible. Thus the attempt
bound reduces to min(m−a,H−L), or min(m−a,H−used) given a current receipt.
A mandatory read after restoring H can give used for free at decision time.
No graph search, historical prior or corruption count is required here. The
native result tests transfer of the formulation and bound representation, not
the necessity of that representation. [Protocol and reproduction](codex_recovery/consolidate27/README.md).

<a id="verify24"></a>
### #0024 supplementary DEV · 29 Dec 2026 · response identification and solver control

[Locked design and reproduction](codex_recovery/verify24/README.md).
Same writer family as #0024. The intervention removes the agent's transaction,
holding the external mechanism, event schedule, demand and independent tag fixed.
Each scheduled endogenous response is recomputed. Compare immediately after the
last event and the repair, assuming distinct writable fields, no intervening
writers during recovery and an accepted conditional patch. This test compares
terminal states. Earlier exposure, irreversible effects and access constraints
require a different feasibility analysis.

**Owner criterion.** Suppose the initial input is r, the terminal factual input
is x and the writer is memoryless with response f. Undoing only the input and
retaining the last external value is exact iff f(x,u)=f(r,u). This follows
coordinate by coordinate since the other coordinates already agree. A causal
edge alone is insufficient to decide whether to edit an external value.

**Decision rule.** Given factual rows (x_i,y_i), retain every pair (a,u)
consistent with all rows and the chosen mechanism support. Predict f_a(r,u)
for each pair. The root action is fixed, so the DRD action is the change
to y, including no change. If the set is empty, abstain. With positive weights,
one optional observation u and budget one, DRD and direct grouping coincide.
Act immediately for a singleton target. Otherwise asking strictly increases
decidable mass iff at least one nonempty u-block has a singleton target. If
none does, a query only costs more. This explains equality of plans and reads,
even with a wrong support. The inherited solver does not repair support errors.

**Sensitivity to slope support.** Assume nonnegative integer x,u,a and cap K>0,
with f_a(x,u)=min(K,ax+u), u≤K. Slopes ≥K are observationally equivalent to K
at every admissible x, including zero. This finite quotient preserves support,
not an arbitrary prior. For each u intersect [0,K] with the following constraints.
At x=0 require y=u. At positive x, y<K fixes a=(y-u)/x exactly (reject noninteger
values). A saturated row implies a≥ceil((K-u)/x). Discard empty intersections.
Monotonicity makes equality of response endpoints necessary and sufficient for
agreement over the interval. Test endpoint equality across u before querying,
and within each u-block to decide whether a query is useful. Bounds takes
O((K+1)n) time for n rows and constant streaming space for the extrema, plus
storage if caching all blocks. Explicit pair enumeration takes O((K+1)^2 n)
before DRD. This is an analytic baseline for the declared response class.

**Sharp limit after observing demand.** For compatible data with no unsaturated
positive input, let L be the maximum lower bound above, default zero. At r>0,
the target is identified iff u+Lr≥K. Otherwise slopes L and K both fit and
predict different values. An unsaturated positive row identifies a directly.
Thus extending a saturated trace can be uninformative. At K=4, u=1, r=2, both
a=1 and a=2 give y=4 at x=3 and 4, yet targets differ (3 vs 4). Two pairs of
actual no-history episodes reproduce this collision. The six abstentions of
the expanded class include these four episodes plus two with historical evidence
that the expanded class deliberately excludes from certification. Only under
the stated invariance assumptions could historical evidence disambiguate them.

The original learned set eliminated all but one slope on each matched training
pair. Relative to cold it saved ten demand queries in 80 in-class tests but
lost 16 successes on 20 drift schedules. Widening to the quotient above kept
114/120 exact with zero observed harm and six abstentions. Interval bounds
matched every decision. [Paired results](codex_recovery/verify24/results.txt).
No claim of solver advantage, identification beyond the assumed family, or
generalization to long-running workloads.

<a id="discover29"></a>
### #0029 · Learning the response program and acquiring distinguishing evidence

[Reproduction, code and scope](codex_recovery/discover29/README.md). Exploratory
diagnostics of already opened factual histories. No change to STRATUS, C16 Robust,
Exact DRD or previous protocols. We isolate the representation feeding the
decision problem after a transaction is flagged. No change to the action executor.

#### Research basis

* [Jha et al., ICSE 2010](https://www.microsoft.com/en-us/research/publication/oracle-guided-component-based-program-synthesis/)
  motivate constructing consistent programs from components and asking for
  distinguishing examples. We enumerate a small grammar and retain disagreement
  only insofar as it affects a repair. The environment may expose only a projection
  of a response. An input that distinguishes programs need not identify a repair.
* [Elahi et al., ICML 2024](https://proceedings.mlr.press/v235/elahi24a.html)
  select interventions in a separating system for causal discovery.
  [Agrawal et al., AISTATS 2019](https://proceedings.mlr.press/v89/agrawal19b.html)
  target particular causal features. Our target is the post-intervention action.
  No unrestricted interventions, causal graph recovery or track-and-stop guarantee.
* [Wagenmaker and Jamieson, COLT 2020](https://proceedings.mlr.press/v125/wagenmaker20a.html)
  study active input design for linear system identification.
  [Fiez et al., NeurIPS 2019](https://proceedings.neurips.cc/paper_files/paper/2019/hash/8ba6c657b03fc7c8dd4dff8e45defcd2-Abstract.html)
  distinguish the measurement set from the decision set. We ask when an allowed
  measurement at a different input identifies a counterfactual response. Their
  noise models, rates and design algorithms do not transfer automatically.
* [Zhang et al., ICML 2022](https://proceedings.mlr.press/v162/zhang22ab.html)
  bound counterfactuals using compatible structural models.
  [Xia et al., ICLR 2023](https://openreview.net/pdf?id=vouQcZS8KfW)
  study identification and estimation with neural causal models. Here we can
  explicitly exhibit two compatible deterministic programs. Zero disagreement
  establishes only within-class identification, conditional on shared exogenous
  variables. We do not estimate population counterfactual distributions.
* [Golovin et al., NeurIPS 2010](https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html)
  motivate EC². [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html)
  formulate decision region determination. We use the project's inherited
  exact finite search and compare against independent tree enumeration.
  These acquisition objectives are prior work. EC² minimizes expected remaining
  unnormalized cross-target edge mass, target MI minimizes conditional entropy.
  Frequency + Stopping here is a multi-channel extension with empirical response
  counts and positive smoothing. It checks immediately resolved mass and uses
  search to break zero-gain ties with budget left. No optimality claim for it.

#### Two candidates, one structural question

Let e be an executable response expression, theta_i local parameters, u_i
external demand and O_i the observed projection of the i-th execution. A
world agrees with factual rows and acquired readings. Replace the agent's
input x by its preimage r, retain (e,theta_i,u_i), schedule and independent tag,
then recompute the endogenous response. For #27 all opened drift paths have
one step and total equals y. For #28 the writer is memoryless, so evaluate the
last response after removing all agent writes. The experiment assumes
feasible, separable writes and unchanged context until verification. Only
plans are scored. A new error on a previously correct field is harmful.

A starts each episode with a finite grammar. For each training window h retain e
if some common local assignment explains every row in h. In the current episode
keep the joint support of e, latent inputs, target and sensor answers. Use
positive mass and submit only if all remaining worlds agree. B additionally
maintains the following set across *completed* episodes.

    E_i = E_(i-1) ∩ {e : exists theta_i, u_i with O_i consistent with e}
    W_j = {(e,theta,u) : e in E_(j-1), compatible with current observations}
    group W_j by (edit to reach e(r,theta,u), answers to permitted queries)
    apply inherited decision rule, abstain on emptiness or unresolved disagreement

B shares syntax only. It also intersects the available pre-incident calibration
windows for the current case. An arbitrary parameter shift is admissible.
A code change invalidates the intersection unless an independent revision
boundary starts a new history. If the true code is stable and inside the
grammar, induction preserves it because its own parameters witness membership
at each step. The quantifiers are essential. Requiring one parameter assignment
for all windows recreates historical exclusion. A misspecified stable grammar
can remain nonempty and wrong. The core cannot infer stability solely from fit.

Three terminals, each used at most once, nonempty subsets, binary addition,
multiplication, min and max. 63 syntax trees modulo commutativity of each node.
For #27 the vector can be addressed by the input or one of four fixed indices,
giving 315 syntactic possibilities. The other terminals are offset and demand.
For #28 the terminals are input, a free coefficient and demand. Their physical
roles, integer domains, clipping, event alignment and acceptable observations
are supplied by the adapter. No labels, intervention targets or evaluator
responses enter the learner. Syntactic aliases affect prior mass but do not
affect unanimity. The number of trees can grow combinatorially. There are no
claims about larger languages or latent graph discovery.

#### Separating measurements and evidence limits

For compatible worlds w, let T(w) be the required action and Z_q(w) the
response to a feasible test. A single noiseless test q suffices for every
answer iff for all pairs with different T, their Z_q differ. Necessity follows
by indistinguishability. For sufficiency assign the unique target to each
nonempty answer block. For nonadaptive sets replace Z_q by their vector. This
is the decision-class criterion, applied to programs with local nuisance
parameters. An informative observation about e need not cut these pairs.
A discriminating test on a separate copy requires equivalent code, parameter
and load, identical relevant prior state, no persistent effects and permissions
to run the test. Without these, retain the ambiguity.

In #27, all three consistent expressions compute P[x]+B+u. Thus raw plus
P[r]−P[x] suffices before clipping. This relation is learned within a typed
grammar. A direct controller given the relation performs equally well. Redacting
only the unvisited reference cell of a fresh vector reduces identification
from 36 to 13 of 36. An unrestricted lookup can vary at this cell without
changing the factual readings. In #28 two surviving programs compute capped
a*x+u and capped max(a*x,u). At x=1 and u=1 both can return 1, for a=0
in the first and a=1 in the second. They require 1 and 2 respectively at r=2.
At input 3 their outputs differ. The logged drift cases with unresolved
disagreement admit x=3 as a separating test under the assumed grammar after
all recorded evidence. There was no matched probe, so no outcome is imputed.
[Per-case evidence](codex_recovery/discover29/breakdown28.csv).

In B's historical acquisition ablation the worst-answer elimination count is
zero for the available readings. The policy acquires none. Expected information
and EC² can reduce the syntax set but still do not improve the 20 drift
decisions. [Detailed comparison](codex_recovery/discover29/retrospective.txt).
The benefit of historical acquisition is a research question, not an established
advantage. No live expansion passed the predeclared test.

<a id="active30"></a>
### #0030 · Structural mechanism transfer with action-directed measurements

[Code, protocols and traces](codex_recovery/active30/README.md).
Candidate B is the principal method. Candidate A keeps the current evidence
but removes cross-window transfer. STRATUS, C16 Robust and the existing Exact
DRD implementation remain unchanged. This is an inference and controlled
recovery experiment with a known pending transaction.

#### Information and comparators

In #0029, Direct on the scalar problem used [verify24 intervals](codex_recovery/verify24/decision.py)
and a known capped linear response, including the role of demand as an
intercept. It inferred an unknown integer slope and could read the same
demand sensor. It had structural privilege, not the episode parameters or
target. Replacing its supplied family by the same learned program support
and grouping observations directly reproduces all B decisions, 14/20.
In #0030 the new functional panel also compares first-informative Direct,
exhaustive single-measurement enumeration and a shortest consistent expression
baseline. The structure oracle knows the generator family and must still
infer its nuisance parameters. Twin outcomes are scoring data only.

The read-once grammar from #0029 supplies three typed terminals and four
commutative binary operations. The 63 trees are three singletons, twelve
two-leaf terms and 48 three-leaf trees. The scalar learner fits syntax across
invocations, then local parameters and action classes within the current
one. It does not learn a general causal graph, cap, input semantics, transaction
boundaries, effect of a permitted action or evidence authenticity. Sharing
only syntax relaxes parameter stability while retaining an assumption about code.

#### One observation for a decision

For compatible assignments w, let T(w) be the required edit or resubmission
decision. Q contains only permitted inputs with a matched context, isolated
effects and cost within budget. The instrument supplies possible responses
Z_q(w). In the bounded channel these are clipped intervals. Select a
minimum-cost q for which every pair with distinct T has disjoint response
sets. If there is no such q, use inherited one-step DRD on equal-cost exact
channels, or explicitly compare decidable assignment mass for bounded
readings. Score under uniform syntactic assignment weights. Overlap is
retained for certification regardless of ranking weights. If a reading is
inconsistent or leaves more than one action, abstain. Commit only against
a current version and verify the result in the execution adapter.

    retain expressions feasible in each independently parameterized past window
    infer compatible current worlds using factual observations
    if empty, report conflict
    if actions agree, execute the common repair
    otherwise screen feasible queries for universal separation of action pairs
    select the cheapest separator, or a budgeted acquisition by the rule above
    keep all worlds accepting the actual response
    act iff this nonempty set has a single action

For any q, build a map from possible answer to its set of actions. Every
nonempty block is pure iff q separates the pairs above. This is necessary
and sufficient for a guaranteed single-measurement decision assuming the
real world and error channel are covered. Indeed, a mixed block admits one
answer requiring two repairs. Pure blocks define a correct response map.
For exact measurements the test takes O(|Q||W|) response evaluations by
grouping. Bounded measurements add the support size per answer. With one
equal-cost query and strictly positive assignment weights, universal
separation attains the maximal possible resolved mass. Otherwise the fallback
uses that same objective. Consequently it is expected to tie exhaustive
search with the same tie order. Screening may avoid search, without conferring
an accuracy advantage. Grammar enumeration still scales combinatorially.

The matched input is an intervention on an observation copy, holding the
local mechanism, demand, other intents, state and timing fixed. The repair
removes agent writes, recomputes the endogenous outcome at the reference and
retains the independent update. For the memoryless #0028 writer the terminal
measurement needs no earlier state. For native admission, compare gated
job presence and spec after the intervention under the same namespace policy
and initial usage. Unobserved drift between observation and write, irreversible
effects or a non-equivalent copy invalidate the argument. Without a response
restriction a non-reference probe cannot certify an arbitrary unseen function.

#### Related work and limits of attribution

[Counterexample-guided synthesis](https://people.csail.mit.edu/asolar/papers/Solar-LezamaTBSS06.pdf)
and [oracle-guided program synthesis](https://www.microsoft.com/en-us/research/publication/oracle-guided-component-based-program-synthesis/)
motivate testing disagreements. The environment here returns observations,
not a verifier's proof or a labeled correction. The [active identification
problem of Wagenmaker and Jamieson](https://proceedings.mlr.press/v125/wagenmaker20a.html)
motivates selecting inputs that excite a system. [Elahi et al., ICML 2024](https://proceedings.mlr.press/v235/elahi24a.html)
use separating experiments for causal discovery. We need only distinguish
actions, even if multiple structural parameters survive. [Decision-focused
learning by Mandi et al., ICML 2022](https://proceedings.mlr.press/v162/mandi22a.html)
relates prediction to downstream ranking. We use decision equivalence
directly, without a learned differentiable loss. The inherited
[DRD objective](https://proceedings.mlr.press/v33/javdani14.html) and
[EC²](https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html)
provide the closest controls. Neither version-space filtering nor the
separation criterion is claimed as a new general-purpose solver.

#### Evidence

* [Per-case historical audit](codex_recovery/active30/cases.csv). Gains over
  A are IDs 59, 70, 83, 118. Removing all historical windows sharing any
  factual input still yields 14/20. Evidence against direct row memorization
  is limited to this grammar and split.
* [Matched copies](codex_recovery/active30/matched.csv) resolved six previously
  ambiguous cases. Input 3 was selected from feasible inputs each time. At
  ID 26 the actual response 2 identified the action, but without observing
  demand first, other replies could be ambiguous. A also resolved all six.
* [Locked functional test](codex_recovery/active30/results.txt). B made 49
  correct and five incorrect plans, with 42 abstentions and 77 measurements
  across 96 tests. The policy matched enumeration and DRD on every action and
  query. All five errors were outside transferred support. A post hoc check
  against the full grammar with the same observed reading reduced acceptance
  to 37 correct and zero incorrect, sacrificing twelve correct plans.
  This does not guarantee safety outside the grammar.
* [Native pilot](codex_recovery/active30/native.md). The adapter used
  [server dry-run](https://kubernetes.io/docs/reference/using-api/api-concepts/#dry-run),
  [LimitRange defaults](https://kubernetes.io/docs/concepts/policy/limit-range/)
  and [gated Pods](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-scheduling-readiness/).
  Two calibration windows left one expression, consistent with the documented
  [init container resource rule](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/).
  Its prediction was checked against actual admission and separate twins.
  B's five current probes were all at the reference. Known admission semantics
  and the full rejection payload also admit a direct solution. Eight calibration
  dry-runs dominate the one-probe saving in this short pilot.

<a id="audit31"></a>
### #0031 · When does structural transfer change a recovery decision?

[Audit and reproducible artifacts](codex_recovery/audit31/README.md) · [Research report](../../codex/0031_2026-12-29_advantage.md).
Exploratory analysis of archived #0030 outcomes, with a separate finite
cost study. The #0030 panel, STRATUS, C16 Robust and inherited Exact DRD
are unchanged. Only the archived budget-one results retain their original
status. The alternatives here were designed after seeing those results.

#### Scope and information

For the known offending write, substitute the pre-write input r at its
original position. Hold the exogenous context, outside intent, coefficient
and horizon fixed. Recompute the downstream response at the terminal
comparison time. Within an episode, factual rows, authorized tests and the
counterfactual share the same response curve. No persistence across earlier
windows is assumed for local parameters. The endpoint edit sets the root
and response to (r,T). Its feasibility is assumed here. A real executor
would separately require permission, a valid write precondition, stable
context and evidence that the allowed edit achieves the endpoint. A wrong
plan and a newly damaged previously correct value are distinct outcomes.

Use the #0030 finite library G, a set of earlier windows H and current
observations D. Let a world w = (e,θ) carry a response f_w and admissible
answers Z_q(w), with local parameters θ including demand. Define

~~~text
G_H       = {e in G | for every h in H some θ_h fits h under e}
R(D)      = {(e,θ) | e in G and (e,θ) fits D}
P(D,H)    = {w in R(D) | e(w) in G_H}
T(w)      = f_w(r)
C(V)      = unique member of {T(w) | w in V} if its size is one
C(V)      = abstain otherwise, with a separate conflict flag if V is empty
V(q,z)    = {w in V | z in Z_q(w)}
~~~

Only G_H and the compatible current assignments are inferred. G, clipping,
meaning of each variable, window links, noise bounds, permitted channels,
sequence and edit semantics are given. A keeps R, B uses P. Enum in
[comparisons.py](codex_recovery/active30/comparisons.py) receives the same
G_H as B from [confirm.py](codex_recovery/active30/confirm.py). Hence Enum
already includes B's representation. The solver comparison cannot estimate
the value of learning G_H.

#### Equivalence at one measurement

Let π(w) be a positive weight per assignment, κ_q(z|w) a normalized ranking
distribution over possible answers, and c_q a common positive unit cost.
For a reference V and mass source U contained in V, define

~~~text
J(U,V,q) = Σ_{w in U} π(w) Σ_{z in Z_q(w)} κ_q(z|w) 1[C(V(q,z)) is an action].
~~~

A deterministic channel assigns all mass to its answer. Bounded channels
in #0030 spread weight equally over possible answers. This need not be the
data generator's likelihood near clipping. Certification always uses the
entire compatible set. Syntactically distinct assignments have unit weight,
even if behaviorally identical. Grouping preserves their multiplicities.

**Proposition 1.** Given identical P, feasible menu, endpoint classes,
weights, answer support and ranking law, one read, common costs, the same
tie order and stopping on zero gain, B and exact one-step enumeration have
identical transcripts for any response tape, including an impossible answer.

**Proof.** Both stop if P is empty or unanimous. Otherwise the mass of P
is constant across tests. Minimizing unresolved mass maximizes J(P,P,q).
A universal separator attains the upper bound π(P). With positive weight
on every possible answer, any test attaining that bound must also separate.
The first separator is therefore the first maximizer. Without a separator,
the one-step recursion in [worlds.py](codex_recovery/ident12/worlds.py)
sums the mass of pure children and charges one read at the root. It chooses
the same first positive maximizer or stops. B uses the enumeration score
directly for bounded channels. Filtering by the same answer yields the same
endpoint or abstention. Reapplying this argument to the resulting support
proves equality for repeated one-step selection. Distinct tie order or
weights may break transcript equality. For worlds with (target,q1,q2)
equal to (0,0,0), (0,1,1), (1,1,0), q1 resolves only the first and q2 only
the second. Increasing the second weight changes the optimum. Floating
ties on A in archived cases 37 and 85 exhibit an implementation boundary.

**Consequences.** The two policies have the same query sample path and
therefore the same probe requirements and prediction rule, including on
out-of-class data. Equality is about this specified optimization objective.
It does not establish optimal realized accuracy or exact planning over a
longer horizon. Full-depth optimization recurses on each answer block,
lexicographically maximizing certified mass and minimizing expected probes.
On the 84 exact-channel cases, independent memoized enumeration and inherited
DRD matched at depths 1–3. B at depth two differed from repeated one-step
selection in five transcripts and achieved 62 correct with 85 reads versus
61 with 84. At depth three the corresponding counts were 61/88 and 61/86.
These are the same 84 cases under hypothetical budgets.

#### Using historical hypotheses as proposals

Under unverified stationarity, require a certificate in a stated reference V.
An alternative target in V is a decision-specific counterexample even when
P is unanimous. With R as reference, rank probes by the pair
(J(P,R,q), J(R,R,q)) or reverse the pair as a control. If P is empty,
the second criterion still ranks tests. Stop on a singleton in R,
an empty R, no positive gain, or exhausted budget. Update both sets
after each read. This generalizes the evidence check to the selection
step. The #0030 veto instead preserves B's probe and requires the proposed
action to agree with the full reference. The #0025 per-world protection
requires preserving every success of the uniform optimum. At budget one
that leaves its success set unchanged, since the baseline already maximizes
the number of successful worlds. The new ranking allows loss on some of
those worlds. No dominance follows. Both ranking variants failed to improve
over A. On P a frequency weight of one plus the number of fitting windows
is constant by construction. On R these weights can differ.

If the true response belongs to V and measurements satisfy their bounds,
the true world remains after every filter. Any released action is then
correct regardless of transfer errors. Without that premise, an empty set
can reveal model failure but a singleton cannot establish adequacy. In
particular, cases 63 and 71 have the gate 3 + 1[x≥2] with target r=1.
The in-class 3 + min(x,1) agrees everywhere else, including the meter.
At r=2 in case 79, 1 + 2·1[x≥2] and max(min(x,3),1) agree off the target.
For either pair, take the same public history without a certified code
link. Every adaptive non-reference transcript is identical by induction
on the chosen tests. No policy can guarantee a correct release on both
members. This covers randomized policies by coupling their random seeds.
The [witness table](codex_recovery/audit31/blindspots.csv) also shows
the cases where additional measurements can expose a contradiction.

#### A reference defined by order

We tested a different contract to distinguish dependence on the program
dictionary from dependence on a weaker shape restriction. Assume only that
a bounded integer response is nondecreasing in a scalar input within this
episode, with demand unconstrained by the curve. This contract covers the
archived curves by inspection of the generator and by enumeration. It
requires independent justification elsewhere. A nonmonotone response can
falsify the resulting certificate. Earlier #0024 used a passive lower-end
bound and #0025 enumerated monotone additive responses. Here the reference
allows arbitrary nondecreasing curves, interior targets and active probes.

**Proposition 2.** With observations (x,y,e), possible values at j are bounded
sharply by L(j) = max({0} ∪ {y−e | x≤j}) and
U(j) = min({K} ∪ {y+e | x≥j}). If any L(j)>U(j), the observations conflict.
Otherwise both L and U are feasible nondecreasing curves, providing explicit
witnesses to ambiguity whenever L(r)<U(r). This proves necessity and
sufficiency of L(r)=U(r) for a universally correct terminal edit.

With exact probes and r unavailable, among authorized points left of r
only the greatest can give the strongest lower bound, and among points to
the right only the least can give the strongest upper bound. Observing
those at most two points therefore achieves the same identification as
the full menu on every admissible curve. At budget one a nearer point on
the same side weakly dominates a farther point for certification. This
claim does not apply to independently noisy readings or unequal prices.
If arbitrary responses are permitted, changing just f(r) preserves all
authorized transcripts, making universal recovery impossible.

~~~text
Compute the tight envelopes and release only a nonempty singleton.
For exact channels keep the nearest permitted point on each useful side.
If one read remains, rank outcomes by immediate endpoint certification.
With both exact points affordable, prefer earlier resolution or proven
impossibility with the other point. Stop when no remaining test can help.
Use P to prioritize outcomes, then count all feasible monotone completions.
After a measurement, intersect the envelopes and filter the proposals.
For noisy channels retain all points and use one-step bounded ranking.
~~~

The uniform control counts completions per candidate value via prefix and
suffix cumulative sums over ordered values, O(nK) operations per candidate
on n inputs. Fixed order takes the first useful side. For the same
certificate both controls achieved 26 correct with 81 reads at budget one,
matching transfer. Both uniform and guided achieved 34 with 113 reads at
budget two. The observed full-menu ceiling was 34. Exhaustive checking on
3,780 small exact cases independently compared the two-point result with
the full menu. The curve (1,1,2,1) breaks the assumption, inducing a wrong
answer at r=2 with factual values one at inputs one and three.

#### Cost and literature boundary

For g programs, d local variables of size m, n input points and s operations
per evaluation, explicit table construction takes O(g m^d n s) time and
O(g m^d n) entries. Testing H independent windows of at most l rows costs
O(H g m^d l) in the worst case. Existential elimination by window avoids
a Cartesian product across windows for every comparator that uses it.
A pipeline with independent candidate choices per stage can still multiply
g. Let N assignments survive and Q channels remain. An exact deterministic
one-read scan takes O(NQ) worst-case time with O(K) extra counters for a
bounded answer range. Overlapping outcomes add their multiplicity.
B may inspect every channel for separators and also invoke the bitset
solver. It has no better worst-case bound from this decomposition.
At depth b with at most z outcomes per channel, naive recursive expansion
has up to O((Qz)^b) nodes before state sharing. Neither implementation
establishes a faster general solution. Online timing and amortized cost
are reported separately in [scale.csv](codex_recovery/audit31/scale.csv).

[Decision region determination](https://proceedings.mlr.press/v33/javdani14.html)
motivates grouping hypotheses by action. Its hyperedge-cutting approximation
and the project's exact finite-budget objective are distinct.
[Selective classification](https://www.jmlr.org/papers/v11/el-yaniv10a.html)
motivates coverage and error conditional on acceptance.
[Partial counterfactual identification](https://proceedings.mlr.press/v162/zhang22ab.html)
studies uncertainty across compatible causal models. Here the target is
one episode's feasible edit with shared context.
[Monotone treatment response](https://ideas.repec.org/a/ecm/emetrp/v65y1997i6p1311-1334.html)
provides the shape-restriction precedent.
[Robust active learning under misspecification](https://proceedings.mlr.press/v300/tang26d.html)
addresses distributional effects of experimental design. The indistinguishable
pairs above persist even with every permitted input, a different obstacle.
The application, witnesses and conditional limits are defensible. These
results provide no evidence of a new superior solver or acquisition rule.

### #0032 · Conditional Neural Processes và kiểm toán ngân sách · REFINE

Leave one response law out on #0028 DEV. Categorical CNP maximizes log likelihood of all targets including observations. Replacing its logits by a displacement distribution relative to the closest context output, folded at the domain boundaries, improves 74 to 96 correct of 120 but exactly ties nearest copying. Input centering plus displacement yields 75. The reference input was never seen. No superiority over simple estimators.

### #0033 · Masked conditional recovery · REFORMULATE

Replacing the all-target loss by a leave-one-out loss on factual pairs decreases the centered residual model from 75 to 54/120. Singletons supply no supervision. Restricting test context size to one also yields 54. On the held constant response stratum every target shift is zero, whereas the training pair differences are 16 zeros, 11 ones and three twos. A point conditional distribution inherited from other laws is unreliable.

### #0034 · Mixture over response functions · REFORMULATE

EM on compatible curves leaves 12/120 test contexts with zero mass. Uniform fallback gives 85 correct versus 101 uniform. Reallocating within observable signatures preserves likelihood but changes predictions.

### #0035 · Shared shape prior · REFINE

Positive log-linear weights avoid zero mass. Masked and joint fitting each score 91/120. Curvature alone gets 103. A fixed penalty scores 106 with no additional damage on the scalar endpoint. The variation coefficient changes sign when constants are held out.

### #0036 · Robust action probabilities and synthesis · HOLD

Worst-case posterior action mass over signature reallocations and a hull of priors yields 99/120 at full coverage. At 90 decisions the policy, fixed weights and B-MAP each err four times in expectation. No evidence for superiority.

#### Evidence model and scope for #0032–36

Fix a factual window C, replace the erroneous input by its preimage r=2, hold demand and external tag fixed, recompute the controlled response at the final writer step. A scalar action sets the endpoint y. Equality to the twin is a target prediction proxy under feasible writes. No claim about subsequent controllers. In #0031 the same B trace prefix with one probe yielded 49/96 and 37/63 in the oracle-representable stratum. With two probes it yielded 65/96 and 50/63 respectively. Never condition inference on that stratum.

Let V contain compatible response vectors induced by surviving programs and nuisance assignments. For F(v)=−(TV(v),TV(Δv))/4 define Z(C)=sum exp(θ·F(v)) over matches. Learn θ by masked log partition differences with L2 regularization. The positive prior preserves in-bank support. Form posteriors for θ learned, zero and unit. Partition V by all coordinates except r. For each action a, sum posterior mass of classes unanimously predicting a, then minimize across the three posteriors. Select the largest lower probability or abstain below threshold. Proof and caveats in codex/0036_2026-12-30_learning.md. Experimental candidate on hold. Fixed scores are a necessary control.

### #0037 · Information bottleneck and sufficiency

For each representation partition trajectories by the admissible pre-decision key. Compare the empirical mode ceiling with the fraction of contexts where every compatible mechanism admits a common plan. In the finite scalar setting, condition on each possible sensor value and read only if the target is ambiguous and at least one outcome could resolve it. Scope this criterion to a single remaining query. Preserve intent count, response order and denial context when projecting events. Explicitly account for feasibility and cached usage age. [Audit](../../codex/0037_2026-12-30_information.md).

### #0038 · Recovery-aware observation

For every possible later cancellation query, group source histories by selected pre-write channels and available passive receipts. Maximize unanimous recovery coverage within the acquisition budget. With unique targets, sufficiency on finite support is equivalent to separating every pair whose answer vectors differ. For overlapping plans test common feasibility instead. Empirical identity between a preimage and a later receipt is a learned hypothesis subject to drift. The prototype precommits to a channel subset and uses a declared replay contract. [Report](../../codex/0038_2026-12-30_observation.md).

### #0039 · Adaptive observation under unknown execution

For a late request to undo updates to a subset of existing objects, retain mandatory preimages and decide on each uncached overwrite before it expires. With m independent missing binary preimages, a uniform subset query and one targeted read, the maximum certified fraction is 2^(−max(0,m−1)). Each remaining unknown must be excluded. First unresolved overwrite attains the bound. Bulk reads change the feasible observation set. A learned cursor policy tied this rule. [Report](../../codex/0039_2026-12-30_adaptive.md).

## #0040 · Consolidated method: timed counterfactual action recoverability

### Research decision and scope

Keep Counterfactual Recovery for Long-Horizon AI Agents, STRATUS, C16 Robust and Exact DRD as an available inherited solver. Reposition the candidate paper from a learned architecture to a decision-level theory/method of recovery under concurrent external interventions, partial observation and evidence expiration. Do not claim that learned representation or active acquisition already beats a strong baseline. #0032–36 used the five method-development iterations and stopped under D; #0040 is a strategic audit and does not reopen that cycle or change any locked protocol.

### Unified object of reasoning

At decision time \(t\), let \(W_t(h_t)\) be candidate worlds consistent with factual history. A world includes mechanism, latent/exogenous context and external commitments. Counterfactual intervention changes only designated agent actions; it shares initial state and independent exogenous commitments with the factual path, while recomputing endogenous controller responses and policies. Let \(A(w,z,t)\) denote plans feasible for trigger \(z\) that reach the protected counterfactual projection, preserve legitimate updates, satisfy permissions/version checks and complete by deadline.

An observation policy induces equivalence classes \(C_\tau\) of worlds that yield the same transcript using only channels still available before the deadline. A one-shot robust plan exists on \(C_\tau\) iff

\[
\bigcap_{w\in C_\tau} A(w,z,t)\ne\varnothing.
\]

State identification is sufficient but not necessary for action identification. A known target can still be unreachable. If evidence expiration merges classes while support and action sets stay fixed, their common-plan intersection cannot become easier to satisfy. This organizes #0023–39 but is not yet a novelty claim: the common-action condition is close to Decision Region Determination.

### What the previous results establish

- #0023 snapshot insufficiency holds for its restricted three-value input; audit/provenance can distinguish the histories. Owner is correct under complete ordered logs and independent external assignments, not endogenous response.
- #0024 soundness needs true-world support, correct shared-exogenous intervention, recomputed endogenous response, independent writable coordinates and feasible execution. It does not solve coupled constraints or missing support.
- #0025 support invariance is model-relative. Guard coverage rigidity follows because its uniform reference already maximizes per-world success in that finite problem. This is not universal distributional robustness.
- #0026–27 transfer is sound only under an externally justified valid link. Similar history is insufficient. Native admission tests formulation/adapter, not learned generalization.
- #0037 finite-table information quantities are exact only for the recorded key/distribution. #0038–39 bounds apply to their observation menus. Expiration means loss of distinguishability, not necessarily deletion.
- #0039’s one-GET ceiling is 28/36 online versus 32/36 hindsight: m=0,1,2 occur 1,4,4 times; each configuration is scored on four equally weighted query subsets. Online gets \(4+16+8=28\). Hindsight sees the query before choosing a key and gets \(4+16+12=32\). This gap is future-information privilege, not a solver gap. LIST changes the menu and gets 36/36.

### Baseline and component decision

Use Direct when action structure factorizes; retain Exact DRD for overlapping decision regions or contingent tests only when it changes a decision or measured cost/coverage. #0019 replay identified 44 DRD activations across 237 episodes and zero changed decisions. #0031 showed Candidate B Active and exact enumeration matched per episode under the same hypothesis representation, evidence, actions, objective and tie-breaking. #0039 learned acquisition tied first-unresolved PATCH and was below LIST. These are setting-specific results, not proof that the modules can never help.

Reusable core: counterfactual intervention semantics; field/event provenance; support/uncertainty with explicit misspecification; feasible-action intersection; timed observation availability; abstention; separate recovery, harm, preservation, coverage and cost metrics. Kubernetes UID/RV, RBAC, admission and readback stay in the adapter. Learned CNP/mixture/curvature priors, Candidate B and active sensing remain baselines/ablations until they win matched evaluation.

### Prior-work boundary and next gate

STRATUS (NeurIPS 2025) supplies transactional rollback/retry and TNR; RETRO (OSDI 2010) supplies action-history dependencies, selective re-execution and compensation. Javdani et al. (AISTATS 2014) already formulate decision-region determination with overlapping actions; Exact DRD is inherited. EC² (NeurIPS 2010) and inverse active sensing (ICML 2020) study cost/time-sensitive evidence acquisition. Partial counterfactual identification and transportability (ICML 2022) cover bounds and identifiability over compatible causal models. POMDPs cover belief-state planning under specified models. No novelty follows from renaming these ideas. Candidate distinction must be a nontrivial result about timed evidence and executable counterfactual recovery plus natural workload evidence.

Select Strategy C, theory-first and method-lean; Strategy B is fallback if learning is unnecessary and a nontrivial theorem survives literature reduction. Strategy A is unsupported by #0032–39. Before more Kubernetes runs, audit pinned AIOpsLab/ITBench/controller traces for the joint occurrence of unknown future action, competing obligations, heterogeneous observation cost, expiring evidence, delayed detection, nonuniform risk and interacting mechanisms. Presence in code is not prevalence. If a natural family exists, freeze a paired 6–10 trace study with equal observation/action budgets. Otherwise report the gap and do not claim learning is needed on the current benchmark.

See [#0040 strategic report](../../codex/0040_2026-12-30_strategic.md) and [PAPER_BLUEPRINT.md](../../PAPER_BLUEPRINT.md) for the full audit, strategy matrix and objections.

## #0046 · Phạm vi bảo đảm khi khôi phục từ lịch sử ghi

Một principal được xác thực trả lời ai có credential. Chỉ principal dành riêng cho giao dịch hoặc Audit-Id nhận trực tiếp từ phản hồi ghi mới gắn request với agent. Cả hai điều này chưa xác định trách nhiệm nhân quả. Một controller mang tên khác vẫn có thể phản ứng với lệnh sai. Chỉ coi writer ngoài là ngoại sinh khi hợp đồng thực nghiệm đảm bảo phép ghi cụ thể không phụ thuộc lệnh sai. ABA là bài test phát lại giá trị đã ghi cố định, không phải mô hình writer đọc lại giá trị hiện thời trong thế giới phản thực.

Trong cửa sổ một ghi agent trên một UID, S0 là spec trước ghi. Với chuỗi E các lệnh gán ngoại sinh giữ nguyên khi bỏ lệnh agent, đích tại lúc rollback trước retry là fold(E,S0). Thứ tự phải trùng thứ tự commit. Mỗi JSON Merge Patch xóa khóa null, gán cả mảng và gán cả các giá trị không tạo delta. Adapter dùng phản hồi API của trường gán để giữ chuẩn hóa nếu default và admission bất biến theo can thiệp. Khi đó bằng quy nạp sau từng phép gán, shadow bằng trạng thái bỏ agent trên projection hỗ trợ. Không áp dụng cho strategic merge không biết semantics, tác động liên tài nguyên, controller phụ thuộc, hoặc writer có quyền nhưng không thuộc hợp đồng. Giữ lõi #0023 nguyên vẹn.

Giả định inventory nhất quán, audit ResponseComplete đầy đủ và đúng thứ tự, không thất lạc sự kiện giữa hai lần ghi, UID ổn định, một receipt khớp RV và nguồn có thể xác định. Hợp đồng JSON Merge phải được quản lý ngoài policy vì hình dạng request không chứng minh Content-Type. Khi không có provenance thì từ chối. Kiểm RV cuối với GET phát hiện mất đuôi ABA ngay cả khi spec trùng. Kiểm tra này không chứng minh audit không có lỗ hổng ở giữa hoặc thao tác no-op không tăng RV. Test UID/RV trên patch ngăn ghi đè phiên bản khác sau lập plan. Readback chỉ xác nhận thực thi đích đã lập. Chấm đúng phản thực cần evaluator độc lập. Chỉ khẳng định kết quả trên Service.ports, selector và type đã đo, không bảo đảm khả dụng dịch vụ hoặc mọi trạng thái Kubernetes.

[Protocol và giới hạn pilot](codex_recovery/pre46/protocol.md)

## #0049 · 31/12/2026 · NO-GO pilot trả phí

[Báo cáo](../../codex/0049_2026-12-31_semantic_conflict.md). Không có worker #49. Không gọi API trả phí, không mở lại #48, giữ nguyên pending 0,4223072 USD. Hai cơ hội rollback trên tám episode, không có external writer cùng recovery. Controlled Kubernetes spec 30 ô hợp lệ, Semantic và Three-way cùng 5/6, khác lỗi. ABA invalid trước quyết định, chẩn đoán riêng. Đã dừng control plane riêng, giữ .pilot49. Từ gốc repo chạy python3 research/round_04/codex_recovery/pre49/report.py để kiểm toán. Chưa tích hợp production. Cần đối chiếu billing, kiểm chứng audit đầy đủ và rehearsal miễn phí overlay settlement trước pilot.

Trong thí nghiệm, đích là spec sau khi loại yêu cầu agent và phát lại chương trình ngoài theo thứ tự, đánh giá lại điều kiện đọc. Chỉ chấp nhận nếu đủ lịch sử, binding, hợp đồng chuyển trạng thái và UID, kiểm tra RV nguyên tử rồi đọc lại. Không suy từ status sang an toàn toàn hệ thống. Không học mới. Semantic sửa đúng dependent, từ chối opaque. Một lần mỗi ô, chưa chứng minh ưu thế tổng thể.

## #0050 · STRATUS integration and rehearsal

`SemanticRecovery` is loaded as a runtime subclass of STRATUS `WriteHistoryRecovery`. Its adapter captures the audit cursor with the action node, reconstructs ordered RequestResponse transitions, recomputes conditional external writes on the counterfactual state, emits UID/resourceVersion-guarded patches, retries once after a stale rejection and verifies readback before popping the node. This retains the #0049 method; it does not add learning or a new inference rule.

The frozen #0050 schedule contains 48 valid cells across eight mechanisms and six policies. One dependent harness attempt failed because its test value was 3 while the current value was 2; it remains invalid. A separate six-cell dependent diagnostic used the addendum's single corrected test value. Independent audit of raw spec versus matched twin, UID, feed order, retry and Service rehearsal passed. Semantic is 7/8 with one safe abstention; Owner is also 7/8 and has full coverage. Semantic fixes the observed dependent case but is not better overall.

The no-cost STRATUS rehearsal used a mock inference backend and a local API/controller process: wrong Service port, an intervening selector write, recovery preserving the selector, then retry. No workload health or official evaluator was present. No paid API was used. See [#0050](../../codex/0050_2026-12-31_semantic_counterfactual_recovery.md) and [read-only audit](codex_recovery/pre50/audit50.py). Paid pilot remains NO-GO; audit completeness, actor/action binding and an independent held-out dependent family remain open.

## #0051 · Final architecture and experiment-readiness audit

The current SemanticRecovery runtime does **not** preserve the full causal-response capability measured in #0028. Its replay core reevaluates an observed JSON Patch `test` predicate on the counterfactual state, then applies the literal factual replacement if that predicate passes. It does not recover and reevaluate a state-dependent RHS such as `y=min(4,a*x+u)` under the shared exogenous input. The #0028 method and the #0050 integration are therefore related but not one validated final architecture.

This explains the apparent score difference. #0028 used 120 finite numeric schedules; on its declared dependent family Ours scored 40/40 and Owner 18/40, while Direct24 exactly matched Ours on all plans and reads. #0050 used eight Kubernetes JSON Patch groups with one valid cell each. Owner missed the guarded-dependent cell; Semantic fixed it, but Semantic safely abstained on missing provenance while Owner reached that target by coincidence. They therefore both scored 7/8; Owner coverage was 8/8 and Semantic coverage 7/8. The workloads, observation interface, implementations and causal capability differ, so neither result transfers to the other.

No single locked, independent panel currently contains all seven requested policies under matched information and permissions. In #0050 Direct and Owner+dependency-aware were not separate rows; in #0028 Original/Checked/Three-way were not rerun and Direct24 matched Ours. No new confirmation run was started on already-seen data. A fresh-seed protocol must be hashed before any run and separately test conditional predicates and endogenous RHS recomputation.

The Paper 1 draft still describes the finite C16 work from #003x–#0040. Do not attribute those results to SemanticRecovery or claim the runtime preserves #0028. Current safe claims, missing experiments and costs are recorded in [#0051](../../codex/0051_2026-12-31_final_scientific_validation.md). Paid experiments remain NO-GO.

Infrastructure status: the original exit-255 log shows systemd failed to allocate an inotify object, with OOM=false. Starting the existing `stratus50` container later brought up PID 1 but did not initialize Kubernetes: `admin.conf` and control-plane manifests are absent and kubelet is skipped because `/var/lib/kubelet/config.yaml` is absent. Existing clusters were not deleted or modified. A new isolated `stratus51` node v1.32.2 is Ready with kubelet active. The local AIOpsLab SocialNetwork Helm chart is deployed there with 27/27 pods Ready; no traffic generator, fault task, agent or evaluator was run. The read-only `stratus48-r48-official-original` node is Ready but has no active AIOpsLab application workload; `stratus48-r48-official-ours` reports CRI `unknown service runtime.v1.RuntimeService`. Inotify remains 1024 because setting it to 128 requires interactive sudo. The settlement DB remains read-only and unchanged: one pending 0.4223072 USD reservation, 322 usage entries totaling 0.4659728 USD.
