# Codex · 28/12/2026 · Từ bất đồng giữa chương trình đến ảnh hưởng của từng lần ra quyết định

Báo cáo DEV độc lập, bổ sung cho [METHOD.md](../METHOD.md). C1–C4 là phiên bản trong thư mục này, không phải EXEC mới hay tên tiêu chí EXEC-23. Đã dừng sau chu kỳ có số liệu. **Chưa đạt tiêu chí cải thiện rõ.** Không dùng tập xác nhận EXEC-27, không đổi tiêu chí cũ. Mọi số gỡ khi hỏi ở đây dùng mô phỏng có quyền chạy bên ghi thật tại một số sự kiện.

## 1. Câu hỏi và phương pháp gốc

Trong Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics, có chọn được lần gọi nên kiểm tra từ h0 cố định, không yêu cầu LLM viết thêm đối thủ? STRATUS dùng rollback theo stack. Giữ mục tiêu của EXEC-17 là chạy lại bỏ ghi của agent, giữ sự phụ thuộc qua trạng thái của EXEC-23 và kiểm soát bất định của EXEC-26. So với ảnh chụp, các bên ghi khác vẫn chạy. Không hứa bảo toàn mọi thay đổi khi sai cơ chế.

## 2. Nguyên nhân gốc và kiểm toán TGTA

| Thành phần | Thực tế trong supporting/stratus/ghep |
|---|---|
| Prompt | doi.py S_DIV yêu cầu đa dạng, S_TGTA yêu cầu đổi cơ sở dữ liệu phục hồi cuối. Cùng h0 và yêu cầu hợp lý nghiệp vụ |
| Thông tin | TGTA thêm id, bên ghi, ghi h0 và ghi nhật ký hoặc same. Không cắt số cuộc gọi nhưng cắt 9 ghi mỗi phía |
| Phụ thuộc | quyetdinh.py Do gắn đầu dò điều kiện, min/max. muc so sánh nguyên hai bảng item, cat. Đây là phép chiếu theo schema, không phải truy vết từng trường đã đọc. TGTA dùng điều kiện đầu vào đổi, không gửi điểm chứng thực |
| Tìm kiếm | Một gói ba chương trình, tối đa một lượt sửa theo lỗi nhật ký hoặc trùng đích. Không tối ưu độ dài mô tả, không tìm đầy đủ |
| Biểu diễn | Các hàm Python cụ thể như DIV. Khác máy miền ký hiệu trong may.py. noi.py tích lũy bằng chứng nhiều vết nên không so trực tiếp |
| Bất đồng | doi.py kiểm chênh trạng thái cuối để yêu cầu sửa. chamdoi.py nhận cả bản khớp có r nhưng không khác h0. hoi.py so ghi ngay trên đầu vào h0 |
| Quyết định | Tỉ lệ đồng ý theo ô cho risk, chọn trước b id theo bất đồng, không lập lại kế hoạch. Khi thi hành, một truy vấn trước có thể thay đổi đầu vào truy vấn sau |
| Đặc quyền | exec8.data chỉ đưa s0, sự kiện và st. Không dùng rt để xếp hạng. hoi.SIM dùng bên ghi thật khi hỏi. Không dùng CHON, MENU, IND4/5 vì đặc quyền hoặc chọn theo nhãn |

DEV sau, trước/sau phản hồi, TGTA 32/36 → 36/36 đối thủ khớp và khác đích; DIV 11/36 → 11/36. Tổng token vào/ra chưa gồm h0 là 170.935/110.499 so với 103.498/60.785, tương ứng 16 và 13 lượt. Cờ trước sửa được lấy từ v0 nếu có. Chênh lệch chủ yếu có trước phản hồi. Không thể quy nó riêng cho câu lệnh, lượng thông tin hay thuật toán. Bỏ thay đổi prompt vẫn giữ replay, kiểm khớp, kiểm khác đích, phân tích trạng thái, đánh giá bất đồng và chọn lịch. Không có bảo đảm sinh được đối thủ chỉ bằng những bước đó.

**Thiết kế nhân tố sạch chưa chạy.** Cố định model, h0, seed, ngữ cảnh không có bảng TGTA, số chương trình, trần token và lượt sửa chỉ theo lỗi nhật ký. A dùng DIV và D (bất đồng). B chỉ đổi một câu yêu cầu đổi đích và vẫn dùng D. C giữ prompt A, dùng D rồi ảnh hưởng P. D đầy đủ dùng câu của B và chính sách C. Đo C−A, D−B, B−A và tương tác. Bảng thông tin và phản hồi khác đích là hai yếu tố riêng cần tách nếu kiểm toàn bộ TGTA. Không có cache B thuần. Ollama localhost không kết nối được. Không khởi chạy dịch vụ hay dùng API. A/C đã đo từ cache, bảng TGTA chỉ là đối chiếu gói.

## 3. Thay đổi kiến trúc

```mermaid
flowchart TD
 D[Nhật ký và h0 đã khớp] --> F[Đếm chứng thực trên vết thật]
 D --> R[Replay bỏ các ghi của agent]
 R --> I[Lần gọi có đầu vào đổi]
 I --> C1[C1 lịch chung trên kho mô hình]
 I --> C2[C2 ép một site toàn chương trình]
 I --> C3[C3 đảo một lần thực thi điều kiện]
 C2 --> K[Kiểm toàn bộ ghi factual]
 K --> C1
 C3 --> X[Chạy lại hậu tố qua h0]
 X --> W[Ô còn lệch ở đích cuối]
 W --> C4[C4 tối đa ảnh hưởng trong lịch có chứng thực tối ưu]
 F --> C4
 C4 --> Q[Đóng băng lịch]
 C1 --> Q
 Q --> S[Mô phỏng hỏi bên ghi và chấm]
 T[Luật thật] -.-> S
```

C1 và C2 là nhánh chẩn đoán. C4 chỉ cần h0 và nhật ký. Không chạy chuỗi cả bốn trong triển khai C4.

## 4. Cơ sở chuyển giao và khác biệt

- [Javdani et al., AISTATS 2014, Decision Region Determination](https://proceedings.mlr.press/v33/javdani14.pdf), mục 2–5. HEC cắt siêu cạnh giữa giả thuyết chưa có miền quyết định chung. Mục tiêu là chi phí test thích nghi để đi tới quyết định, có thí nghiệm MovieLens. Ở đây một truy vấn còn ghi vào trạng thái và đổi đáp án sau, nên không chuyển bảo đảm xấp xỉ.
- [Chua et al., NeurIPS 2018, PETS](https://proceedings.neurips.cc/paper/7725-deep-reinforcement-learning-in-a-handful-of-trials-using-probabilistic-dynamics-models.pdf), §5 và [MPC.py](https://github.com/kchua/handful-of-trials/blob/master/dmbrl/controllers/MPC.py#L242-L333). TS∞ giữ cùng mô hình xuyên quỹ đạo khác TS1, đánh giá trong các bài toán điều khiển. C1 ghép đích ẩn và quỹ đạo lai cùng mô hình, tối thiểu hóa Hamming cuối với lịch tĩnh. Không kế thừa giả định có ensemble hiệu chuẩn hay MPC thích nghi.
- [Zhang, Gupta và Gupta, ICSE 2006, Locating Faults Through Automated Predicate Switching](https://www.cs.purdue.edu/homes/xyzhang/spring07/Papers/icse06.pdf), mục tìm kiếm và thực nghiệm. Họ đảo từng lần thực thi điều kiện, tìm đầu ra đúng rồi định vị lỗi. Có lỗi tính toán dữ liệu không sửa được bằng đảo nhánh trong s-flex. C3–C4 không biết đầu ra đúng, đo độ nhạy cuối để phân bổ lượt hỏi. Không nhận tính mới cho predicate switching. Chưa đối chiếu mã gốc của HEC hay predicate switching.

## 5. Công thức, thuật toán và độ phức tạp

Ký hiệu H là khoảng cách số ô khác, kể cả tạo và xóa. R_h là đích do h sinh khi bỏ agent. R(h0,h,Q) dùng h tại các id trong Q và h0 tại các lần gọi khác. Cả hai dùng trạng thái đang tiến hóa. T sự kiện, m lần gọi hợp lệ, K đối thủ, B tối đa 3, L lần thực thi điều kiện đủ điều kiện, C chi phí một bước gồm sao chép. Bỏ qua hệ số của 20 phá hòa.

### C1 · Liệu giá trị từng câu hỏi có cộng được?

doichung.py đã có V(i) cho một lần hỏi. C1 chọn Q cực tiểu tổng H(R(h0,h,Q),R_h) qua h trong kho, trọng số bằng nhau. Nếu không có đối thủ thì mọi lịch hòa. Ghép sai bằng xoay vòng các đích. Giữ mô hình cố định suốt quỹ đạo. Hợp nhất trạng thái trùng theo biểu diễn JSON có thứ tự, memo cạnh theo thời gian, trạng thái, model. Không hợp nhất model chỉ vì cùng đích. Nếu h0 và h ghi x,y lần lượt là 0,0 và 1,1, sau đó z=x AND y rồi x,y bị xóa về 0, mỗi câu hỏi đơn lẻ có ích 0 nhưng cặp có ích 1. Không có tính giảm lợi ích biên nói chung.

### C2 · Liệu thiếu đối thủ do bộ sinh?

Ép từng If hoặc IfExp tĩnh thành True rồi False, lọc khớp toàn bộ ghi thật, giữ khi đổi đích, dùng C1. Mỗi site sửa toàn cục. Đảm bảo khớp trên D nếu chạy hợp lệ, không bảo đảm hợp lý ngoài D. Không sửa vòng lặp hay ý nghĩa phép toán. Khi không đủ đối thủ, lỗi của mô hình sinh không thể khắc phục bằng lập lịch một mình.

### C3 · Liệu can thiệp tại một lần thực thi định vị được ảnh hưởng?

Xét từng lần thực thi If/IfExp ở trạng thái phản thực có item hoặc cat khác factual. Đảo đúng lần đó, chạy tiếp h0. Đây là đầu dò độ nhạy cục bộ, không phải chương trình nghiệp vụ được chứng nhận. Gọi Δ_j là tập ô cuối khác h0 và n_j là số lần gọi thật từng đi qua cùng site với kết quả ban đầu. Trọng số w_ik = max của 1/(1+n_j) trên j ở lần gọi i làm lệch ô k, mặc định 0. Chọn Q tối đa tổng theo k của max w_ik trong Q. Phủ các tập cố định cho hàm đơn điệu dưới mô đun vì đóng góp biên mỗi ô là phần vượt max trước đó. Tính chất này chỉ thuộc đại lượng thay thế. Vét cạn ở đây. C3 có thể cộng các ô của những thế giới loại trừ nhau.

### C4 · Có nên để độ nhạy lấn át bằng chứng?

S_i là số lần chứng thực thấp nhất theo đầu dò gốc quyetdinh.py, gồm cả biểu thức Boolean và cực trị. Khác n_j chỉ xét If/IfExp. Giữ vector S đã sắp nhỏ nhất từ điển trong mọi lịch kích thước b. Trong các lịch này tối đa tổng P_i, với P_i = max_j |Δ_j|/(1+n_j) của một lần đảo hợp lệ. Nếu không có thì P_i=0, không hàm ý h0 đúng. Protocol v4 ghi số ô lớn nhất, chưa nêu rõ kế thừa trọng số C3. raw_check.py kiểm cả cách hiểu P_i = max_j |Δ_j|. Hai cách trùng mọi số lỗi trung bình theo seed và b trên DEV sau. Không suy ra trọng số có ích.

```text
C1  for Q in combinations(ids,b): simulate paired targets and hybrid states; minimize sum loss
C2  for site,bit: force bit everywhere; retain if factual matches and target changes; run C1
C3  for occurrence j: flip once; replay suffix; record surviving changed keys and support
    for Q: maximize sum over keys of strongest witness within Q
C4  reuse C3 witnesses; sort by (S ascending, P descending, common tie order); take first b
    freeze schedule; only evaluator may now invoke true writers
```

C1 vét cạn O(KTC Σ_{b=1..B} binom(m,b)) trước memo. Bộ nhớ phụ thuộc số trạng thái và cạnh đạt được. C2 thêm O(sTC) với s site. C3 tạo đầu dò O(LTC), rồi O(bd binom(m,b)) mỗi b với d số ô liên quan. C4 độc lập chỉ cần O(LTC + m log m), lưu điểm cực đại và trạng thái đang chạy. Script so sánh vẫn tính cả C3. Tối ưu C4 đúng cho mục tiêu ràng buộc vì chỉ nhóm đồng hạng tại biên b có thể đổi và tổng P tách theo i. Điều này không chứng minh tối ưu sai số thật. Giả định hàm bên ghi tất định, không có trạng thái ẩn, id sự kiện duy nhất, input đơn giản, một lỗi nhánh đại diện được sai lệch. Nếu h0 sai ở hằng số hay thiếu hẳn nhánh, đầu dò có thể mù.

## 6. Thực nghiệm

Đọc protocol_v1 đến protocol_v4 và protocol_checks trước khi diễn giải. DEV đã được xem qua nhiều vòng. 12 cơ chế 1300–1311, sau, cùng 151 ô hư hại, h0 còn 37. Gỡ = 100 × (1 − tổng lỗi trung bình b=1,2,3 / tổng hư hại). Bằng điểm dùng 20 hoán vị cùng seed. CI percentile 2.000 bootstrap ghép cặp seed 42 theo cơ chế, không đếm lần phá hòa, ô hay b là mẫu độc lập. Đích chính mỗi vòng yêu cầu các cận dưới dương. Không hiệu chỉnh cho lựa chọn nhiều phiên bản. Khoảng mang tính mô tả DEV.

| Vòng và kho | Phương pháp | Gỡ % | Hiệu điểm [95%] và quyết định |
|---|---|---:|---|
| C1 DIV | Bất đồng D / V đơn / lịch chung | 86,98 / 84,92 / 85,56 | Chung − D −1,41 [−3,35; 0,05], − V +0,64 [0; 1,76]. Trượt |
| C1 DIV | Đảo ghép đích | 76,30 | Ghép đúng +9,26 [1,76; 17,74], không phải thắng baseline mạnh |
| C1 IND / TGTA | Lịch chung | 84,37 / 87,28 | So V đơn 0 / −0,26 điểm |
| C2 h0 | Ép site + lịch chung | 81,90 | −6,66 [−14,38; 2,98] so với S. Trượt |
| C3 h0 | Phủ / top b / bỏ trọng số | 86,31 / 86,31 / 83,30 | Phủ − S −2,24 [−9,62; 5,77]. Trượt |
| C4 đối chứng | S / S ưu tiên sớm | 88,55 / 90,29 | Chọn sớm đã giải thích một phần hiệu |
| C4 h0 | P riêng / S rồi P | 88,30 / **91,50** | +2,95 [−0,59; 8,28] so với S, +1,21 [−0,78; 3,69] so với sớm. Trượt |
| C4 ablation | S rồi tổng ảnh hưởng từng ô | 91,61 | Hơn P 0,11 điểm từ 1310. Chưa chứng minh lợi ích nhân chứng đơn |
| Oracle lịch | Biết luật thật để chọn trước | 94,70 | Còn 15, 6, 3 ô theo b. Chỉ trên tập id hợp lệ |

Không hỏi, risk tại 75% trong 147 ô h0 sửa (25 ô sai) là 8,75% với S, 13,67% với C2, 8,48% với điểm ô C3. C4 không có điểm ô riêng. Không suy ra khả năng phục hồi không truy vấn từ số 91,50%.

## 7. So sánh cùng cache, thành công và thất bại

| Kho | D | D rồi P | D rồi S | S rồi D | S rồi D rồi P |
|---|---:|---:|---:|---:|---:|
| DIV | 86,98 | 88,96 | 90,28 | 90,94 | 91,06 |
| TGTA | 87,02 | 87,20 | 87,81 | 90,91 | 91,17 |

C−A trên DIV +1,99 [−0,51; 5,79]. Tương ứng trong gói TGTA +0,18 [−0,22; 0,90]. Điểm cho mọi policy được tính chung, cùng số câu hỏi và cache LLM, không có dữ liệu chứng minh lợi thế chi phí CPU so với chạy riêng S. Không lấy hiệu giữa hai kho làm hiệu riêng của prompt.

- C1 trên DIV, seed 1309, hỏi id 37 gỡ 4 ô thật nhưng cả ba thế giới ước lượng 0. Có bất đồng đầu ra cục bộ nhưng không dự đoán được hậu quả thật. C1 hơn V ở 1309 vì có tương tác, vẫn thua D. Tại 1302, id 38 gỡ 6 ô nhưng hỏi riêng 46, 61 hoặc 62 làm tăng 1 ô lỗi. Đây là chẩn đoán sau khi chốt lịch.
- C2 thử 178, khớp 40, đổi đích 7 trên ba cơ chế. Nghi trúng 6/37, có giá trị đúng ở 6, báo nhầm 2. Thắng S ở 1302, thua ở 6 cơ chế, hòa 5. Không đủ độ phủ.
- C3 có 2.405 phép lật, 841 không đổi ghi, 443 mất tác động ở đích, 63 lỗi thực thi đã đếm, 1.058 còn tác động. Ở 1309, id 40 và 41 có thể động tới 33 ô mỗi lần khi cộng các kịch bản, lấn át id 37. Tác động tiềm năng lớn không đồng nghĩa h0 dễ sai.
- C4 so với ưu tiên sớm, thắng 1305, 1307, 1310; thua 1309; hòa 8 gồm 4 h0 đã đúng (1301, 1303, 1308, 1311). 1305 còn [0,0,0] thay [2,2,0], 1309 còn [11,7,3] thay [9,7,3]. Tổng số ô còn sai của C4 theo b lần lượt là 20, 12 và 6,5. Không thắng sớm khi b=1 xét tổng.

## 8. Giữ, sửa, bỏ

Giữ h0, replay, kiểm toàn bộ nhật ký, lịch đóng trước và tính theo cơ chế. Giữ C1 làm phép chẩn đoán có ghép. Không dùng ép toàn cục C2 làm bộ sinh chính. Chuyển C3 thành đầu dò ảnh hưởng phụ thuộc bằng chứng trong C4. Trọng số và cách gộp chưa đủ bằng chứng để nhận đóng góp riêng.

## 9. Tổng quát và giới hạn

- Cùng 12 cơ chế nhưng dùng cả vết (ca), S 95,98%, sớm 98,23%, C4 98,23%. Không có lợi hơn sớm.
- Sáu tập con khác rỗng và khác toàn bộ ba ghi agent, giữ ghi còn lại bằng phép gán user. 72 trường hợp, một không có id hợp lệ, lấy tối đa b. Gộp theo cơ chế. S 88,68%, sớm 90,43%, C4 91,79%. So sớm +1,36 [−0,73; 3,88]. Đây là kiểm nhạy, các vết phụ thuộc mạnh.
- Vết 30000–30019 mỗi cơ chế, giữ h0 cũ. 232/240 không qua kiểm khớp. 8 còn lại chỉ từ 1302, 1303, 1308; tổng 134 ô ban đầu, 4 ô còn sai ở cả ba ngân sách với S, sớm và C4. Không diễn giải thành hiệu năng toàn tập hoặc xác nhận ngoài phân phối.
- Các lịch hỏi dùng simulator thật khi thực hiện. Phép lật cục bộ có thể tạo trạng thái không hợp lệ, dù chỉ dùng để xếp và không trực tiếp ghi vào hệ thật. Chưa xử lý vòng lặp phụ thuộc trạng thái, lỗi số học hoặc chứng minh bất biến. Thiếu đối chứng prompt thuần, dữ liệu độc lập và hạ tầng truy vấn thật.

## 10. Vòng phát triển tiếp theo

Câu hỏi còn mở là có suy ra ảnh hưởng **khả thi** khi cơ chế sai ở biểu thức tính hoặc thiếu nhánh hay không. Kiểm tra tác động sau khi giữ nguyên các ghi factual và đảm bảo cùng một thay đổi chương trình giải thích nhiều vết. Đối chứng phải gồm S ưu tiên sớm, S rồi DIV, C4 và ghép đích sai. Giữ giới hạn bằng chứng, không thay tiêu chí các vòng đã trượt.

## Core Methodological Contribution

Đã cài một cách đo ảnh hưởng lên đích phục hồi bằng can thiệp vào một lần thực thi quyết định rồi chạy lại hậu tố, tách khỏi việc sinh đối thủ bằng lời. Cơ chế chỉ có tín hiệu khi bị ràng buộc bởi bằng chứng. Chưa xác nhận vượt ưu tiên sớm, chưa cho thấy lợi ích riêng của gộp theo nhân chứng hoặc của TGTA, chưa xác lập novelty. Bằng chứng mạnh nhất hiện nay là phép tách giữa sai lệch của kho mô hình, độ nhạy của quyết định và lợi ích phục hồi thực.

## Tái lập

Python 3.14.7, thư viện chuẩn, chạy tại thư mục này. Không chạy với -O. Chỉ dùng cache DEV đã kiểm tra; bộ lọc AST và builtins giới hạn trong dev.py không phải sandbox cho mã bên ngoài. Không dùng sandbox-exec lồng vì môi trường không cho phép. Không tải trọng số, không gọi dịch vụ, không dùng GPU.

```sh
python3 -B test_replay.py -v
python3 -B reproduce.py
python3 -B report.py v1.jsonl
python3 -B summary.py v2.jsonl
python3 -B paired.py v3_sau.jsonl v3_ca.jsonl
python3 -B report.py v4_sau.jsonl
python3 -B checks.py checks.jsonl
shasum -a 256 -c SHA256SUMS
```

reproduce.py chạy mỗi phiên bản trong bộ nhớ và so từng byte với chín tệp đã lưu. replay.py và dev.py cho C1, mutate.py cho C2 (khóa DIV trong v2.jsonl chỉ là tên vị trí chứa kho ép nhánh), influence.py cho C3, witness.py cho C4, checks.py cho đối chiếu và mask, transfer.py cho vết mới. tests.txt ghi sáu phép kiểm, gồm 288 lịch so hàm replay gốc và vét cạn tối ưu ràng buộc. reproduce.txt là thời gian cả pipeline chấm và đối chứng, không phải latency từng phương pháp. Xem protocol trước khi dùng số liệu.
