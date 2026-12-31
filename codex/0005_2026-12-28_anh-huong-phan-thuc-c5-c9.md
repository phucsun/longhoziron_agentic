# Codex 0005 · 28/12/2026 · Chu kỳ C5–C9

**Giữ C4 làm mốc.** C6 tìm được nhiều lỗi hơn, nhưng không chuyển hết tín hiệu thành phục hồi. Không thay đổi EXEC-27. Đã thực hiện năm phiên bản, kiểm tra 240 vết chuyển giao và khóa một phép kiểm trên 64 cơ chế mới có đặc quyền về họ luật. Không gọi thêm LLM hoặc API trả phí.

- [Báo cáo và mã nguồn](../research/round_04/codex_recovery/feasible/README.md)
- [METHOD §12](../research/round_04/METHOD.md#codex-c5-c9)
- [Nhật ký nghiên cứu](../research/round_04/research_log.md)

Báo cáo đầy đủ ở dưới lưu cả số âm, cách hiểu các điều kiện và giới hạn. Bản ghi này là ảnh chụp khi kết thúc chu kỳ.

# 28/12/2026 · Ảnh hưởng phản thực dưới ràng buộc quan sát · C5–C9

[Phương pháp chính](../research/round_04/METHOD.md) · [C1–C4](../research/round_04/codex_recovery/README.md) · [Số liệu DEV](../research/round_04/codex_recovery/feasible/metrics.txt) · [Kiểm tra độc lập](../research/round_04/codex_recovery/feasible/independent.txt) · [Kiểm thử](../research/round_04/codex_recovery/feasible/tests.txt)

**Quyết định.** Giữ C4 làm mốc. Giữ C6 làm công cụ tìm cơ chế phản bác. Không công nhận C5–C9 vượt C4. Tách kết quả DEV, stress test sai mô hình và kiểm độc lập biết họ luật. Không dùng dữ liệu xác nhận EXEC-27. Không gọi model hoặc dịch vụ trả phí.

## 1. Câu hỏi và phạm vi

STRATUS là parent. Đích xuyên suốt là R_h*(0), bỏ ghi của agent và chạy lại các bên ghi khác. Từ EXEC-17 giữ phép đo theo ô, từ EXEC-23 giữ phụ thuộc qua chuỗi sự kiện, từ EXEC-26 giữ bất định trên cơ chế và trạng thái chung. Câu hỏi lần này là có thể dùng các biến đổi chương trình phù hợp **mọi ghi đã thấy** để định lượng lợi ích thực của kiểm tra hay không. Hợp lệ quan sát không bảo đảm đúng nghiệp vụ. Không dùng bất biến thật làm bộ lọc.

## 2. Vì sao C4 chỉ thắng ba cơ chế? Phân tích thăm dò

Đếm đồng hạng tại biên b khi số sự kiện cùng điểm S ở biên lớn hơn số chỗ còn lại. Gọi P có khả năng tác động nếu trong nhóm này có ít nhất hai giá trị P khác nhau.

| b | S hòa | P phân biệt | Sớm và C4 khác lỗi |
|---|---:|---:|---:|
|1|9|8|2|
|2|6|6|2|
|3|8|6|1|
|Tổng|23/36|20/36|5/36|

Trong 16/36 ô seed × b, tập lịch của C4 dưới 20 hoán vị khác lịch sớm, kể cả do phá hòa còn lại. Chỉ 5 ô thay đổi lỗi. S ngẫu nhiên 88,55%, S sớm 90,29%, C4 91,50%. Đổi ngẫu nhiên sang sớm đã cho 1,73 điểm; C4 hơn sớm 1,21 [−0,78; 3,69]. Đây là hai so sánh với chính sách khác nhau, không phải phân rã nhân quả cộng được.

- 1305, C4 hỏi 56 thay 40, thắng 2 ô khi b=1 và 2 ô khi b=2. 1307, đổi 50 thành 62 khi b=2 cứu thêm 2. 1310, ở b=3, S sớm dùng 50, C4 hòa giữa 53 và 60, trung bình giảm 1,5 ô.
- 1309, id 37 và 48 cùng S=1. P lần lượt 0,67 và 2,5 nhưng lợi ích thật là 4 và 2. C4 chọn 48, mất 2 ô so với sớm ở b=1, triệt tiêu đúng 2 ô thắng ở 1305. Với b=2 cả hai hỏi 37 và 48. C6 sinh được đối thủ khác tại 37 với tác động cuối trong khi C5 dự đoán tác động bằng 0.
- 1310, P của 53 và 60 cùng 0,5 nhưng tổng ảnh hưởng là 0,75 và 2,67. Tổng chọn 60, lỗi 2 thay 2,5. Toàn bộ chênh 91,61 − 91,50 đến từ đó.
- Bỏ bốn cơ chế h0 đúng chỉ để chẩn đoán, còn 107 ô hư hại, 14/24 hòa, P phân biệt 13/24. C4 hơn S 4,16 [−0,55; 11,89], hơn sớm 1,71 [−0,97; 5,43]. Cùng tử số, mẫu số nhỏ đi. Không thay tiêu chí gốc.

## 3. Kiến trúc và cơ sở kế thừa

```mermaid
flowchart TD
 D[Nhật ký một hay nhiều vết] --> F[Ràng buộc từng ghi tại prefix quan sát]
 H[h0 và thư viện chương trình] --> F
 F --> C5[C5 tích các hàm bên ghi]
 F --> C6[C6 tổng hợp điều kiện phân biệt các mâu thuẫn]
 C5 --> V[Kho thế giới phù hợp D]
 C6 --> V
 V --> T[Đích riêng từng thế giới]
 V --> Y[Replay lai khi xác minh]
 T --> L[Hamming cuối theo cặp cùng thế giới]
 Y --> L
 L --> P[C5 và C6 lịch tĩnh]
 L --> U[C7 phân lớp theo chuỗi đáp án]
 L --> A[C8 cây chính sách thích nghi]
 L --> B[C9 lập lại kế hoạch trên hậu tố]
 P --> E[Thi hành và chấm]
 U --> E
 A --> E
 B --> E
 O[Cơ chế thật] -.-> E
```

- [Lau et al., Machine Learning 2003, Programming by Demonstration Using Version Space Algebra](https://homes.cs.washington.edu/~weld/papers/mlj02.pdf) dùng phép hợp thành không gian chương trình cho thao tác văn bản, gồm join phụ thuộc. C5 phân rã theo bên ghi tại trạng thái factual đã biết. Khi bỏ agent các trạng thái lại phụ thuộc nhau, không thể ghép độc lập phiếu đầu ra.
- [Alur, Radhakrishna và Udupa, TACAS 2017](https://www.cis.upenn.edu/~alur/Tacas17.pdf) chia bài toán tổng hợp thành tìm biểu thức cục bộ và cây quyết định ghép chúng trên ví dụ. C6 dùng hàm ghi nguyên giao dịch làm biểu thức, tìm hội literal ngắn nhất để tách một điểm phản thực khỏi các ví dụ cấm. Không có đáp án đúng tại điểm đó. Giữ nhiều nghiệm để đánh giá quyết định thay vì chọn một cây duy nhất.
- [Kaelbling, Littman và Cassandra, Artificial Intelligence 1998](https://www.cassandra.org/arc/papers/aij98.pdf) cung cấp nền điều khiển theo niềm tin. C8 giữ tập hữu hạn cùng chuỗi đáp án, có hành động thay đổi cả trạng thái lẫn thông tin. [PETS, Chua et al. 2018](https://proceedings.neurips.cc/paper/7725-deep-reinforcement-learning-in-a-handful-of-trials-using-probabilistic-dynamics-models.pdf) và [mã MPC](https://github.com/kchua/handful-of-trials/blob/master/dmbrl/controllers/MPC.py) là nền mô phỏng theo quỹ đạo và lập lại kế hoạch. Không kế thừa bảo đảm trên luật thật khi h* ngoài kho.
- EXEC-13/setexec giữ cấu trúc và khoảng ngưỡng; F2 đã có ngoại lệ điều kiện với mẫu ghi và biểu thức số. may.py đã có thế giới ký hiệu có lỗ. Không nhận tính mới cho phép giữ tập, thêm guard, hoặc phản thực. C6 thay đơn vị tổng hợp bằng cả hàm giao dịch, lấy các quyết định nội bộ của **hai** hàm làm thuộc tính, tìm điều kiện bằng bài toán phủ mâu thuẫn tại điểm cần phân biệt. C5–C9 đánh giá hậu quả xác minh bằng hai quỹ đạo chung thế giới. C5 dùng lại mục tiêu C1. Chưa kiểm mã gốc của mọi công trình.

## 4. A, B, C và nguyên lý

Cho h có trọng số p_h trong tập V(D). Ở trạng thái trước i của h0, W là danh sách ghi. Y_h(Q) chạy h0 trừ tại Q dùng h trên **trạng thái lai hiện tại**. T_h là trạng thái khi dùng h suốt vết phản thực. H đếm ô khác, kể cả tạo/xóa.

- A_i = E[1{W_h ≠ W_0}] là khối lượng bất đồng, chỉ là xác suất lỗi nếu phân phối mô hình đúng.
- B_i = E[H(Y_h(∅),Y_h({i}))] là thay đổi cuối do can thiệp một lần. Khi A>0, B/A là cường độ có điều kiện bất đồng.
- C(Q) = E[H(Y_h(∅),T_h) − H(Y_h(Q),T_h)] là số ô lỗi kỳ vọng gỡ được. Mẫu số tổng hư hại cố định trên tập nên tối đa C tương ứng tối thiểu lỗi cuối kỳ vọng. Kỳ vọng trong kho có thể sai lệch ngoài kho.

Bất đẳng thức tam giác cho |C({i})| ≤ B_i. Khi không có bất đồng tại i, cả hai bằng 0. Nếu có bất đồng, C({i}) = A_i E[giảm lỗi | bất đồng]. Dấu và cường độ phụ thuộc T_h và đường đi. Ví dụ thay giá trị 0 thành 1 luôn cho B=1, nhưng T bằng 0, 1 hoặc 2 cho C lần lượt −1, +1, 0. Không được nhân hai điểm không hiệu chuẩn. Nhiều truy vấn có tương tác như phản ví dụ AND của C1.

Trên 283 lần gọi thật ở đầu vào h0, **27** khác ghi, **24** khác trạng thái cuối sau thay một lần, **16** có ích, 7 có hại và 4 hòa trong 27. Ba trường hợp bị ghi đè và một thay đổi không giảm lỗi. Tại 1302, hỏi riêng 38 gỡ 6, nhưng hỏi riêng 46, 61 hoặc 62 làm tăng 1 ô lỗi. Đó là lỗi lan truyền khi chỉ sửa một đoạn của chuỗi.

## 5. Không gian biến đổi và thuật toán

V(D) gồm các chương trình tất định g thỏa g_writer(x_e)=W_e với mọi sự kiện bên ngoài trên mọi vết đã cho. x_e lấy từ prefix ghi thật. Cùng một g dùng lại cho mọi lần gọi và không quan sát ghi của e trước khi dự đoán. Khớp từng prefix suy ra khớp cả vết bằng quy nạp nếu trạng thái đầu và các phép gán ngoại sinh giống nhau.

**C5.** Gọi L_w là tập các hàm writer w của h0 và ba DIV. Lọc theo mọi ràng buộc của w rồi lấy tích Descartes. Giữ trọng số đều trên tổ hợp chỉ số, gồm h0. Đây là giả định về phân phối, chưa khử mọi bản trùng.

**C6.** Dùng 12 chương trình h0 DEV làm thư viện cố định, không dùng nhãn của donor. Cho mỗi writer, hàm donor f và h0, xét g(x)=f(x) nếu φ(x), còn lại h0(x). φ là hội tối đa hai literal về sự xuất hiện hoặc vắng mặt của kết quả các đầu dò điều kiện và min/max từ cả hai hàm. Với điểm phản thực u mà f khác h0, đặt N_f là các điểm factual nơi f sai. Mỗi literal đúng ở u phủ các điểm N_f nơi nó sai. Tìm hội ngắn nhất phủ toàn bộ N_f, hòa từ điển. Nếu chữ ký u trùng một điểm cấm, không có hội phân biệt trong biểu diễn này. Xét một guard mỗi điểm, một writer được thay mỗi thế giới. Kiểm lại toàn bộ ghi. Giữ đại diện đầu cho cùng đích và cùng vector ghi dọc đường h0. Đây là phép giảm xấp xỉ, có thể khác trên đường lai. C6 không tìm tất cả V(D).

Hàm donor có thể dùng hằng số, ngưỡng, biểu thức số, biến đọc, nhánh thiếu và quy tắc cập nhật khác h0. C6 chuyển nguyên hàm và thêm nhánh mới, không có bộ giải tạo tự do mọi hằng số hoặc biểu thức ngoài thư viện. Chưa bảo đảm bất biến hoặc quan hệ xuyên writer. Khi h0 không còn khớp, các ứng viên cũ được lọc tiếp, không tuyên bố không gian tổng quát rỗng. Phép lọc hai vết dùng kho đã sinh, không tái tổng hợp toàn bộ.

**C7.** Mỗi lịch Q tạo phân hoạch theo transcript trả lời. Cùng transcript cho cùng trạng thái lai vì prefix ban đầu và h0 cố định. Trong lớp G, chọn x thuộc {Y(Q)} ∪ {T_h : h thuộc G} cực tiểu tổng H(x,T_h), hòa giữ Y. Tổng chi phí tối thiểu qua các lớp không lớn hơn chi phí lai trên cùng kho. Ngoài hỗ trợ giữ Y và đếm. Có thể sai nặng nếu một thế giới tình cờ trùng câu trả lời.

**C8.** Trạng thái quy hoạch động (j,x,G,b). Giá trị cuối là tổng H(x,T_h) trên G. Bỏ qua thì chuyển theo h0. Hỏi thì tổng giá trị các nhánh theo từng đáp án a, trạng thái apply(x,a), tập G_a, b−1. Chọn min, hòa hỏi sớm, ngoài hỗ trợ dừng hỏi. Không hỏi tại sự kiện user. Tối ưu chính xác trong kho hữu hạn với ngân sách tối đa b do phân hoạch rời và nguyên lý Bellman. Chi phí dừng ca ngoài hỗ trợ được đo bằng tĩnh có cùng luật dừng.

**C9.** Sau mọi câu trả lời, lấy trạng thái hiện tại làm gốc chung của đích và replay lai mới, giải lại lịch tĩnh trên hậu tố cho ngân sách còn lại và chỉ thực hiện câu đầu. Dùng mọi mô hình khớp D gốc, không giả định tập này khớp các truy vấn mới. Đổi mục tiêu sau mỗi bước nên không bảo đảm giảm tổn thất so với đích ban đầu.

```text
C5  filter writers by observed records; join; enumerate Q; minimize paired loss
C6  for each donor and writer:
        collect conflicts on factual prefixes
        for each differing h0 counterfactual input:
            solve bounded literal cover of conflicts
            replay candidate on all observations; keep feasible witnesses
    merge approximate signatures; optimize C(Q)
C7  for Q: group world rollouts by reply transcript; minimize within each group
C8  solve(j,x,G,b) = min(skip cost, sum of successor costs over answer classes)
C9  while b remains: reanchor paired suffixes; solve Q; execute first query
```

Với K thế giới, T sự kiện, m id, d ô và c chi phí chuyển, N = tổng các tổ hợp m chọn b tới B. C5 tích tối đa L^w với L lựa chọn mỗi bên. C6 tạo tối đa O(Lm) nhân chứng trước gộp, mỗi điểm O(p²n) với p atom, n quan sát, cộng kiểm replay. Lịch tĩnh O(NKTc) trước memo. C7 thêm O(NK²d) cho medoid. C8 O(ZKc) với Z trạng thái niềm tin đạt được, có thể mũ theo K, chưa kể chi phí H ở lá. C9 tối đa B lần tìm lịch. Bộ nhớ gồm bảng cạnh và các trạng thái đạt được, không bảo đảm đa thức theo chân trời.

## 6. Thực nghiệm DEV và chi phí

Các protocol5.md đến protocol9.md được ghi trước từng vòng. Chỉ dùng DEV sau, 12 seed 1300–1311, 151 ô hư hại. Gỡ = 100(1 − tổng lỗi trung bình trên b=1,2,3 /151). Hòa 20 hoán vị cho C1–C7, C8–C9 dùng sớm đã ghi trước. CI percentile 95% ghép theo seed, 2.000 mẫu seed 42. Không coi ô, hoán vị, b độc lập. Không chỉnh đa so sánh. Chẩn đoán C4, kiểm sai mô hình và oracle đều thăm dò.

### Không hỏi

| Chính sách trạng thái | Gỡ % | Lỗi cuối | Sửa sai | Phá ô đúng | Mất thay đổi | Ca vi phạm |
|---|---:|---:|---:|---:|---:|---:|
| h0 |75,50|37|25|8|4|2|
| Medoid donor nguyên hàm |78,15|33|23|5|4|2|
| Medoid C6 |66,23|51|39|21|9|2|

Risk theo ô h0 sửa, rủi ro thấp tốt hơn. 147 ô sửa, 25 sai. Hòa lấy kỳ vọng. Không coi đây là kết quả commit một trạng thái.

| Xếp theo tỉ lệ đồng ý | 50% | 75% | 100% |
|---|---:|---:|---:|
| IND |12,86|12,86|17,01|
| DIV |10,69|10,69|17,01|
| TGTA |5,22|5,22|17,01|
| Donor không guard |14,29|14,29|17,01|
| C6 |0|1,13|17,01|

C6 nhất trí trên 82 ô sửa, không sai ở DEV. Không có bảo đảm ngoài tập. So S ở 75% là 8,75%, C3 là 8,48%. C4 không có điểm ô khác C3.

### Hỏi có giới hạn trong simulator

Mỗi cột đếm là tổng trên 12 seed sau trung bình ngân sách và phá hòa. Sai là ô đã đổi nhưng khác đích. Phá là ô vốn đúng bị đổi. Mất là phần trong 847 ô có giá trị hiện tại khác s0 và bằng đích bị phá, một proxy cho bảo toàn thay đổi hợp lệ. Không đếm lịch sử đã bị ghi đè. Vi phạm là số ca có ít nhất một lỗi theo exec21.inv, loại bản ghi ord/po đã nằm sẵn trong s0 để tránh đếm tồn kho hai lần.

| Chính sách | Gỡ % | Lỗi cuối | Sai | Phá | Mất | Vi phạm |
|---|---:|---:|---:|---:|---:|---:|
| S |88,55|17,28|11,62|4,07|0,67|0,50|
| S sớm |90,29|14,67|9,67|1,67|0,67|0|
| DIV |86,98|19,67|13,47|3,47|2,57|0|
| TGTA |87,02|19,60|11,35|2,67|0,67|0,33|
| C1 DIV / C5 |85,56|21,80|14,47|3,20|1,90|0,97|
| C3 |86,31|20,67|12,67|3,67|2,67|0|
| C4 |91,50|12,83|7,17|1,50|0,67|0|
| C4 tổng |91,61|12,67|7,00|1,33|0,67|0|
| C6 không guard |82,47|26,47|18,85|4,60|3,70|0|
| C6 |89,85|15,33|10,67|2,33|1,33|0,67|
| C7 |83,84|24,40|16,48|5,63|2,73|1,27|
| C8 |84,77|23,00|15,67|4,33|2,67|0,67|
| C9 |89,18|16,33|11,67|3,00|2,00|0,67|

EXEC-23 và EXEC-26 gốc có lịch sử, cơ chế bù, đầu vào và tập khác, không có cùng giao diện truy vấn; không nhập bảng hay gắn tên các phương pháp đó cho một phép bỏ thành phần. Số cũ giữ tại METHOD.md. C1 được tái lập bằng kho DIV có thêm h0, đóng góp tổn thất h0 bằng 0 với mọi Q, và so khớp từng seed với v1. Chỉ riêng ép site C2 đã có ở vòng trước.

### Thời gian tham khảo

Tổng 12 seed Python CPU một lượt. C5 tích 1,53 giây so gói 0,34. C6 tạo kho 0,69 và đánh giá lịch 4,55 giây. C7 lập lịch 3,93 giây. C8 khoảng 4,17 giây gồm cả đối chứng tĩnh. C9 4,16 giây gồm thi hành. Không đồng nhất phạm vi đo nên không nhận lợi thế tốc độ. Các nhánh C6 dùng h0 đã lưu của seed khác, không gọi LLM mới nhưng có thêm thư viện so với C4. Đối chứng không guard giữ đúng thư viện. Chưa đối sánh tuyệt đối CPU.

## 7. So sánh, ablation và phân rã thất bại

- **C5.** Số đích khác nhau tăng từ 4 lên 8 ở 1302, 3 lên 4 ở 1304, 2 lên 3 ở 1309, nhưng 12/12 seed giữ nguyên lịch kể cả phá hòa. C5 trừ C4 −5,94 điểm [−11,35; −1,70]. C5 có bất đồng ở 8/27 lần sai và 2/256 lần đúng. Không giải quyết sai lệch đồng thuận bằng tích đơn thuần.
- **C6.** Kho sau gộp 166 thế giới trên 12 seed so với 25 khi không guard. Phát hiện 25/27 lần sai nhưng báo động giả 48/256. Trong 56 lần dự đoán C dương chỉ 15 thật sự có lợi, bắt được 15/16 lần có lợi. C6 trừ không guard +7,37 [0,61; 13,23], thắng 6, hòa 4, thua 2. So C4 −1,66 [−7,39; 3,59], thắng 1304, 1309, 1310; thua 1300, 1302, 1306, 1307; hòa 5. Trên 1309, b=1,2,3 lỗi 9/5/3 so với C4 11/7/3. 1302 chọn 41 thay 38 khi b=1, mất 6 ô. Đủ bằng chứng về tác dụng của guard so với thư viện thô trên DEV, chưa đủ cho tuyên bố chung.
- **C7.** Lịch cũ + lai 89,85%, lịch cũ + cập nhật 88,96%, lịch mới + lai 85,21%, lịch mới + cập nhật 83,84%. Mất cả ở chọn câu hỏi lẫn ngoại suy. So C6 −6,00 [−10,63; −0,80]. Transcript ngoài kho trung bình 16,6/36 ô seed × b. Cập nhật làm hại cả trường hợp h0 đúng 1308. Không chọn medoid toàn cục làm mặc định.
- **C8.** Lỗi kỳ vọng cộng theo seed trong kho giảm 24,36 → 21,64 với chính sách thích nghi. Ngoài kho, tĩnh đủ lượt 89,85%, tĩnh dừng khi ngoài kho 85,21%, thích nghi 84,77%. Hiệu thích nghi trừ tĩnh cùng dừng −0,44 [−2,53; 1,02]. Ngoài hỗ trợ ở 15/36, dùng 58/72 lượt cho 36 ca, tĩnh cùng dừng 57/72. Mở b từ 2 lên 3 làm lỗi tăng 19 → 23, không mâu thuẫn với tối ưu trong kho. C8 trừ C4 −6,73 [−10,80; −2,64].
- **C9.** Dùng 72/72 lượt, lỗi 27/13/9 so C6 27/13/6. So C6 −0,66 [−2,31; 0], so C4 −2,32 [−9,19; 3,24]. Khôi phục được phần lớn suy giảm do dừng, nhưng ở 1306 b=3 đổi 39,62,63 thành 39,44,62, làm mất ba ô. Không có bằng chứng tái neo tốt hơn lịch tĩnh. Điểm yếu là neo có thể sai ngay từ trước lần hỏi.

Cả năm phiên bản trượt ít nhất một tiêu chí chính. Điểm phục hồi và độ an toàn phải xem đồng thời.

## 8. Phân rã oracle và điều giữ lại

**Kiểm lại.** Báo cáo cũ ghi oracle 94,70%. Từ 15, 6, 3 lỗi và 151 ô, 100 × (1 − 24/453) = **94,70199%**, làm tròn 94,70% như cũ. Đối chiếu lại chứ không thay metric.

- Tất cả 283/283 lần gọi bên ngoài trên DEV sau đều có đầu vào đổi theo phép chiếu hai bảng. Mở tập id không thêm vị trí nào. Không tổng quát kết luận ra miền khác.
- Một oracle đã biết h* trong hệ tất định có thể viết trước chính lịch mà một chính sách thích nghi sẽ đi qua. Do đó không có khoảng cách tiên tri tĩnh/thích nghi khi cùng phép ghi và ngân sách chính xác. Ở b tối đa thay vì chính xác, so thêm lịch rỗng và ít câu hơn có thể đổi trần nếu can thiệp gây hại. Trên bộ này các cực tiểu theo b không tăng ở mỗi seed.
- Hỏi 1/2/3 còn 15/6/3 ô. Ba ô cuối đều ở 1309. Hỏi mọi bên ghi còn 0. Oracle chọn Q cho lớp cập nhật cụ thể C7 cũng còn 15/6/3. Không suy rằng mọi cách cập nhật đều bị chặn ở đây.
- Giữ h0 cho mọi chỗ không hỏi tạo nút thắt. Biết h* rồi thay toàn bộ h0 đạt 100% theo định nghĩa. Khoảng cách 3,20 điểm C4 tới oracle lịch chỉ là phần chọn lịch. Không đo giới hạn thông tin chung.
- Phản ví dụ có hai hàm cho y=0 khi x=0 nên cùng khớp sau agent đặt x=0. Khi bỏ agent, x=2. h0 luôn trả 0, h1 có nhánh x>0 trả 2x+3. h0 không có điều kiện để đảo. C3/C4 không thể đo ảnh hưởng nhánh này bằng predicate switching trên h0. Hai thế giới đồng xác suất cho cận dưới 0,5 ô lỗi kỳ vọng nếu không hỏi; hỏi đúng ghi xóa bất định đó. Đây là ví dụ lý thuyết nhỏ, không phải trần thực nghiệm.

Giữ replay, tác động lên đích chung và ràng buộc toàn nhật ký. Giữ C6 cho tìm nhân chứng. Bỏ giả định tần suất nhân chứng là niềm tin đúng và không mặc định cập nhật toàn cục, dừng hoặc tái neo sẽ cải thiện.

## 9. Sai mô hình và khả năng chuyển giao

### Chẩn đoán thăm dò 240 vết

Mỗi seed 1300–1311 giữ nguyên hàm thật của exec15.rules. Mỗi seed có 20 vết 30000–30019, cùng họ bộ sinh với DEV. Không đổi cơ chế theo thời gian. So tại prefix thật, không cho lỗi h0 từ bước trước lan vào phép so. Tất cả 240 khớp khi dùng luật thật, h0 cũ trượt 232, không exception. Không loại trừ mọi lỗi triển khai, nhưng không có dấu hiệu lỗi tái sử dụng hay shift được chủ động tạo. Các seed vết giống nhau giữa các cơ chế, không xem 240 là mẫu độc lập.

| Sai khác tại prefix thật | Số lần gọi | Số vết có ít nhất một |
|---|---:|---:|
| Khác tập trường ghi |861|196|
| Cùng trường, sai số |350|160|
| Cùng trường, sai nhãn chuỗi |11|9|
| repricer |654|177|
| shop |374|152|
| reorder |194|122|

Các dòng theo loại và theo bên ghi là hai cách phân rã cùng 1.222 lỗi. Không suy từ khác trường thành thiếu nhánh.

- 101 vết có lỗi shop ở số lượng chưa thấy trong vết nguồn. 9 có trạng thái đơn hàng chưa thấy. Đây là dấu hiệu thiếu bằng chứng, chưa chứng minh thiếu cấu trúc.
- Thay đúng một literal nguyên gốc >1 bằng số 1–100, giữ nguyên toàn bộ log nguồn và vết mới, giải thích trọn 13/232 vết. Tất cả liên quan ngưỡng. Ví dụ 1308 đổi qty ≥10 thành ≥9 khớp thêm 8 vết khi xét riêng từng cặp. Không suy 219 vết khác đều là lỗi cấu trúc vì phép thử hẹp.
- Can thiệp một trường số tại đầu vào sai bằng giá trị ở trạng thái đầu nguồn. 191 vết có nhân chứng luật thật đổi ghi nhưng h0 không đổi, 152 vết có chiều ngược. Có chồng lấp, không cộng số. Có thể do ngưỡng, nhánh, công thức hoặc biến đọc. Chưa tách riêng tỷ lệ nhân quả của từng dạng. Ví dụ 1309 h0 dùng cost+52 và điều kiện theo reorder_point cho giá, trong khi luật thật còn phụ thuộc margin và chiết khấu theo tồn kho. Phân tích luật thật chỉ dùng sau quyết định.
- Chạy stress trên 232 vết sai bằng cách đếm đầu dò ở prefix thật cả khi dự đoán không khớp, rồi chạy phản thực bình thường. Không phải quy trình C4 đã khóa. Gỡ không hỏi 44,59% (1.730/3.122 còn sai), S 57,20%, S sớm 57,05%, C3 60,23%, C4 58,59%. Có 244/1.730 ô lỗi không bị bất kỳ đầu dò C3 nào chạm tới. Chênh với DEV không phải tác động nhân quả thuần vì thay cả vết.
- Thêm vết 30000 vào bộ lọc các nhân chứng C6 đã sinh, chỉ seed 1304 còn 4 nghiệm. Thêm 30001 không còn nghiệm ở cả 12. Đây là cạn **kho mẫu**, không phải hết khả năng suy luận.

### Oracle biết họ luật

Dùng arch/tran.post trên nhật ký, xác suất khớp vết mới tính bằng tỷ số khối lượng các luật giải thích cả hai tập trên khối lượng giải thích tập cũ. 15 vết cuối mỗi seed chỉ để đánh giá. Khi thêm 0/1/2/5 vết đầu, xác suất trung bình 17,98/40,55/65,50/82,78%. h0 cố định đúng 6/180 trên cùng 15 vết cuối. Khác prior và ngữ pháp nên không quy toàn bộ chênh lệch cho một thành phần. Trên vết nguồn, 256 mẫu mỗi seed tìm được nhiều đáp án ở 8/5/3/1 cơ chế tương ứng, tổng 19/9/4/2 ô có bất đồng, cận dưới do lấy mẫu. Điều này chứng minh có mơ hồ thật ở một số ca và còn mất mát do biểu diễn.

### Kiểm tra đã khóa trên cơ chế mới, đặc quyền ngữ pháp

[Protocol](../research/round_04/codex_recovery/feasible/protocol_independent.md) và lock_independent.sha trước sinh. Seed 61000–61063, vết 71000–71063. Chương trình h0 rút từ họ luật đã biết, chỉ dựa trên nhật ký. Không dùng tham số thật làm h0. Dùng thêm 12 mẫu cùng họ làm đối chứng. 64/64 seed, không loại. Đây là phép chuyển bộ sinh h0, không phải xác nhận LLM. Sự cố trước khi có bản ghi đầu tiên do trình đọc AST không nhận f-string. Giữ bản khóa independent_locked.py, chỉ đổi cách định dạng id đơn nhập tương đương trong independent.py, kiểm 12 seed. Không sửa tiêu chí. Không dùng kết quả để chỉnh C6.

| Dữ liệu | Ô h0 sửa sai / sửa | Cơ chế có lỗi | Risk75 C6 | Không guard | S | 12 mẫu cùng họ |
|---|---:|---:|---:|---:|---:|---:|
| Một vết |46/919|20|2,55|3,15|2,51|0,00|
| Ba vết |15/920|9|0,58|1,63|1,30|0,11|

Chính một vết, C6 trừ S +0,03 [−1,59; 1,63], trừ không guard −0,61 [−2,26; 0,85]. Không đạt. Ba vết là phụ, thay h0 và ngẫu nhiên lấy mẫu, không đủ 20 ô sai. Không dùng kết quả phụ để cứu phép thử chính. Số 0 chỉ ở độ phủ 75% với dữ liệu và ngữ pháp này.

## 10. Vòng tiếp theo

Câu hỏi kế tiếp là học không gian hàm bên ghi dùng chung qua nhiều vết sao cho còn nghiệm khi thêm dữ liệu và dự đoán được phân phối câu trả lời ngoài vết. Cần kiểm cả khả năng bao phủ đáp án và báo động giả trước khi tối ưu tiếp cây quyết định. Không dùng lại 64 seed đã xem để tuyên bố xác nhận tiếp. Không đổi bài toán.

## Core Methodological Contribution

Đã chuyển từ đảo điều kiện cục bộ sang tổng hợp nhân chứng giao dịch khớp nhật ký, đo ảnh hưởng có hướng và giá trị kiểm tra trực tiếp bằng quỹ đạo ghép. Tách được rủi ro của việc ghép chương trình, của phân phối mô hình và của quyết định hậu kiểm. Kết quả chính là cơ chế tìm nhân chứng tăng độ bao phủ lỗi nhưng **không đủ** để cải thiện phục hồi. Chưa có đóng góp vượt baseline đã xác nhận. Các phép join, học cây điều kiện, Bayes risk và quy hoạch động là kỹ thuật kế thừa.

## Tái lập và giới hạn kiểm toán

Dùng Python 3.14.7, thư viện chuẩn, chạy tại thư mục này, không dùng -O. Chỉ thực thi mã từ cache DEV đã kiểm tra; bộ lọc AST không phải sandbox cho nguồn lạ. Mỗi script sinh JSONL ra stdout. Không ghi đè file hiện có. Các script sau dùng artifact đã lưu. Muốn tái lập toàn pipeline độc lập cần sao chép cây dự án sang vị trí làm việc riêng và lưu stdout theo tên bên dưới.

| Script | Artifact |
|---|---|
| oracle.py, diagnose.py, rootcause.py, info.py | oracle.jsonl, transfer.jsonl, roots.jsonl, info.jsonl |
| c5.py → c6.py → c7.py → c8.py → c9.py | c5.jsonl đến c9.jsonl |
| metrics.py | metrics.jsonl |
| independent.py | independent.jsonl |

```sh
python3 -B test_cycle.py -v
python3 -B summarize.py
python3 -B metrics.py show
python3 -B final_checks.py
python3 -B independent.py show
shasum -a 256 -c SHA256SUMS
```

Bảy kiểm thử gồm phủ literal so vét cạn 250 bài, phản ví dụ nhánh thiếu, đối chiếu 480 lịch với Graph, Bellman so vét cạn theo câu hỏi đầu và kiểm giá trị bằng chạy từng thế giới, rủi ro cập nhật trong kho, template số, kiểm khóa dữ liệu. final_checks.py còn đối chiếu 36 lịch C9 với replay cũ. Không có kiểm định độc lập bằng Claude. Không coi phần thời gian chạy là tái lập từng byte.
