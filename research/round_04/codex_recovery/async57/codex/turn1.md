## 1. Độ phức tạp

Gọi \(\Omega(L)\) là tập thế giới phù hợp log, gồm mọi gán tham số và vị trí đọc thỏa các ràng buộc factual. Giả sử một thế giới có độ dài mô tả đa thức và kiểm tra được trong thời gian đa thức. SPEC hiện chưa định nghĩa tập hành động hay vị từ an toàn, nên các kết quả dưới đây phân biệt rõ từng cách hiểu.

| Bài toán | Độ phức tạp tổng quát | Lý do |
|---|---|---|
| Kiểm tra một hành động \(A\) cho trước có an toàn với mọi thế giới không | **coNP**, coNP-đầy đủ khi an toàn nghĩa là kết quả bằng đích phản thực trong mọi thế giới | Phản chứng là một thế giới khả thi làm hành động sai. |
| Quyết định một giá trị phản thực có duy nhất không | **coNP-đầy đủ** | Không duy nhất có chứng cứ là hai thế giới cho hai giá trị khác nhau. |
| Quyết định một giá trị \(v\) có thể là phản thực không | **NP-đầy đủ** trong lớp khó bên dưới | Chứng cứ là một thế giới khả thi tạo ra \(v\). |
| Có tồn tại hành động phục hồi an toàn không | **coNP** nếu hành động phải ghi đúng một đích phản thực chung; **Σ₂P** với vị từ an toàn tổng quát \(\exists A\,\forall\omega\in\Omega(L):Safe(A,\omega)\) | Trường hợp khớp đích rút về câu hỏi đích có duy nhất không. Vị từ an toàn tổng quát cho phép hành động mã hóa lựa chọn existential bên ngoài lượng từ thế giới. |
| Tìm hành động an toàn chi phí tối thiểu | Ngưỡng “chi phí \(\le B\)” là **coNP** trong trường hợp khớp đích, **Σ₂P-đầy đủ** trong dạng tổng quát; tối ưu tổng quát thuộc \(FP^{\Sigma_2^P}\) | Tối ưu thêm một lượng từ \(\min_A\) trên bài toán an toàn robust. |
| Chính sách thích nghi | Kiểm tra một policy cho trước: **coNP**. Tổng hợp policy một bước: như bài toán tồn tại hành động, theo từng lớp quan sát. Policy nhiều bước với quan sát từng bước và môi trường đối kháng: **PSPACE-đầy đủ** trong mô hình trò chơi hữu hạn, horizon đa thức | Mỗi vòng tạo thêm xen kẽ giữa chọn hành động và mọi diễn tiến/quan sát có thể xảy ra. Kết quả PSPACE là cho mô hình trò chơi partial-observation chuẩn, chưa tự động áp vào SPEC tĩnh hiện tại. [Chatterjee và cộng sự](https://lsv.ens-paris-saclay.fr/~doyen/papers/The_Complexity_Partial-Observation_Parity_Games.pdf) chứng minh trường hợp game acyclic. |

Điểm phân biệt quan trọng: với **phục hồi chính xác**, “có tồn tại giá trị để ghi sao cho đúng trong mọi thế giới” tương đương “giá trị phản thực là duy nhất”; không phát sinh thêm tầng lượng từ. Tầng \(\exists A\forall\omega\) chỉ xuất hiện khi “an toàn” cho phép các hành động khác nhau theo một quan hệ an toàn tổng quát, chưa được SPEC định nghĩa.

## 2. Siết định lý độ khó #0056/T12

T12 có **kết luận đúng**, nhưng chứng minh viết trong THEORY chưa đủ: câu “các latch \(z_i\) nhận mọi vector bit” cần một gadget hiện thực hóa lựa chọn độc lập dưới log, δ và hàm được phép. Có thể sửa bằng gadget cụ thể sau.

- Miền chỉ cần hai giá trị \(0,1\); với FAM của dự án, dùng tập con này trong \(D=5\).
- \(\delta=1\), đúng một write của agent, không có level.
- Arity tối đa 2, tham số được biết trước.
- Chỉ cần hai hàm cố định trong FAM: `max` với θ=(0,0,0) thực hiện OR trên bit; `match` với θ=(0,1,1) thực hiện XOR. Hai cấu hình này có trong [model.py](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/model.py:11). OR, XOR và hằng số tạo được AND và NOT, nên mã hóa được mạch Boolean fan-in 2.

**Gadget.** Nguồn \(x\) ban đầu là 0; agent ghi \(x=1\) ở slot 1. Ngoại sinh ghi \(e=0\), rồi \(e=1\) trong hai slot kế tiếp. Sau đó latch \(z_0\) ghi; lặp cặp write ngoại sinh này rồi ghi \(z_1,\ldots,z_n\). Cửa sổ \(\delta=1\) của mỗi \(z_i\) chứa đúng hai vị trí \(e=0,1\). Factual \(x=1\), nên `max(x,e)=1` ở cả hai vị trí và log latch luôn nhất quán. Phản thực \(x=0\), nên \(z_i'\) độc lập chọn được 0 hoặc 1 nhờ vị trí đọc riêng của \(e\).

Sau khi các \(z_i\) đã ghi, đặt một mạch latch có các cổng OR/XOR tính \(w=z_0\land\varphi(z_1,\ldots,z_n)\). Ghi các cổng theo thứ tự topo, đủ trễ để mọi vị trí đọc của cổng chỉ thấy các latch đầu vào đã ổn định. Khi đó:

- \(w'=0\) luôn khả thi nhờ chọn \(z_0=0\);
- \(w'=1\) khả thi khi và chỉ khi \(\varphi\) thỏa được.

Vì vậy, \(w'\) duy nhất khi và chỉ khi \(\varphi\) **không** thỏa được. Đây là rút gọn từ UNSAT, cho coNP-độ khó. Membership coNP theo cặp thế giới làm chứng cho không duy nhất.

Các cận trong lớp này là chặt:

- \(\delta=0\) và không có level: mọi vị trí đọc là `slot−1`, nên không còn bất định thời điểm.
- Không có write agent: hai thế giới trùng nhau, giả sử cùng ngữ nghĩa lịch.
- Arity 1, θ cố định, không level: mỗi đích chỉ nhận một chuỗi phụ thuộc đơn; lan truyền tập giá trị miền hữu hạn giải được đa thức. Tôi chưa chứng minh kết quả này cho biến thể θ chưa biết hoặc có tương quan ngoại sinh ẩn.

Do đó, nguồn khó **không cần một hàm bảng tùy ý hay hàm có arity lớn**. Nó đến từ các lựa chọn đọc độc lập tạo bit ẩn, rồi các write arity-2 ghép chúng thành phép tính SAT. Tổng số write latch vẫn tăng tuyến tính theo kích thước mạch; kết quả chỉ giới hạn **số write của agent** ở một.

## 3. Lớp dễ và thuật toán chính xác

Một lớp đủ để giải đa thức, không liệt kê lịch, là: θ đã biết; ngoại sinh quan sát đủ; arity \(a\) và miền \(D\) cố định; và với mỗi latch, tổ tiên của các đối số đọc đôi một rời nhau. Đây là điều kiện chính của T13c. Lý do rời nhau là nó cho phép tích Descartes giữa các tập giá trị đối số mà không làm mất tương quan do cùng một latch ẩn.

```text
PROPAGATE(log):
  dựng timeline factual và các lớp vị trí tương đương trong từng cửa sổ

  duyệt latch theo slot:
    với mỗi đối số r:
      C[r] ← các lớp (giá trị factual, tập giá trị phản thực khả dĩ)
               tại những vị trí đọc hợp lệ

    Y[j] ← rỗng
    với mỗi tổ hợp một lớp từ từng C[r]:
      nếu f(theta, giá trị factual các đối số) = y_logged:
        thêm f(theta, một giá trị phản thực từ mỗi lớp) vào Y[j]

    cập nhật timeline của latch j: trước write là 0; sau write là Y[j]

  trả các tập Y[j]
```

Vị trí được gộp theo chữ ký giá trị/hành vi trong cửa sổ; không cần thử mọi tổ hợp lịch toàn cục. Với \(K\) lớp trên mỗi đối số, thời gian theo dạng T13c là \(O(N+L K^aD^a)\), cộng chi phí dựng lớp; \(N\) là kích thước log, \(L\) số latch. Với \(a,D\) cố định và \(K\) đa thức, đây là đa thức và **chính xác theo lớp lịch đã khai báo**.

Nếu hành động và vị từ an toàn tách được theo latch, chi phí cộng được, thì sau `PROPAGATE`, xét mọi hành động cục bộ \(A_j\) và giữ hành động nhỏ nhất thỏa \(Safe_j(A_j,v)\) với **mọi** \(v\in Y_j\). Chi phí là \(O(\sum_j |A_j|D)\). Nếu hành động có ràng buộc toàn cục, cách tổng quát là CEGIS:

1. Tìm hành động rẻ nhất an toàn với các thế giới phản ví dụ đã biết.
2. Giải SAT cho \(\Phi(\omega)\land\neg Safe(A,\omega)\).
3. Nếu UNSAT, trả hành động; nếu SAT, thêm thế giới mới và lặp.

CEGIS không liệt kê lịch, nhưng số vòng có thể mũ; nó không xóa độ khó tổng quát.

Đây không phải thuật toán mới: lan truyền tập trên DAG liên hệ với phân tích luồng dữ liệu/abstract interpretation của Kildall và Cousot–Cousot; loại bỏ biến theo độ rộng cấu trúc là bucket elimination của Dechter. [Cousot–Cousot (1977)](https://cs.nyu.edu/~pcousot/publications.www/CousotCousot-POPL-77-ACM-p238--252-1977.pdf), [Dechter (1999)](https://www.sciencedirect.com/science/article/pii/S0004370299000594). Phần đáng giữ từ T13c là điều kiện cấu trúc cho phép lan truyền tập trở nên **chính xác**, không phải phát minh một thuật toán mới.

## 4. Phản ví dụ ngữ nghĩa

1. **Giữ vị trí đọc, không giữ phiên bản.** \(x\) ban đầu 0; agent ghi 1 ở slot 1; ngoại sinh ghi 1 ở slot 2; latch ghi \(y=1\) ở slot 3 với \(\delta=1\). Đọc tại \(p=1\) hay \(p=2\) đều khớp factual. Trong phản thực, tại \(p=1\), \(x'=0\); tại \(p=2\), \(x'=1\). Cùng thời điểm vật lý nhưng phiên bản bị agent ghi biến mất ở phản thực.

2. **Lịch level đổi theo kích hoạt.** \(x=z=0\), level \(v\) khởi tạo bằng \(f(x,z)=z\). Ngoại sinh đổi \(z\) thành 1 nhưng controller chỉ chạy khi có write vào \(x\). Factual: agent ghi \(x=1\), controller chạy rồi ghi \(v=1\). Phản thực: write đó không có, controller không chạy và \(v\) vẫn 0. Phát lại lịch write factual ở slot cũ sẽ tính \(f(0,1)=1\), sai. Nếu controller thực sự polling độc lập với write agent thì phản ví dụ này không áp dụng; SPEC cần nói rõ trigger/lịch.

3. **Write cũ còn bay.** Controller đọc \(x=1\) do agent và tính sẵn \(y=1\), nhưng write bị trì hoãn. Recovery khôi phục \(x=0\), sửa latch \(y=0\); write đang bay sau đó ghi \(y=1\). CAS chỉ kiểm phiên bản của \(y\) lúc commit vẫn có thể thành công nếu writer lấy phiên bản mới sau recovery. Cần drain toàn nón nhân quả hoặc fence read-set/epoch.

4. **Ổn định không đồng nghĩa đúng.** Latch đã chép \(x=1\); recovery đưa nguồn về \(x=0\). Không còn write nào nữa, nên hệ ổn định vĩnh viễn, nhưng latch vẫn 1 trong khi đích phản thực là 0. Ngoài ra, một khoảng im lặng hữu hạn không chứng minh hết write trễ.

### Báo cáo phương pháp ngắn

- **Hiện trạng / giới hạn:** T12 có kết luận đúng nhưng cần gadget cụ thể; T13c là lớp tractable có điều kiện. SPEC chưa định nghĩa hành động, chi phí, invariant an toàn và lịch trigger level.
- **Nguyên nhân gốc:** vị trí đọc ẩn tạo lựa chọn phản thực độc lập; các cổng sau đó có thể ghép lựa chọn thành phép tính toàn cục.
- **Cải tiến đề nghị:** biểu diễn thế giới bằng CSP trên lớp đọc tương đương; dùng lan truyền tập khi rời tổ tiên, solver/CEGIS khi có tương quan.
- **Vì sao hợp lý:** bỏ các lịch chỉ khác ở giá trị không liên quan, giữ tương quan khi cần và trả chứng nhận an toàn theo mọi thế giới.
- **Đóng góp toán học/thuật toán:** ranh giới độ khó coNP và gadget δ=1, một write agent, arity 2; thuật toán lớp dễ kế thừa kỹ thuật chuẩn.
- **Bằng chứng:** chỉ có chứng minh phác thảo; lượt này không chạy code hay thí nghiệm.
- **So với #0056:** sửa chỗ thiếu cụ thể trong T12, giữ điều kiện T13c nhưng nhấn mạnh nguyên nhân mất chính xác là tương quan tổ tiên.
- **Giữ / sửa / bỏ:** giữ cửa sổ vị trí đọc và lớp giá trị; sửa chứng minh hardness; không giả định lịch level cố định khi thiếu trigger semantics.
- **Thách thức:** formalize action space, safety, chi phí và phân biệt khoảng xấp xỉ lịch robust với lịch thực thi.
- **Bước tiếp theo:** khóa formalism hành động; chứng minh complexity riêng cho partial repair và tối ưu có ràng buộc toàn cục.

### Core Methodological Contribution

Kết quả khoa học của lượt này là một hardness witness hẹp hơn: bất định thời điểm đọc đủ khó với δ=1, một write agent và hai hàm cổng cố định. Hạn chế kiến trúc là chọn hành động dựa trên tập giá trị biên có thể mất tương quan toàn cục. Chưa có cơ chế tối ưu phục hồi mới; phần lan truyền chính xác thuộc kỹ thuật đã biết. Đây là tiến triển lý thuyết, chưa phải bằng chứng thực nghiệm hay đóng góp thuật toán mới.

### ICML-Level Scientific Contribution Assessment

1. **Bài toán tổng quát:** phục hồi phản thực robust từ log thiếu quan sát trong hệ nhiều tác nhân có can thiệp ngoài.
2. **Giới hạn nguyên lý:** hidden reads cho phép nhiều thế giới cùng khớp log nhưng khác đích; nhận dạng luôn đúng là coNP-khó trong lớp hẹp trên.
3. **Đóng góp chính:** siết chứng minh độ khó và nêu lớp cấu trúc cho phép giải chính xác đa thức.
4. **Học vs khai báo:** lượt này không học gì; θ, hàm, cửa sổ và lịch đều khai báo/quan sát.
5. **Ngoài Kubernetes:** formulation còn nguyên trong hệ ghi-đọc bất đồng bộ, nhưng chưa có kiểm chứng miền khác.
6. **Generalization evidence:** chưa có trong lượt này.
7. **Baseline đơn giản:** khôi phục nguồn rồi chờ đủ cho level hội tụ; không xử lý latch đã giữ giá trị cũ.
8. **Phản biện “engineering”:** gadget coNP-hard và ranh giới cấu trúc là lập luận lý thuyết, nhưng chưa đủ tạo đóng góp paper nếu thiếu thuật toán thắng baseline.
9. **Phản biện còn mở:** semantics level, trigger, write đang bay và action safety chưa đặc tả đủ.
10. **Tuyên bố được hỗ trợ:** hardness coNP cho lớp nêu trên; thuật toán đa thức chỉ cho lớp rời tổ tiên; chưa hỗ trợ tuyên bố tìm phục hồi tối thiểu đa thức tổng quát.

Tôi chỉ đọc các tệp được phép, không mở `solve56.py` hay `async57`, không chạy code và không ghi nhật ký vì yêu cầu lượt này là **chỉ đọc, không sửa file**.
rc 0
