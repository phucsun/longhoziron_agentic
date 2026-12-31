## #0054 · Phục hồi có chứng nhận khi hợp đồng cơ chế có thể sai · phương pháp hiện hành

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
*Hệ quả:* khi `b≥1`, so với chạy lại có ghi nhớ, đồ thị chỉ tiết kiệm được lượt chạy ở những write mà hạ nguồn **hấp thụ** giá trị của nó.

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
