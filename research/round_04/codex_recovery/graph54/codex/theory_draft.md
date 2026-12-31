## #0054 · Phục hồi có chứng nhận dưới hợp đồng cơ chế có thể sai · phương pháp hiện hành

Cài ở `codex_recovery/graph54/solve.py`. Unified #0053 là trường hợp riêng (mục T3). Chưa nối vào runtime.

### Bài toán

**Đầu vào.** Trạng thái `s⁰` trước khi agent ghi; biến `a` agent đã ghi sai; chuỗi `n` lần ghi sau đó. Lần ghi `j` đổi biến `v_j` thành giá trị đã ghi lại `y_j`, và có tập ứng viên `K_j` gồm các cặp (cơ chế `m`, các biến nó đọc). `|K_j|>1` khi thiếu provenance; `m=∅` là ghi literal. Có thêm các bản ghi `(m,x,y)` trước đó trong cùng log, và lịch sử các phiên cũ.

**Hợp đồng.** `y_j = f_m(θ_m, x_j, u_j)`. `θ_m ∈ Θ_m` hữu hạn, chưa biết và **dùng chung** cho mọi lần ghi của `m`. `u_j` riêng cho từng lần ghi, chưa biết. Cơ chế có thể được khai báo *tất định* (không có `u`).

**Hợp đồng có thể sai.** Thêm giá trị `θ_m=⊥`, giá 1: `m` là một hàm bất kỳ của `(x,u)`. Với mọi hàm, đầu vào cũ cho lại đầu ra cũ. Log bác bỏ mọi `θ_m∈Θ_m` thì sai lệch của `m` đã **bị phát hiện** và giá của ⊥ về 0. `b` là số sai lệch **chưa phát hiện** mà ta muốn chịu được.

**Thế giới** `ω`: một bộ `(θ, κ, u)` giải thích được toàn bộ log, `κ_j∈K_j`. Phát lại không có write của agent cho `x'_j(ω), y'_j(ω)`. `cost(ω)=Σ_m c_m(θ_m)`. Với tọa độ `c`, đặt `M_c(v)=min{cost(ω): s'_c(ω)=v}`.

**Đầu ra.** Ghi `v` vào `c` khi và chỉ khi `{v : M_c(v)≤b}={v}`; ngược lại từ chối. **Bán kính** `ρ_c = min_{v≠v*} M_c(v) − 1` là số sai lệch chưa phát hiện lớn nhất mà kết luận `v*` vẫn đứng.

### Kiến trúc

~~~mermaid
flowchart LR
 A[Log có thứ tự] --> B[Khử u cục bộ, lọc θ, phát hiện hợp đồng bị bác bỏ]
 B --> C[Tiền lệ: đầu vào nào của m đã có đầu ra trong log]
 C --> D[Cận dưới chi phí L, lan truyền xuôi]
 D -->|một giá trị| E[Hằng số: ghi hoặc cắt khỏi đồ thị]
 D -->|nhiều giá trị| F[Nón còn lại: khử biến min-plus hoặc SAT]
 F -->|một giá trị trong ngân sách| G[Ghi, kèm bán kính]
 F -->|từ hai giá trị| H[Từ chối: mọi phương pháp an toàn cũng phải từ chối]
~~~

```text
RECOVER(log, contract, b)
 1  for each attributed write (m,x,y), old and new:  Θ_m ← {θ : ∃u f_m(θ,x,u)=y}
 2  if Θ_m = ∅: c_m(⊥) ← 0                               # detected violation
 3  Pre_m ← {x ↦ y} from writes of m in this log, if m is deterministic
 4  R_j(θ,x') = {f_m(θ,x',u) : f_m(θ,x_j,u)=y_j};  R_j(⊥,x') = {y_j} if x'=x_j, {Pre_m(x')} if known, else all values
 5  for j = 1..n:                                        # forward lower bound
       L_j(v) = min over κ, x' in ∏ supp L_parent, θ of  ⊕_p L_p(x'_p) ⊕ c_m(θ)   s.t. v ∈ R_j(θ,x')
       ⊕ is + between parts with disjoint upstream mechanisms, max otherwise;  drop v with L_j(v) > b
       if one value is left: L_j ← constant, forget its upstream
 6  for each coordinate c with last writer j:
       if L_j constant: commit it
       G ← ancestors of j through non-constant writes
       M ← min-plus elimination over {θ_m, x'_i : i ∈ G}, or two SAT calls when a table is too large
       commit v if {v : M(v) ≤ b} = {v}, else refuse
```

### Kết quả

**T0 · Khử cục bộ.** Vì mọi giá trị factual đã được ghi lại, điều kiện "ω giải thích log" tách theo từng lần ghi khi biết `θ`. Do đó `M_c(v)=min_{θ,x'} Σ c_m(θ_m)` với ràng buộc `y'_j ∈ R_j(θ,x'_j)` cho mọi `j`. Phía factual biến mất khỏi đồ thị. *Chứng minh:* `u_j` chỉ có mặt trong hai phương trình của lần ghi `j`; chiếu nó đi cho đúng `R_j`. ∎ Nếu lần ghi mơ hồ mà không ứng viên nào luôn giải thích được, nó để lại một ràng buộc chung trên các `θ` ứng viên; ràng buộc này luôn được giữ.

**T1 · Đúng và chặt.** (i) Nếu có không quá `b` sai lệch chưa phát hiện, mọi giá trị được ghi là đúng. (ii) Nếu thuật toán từ chối, có hai thế giới cùng giải thích log, cùng trong ngân sách, cho hai giá trị khác nhau; vậy không phương pháp tất định nào chỉ dùng thông tin này đúng ở cả hai. *(i): thế giới thật có giá ≤ b nên nằm trong tập đang xét. (ii): định nghĩa của M.* Phần (ii) với cơ chế tất định cần thêm điều kiện ở T5.

**T2 · Độ khó.** Quyết định `c` xác định được là coNP-đầy đủ, ngay cả khi `b=0`, miền nhị phân, mỗi hàm đọc ≤ 2 biến và mỗi tham số dùng một lần. *Chứng minh:* hai thế giới khác kết quả là chứng cứ cho phần bù. Rút gọn từ UNSAT của `φ`: write của agent đổi `x` từ 1 thành 0; `y_i = x∧θ_i` đều được ghi là 0, nên `θ_i` tự do; các cổng đã biết tính `z = x∧w∧φ(y)` với `w = x∧θ_0`. Factual `z=0`. Phản thực `z' = θ_0∧φ(θ)` là hằng số 0 khi và chỉ khi `φ` không thỏa được. ∎

**T3 · Khi nào quy tắc cục bộ là đủ.** (i) `L_j(v) ≤ M_j(v)` trên mọi đồ thị, nên quy tắc cục bộ không bao giờ ghi sai trong ngân sách. (ii) Nếu đồ thị nhân tử còn lại của `c` (biến: các write không hằng số và các `θ` dùng trong nón; nhân tử: các write) là **rừng** và không có ràng buộc mơ hồ chung, thì `L=M`. *Chứng minh (ii):* quy nạp theo `j`. Trong rừng, bỏ nhân tử `j` thì các cha và `θ_m` nằm ở các thành phần rời nhau, nên không chung cơ chế; giá tối thiểu của hợp bằng tổng các giá tối thiểu, đúng phép ⊕ ở bước 5. ∎ Với `b=0` đây là kết quả cổ điển về lan truyền trên cây; phần của chúng ta là phép ⊕ theo tập cơ chế thượng nguồn và cách áp dụng sau khi cắt.

*Hệ quả cho #0053:* mọi ca ở đó có đồ thị còn lại là rừng, nên Unified (không sensor), `test_reading` và suy luận chung phải trùng nhau.

*Phản ví dụ khi có chu trình:* `x: 1→0`; hai lần ghi `p=x∧θ`, `q=x∧θ` dùng chung `θ`; rồi `z = p⊕q`. Factual `p=q=z=0`. Suy luận chung: `z'=0` chắc chắn. Cục bộ: `p',q'∈{0,1}` độc lập nên `z'∈{0,1}`, phải từ chối.

**T4 · Phép cắt an toàn.** Thay mọi write có `L_j` một giá trị bằng hằng số và bỏ nhân tử của nó không đổi tập `{v: M_c(v)≤b}`. *Chứng minh:* mọi thế giới giá ≤ b cho đúng hằng số đó (T3.i). Ngược lại, mỗi nghiệm của bài toán đã cắt là một gán `θ` giá ≤ b; phát lại với `θ` đó cho một thế giới đầy đủ và write bị cắt nhận đúng hằng số. ∎ Chi phí `O(n·|Θ|·d^{r+1})` cho lượt xuôi và `O(|G|·D^{w+1})` cho phần còn lại, `w` là bề rộng của đồ thị **đã cắt**.

**T5 · Không phát minh giá trị.** Giả sử `b≥1`, lần ghi cuối `j` của `c` được quy cho cơ chế `m`. Mọi giá trị `v` có thể chứng nhận đều là **giá trị m đã từng ghi trong log này**: `v=y_j`, hoặc `v=Pre_m(x)` với `m` tất định. *Chứng minh:* lấy thế giới `θ_m=⊥`, các cơ chế khác theo hợp đồng, và `f̃` bằng `w≠v` tại mọi đầu vào chưa có trong log. Nó giải thích log và có giá ≤ 1. Đầu ra phản thực của `j` khi đó là một giá trị đã ghi lại hoặc là `w`. Nếu `v` chưa từng được ghi, kết quả khác `v`. ∎

*Ý nghĩa:* tính lại từ công thức **không bao giờ** chịu được một sai lệch chưa phát hiện. Chỉ hai loại patch chịu được: giữ nguyên giá trị (patch của Owner) và **lặp lại tiền lệ**.

*Hệ quả:* nếu log đã chứa mọi đầu vào mà `m` có thể gặp, đầu ra của `m` được chứng nhận với mọi `b`, không cần hợp đồng. Log càng dài, vùng phục hồi không cần hợp đồng càng rộng.

*Phần nới lỏng:* bước 4 cho các đầu vào chưa thấy nhận giá trị độc lập nhau. Điều này an toàn (nhiều thế giới hơn), nhưng có thể từ chối thừa khi hai write của cùng một `⊥` tất định cùng gặp một đầu vào chưa thấy.

**T6 · Tách biệt với phát lại tập trạng thái.** Có họ ca với `W` lần ghi mà tập trạng thái chung có `2^W` phần tử, trong khi đồ thị còn lại có bề rộng hằng số. *Ví dụ:* `W` write đọc `x` với `u_i` nhị phân riêng, mỗi write có hai giá trị phản thực, rồi một tọa độ khác chỉ phụ thuộc một trong số đó. ∎

### Điều kiện thất bại

- **Đọc ẩn.** Cơ chế đọc một biến không khai báo. ⊥ không bao phủ trường hợp này, vì "đầu vào cũ cho đầu ra cũ" không còn đúng. Log chỉ phát hiện khi cùng đầu vào khai báo cho hai đầu ra khác nhau ở một cơ chế tất định; khi đó thuật toán từ chối toàn bộ.
- **Log thiếu write.** Ngoài phạm vi; phải từ chối ở tầng adapter như #0053.
- **Sai lệch vượt `b`.** Không có bảo đảm.
