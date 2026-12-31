# #0054 · Deep Algorithmic Research for Counterfactual Agent Recovery

**Kết luận.** Unified #0053 trùng với quy tắc đơn giản vì mọi ca ở đó có đồ thị phụ thuộc là rừng, và trên rừng quy tắc cục bộ đã chính xác. Suy luận chung trên đồ thị có chu trình là đúng nhưng lợi ích nhỏ: thêm 0–0,8 điểm coverage khi tin hợp đồng, 0,3–4,9 điểm khi chịu một sai lệch. Phần có giá trị hơn nằm ở câu hỏi khác: **khi hợp đồng cơ chế có thể sai, phục hồi nào còn đáng tin?**

Câu trả lời, có chứng minh và đã thử trên mô phỏng: muốn chịu được dù chỉ một sai lệch chưa phát hiện, chỉ được giữ giá trị cũ, hoặc lặp lại một đầu ra đã có trong log nếu cơ chế tất định. Điều này đúng khi biết chắc cơ chế nào ghi cuối và sai lệch của nó còn nằm trong ngân sách. Tính lại từ công thức thì không chịu được. Khi thiếu bản ghi, một lần chạy thử cô lập cung cấp đúng bản ghi đó.

**Hai kết quả bất lợi cần biết ngay**
- Ở mức bảo đảm này, chạy thử theo đồ thị gần như không rẻ hơn **chạy lại có ghi nhớ**: 529 so với 565 lượt, và 3.844 so với 3.865.
- Solver không phải đóng góp. SAT có sẵn nhanh hơn ở 24/36 cấu hình.

| Đánh giá | Kết quả |
|---|---|
| Đóng góp thuật toán đủ cho A* | **Chưa.** Có lõi lý thuyết rõ, còn hẹp, chưa có bằng chứng ngoài mô phỏng |
| Một chu kỳ đầy đủ theo yêu cầu | **Xong**, gồm hai lần xác nhận khóa trước |
| Nối vào runtime STRATUS | **Chưa** |

API $0. Không đụng cluster, kernel, EXEC-27, ledger hay protocol #0053. Thư mục: `G = research/round_04/codex_recovery/graph54/`; dữ liệu thô `.pilot54/`.

**Từ dùng trong báo cáo**
- *Hợp đồng*: khai báo rằng cơ chế `m` (controller, script) thuộc một họ hàm hữu hạn và chỉ đọc các biến đã nêu.
- *Sai lệch chưa phát hiện*: cơ chế vi phạm hợp đồng mà log chưa cho thấy. `b` là số sai lệch loại này muốn chịu được.
- *Tiền lệ*: bản ghi "`m` nhận `x`, cho `y`" đã có trong log, với `m` tất định.
- *Tọa độ*: một biến cần quyết định; một ca có vài tọa độ. *Coverage*: tỷ lệ tọa độ được ghi thay vì từ chối.

---

## 1. Current method and remaining limitations

Unified #0053 phát lại log theo thứ tự trong từng thế giới phù hợp với hợp đồng, chỉ ghi khi mọi thế giới đồng thuận. Ba hạn chế khi bắt đầu vòng này:

1. Trùng hoàn toàn với `test_reading`, một quy tắc vài dòng.
2. Tin hợp đồng tuyệt đối. Trường hợp hợp đồng sai chưa từng được thử.
3. Tiêu chí đồng thuận **đã được công bố**: [Huang và cộng sự, 30/12/2026](https://arxiv.org/abs/2612.48887) giữ các phép toán khả dĩ của từng lần sửa, phát lại, và chỉ ghi khi mọi kết quả trùng nhau. Không còn được nhận tiêu chí này là mới.

## 2. Root-cause analysis: vì sao Unified bằng quy tắc đơn giản

| Giả thuyết | Kết luận | Bằng chứng |
|---|---|---|
| H1 · Benchmark quá đơn giản | Đúng một phần | Cả 10.528 ca #0053 có đồ thị còn lại là rừng |
| H2 · Kiến trúc dư thừa | Đúng phần lớn | Trên đồ thị có chu trình, suy luận chung thêm 0,0–0,8 điểm coverage ở `b=0`; ở ngân sách 1 thêm 0,3–4,0 điểm, cao nhất 4,9 ở nhóm đồ thị ngẫu nhiên |
| H3 · Chỉ tương đương dưới điều kiện cụ thể | **Đúng, chứng minh được** | T3: rừng, tính cả ràng buộc mơ hồ chung, thì cục bộ = chính xác |

Phản ví dụ khi có chu trình: `x` đổi 1→0; cùng một cơ chế ghi `p=x∧θ` và `q=x∧θ`; rồi `z=p⊕q`. Suy luận chung biết chắc `z=0`. Quy tắc cục bộ quên rằng `p` và `q` dùng chung `θ` nên phải từ chối.

**Giả định gốc bị thách thức** không phải "suy luận chưa đủ mạnh" mà là "hợp đồng luôn đúng". Khi một cơ chế có nhánh lạ, giao thức đồng thuận hoặc từ chối gần hết (coverage 15,7%), hoặc ghi sai.

## 3. Proposed architectural improvement

### 3.1 Phương pháp nền

| Parent | Ý tưởng và giả định | Hạn chế với bài toán này | Kế thừa | Phần đổi |
|---|---|---|---|---|
| [Huang và cộng sự 2026](https://arxiv.org/abs/2612.48887) | Giữ phép toán khả dĩ từng lần sửa, phát lại tập trạng thái, ghi khi đồng thuận. Giả định tập ứng viên bao phủ phép toán thật | Ứng viên độc lập từng lần sửa; tập trạng thái có thể bùng nổ (họ giới hạn 2.048); thiếu ứng viên thì ghi sai, chính họ nêu | Tiêu chí đồng thuận | Tham số dùng chung giữa các write; ngân sách cho hợp đồng sai |
| [RETRO, OSDI 2010](https://www.usenix.org/legacy/events/osdi10/tech/full_papers/Kim.pdf) | Chỉ chạy lại hành động có đầu vào đổi | Phải chạy lại được; không nói khi nào có thể tránh chạy | Chạy lại chọn lọc | Chỉ chạy khi chứng nhận thất bại; bản ghi trong log thay cho một lần chạy |
| Suy luận phản thực trên đồ thị: [Han–Chen–Darwiche, IJCAI 2023](https://arxiv.org/abs/2211.13447); [Zhang–Tian–Bareinboim, ICML 2022](https://proceedings.mlr.press/v162/zhang22ab.html); bucket elimination của Dechter | Độ phức tạp theo treewidth; mô hình ngoại sinh chưa biết bằng miền hữu hạn | Giả định cấu trúc đúng; không có khái niệm hợp đồng bị vi phạm | Khử biến, giới hạn theo treewidth | Phía factual được chiếu đi vì log ghi đủ; chi phí = số hợp đồng vi phạm |

Hai bài đầu và Han và cộng sự được đọc phần phương pháp từ bản gốc; các công trình agent khác (Lancet, EvoUndo, AgentRewind) chỉ đọc phần giả định.

### 3.2 Cơ chế

~~~mermaid
flowchart LR
 A[Log có thứ tự] --> B[Lọc tham số, phát hiện hợp đồng bị bác]
 B --> C[Bảng tiền lệ]
 C --> D[Lan truyền cận dưới chi phí, cắt hằng số]
 D --> F[Phần còn lại: khử biến hoặc SAT]
 F -->|một giá trị| G[Ghi]
 F -->|nhiều giá trị| H{Chạy thử được?}
 H -->|có| P[Chạy m trên x' ở nơi cô lập]
 P -->|thêm tiền lệ| C
 H -->|không| R[Từ chối]
~~~

Mỗi cơ chế có thêm một khả năng `⊥`: "là hàm bất kỳ, chỉ cần khớp log", với giá 1. Giá trị chỉ được ghi khi mọi giá trị khác cần nhiều hơn `b` vi phạm.

## 4. Why the improvement should work

- **Hợp đồng sai thành một phần của mô hình**, không còn nằm ngoài. Nếu số sai lệch chưa phát hiện không quá `b`, thế giới thật vẫn được xét nên không ghi sai.
- **Log bác bỏ hợp đồng của một cơ chế thì chỉ bỏ hợp đồng đó**, không từ chối cả ca.
- **Từ chối chỉ ra đúng bản ghi còn thiếu.** T5 nói bản ghi đó phải là đầu ra của `m` trên một đầu vào cụ thể, nên một lần chạy thử là đúng loại thông tin cần.

## 5. Mathematical formulation and algorithm

Định nghĩa, pseudocode và lý do chứng minh đầy đủ ở [METHOD.md](../research/round_04/METHOD.md). Tóm tắt:

| Kết quả | Nội dung | Điều kiện | Tính mới |
|---|---|---|---|
| T0 | Phía factual khử được theo từng write | Mọi giá trị factual đã ghi lại | Quan sát đơn giản |
| T1 | Không ghi sai; từ chối là bắt buộc khi tập thế giới chính xác | Log đủ, đọc đủ, sai lệch ≤ `b` | Theo định nghĩa |
| T2 | coNP-đầy đủ | Hàm cho bằng bảng hoặc mạch | Độ khó loại này đã biết |
| T3 | Rừng thì quy tắc cục bộ = chính xác | Tính cả ràng buộc mơ hồ | Min-sum trên cây; phần áp dụng là của ta |
| T4 | Cắt hằng số không đổi kết quả | Giữ ràng buộc mơ hồ | Kỹ thuật chuẩn |
| **T5** | **Với `b≥1` chỉ chứng nhận được giá trị cũ hoặc tiền lệ** | Writer cuối cố định trong mọi thế giới; `⊥` còn trong ngân sách; tiền lệ cần cơ chế tất định | **Của ta**; chứng minh ngắn |
| **T7** | **Chạy thử đủ để chứng nhận mọi thứ với mọi `b`; chỉ bỏ được lượt chạy mà hạ nguồn hấp thụ** | Quy rõ, tất định, chạy cô lập được | **Của ta**; chứng minh ngắn |

**Độ phức tạp.** Lượt xuôi `O(n·|Θ|·D^{r+1})`. Phần còn lại `O(|G|·q^{w+1})` với `q=max(D,|Θ|+1)` và `w` là bề rộng đồ thị đã cắt; xấu nhất vẫn hàm mũ.

T6 của bản nháp (tách biệt với phát lại tập trạng thái) đã bỏ khỏi danh sách kết quả vì là phân tách chuẩn.

## 6. Experimental evidence

Mô phỏng: miền 5 giá trị, 5 họ cơ chế, khoảng 25 write mỗi ca. Khóa mã và dự đoán trước, rồi mới rút 8 seed. Đơn vị là ca; các tọa độ trong một ca không độc lập. Kết quả chỉ mô tả generator này.

### 6.1 Hợp đồng đúng và sai

2.000 ca mỗi điều kiện. Mỗi ô: **% tọa độ được ghi / số tọa độ ghi sai**.

| Phương pháp | Hợp đồng đúng | Sai tham số | Nhánh lạ | Lịch sử cũ | 2 nhánh lạ | Đọc ẩn |
|---|---:|---:|---:|---:|---:|---:|
| Owner (giữ writer cuối) | 100 / 664 | 100 / 602 | 100 / 691 | 100 / 609 | 100 / 985 | 100 / 522 |
| Đồng thuận kiểu Huang | 86,1 / 0 | 28,1 / 5 | 15,7 / 12 | 34,6 / 2 | 1,8 / 6 | 16,6 / 3 |
| Quy tắc #0053 đã khóa | 85,9 / 0 | 28,0 / 5 | 15,7 / 12 | 34,6 / 2 | 1,8 / 6 | 16,6 / 3 |
| Suy luận chính xác, tin hợp đồng | 86,7 / 0 | 28,2 / 5 | 15,8 / 12 | 34,7 / 2 | 1,8 / 6 | 16,7 / 3 |
| Ours `b=0`, chỉ bỏ hợp đồng đã bị bác | 86,7 / 0 | 78,0 / 5 | 73,5 / 12 | 79,7 / 2 | 62,5 / 39 | 59,0 / 18 |
| Ours, tổng ngân sách 1 | 35,3 / 0 | 62,9 / 0 | 64,0 / 0 | 58,7 / 0 | 21,9 / 34 | 49,0 / 14 |
| Ours `b=1`, bảo đảm mạnh | 35,3 / 0 | 33,0 / 0 | 28,0 / 0 | 31,0 / 0 | 24,7 / 1 | 24,7 / 4 |

- **Lợi ích:** với một nhánh lạ, tổng ngân sách 1 ghi 64,0% và không sai; tin hợp đồng ghi 15,8% và sai 12. Chênh lệch dương ở cả 8 seed (35,6 đến 56,0 điểm).
- **Cái giá:** khi hợp đồng đúng, coverage rơi từ 86,7% xuống 35,3%.
- **0 ghi sai không phải 0 rủi ro:** 0/2.000 ca chỉ cho cận trên khoảng 0,15% ca (95%, coi các ca độc lập).
- **Đọc ẩn phá bảo đảm**, đúng dự đoán.

Cài Huang là bản của chúng tôi theo Eq. 6, thêm phần phát hiện hợp đồng bị bác; không phải mã của tác giả, và không có bước hỏi người dùng.

### 6.2 Log dài hơn thì phục hồi được nhiều hơn

Cùng 480 ca, thuật toán chỉ được xem `h` bản ghi cuối trong 1.000 bản ghi cũ; một cơ chế có nhánh lạ, mọi cơ chế tất định.

| h | Có tiền lệ | Bỏ bảng tiền lệ | Sửa đúng giá trị cần đổi (có / bỏ) |
|---:|---:|---:|---:|
| 0 | 69,5% | 61,1% | 104 / 72 trên 244 |
| 30 | 85,9% | 70,5% | 157 / 87 |
| 100 | 90,4% | 72,2% | 183 / 90 |
| 1.000 | 96,6% | 75,2% | 220 / 97 |

Không ghi sai ở cả hai cột. Kết quả này chỉ cho generator ở đây, với 5 giá trị mỗi biến nên đầu vào lặp lại nhiều. Miền lớn hơn thì lợi ích có thể mất.

### 6.3 Tinh chỉnh: chạy thử khi bị từ chối

Protocol thứ hai, khóa sau lần xác nhận đầu, seed mới, 800 ca mỗi điều kiện. Trên log quy rõ và tất định, mọi cách dưới đây đều hoàn tất 100% và không ghi sai. Số lượt chạy:

| Điều kiện | Chạy lại (RETRO) | Chạy lại có ghi nhớ | Ours `b=1` | Ours `b=0` |
|---|---:|---:|---:|---:|
| Hợp đồng đúng | 1.125 | 405 | 364 | 10 |
| Nhánh lạ | 1.431 | 565 | 529 | 113 |
| Nhánh lạ, 100 write | 1.648 | 566 | 387 | 37 |
| Fan-out/fan-in | 9.432 | 3.865 | 3.844 | 989 |

- **`b=1` gần như bằng chạy lại có ghi nhớ**, trừ log 100 write (ít hơn 32%). Kiểm bằng can thiệp: cả 83 lượt được bỏ qua trong 960 ca đều là write mà đổi đầu ra của nó không đổi kết quả cuối.
- **Tin hợp đồng cho tới khi bị bác (`b=0`) mới thật sự tiết kiệm**, 74–98% so với chạy lại có ghi nhớ, nhưng không còn bảo đảm trước sai lệch chưa phát hiện. Ở nhóm có cơ chế ngẫu nhiên, nó ghi sai 6 tọa độ trên 4/800 ca.
- **Bảng nhớ:** cả hai bên chỉ nhớ bản ghi trong log hiện tại. Cho cả hai dùng thêm phiên cũ thì kết luận không đổi (nhánh lạ 433 so với 459; fan 2.818 so với 2.837; hậu nghiệm, 700 ca).
- **Khi có cơ chế ngẫu nhiên và write mơ hồ**, ours `b=1` ghi 38,6–45,3%, chạy lại có ghi nhớ 15,5–21,7%. Một phần chênh lệch đến từ việc bản chạy lại dừng ở write mơ hồ.

### 6.4 Tính đúng và chi phí

- **Oracle độc lập** (không dùng mã của solver): 178.850 tọa độ, 0 ghi sai. Bản chính xác không từ chối thừa trên log quy rõ; log mơ hồ còn từ chối thừa 178 tọa độ.
- **Tương đương #0053:** 10.528/10.528 ca có exact = cục bộ = Unified không sensor.
- **Thời gian:** cắt giảm thời gian so với khử biến chuẩn ở đồ thị rộng hoặc sâu (depth 16: 1,2 so với 26,3 ms). Tính cả 36 cấu hình, ours nhanh hơn khử biến chuẩn ở 16 và nhanh hơn SAT thuần ở 12.
- **Bộ nhớ chưa đo trực tiếp**; chỉ có kích thước bảng lớn nhất trong dữ liệu thô.

### 6.5 Chấm dự đoán đã khóa

| Dự đoán | Kết quả |
|---|---|
| P1 Chính xác | Đạt. Lượt oracle thứ tám bị sót, chạy bù sau khi Codex nêu |
| P2 Rừng ⇒ khoảng cách 0 | **Không đạt theo câu chữ: 2/60.411 tọa độ lệch.** Cả hai có ràng buộc mơ hồ chung mà bộ phân loại "rừng" bỏ sót; bỏ ràng buộc đó thì khoảng cách mất. T3 vốn đã loại trường hợp này. Chạy lại **hậu nghiệm** với bộ phân loại đã sửa trên seed mới: 0/70.114 |
| P3 Không ghi sai trong ngân sách | Đạt |
| P4 Coverage và tiền lệ | Đạt |
| P5 Log dài | Đạt |
| P6 Đọc ẩn phá bảo đảm | Đạt (14 ghi sai) |
| P7 Cắt giảm thời gian | Đạt ở 9/10 cấu hình; width 32 với `k=1` cả hai đều tràn bảng nên không phân xử được |
| R1–R5 (tinh chỉnh) | Đạt cả năm |

## 7. Comparison with previous versions

| | #0053 | #0054 |
|---|---|---|
| Khi log bác hợp đồng | Từ chối cả ca | Chỉ bỏ hợp đồng đó |
| Sai lệch chưa phát hiện | Không bảo đảm | Bảo đảm tới `b` |
| Tham số dùng chung nhiều write | Theo từng ca, bằng liệt kê | Suy luận chính xác trên đồ thị |
| Khi từ chối | Đọc sensor `u` | Chạy thử một cơ chế |
| Bằng chứng | Kubernetes thật, 480 ca | **Chỉ mô phỏng** |

## 8. What has been retained, modified and removed

- **Giữ:** phát lại theo thứ tự, đồng thuận hoặc từ chối, Owner làm patch mặc định khi chứng nhận được, tầng runtime và guard #0053.
- **Đổi:** hợp đồng từ giả định thành thứ có giá; sensor thành chạy thử trong prototype.
- **Bỏ:** gộp tham số tương đương (đúng nhưng không nhanh hơn); T6; ý định coi solver là đóng góp.

**Phân tích thất bại**

| Thất bại | Nguyên nhân | Loại giới hạn | Sửa |
|---|---|---|---|
| Coverage 35,3% khi hợp đồng đúng | T5: thiếu bản ghi | Thông tin | Chạy thử, đã làm |
| `b=1` không rẻ hơn chạy lại có ghi nhớ | T7(ii) | Lý thuyết | Không sửa được bằng solver; phải định giá niềm tin theo bằng chứng |
| Cơ chế ngẫu nhiên vẫn bị từ chối | `u` không quan sát được | Thông tin | Ghi lại `u`, hoặc sensor như #0053 |
| Đọc ẩn | Biểu diễn thiếu biến | Biểu diễn | Bắt đọc ở tầng runtime |
| Suy luận chung ít tác dụng | Đa số phần còn lại là rừng | Cấu trúc dữ liệu | Giữ vì đúng và rẻ; không coi là đóng góp chính |

## 9. Remaining scientific challenges

1. T5 và T7 có chứng minh ngắn; reviewer có thể coi là hiển nhiên. Giá trị phải được chứng tỏ qua hệ quả trên hệ thống thật.
2. Chọn `b` hiện chỉ có 0 hoặc 1: một bên có thể ghi sai, một bên gần như phải chạy lại hết.
3. Chưa có dữ liệu về tần suất controller thật vi phạm hợp đồng hoặc lặp lại đầu vào.
4. Chạy thử giả định có nơi cô lập cho kết quả giống ngoài thật.

## 10. Next concrete method-development iteration

**Thay ngân sách đếm bằng giá theo bằng chứng.** Hiện mọi vi phạm có giá 1, dù hợp đồng đã qua 0 hay 500 lần có thể bị bác. Vòng tới định giá `⊥` của `m` theo số bản ghi *có khả năng* bác bỏ hợp đồng gần đầu vào `x'`, rồi chạy thử những write mà rủi ro trên mỗi lượt là lớn nhất.

- **Dự đoán bác bỏ được:** ở cùng tỷ lệ ghi sai, cách này cần ít lượt chạy hơn mọi điểm trộn giữa `b=0` và chạy lại có ghi nhớ. Không đạt thì bỏ ý này.
- **Baseline khóa trước:** chạy lại có ghi nhớ; `b=0`; chạy thử ngẫu nhiên cùng ngân sách.
- **Song song, không tốn API:** đo trên audit log Kubernetes sẵn có xem đầu vào lặp lại bao nhiêu. Nếu hiếm, lợi thế ở mục 6.2 không chuyển sang thực tế.

---

## Core Methodological Contribution

- **Học được gì:** dưới hợp đồng có thể sai, giới hạn của phục hồi nằm ở *bản ghi nào đã có*, không ở sức mạnh suy luận.
- **Hạn chế kiến trúc:** mọi phương pháp đồng thuận trước đó, gồm cả của ta, coi tập ứng viên là đầy đủ.
- **Cơ chế:** ngân sách vi phạm hợp đồng, chứng nhận bằng tiền lệ, chạy thử khi chứng nhận thất bại.
- **Khác công trình gần nhất:** Huang và cộng sự không có tham số dùng chung và nêu thiếu ứng viên là giới hạn; RETRO luôn chạy lại khi đầu vào đổi.
- **Tiến bộ khoa học hay engineering:** khoa học, nhưng ở mức một lõi hẹp, chưa đủ thành bài A*.

## Trả lời 10 câu hỏi

1. **Đóng góp kỹ thuật mới?** T5, T7 và thuật toán chứng nhận theo ngân sách vi phạm dựa trên chúng.
2. **Giải quyết hạn chế nào?** Phục hồi đồng thuận ghi sai hoặc từ chối cả ca khi hợp đồng sai.
3. **Vì sao kỳ vọng hoạt động?** Thế giới thật vẫn nằm trong tập xét khi có không quá `b` sai lệch chưa phát hiện.
4. **Điều kiện đúng?** Log đủ write, khai báo đủ biến đọc, tính tất định khai báo đúng, sai lệch ≤ `b`; chạy thử phải trung thực.
5. **Khi nào có lợi thế?** Một cơ chế có hành vi lạ; log dài và đầu vào lặp lại; có write mơ hồ hoặc ngẫu nhiên xen kẽ.
6. **Khi nào không?** Hợp đồng đúng (mất khoảng 51 điểm coverage nếu không chạy thử); mọi thứ đều chạy lại được (chạy lại có ghi nhớ là đủ); đồ thị rừng (quy tắc cục bộ là đủ).
7. **Phần kế thừa?** Đồng thuận (Huang), chạy lại chọn lọc (RETRO), khử biến và SAT, mô hình ngoại sinh hữu hạn.
8. **Phần của chúng ta?** Ngân sách vi phạm trên tham số dùng chung, tiền lệ làm chứng nhận, T5, T7, điều kiện tương đương áp cho #0053.
9. **Bảo vệ được trước reviewer A*?** T3 cho #0053, T5, T7 với đủ điều kiện, và số liệu mô phỏng có khóa trước. **Không** bảo vệ được: solver nhanh hơn, lợi thế trên hệ thống thật, rẻ hơn chạy lại ở `b=1`, tiêu chí đồng thuận là mới.
10. **Cải tiến tiếp phần nào?** Cách định giá niềm tin vào hợp đồng (mục 10).

## Phản biện Codex

Bốn lượt Codex hoàn tất: giải độc lập, phản biện định lý trước khi khóa, kiểm toán kết quả, và rà báo cáo này. Bản ghi: `G/codex/turn1–4.md`.

- **Lượt 1** tự đi tới cùng kết luận độ khó và cùng phản ví dụ tham số dùng chung, và cảnh báo khử biến là kỹ thuật cũ.
- **Lượt 2** tìm ra T1, T5 phát biểu quá rộng. Đã sửa: T5 cần writer cố định; tính chặt của T1 cần tập thế giới chính xác. Lỗi ngân sách mà Codex nêu là khác định nghĩa (`k` đếm tổng, `b` đếm phần chưa phát hiện); hai định nghĩa nay ghi rõ.
- **Lượt 3** chấp nhận T5, T7 có điều kiện, xác nhận P2 không đạt theo câu chữ, và nêu lượt oracle thiếu cùng câu hỏi về bảng nhớ của baseline. Đã chạy bù cả hai. Codex báo không thấy dữ liệu thô nên **chưa tự tính lại từ dữ liệu thô**, chỉ từ bản tổng hợp.
- **Lượt 4** tính lại từ dữ liệu thô, các bảng 6.1 và 6.3 khớp. Tìm ra một số sai phạm vi (lợi ích của suy luận chung ở ngân sách 1 lớn hơn con số tôi ghi) và hai câu nói quá; đã sửa cả ba.

## Kiểm lại

```bash
cd research/round_04/codex_recovery/graph54
sha256sum -c lock.sha256 lock_active.sha256
python -B show54.py ../../../../.pilot54/misspec.*.jsonl     # bảng 6.1
python -B showa.py ../../../../.pilot54/active.*.jsonl       # bảng 6.3
```
Cần numpy, python-sat. Bản tổng hợp đã lưu: `misspec.txt`, `horizon.txt`, `acyclic.txt`, `scale.txt`, `oracle.txt`, `reg53.txt`, `test54.txt`, `active.txt`, `post/`.
