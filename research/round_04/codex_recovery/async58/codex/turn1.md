# Phạm vi và giả định

Tôi đã đọc [SPEC_ORACLE.md](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/SPEC_ORACLE.md), [THEORY57.md](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/THEORY57.md), trạng thái nghiên cứu và các mục chỉ thị được yêu cầu. Tôi không mở `async58`, không chạy code và không sửa file.

Dichotomy dưới đây cần mô hình rõ hơn “F hữu hạn”:

- Mỗi latch có một hàm đã biết \(g_j\in F\); bất định là **lớp đọc/vị trí đọc**, không phải latch được tự chọn một hàm.
- \(\theta\) đã biết; log factual đầy đủ khiến tập lớp đọc hợp lệ của từng write là cục bộ như L1.
- Có hằng 0 và 1, fan-out tự do và cho phép một biến làm nhiều đối số như trong mạch Boolean chuẩn.
- Mỗi hàm có arity cố định; \(F\) hữu hạn. Cửa sổ đọc có ít nhất hai vị trí khi xét nhánh khó.

Nếu hàm cũng được chọn tự do theo từng lớp, thiếu hằng, cấm tái sử dụng đầu vào, hoặc các lớp đọc bị ràng buộc chung giữa write, phân loại phải xét lại.

# Câu 1 — Độ phức tạp khi log đầy đủ

## Dichotomy

Gọi \(M\) là lớp hàm Boolean đơn điệu và \(L\) là lớp hàm affine trên \(\mathbb F_2\), tức:

\[
g(x_1,\ldots,x_a)=b\oplus\bigoplus_{i\in I}x_i.
\]

Với mô hình ở trên:

\[
\boxed{
\text{IDENTIFY}(t)\in P
\quad\text{nếu }F\subseteq M\text{ hoặc }F\subseteq L;
\qquad
\text{coNP-đầy đủ trong các trường hợp còn lại.}
}
\]

“IDENTIFY” hỏi đầu ra phản thực của latch \(t\) có cùng một giá trị trong mọi thế giới hợp lệ hay không. Nếu không có thế giới nào khớp log thì báo log mâu thuẫn riêng; không xem tính đúng rỗng là chứng nhận.

### Chiều đa thức: hàm đơn điệu

Theo L1, sau khi lọc bằng giá trị factual, mỗi write có một tập lớp đọc cục bộ và độc lập với các write khác. Với hàm đơn điệu, tính hai thế giới cực trị:

\[
\mathrm{lo}_j=\min_{c\in C_j}g_j(c,\mathrm{lo}),\qquad
\mathrm{hi}_j=\max_{c\in C_j}g_j(c,\mathrm{hi}).
\]

Tính theo thứ tự thời gian của latch. Quy nạp cho thấy mọi thế giới có \(y'_j\in[\mathrm{lo}_j,\mathrm{hi}_j]\). Mỗi cực trị đồng thời đạt được: chọn tại mỗi latch lớp đọc đạt cực trị tương ứng khi cha ở cực trị. Vì miền Boolean có thứ tự \(0<1\), \(y'_t\) là hằng khi và chỉ khi \(\mathrm{lo}_t=\mathrm{hi}_t\).

Đây là lập luận cực trị của T4 trong THEORY57; nó đúng cho AND/OR, hằng số và mọi hàm đơn điệu, không phụ thuộc fan-in cố định.

### Chiều đa thức: hàm affine, kể cả XOR

Karr-style affine analysis vẫn giải được câu hỏi “một tọa độ có hằng không” dù mỗi latch có nhiều lớp đọc. Điểm cần giữ chính xác là **bao affine của tập trạng thái**, thay vì giả vờ mọi lớp đọc tạo cùng một hàm.

Đặt \(S_j\subseteq\mathbb F_2^m\) là các vector latch phản thực có thể có sau một tiền tố của log. Mỗi lớp đọc \(c\) tạo một phép biến đổi affine \(T_{j,c}\): giữ các tọa độ cũ và thêm tọa độ \(g_j\) trên các biến được đọc. Khi đó:

\[
S_{j+1}=\bigcup_{c\in C_j}T_{j,c}(S_j).
\]

Nếu \(A_j=\operatorname{aff}(S_j)\), thì:

\[
\operatorname{aff}(S_{j+1})
=
\operatorname{aff}\!\left(\bigcup_{c\in C_j}T_{j,c}(A_j)\right),
\]

vì với mỗi phép biến đổi affine \(T\),  
\(\operatorname{aff}(T(S))=T(\operatorname{aff}(S))\).

Bao affine được lưu bằng một điểm cộng cơ sở vector và cập nhật bằng khử Gauss. Một tọa độ \(t\) hằng trên \(S_j\) khi và chỉ khi nó hằng trên \(A_j\): nếu tọa độ thay đổi giữa hai trạng thái thật thì bao affine cũng chứa cả hai giá trị Boolean. Vì vậy phép trừu tượng này có thể làm mất tương quan giữa các tọa độ, nhưng **không làm sai câu hỏi hằng/không hằng của từng tọa độ**.

```text
AFFINE-IDENTIFY(C[1..m], initial):
    A ← affine_hull({initial})

    for latch j in temporal order:
        U ← ∅
        for each locally admissible read class c in C[j]:
            T ← affine map induced by g_j and c
            U ← U ∪ T(A)
        A ← affine_hull(U)

    if coordinate t is fixed over A:
        return its fixed bit
    else:
        return AMBIGUOUS
```

Với trạng thái có \(m\) latch và số lớp đọc đầu vào đa thức, mỗi bước chỉ cần biến đổi cơ sở affine và khử Gauss; tổng thời gian đa thức. Đây là điều chỉnh trên ý tưởng affine-subspace của Karr, không phải phép lan truyền độc lập các tập giá trị từng latch. Karr trình bày cách biểu diễn và hợp các không gian affine trong phân tích chương trình năm 1976 ([Karr, *Affine Relationships Among Variables of a Program*](https://www-apr.lip6.fr/~mine/enseignement/mpri/attic/2014-2015/exos/karr.pdf)).

### Chọn vị trí đọc có làm mất tính affine không?

**Có, nếu biến lựa chọn thành một bit selector trong cùng biểu thức.** Ví dụ latch chọn \(x\) hoặc \(y\):

\[
z=(1-s)y\oplus sx
  =y\oplus s(x\oplus y).
\]

Biểu thức này có hạng tích \(sx\), nên không affine theo đồng thời \(s,x,y\). Do đó không thể thay tất cả lớp đọc bằng một phương trình affine duy nhất.

**Nhưng điều này không làm bài toán IDENTIFY cho F affine thành coNP-khó.** \(s\) chỉ chọn một trong các phép biến đổi affine đã biết; cập nhật bao affine qua hợp hữu hạn các phép biến đổi vẫn chính xác đối với tính hằng của từng tọa độ. Đây là chỗ phương pháp affine phải xử lý union đúng, thay vì coi lựa chọn đọc như một phép biến đổi affine đã cố định.

### Chiều coNP-đầy đủ

Nếu \(F\) chứa ít nhất một hàm không đơn điệu và một hàm không affine, còn có hằng 0 và 1, Post’s criterion cho biết các hàm có thể tổ hợp từ \(F\) biểu diễn được mọi hàm Boolean. Các lớp đơn điệu và affine là hai trong những lớp đóng cực đại trong phân loại hàm Boolean của Post ([Post, 1941](https://press.princeton.edu/books/paperback/9780691095707/the-two-valued-iterative-systems-of-mathematical-logic)).

Dùng tính đầy đủ hàm để dựng mạch \(C(r_1,\ldots,r_n)\) tính công thức SAT. Một write tác nhân duy nhất tạo nguồn counterfactual khác factual: nguồn factual đổi từ 1 sang 0 do write tác nhân; latch `q_i` đọc sau write đó nên factual là 0, counterfactual là 1. Latch `r_i` được đặt ngay sau `q_i`, với \(\delta=1\): nó có thể đọc trước hoặc sau khi `q_i` ghi. Cả hai vị trí cho factual 0, nhưng counterfactual lần lượt là 0 hoặc 1. Vì vậy mỗi \(r_i\) là một bit tự do trong các thế giới phù hợp log.

Đặt đích là mạch:

\[
y'_t = r_0\land C(r_1,\ldots,r_n).
\]

Có thế giới cho \(y'_t=0\) bằng cách chọn \(r_0=0\). Có thế giới cho \(y'_t=1\) khi và chỉ khi công thức SAT thỏa được. Có thể dàn các cổng tính \(C\) cách nhau đủ xa để cửa sổ đọc của chúng luôn nằm sau khi cha đã ghi; do đó chỉ các bit \(r_i\) mang bất định. IDENTIFY trả “hằng” khi và chỉ khi công thức không thỏa được, suy ra coNP-hard.

Một chứng cứ không-identify gồm hai thế giới với đầu ra khác nhau, mỗi thế giới có số lớp đọc đa thức; kiểm tra chúng đa thức. Kết hợp membership coNP với reduction trên cho coNP-đầy đủ. Mạch SAT/circuit là nguồn hardness; Post cung cấp điều kiện để \(F\) tổng hợp được mạch cần thiết.

Schaefer 1978 là nguồn gốc của dichotomy cho Boolean CSP với ngôn ngữ quan hệ cố định. Kết quả đó liên quan nhưng **không trực tiếp chứng minh** dichotomy này, vì bài toán ở đây có lựa chọn lớp đọc thời gian và câu hỏi đầu ra trên mạch. [Schaefer, *The Complexity of Satisfiability Problems*](https://dl.acm.org/doi/10.1145/800133.804350).

## Các trường hợp được hỏi

| Họ hàm / ràng buộc | Kết luận |
|---|---|
| Chỉ XOR, XNOR, NOT, hằng, projection | P: tất cả affine, dùng bao affine |
| Chỉ AND/OR và hằng | P: đơn điệu, dùng hai cực trị |
| Chỉ hàm unary | P: mọi hàm Boolean unary đều affine; cũng có thể duyệt các đường cha với đảo dấu |
| NOT đơn lẻ hoặc kết hợp chỉ với XOR | P: affine |
| AND/OR kèm NOT, hoặc OR kèm XOR | coNP-đầy đủ khi có cả hằng 0,1 và \(\delta\ge1\) |
| Fan-in cố định tối đa 2 | Không cứu trường hợp khó; bộ cổng complete có thể mô phỏng SAT bằng cổng nhị phân |
| Fan-in tối đa 1 | P; rơi vào affine/unary |
| Đọc cùng một giá trị latch hai lần trong một lớp | XOR triệt tiêu, AND/OR lũy đẳng; thuật toán affine vẫn giữ đúng tương quan |
| Cùng tên biến nhưng hai thời điểm đọc khác nhau | Không phải cùng giá trị. Có thể đọc 0 trước write và 1 sau write trong counterfactual |
| \(\delta=0\), hàm cổng đã biết | P: không còn lựa chọn vị trí đọc |
| \(\delta=1\) hoặc bất kỳ cận dương cố định nào | Không làm nhánh khó dễ đi; gadget trên chỉ cần hai thời điểm đọc |

**Dichotomy đầy đủ có điều kiện:** với hằng 0/1, lớp đọc cục bộ độc lập, cổng cố định theo latch và lựa chọn đọc thực sự khả dụng, đúng là “subset của monotone hoặc affine” so với “các trường hợp còn lại coNP-đầy đủ”. Nếu bỏ hằng, hoặc cho phép từng lớp chọn cả hàm \(g\), không dùng nguyên dichotomy này; trường hợp \(\delta=0\) cũng chỉ P khi hàm không được tự chọn nondeterministically.

# Câu 2 — Khi log factual thiếu

## (a) Phản ví dụ nhỏ cho L1

Xét hai lựa chọn lớp đọc \(c,d\in\{0,1\}\).

- Latch A có giá trị factual ẩn \(H=c\); vì log thiếu giá trị của A nên cả hai lớp của A đều còn hợp lệ.
- Latch B có factual output được quan sát là 0. Một lớp đọc của B lấy \(H\), đối số kia có thể lấy giá trị \(d\), và hàm là XOR. Điều kiện factual của B là:
  \[
  H\oplus d=0.
  \]
  Do \(H=c\), ta có \(d=c\).

Tập lựa chọn toàn cục là:

\[
R=\{(0,0),(1,1)\}.
\]

Chiếu lên từng write đều được \(\{0,1\}\), nên tích cục bộ sẽ chứa cả \((0,1)\) và \((1,0)\), vốn không phải thế giới hợp lệ. Một factual bit ẩn đã nối hai ràng buộc vốn tách biệt trong L1.

Cùng cấu trúc xuất hiện khi thiếu event: một biến ẩn biểu diễn event có xảy ra hay không được nhiều write đọc. Khi thiếu provenance, biến ẩn là event do agent hay ngoại sinh tạo ra; nó quyết định cả việc write có bị xóa trong counterfactual hay không.

## (b) Điều kiện cần và đủ để còn phân rã

Giữ \(\theta\) cố định. Gọi \(C_j\) là biến chọn lớp đọc của write \(j\), \(U\) là toàn bộ giá trị factual, event, thời điểm hoặc provenance bị ẩn. Định nghĩa quan hệ các lựa chọn khả thi sau khi loại latent:

\[
R_\theta
=
\{c\in\prod_j C_j:
  \exists u,\ \text{mọi factual constraint đều đúng}\}.
\]

L1 phân rã theo từng write **khi và chỉ khi**:

\[
R_\theta=\prod_j \pi_j(R_\theta),
\]

với \(\pi_j\) là phép chiếu lên lựa chọn của write \(j\). Nói cách khác, sau khi chiếu bỏ phần ẩn, mọi tổ hợp của các lựa chọn cục bộ khả thi vẫn phải khả thi toàn cục.

Tương đương, quan hệ phải đóng dưới phép “ghép chéo”: lấy hai thế giới hợp lệ bất kỳ, thay lựa chọn của một tập write bằng lựa chọn tương ứng từ thế giới kia, vẫn phải nhận được thế giới hợp lệ. Phân rã theo các nhóm write thay vì từng write dùng cùng điều kiện trên từng khối.

Không bắt buộc mọi giá trị phải được ghi nếu latent đó độc lập hoặc ràng buộc của nó sau phép chiếu vẫn giữ quan hệ hình chữ nhật này. Ngược lại, chỉ cần một latent chung tạo tương quan giữa hai write là đủ phá L1. Nếu \(\theta\) cũng chưa biết và được chia sẻ, điều kiện này xét **có điều kiện theo \(\theta\)**; hợp trên nhiều \(\theta\) vẫn có thể ghép các tích thành một quan hệ không phân rã.

## (c) Thuật toán chính xác FPT

Chọn:

- \(h\): số bit latent primitive cần hoàn chỉnh, gồm giá trị factual ẩn, cờ event và provenance; dữ liệu nhiều giá trị được mã hóa nhị phân/one-hot.
- \(w\): treewidth lớn nhất của đồ thị primal cho hệ ràng buộc Boolean sau khi cố định một completion latent; hệ này gồm lựa chọn lớp đọc, giá trị latch factual/counterfactual và mọi ràng buộc tính lại.
- Tham số \(k=h+w\).

Với arity cổng cố định, mã hóa một lựa chọn đọc thành selector Boolean one-hot và mã hóa các quan hệ bằng CNF/Tseitin có kích thước đa thức theo input. Với mỗi completion latent, SAT có treewidth \(w\) giải được trong \(2^{O(w)}\mathrm{poly}(n)\), theo variable elimination/bucket elimination. Dechter trình bày khung và cận theo induced width cho loại suy luận này ([Dechter 1999](https://www.sciencedirect.com/science/article/pii/S0004370299000594)).

```text
PARTIAL-IDENTIFY(observation O, target t):
    outputs ← ∅
    any_world ← false

    for each completion z ∈ {0,1}^h:
        Φ_z ← encode factual constraints, read choices,
               event/provenance semantics, and counterfactual replay
               conditioned on z

        for b in {0,1}:
            if TREEWIDTH-SAT(Φ_z ∧ (y'_t = b), width w):
                outputs ← outputs ∪ {b}
                any_world ← true

    if not any_world:
        return INCONSISTENT_LOG
    if |outputs| = 1:
        return the sole value
    return AMBIGUOUS
```

Mỗi completion được xét đúng một lần; với mỗi \(b\), solver kiểm tra đúng tồn tại thế giới hoàn chỉnh có \(y'_t=b\). Do đó tập kết quả là chính xác. Thời gian:

\[
O(2^h\,2^{O(w)}\operatorname{poly}(n))
=
O(2^{O(k)}\operatorname{poly}(n)).
\]

Đây là FPT theo **số latent bits cộng với độ rộng tương tác**, không phải FPT theo số latch thiếu đơn thuần. Nếu \(\theta\) chưa biết hữu hạn, đưa các bit mã hóa \(\theta\) vào \(h\) hoặc giữ nó trong đồ thị ràng buộc.

Khi tham số lớn không có cam kết hiệu quả: \(h=n\) có thể mã hóa các biến của Circuit-SAT trong log thiếu; hoặc \(h=0\) mà \(w\) lớn đã đủ cho độ khó T2 của THEORY57. Vì vậy “ít factual values ẩn” không thay cho kiểm soát cấu trúc phụ thuộc.

## (d) Bốn loại nhận dạng khác nhau

- **Nhận dạng trạng thái:** mọi thế giới khớp quan sát gán cùng giá trị cho biến factual hoặc counterfactual cần xét.
- **Nhận dạng cơ chế:** mọi thế giới khớp quan sát dùng cùng \(\theta\), hàm đáp ứng hoặc luật nhân quả.
- **Nhận dạng hành động:** mọi thế giới cho cùng hành động an toàn/tối ưu, hoặc có một hành động an toàn chung. Trạng thái và cơ chế vẫn có thể chưa được nhận dạng.
- **Nhận dạng chính sách:** xác định được cùng ánh xạ từ lịch sử quan sát sang hành động cho các tình huống tương lai. Biết hành động đúng ở quan sát hiện tại không xác định chính sách trên các lịch sử khác.

Ví dụ, hai giá trị môi trường ẩn khác nhau có thể đều buộc “khởi động lại” là hành động an toàn. Khi đó trạng thái chưa nhận dạng nhưng hành động đã nhận dạng.

## (e) Bài toán đổi lớp khi log thiếu

Với factual log đầy đủ, L1 cho phép kiểm tra có thế giới hay không bằng cách kiểm tra cục bộ mỗi write: đa thức. Khi factual values thiếu, câu hỏi **có tồn tại completion nào khớp quan sát không** trở thành NP-đầy đủ với họ cổng functionally complete. Reduction: ẩn các input bits của một mạch Boolean, không ghi các latch trung gian, và quan sát output cuối bằng 1. Có completion khớp log khi và chỉ khi mạch có input làm output 1. Membership NP đến từ chứng cứ là các giá trị ẩn và lựa chọn đọc.

Phân loại các câu hỏi liên quan, giả sử cổng đủ biểu diễn SAT:

- **HAS-COMPATIBLE-WORLD:** P dưới L1; NP-đầy đủ khi thiếu log.
- **POSSIBLE(\(t,b\)):** NP-đầy đủ cả hai phía; full-log đã NP-đầy đủ theo T2.
- **NONUNIQUE:** “có hai thế giới tương thích cho hai đầu ra khác nhau” là NP-đầy đủ.
- **IDENTIFY:** nếu là bài toán có lời hứa log nhất quán, vẫn coNP-đầy đủ. Nếu “nhất quán và duy nhất” là một câu trả lời Boolean, không có thế giới thì trả false, bài toán thuộc DP. Nó DP-đầy đủ với cổng complete: ghép một mạch A để đảm bảo có thế giới iff A thỏa và một gadget B làm đầu ra biến thiên iff B thỏa. Khi ấy câu trả lời “nhất quán và duy nhất” đúng iff A thỏa và B không thỏa, dạng SAT-UNSAT.
- **VERIFY(action):** coNP-đầy đủ dưới lời hứa nhất quán; nếu phải đồng thời xác nhận log có thế giới, cũng có điều kiện NP giao với điều kiện coNP.

Như vậy log thiếu không chỉ làm mất tích phân rã; nó làm câu hỏi “log có thể nhất quán không?” đổi từ P sang NP-đầy đủ. Còn phân loại IDENTIFY phải nêu rõ có lời hứa nhất quán hay không.

# Đánh giá phương pháp theo mục 19–21

## Core Methodological Contribution

Kết quả có ích nhất là phân biệt hai cơ chế: **bao affine** xử lý đúng câu hỏi hằng của từng output dù lựa chọn dây tạo quan hệ phi tuyến với selector; log thiếu thì phá tích L1 chính xác khi projection của quan hệ khả thi không còn hình chữ nhật. Đây là kết quả lý thuyết có điều kiện, chưa phải đóng góp mới đã xác lập: affine hull kế thừa Karr, elimination theo treewidth kế thừa Dechter, độ đầy đủ Boolean dựa trên Post. Chưa có thực nghiệm hoặc bằng chứng chuyển giao.

## Tự đánh giá tám câu theo mục 19.6

1. Câu hỏi khoa học: khả năng nhận dạng phản thực khi thời điểm đọc và factual evidence không đầy đủ.
2. Hạn chế đang xét: L1 cần các ràng buộc factual tách cục bộ; trễ tạo nhiều thế giới.
3. Giả định bị thách thức: mọi giá trị factual đều đã được quan sát.
4. Cơ chế thay: bao affine cho hàm affine; constraint solving có tham số cấu trúc cho log thiếu.
5. Vì sao tốt hơn: bao affine giữ chính xác tính hằng theo tọa độ; treewidth DP giữ chính xác mọi ràng buộc ở width thấp.
6. Sau khi bỏ heuristic: còn theorem và thuật toán chính xác, không có kết quả thực nghiệm.
7. Bằng chứng cần có: proof như trên; sau đó đo độ rộng/cost trên trace đại diện và đối chứng SAT/variable elimination.
8. Tổng quát hóa: công thức trên hệ Boolean hữu hạn độc lập Kubernetes; adapter phải cung cấp event, state và provenance đúng nghĩa.

## Bảy câu hỏi tổng quát hóa

1. Bỏ Kubernetes/STRATUS, bài toán vẫn tồn tại: suy luận trạng thái sau can thiệp từ trace một phần.
2. Lõi thuật toán độc lập API: chọn lớp đọc, latent factual variables, ràng buộc tính lại.
3. Giả định tổng quát: miền hữu hạn, log và hàm cổng mã hóa hữu hạn. Giả định hệ thống: semantics của event/provenance và intervention cụ thể.
4. Thuật toán xác định tập đầu ra; chưa học được cơ chế nào.
5. Ý nghĩa AI: suy luận phản thực và quyết định phục hồi khi trace thiếu.
6. Dùng được miền khác nếu adapter dựng đúng transition và observation constraints.
7. Cần kiểm tra OOD theo cơ chế, thiếu provenance, horizon và baseline exact; hiện chưa có thực nghiệm.

## ICML-Level Scientific Contribution Assessment

1. **Bài toán tổng quát:** nhận dạng phản thực và hành động phục hồi từ lịch sử thực thi thiếu dữ liệu.
2. **Giới hạn nguyên lý:** giá trị ẩn chung liên kết các ràng buộc factual; lựa chọn đọc phi tuyến có thể làm bài toán khó.
3. **Đóng góp chính ở lượt này:** phân loại Q1 có điều kiện và điều kiện rectangularity/FPT Q2.
4. **Học so với khai báo:** không có phần nào được học; \(F,\theta\) và semantics được khai báo, latent facts được suy luận.
5. **Bỏ Kubernetes:** các kết quả toán học vẫn còn nguyên.
6. **Bằng chứng generalization:** hiện chỉ là chứng minh trên mô hình Boolean trừu tượng.
7. **Baseline đơn giản mạnh nhất:** monotone extrema, affine-hull propagation và SAT/treewidth; trong miền affine/monotone, solver tổng quát không cần thiết.
8. **Bằng chứng chống nhận định “engineering”:** có proof và reduction, nhưng chưa có lợi thế thực nghiệm để khẳng định đóng góp ICML.
9. **Phản biện chưa giải quyết:** độ trung thực của semantics khi thiếu event/provenance, khả năng dựng latent encoding, độ rộng thực tế và tính mới so với các thuật toán CSP.
10. **Claim được hỗ trợ:** các định lý đúng trong giả định đã nêu; chưa hỗ trợ claim hiệu quả thực tế, học được cơ chế hay tổng quát hóa empirical.

Theo giới hạn chỉ đọc, tôi không ghi nhật ký Markdown vào `codex/` và không cập nhật `codex/README.md`.
rc 0
