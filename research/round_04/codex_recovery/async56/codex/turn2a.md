## Lỗi theo mức ảnh hưởng

1. **T15 — điều kiện sửa latch chưa đủ để bảo đảm an toàn** (`THEORY.md:71`). CAS trên object đích không chặn writer còn mang dữ liệu stale từ object nguồn. Tái hiện: reader đọc `x=bad`; recovery sửa `x=good`, rồi CAS sửa `y`; sau đó reader đọc resourceVersion mới của `y` và ghi kết quả tính từ `x=bad` bằng CAS thành công. Cần drain hoặc fence cả lần ghi đang bay, hoặc buộc writer xác thực epoch/version của nguồn khi commit. “Đọc đã kết thúc” không đủ nếu phần ghi còn pending.

2. **T13c — giả định độc lập cần nói rõ hơn** (`THEORY.md:66–67`). Trong oracle đóng, log ngoại sinh đầy đủ và các lựa chọn thời điểm độc lập, mệnh đề có vẻ đúng. Nhưng phần mô hình nói ngoại sinh không quan sát được là `⊥` (`THEORY.md:16`): nếu `u∈{0,1}` là cùng một latent dùng chung và latch đọc `x` hai lần qua XOR, kết quả thật luôn `u XOR u = 0`; lan truyền hai tập `{0,1}` độc lập có thể cho thêm `1`. Sửa bằng cách giới hạn định lý vào trace ngoại sinh đầy đủ như `SPEC_ORACLE.md:7–13`, hoặc giữ biến latent dùng chung trong biểu diễn và lan truyền quan hệ thay vì tích Descartes.

3. **T12 — phát biểu độ phức tạp thiếu điều kiện mã hóa** (`THEORY.md:62–64`). Phép quy từ UNSAT có vẻ hợp lệ trong gadget đã nêu, nhưng “linear khi biết vị trí đọc” chỉ rõ nếu `θ` đã cố định/biết, miền giá trị và hàm có biểu diễn tường minh với phép tính đa thức. Nếu `θ` chỉ có tập ứng viên dùng chung qua nhiều write, câu “mọi `f` đã biết” chưa quyết định nó có biết `θ` hay không; T13d còn cho thấy việc duyệt `θ` là một chiều riêng. Hãy ghi rõ mô hình đầu vào và thêm “`θ` cố định” cho kết quả tuyến tính. Chưa thấy phản ví dụ bác bỏ hardness reduction.

## Rà từng định lý

- **T8** (`:43–45`): đúng dưới cửa sổ của SPEC, vì `j−1` nằm trong cửa sổ; không thấy lỗi định lý.
- **T9** (`:47–50`): quy nạp hợp lệ với DAG, ngoại sinh hữu hạn, nguồn được phục hồi đúng, và fair resync như giả định. Điều kiện khá mạnh, nên hệ quả “chờ là đủ” chỉ áp dụng đúng lớp này.
- **T10** (`:52–53`): phản ví dụ không định danh hợp lý.
- **T10b** (`:55–56`): đúng nếu `c,c′` chỉ là các tuple *khả thi* còn lại sau toàn bộ bằng chứng, cùng kết quả đọc `y`, và phép đọc latch chính xác. Nên ghi rõ tập khả thi đó; hiện ký hiệu dễ bị hiểu là mọi tuple trong miền.
- **T11** (`:58–60`): đúng theo điều kiện đã viết; phân biệt race factual với bất định phản thực là hệ quả hữu ích.
- **T13a,b** (`:66–67`): quotient theo cặp `(giá trị factual, nút phản thực)` có vẻ chính xác; reduction về #0054 là kế thừa, không phải đóng góp mới.
- **T13d** (`:66`): đúng nếu mỗi tổ hợp `θ` được kiểm nhất quán toàn cục, rồi hợp các tập kết quả.
- **T14** (`:69`): đúng như tính chất của chứng nhận SAT nếu encoding biểu diễn chính xác toàn bộ lớp lịch. An toàn chỉ tương đối với lớp lịch đã khai báo.
- **T15**: xem lỗi ưu tiên cao ở trên; phần mô tả CAS cùng object là đúng với điều kiện writer CAS từ version cũ của chính object đó.

## Lịch phản thực và bằng chứng

Giữ vị trí đọc là giả định hợp lý cho phép thử có kiểm soát nếu thời điểm đọc là nhiễu ngoại sinh chung, còn can thiệp chỉ bỏ write. Nó không phải quy luật hệ thống: tải, hàng đợi hoặc trigger có thể đổi lịch, và THEORY đã loại một số trường hợp này (`:20–23`).

Lớp robust bao asim **trong giới hạn**: `asim.py:27–45` dùng cùng delay ở hai thế giới; delay nguồn bị chặn bởi `delta`, còn tick level có khoảng cách tối đa `Lam`. Solver robust nới các lựa chọn đọc nên bao lịch này khi các cận đúng. Nó không bao trigger đổi việc latch có fire hay không trừ khi bật ngữ nghĩa trigger; `PROTOCOL_SIM.md:11,16` cũng nêu đây là ca ngoài giả định. Khi `true_delta > delta`, bảo đảm không còn.

Pilot live xác nhận giá trị đọc nằm trong cửa sổ binding–Running trong dữ liệu tóm tắt (`live.txt:6,33`), nhưng không nhận dạng lịch phản thực: chỉ quan sát một thế giới. Ngoài ra, `live56.py:66–79` đọc log mọi pod trước quyết định, nên số “pod reads” được tính cho `window_then_look` chưa chứng minh số lần đọc thực tế ít hơn đọc mọi pod. Tôi chỉ đọc phần tóm tắt, chưa mở dữ liệu thô trong `.pilot56/` hay tái kiểm các seed.

## Tính mới và đánh giá đóng góp

T8/T14 chủ yếu là bổ đề thay biến và soundness của chứng nhận; T9 gần với eventual stable reconciliation của Anvil; T13a gần quotient/state abstraction và T13b là quy về #0054. Dùng SAT trên các lịch khả thi cũng có tiền lệ gần trong predictive race detection của Huang, Meredith và Rosu, dù họ kiểm race chứ không tính giá trị phản thực sau intervention. Kiểm tra consistency của lịch sử trong Biswas–Enea và Elle cũng là liên quan, nhưng không trực tiếp giải bài toán này. [Anvil, OSDI 2024](https://www.usenix.org/system/files/osdi24-sun-xudong.pdf), [Huang et al., PLDI 2014](https://fsl.cs.illinois.edu/publications/huang-meredith-rosu-2014-pldi.pdf), [Biswas–Enea, OOPSLA 2019](https://www.lix.polytechnique.fr/~cenea/papers/oopsla19.pdf), [Elle, PVLDB 2021](https://www.vldb.org/pvldb/vol14/p268-alvaro.pdf).

Điểm có tiềm năng riêng là T12: hardness của tính duy nhất đầu ra phản thực dưới vị trí đọc ẩn. Nhưng hiện chứng minh dùng gadget SAT→UNSAT chuẩn; chưa đủ để nhận đây là đóng góp phương pháp mới. T10b là tiêu chuẩn tiền ảnh/quan sát đủ dùng; T11 là phân biệt đúng nhưng chưa thành cơ chế mới.

### Core Methodological Contribution

Có một formulation SAT kiểm định duy nhất đầu ra dưới lịch đọc ẩn và một hardness result có khả năng đóng góp lý thuyết. Chưa có phần học; `θ`, cửa sổ và cơ chế được khai báo. Lõi còn tồn tại ngoài Kubernetes về mặt toán, nhưng bằng chứng chuyển miền chưa có. Baseline đọc mọi latch mạnh về độ đúng nhưng tốn đọc; chưa chứng minh lợi thế tổng thể về chi phí/rủi ro. Hiện tiến bộ chủ yếu là formulation và kiểm chứng có điều kiện, novelty chưa được xác lập.

### ICML-Level Scientific Contribution Assessment

1. Bài toán tổng quát: recovery phản thực từ log bất toàn khi nhiều writer đồng thời can thiệp.
2. Giới hạn nguyên lý: mất thông tin read-from tại latch.
3. Đóng góp hiện có: mô hình tập thế giới khả thi và chứng nhận duy nhất bằng SAT.
4. Học: không có; cơ chế, cận thời gian và quan sát đều khai báo.
5. Bỏ Kubernetes: định lý còn, bằng chứng thực nghiệm tổng quát chưa có.
6. Generalization: simulator và một cluster trong tóm tắt; chưa kiểm raw.
7. Baseline mạnh: đọc mọi latch đạt nhãn đúng nhưng tốn quan sát.
8. Chống nhận xét “engineering”: hardness result có thể hỗ trợ, nhưng chưa chứng minh novelty ngoài phép quy chuẩn.
9. Phản biện chưa giải: lịch phản thực, ngoại sinh ẩn, writer còn bay sau CAS.
10. Tuyên bố được hỗ trợ: soundness có điều kiện theo lớp lịch; chưa hỗ trợ tuyên bố phổ quát hay ưu thế phương pháp.

Không chạy mô phỏng, không sửa file và không ghi nhật ký vì lượt này yêu cầu chỉ đọc.
