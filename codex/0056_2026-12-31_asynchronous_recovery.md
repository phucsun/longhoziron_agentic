# #0056 · Phục hồi phản thực khi controller đọc trễ

**Kết luận**
- **Đọc trễ là thật và có làm sai quyết định phục hồi.** Trên cluster thật, 61/336 lần ghi (18%) dùng phiên bản cũ. Sau khi nguồn đã sửa và hệ thống đã lắng, 131/720 pod vẫn giữ giá trị sai.
- **Chờ lắng đủ cho controller điều hòa liên tục, không đủ cho giá trị "đọc một lần rồi giữ"** (gọi là *latch*, ví dụ biến môi trường của pod). Chờ lâu hơn không giúp gì.
- **Cách xử lý:** coi vị trí đọc là ẩn, chỉ hành động khi mọi vị trí khả dĩ cho cùng kết quả. Trên cluster: 0 pod sai còn lại, 0 lần khởi động lại thừa, cần đọc 170/720 pod. Trên mô phỏng: 0 quyết định sai trong 28.800, sửa được 68% giá trị cần sửa.
- **Mức đóng góp:** chắc ở mức phát hiện khoa học; có kết quả lý thuyết; phần thuật toán chưa đủ để gọi là đóng góp mới. Trên cluster, bài toán rút về một luật cửa sổ đơn giản; bộ giải đầy đủ mới chỉ chạy trên mô phỏng.

API $0. Namespace thử `async56` đã xóa sau khi lưu dữ liệu. Chưa commit. Thư mục: `K = research/round_04/codex_recovery/async56/`. Định lý và chứng minh đầy đủ: [THEORY.md](../research/round_04/codex_recovery/async56/THEORY.md).

## 1. Current method and remaining limitations
#0054 cho rằng mỗi lần ghi đọc trạng thái ngay trước nó. #0055 thấy giả định này chỉ khớp 56% lần ghi `Deployment.status`, nhưng mới suy từ công thức chứ chưa quan sát trực tiếp phiên bản được đọc.

## 2. Root-cause analysis
**Đo trực tiếp thay vì suy từ công thức.** Mỗi phiên bản nguồn mang một nhãn duy nhất, và writer chép nhãn đó. Nhãn được chép cho biết phiên bản đã đọc. [Protocol khóa trước](../research/round_04/codex_recovery/async56/PROTOCOL_LIVE.md), 3 seed mới, sáu dự đoán L1–L6 đều đạt.

| Nguyên nhân có thể | Kết quả kiểm |
|---|---|
| Đọc trạng thái cũ | **Có**: 61/336 lần ghi chép nhãn cũ, trễ 1–4 phiên bản, bản cũ đã bị thay trước đó tối đa 0,30 s |
| Điều hòa chưa xong | **Có, và tự hết**: sau khi lắng 96/96 trạng thái đúng công thức; trước đó 515/593 |
| Sai công thức (hợp đồng) | Không thấy dấu hiệu: công thức khớp 96/96 khi đã lắng |
| Log thiếu | **Có**: audit log chỉ ghi metadata của pod và ConfigMap; phải dùng luồng watch |
| Nhiều controller tương tác | Có mặt trong hệ thống; chưa tách riêng ảnh hưởng |
| Trạng thái khác tình cờ cho cùng đầu ra | Loại trừ ở phép đo có nhãn; vẫn là khả năng với số liệu #0055 |

"Đã lắng" = 3 giây không có phiên bản mới của object nào trong trial. Thời gian lắng: trung vị 2,63 s, p95 7,25 s.

**Nguyên nhân gốc:** mô hình cũ không có biến cho thời điểm đọc, và không phân biệt writer điều hòa liên tục với writer đọc một lần.

## 3. Proposed architectural improvement
- Mỗi lần ghi có **vị trí đọc ẩn riêng cho từng biến**, nằm trong một cửa sổ kiểm được (từ happens-before, CAS hoặc cận trễ).
- Tách bốn loại bất định: cơ chế (dùng chung), thời gian (riêng từng lần đọc), nguồn gốc của giá trị, ngoại sinh.
- Tách ba loại writer: điều hòa liên tục, latch, giá trị từ ngoài.
- Lịch phản thực **không** mặc định bằng lịch thật: controller điều hòa được phép ghi thêm hoặc bỏ ghi trong phản thực.

~~~mermaid
flowchart LR
 A[Log có thứ tự + cửa sổ đọc] --> B[Gộp vị trí đọc theo cặp giá trị thật / phản thực]
 B --> C{Mọi thế giới khả dĩ cho cùng giá trị?}
 C -->|có, bằng giá trị cũ| K[Giữ]
 C -->|có, khác giá trị cũ| R[Sửa]
 C -->|không| L{Đọc latch có phân biệt được?}
 L -->|có| M[Đọc rồi quyết]
 L -->|không| N[Từ chối]
~~~

## 4. Why the improvement should work
Không cần biết chính xác controller đọc phiên bản nào; chỉ cần mọi phiên bản khả dĩ dẫn tới cùng hành động. Pod có cửa sổ đọc không chạm giá trị sai thì chắc chắn giữ được, dù không biết nó đọc lúc nào.

## 5. Mathematical formulation and algorithm
`y_j = f_m(θ_m, s[ρ_j(r)](r) với mỗi biến r)`, `ρ_j(r)` ẩn trong cửa sổ. Phản thực dùng `s'` tại **cùng vị trí**, không phải cùng số phiên bản, vì phiên bản đó có thể chính là lần ghi bị bỏ. Thuật toán gộp vị trí thành lớp rồi hỏi SAT hai lần cho mỗi giá trị.

| Định lý | Nội dung | Phản ví dụ khi bỏ giả định |
|---|---|---|
| T8 | Đọc-ngay-trước hợp lệ khi cặp (giá trị thật, phản thực) không đổi trong cửa sổ | Log khớp hoàn toàn mà vẫn chứng nhận sai |
| T9 | Chờ là đủ khi mọi writer hạ nguồn điều hòa liên tục, tất định, không chu trình, đọc lại đủ mới | Latch; hai controller giữ bit của nhau; ngoại sinh phản ứng |
| T10 | Có hai lịch sử cùng log, cùng trạng thái mãi mãi, khác phản thực | Vì vậy không cách chờ nào phân biệt được |
| T10b | Một lần đọc latch là đủ khi không có hai khả năng cùng giá trị thật mà khác phản thực | Hàm gộp hai phiên bản vào một đầu ra |
| T11 | Hành động có thể xác định dù vị trí đọc không xác định; log không có race vẫn có thể có race phản thực | Dò race trên log vừa từ chối thừa vừa bỏ sót |
| T12 | Chỉ riêng vị trí đọc ẩn đã làm bài toán coNP-đầy đủ, dù mọi hàm đã biết | Biết vị trí đọc: thời gian tuyến tính |
| T13 | Số lớp không phụ thuộc độ dài trễ; nếu biết hàm, log có đủ ngoại sinh và không latch nào đi vào theo hai đường thì lan truyền cục bộ là chính xác | Hai đường: vẫn an toàn, có thể từ chối thừa |
| T14 | Đúng và đủ **đối với lớp lịch đã chọn** | Lịch thật nằm ngoài lớp thì mất bảo đảm |
| T15 | Sửa latch chỉ an toàn sau khi mọi lần ghi còn bay trong phần bị nhiễm (kể cả qua giá trị trung gian) đã xong hoặc bị chặn | CAS trên object đích không chặn dữ liệu cũ từ object khác |

Kiểm bằng máy: phép quy của T12 khớp 12.238/12.238 công thức ngẫu nhiên. T13c đúng tuyệt đối trên 174.388 ca dạng rừng; ngoài rừng có 29 ca cho tập rộng hơn mức cần. Lan truyền cục bộ không loại nhầm giá trị khả dĩ nào trong 191.391 ca.

## 6. Experimental evidence

### 6.1 Cluster thật (khóa trước, 180 trial, 720 pod)
Agent ghi sai một ConfigMap, sau đó nguồn được sửa. Câu hỏi: pod nào phải thay? Bảng gộp ba nhóm, mỗi nhóm 240 pod: chỉ agent ghi (61 pod sai), có thêm một lần ghi hợp lệ từ ngoài (70), agent ghi muộn 8 giây sau khi triển khai (0).

| Cách làm | Pod sai còn lại | Khởi động lại thừa | Lượt đọc pod cần |
|---|---:|---:|---:|
| Sửa nguồn rồi chờ lắng | 131 | 0 | 0 |
| Đọc-ngay-trước (#0054) | 62 | 75 | 0 |
| Trễ cố định 0,8 s (chọn ở seed phát triển) | 46 | 20 | 0 |
| Đọc lúc gán node | 30 | 1 | 0 |
| Khởi động lại tất cả | 0 | 589 | 0 |
| Đọc mọi pod | 0 | 0 | 720 |
| Cửa sổ, không đọc | 0 | 85 | 0 |
| **Cửa sổ, đọc khi chưa chắc** | **0** | **0** | **170** |

- Độ trễ cố định tốt nhất chọn sau khi biết kết quả là 1,0 s, vẫn 58 lỗi.
- Cả 720 giá trị đọc được đều nằm trong cửa sổ [gán node, Running].
- Chạy trực tuyến: thay 131 pod, sau đó 0/720 pod sai.
- **170 là số lượt chính sách cần, không phải số lượt mã thí nghiệm đã đọc.** Mã đọc cả 720 pod để chấm điểm; quyết định chỉ dùng 170. Thời gian tiết kiệm chưa đo.
- "Đọc mọi pod" cũng đúng hoàn toàn. Khi đọc rẻ, nó là lựa chọn đơn giản hơn.
- Nhóm agent ghi muộn 8 giây (60 trial): mọi cách đều 0 lỗi, trừ hai cách tốn chi phí thừa. Lợi thế chỉ có khi lần ghi sai trùng lúc pod khởi động.

### 6.2 Mô phỏng (khóa trước, 8 seed, 2.880 ca, 28.800 latch, chín điều kiện trong giả định)

| Cách làm | Ra quyết định | Quyết định sai | Sửa đúng / 901 cần sửa |
|---|---:|---:|---:|
| Chờ lắng | 100% | 901 | 0 |
| Từ chối mọi giá trị có thể nhiễm | 86,0% | 0 | 0 |
| Chạy lại mọi giá trị có thể nhiễm | 100% | 782 | 650 |
| #0054, đọc-ngay-trước | 63,6% | 49 | 424 |
| Trễ cố định 1 bước | 84,3% | 463 | 497 |
| Vị trí mới nhất khớp log | 82,6% | 555 | 508 |
| Vị trí ẩn, không chia sẻ cơ chế | 84,0% | 0 | 239 |
| Vị trí ẩn, lịch phản thực = lịch thật | 98,5% | 33 | 661 |
| **Đề xuất** | 90,8% | **0** | 611 |

- **Đọc-ngay-trước vừa từ chối nhiều hơn vừa sai.** Chạy lại sai vì nó lấy giá trị hiện tại, không phải giá trị lúc đó.
- **Coi lịch phản thực bằng lịch thật là không an toàn:** 33 lỗi, tất cả ở điều kiện có controller điều hòa.
- **Chia sẻ cơ chế** giữa các lần ghi nâng số sửa đúng từ 239 lên 611. Khi hàm đã biết trước thì phần này không thêm gì.
- **Từ chối thừa:** 0 so với tập thế giới của mô hình. So với hệ thật thì vẫn có thể thừa.
- 0 lỗi trong 2.880 ca cho cận trên 95% khoảng 0,10% số ca, và chỉ cho bộ sinh này.

**Khi giả định vỡ**, tính trên 320 ca mỗi loại:
- Trễ thật lớn hơn cận khai báo: đề xuất sai 3 quyết định.
- Latch chỉ chạy vì chính lần ghi sai: sai 32 quyết định trên 743. Thêm ngữ nghĩa kích hoạt thì về 0. Phần này được thêm sau khi thấy lỗi ở seed phát triển, rồi xác nhận trên seed mới.

**Đối chiếu độc lập.** Codex viết bộ vét cạn chỉ từ đặc tả, không xem mã của tôi: khớp 8.981/8.981 ca. Phép quy về #0054 khớp 143.434/143.434 ca.

### 6.3 Chi phí tính
- 160 latch: 20–64 ms. 640 latch: 192–479 ms, bộ nhớ đỉnh 155 MB. Vét cạn vượt giới hạn từ 160 latch.
- Cửa sổ 16: gộp lớp giảm mệnh đề từ 102–264 nghìn xuống 2–7 nghìn. Ở cửa sổ 64 không chạy bản không gộp, nên dự đoán S7 chỉ được kiểm tới cỡ 16.
- **Không nhanh hơn đường quy về #0054:** khi không có controller điều hòa, đường đó thường nhanh hơn (0,6–3,0 ms so với 1,0–8,5 ms).

## 7. Comparison with previous versions
| | #0054 | #0055 | #0056 |
|---|---|---|---|
| Thời điểm đọc | ngay trước | trễ, suy từ công thức | ẩn; quan sát trực tiếp bằng nhãn |
| Lịch phản thực | bằng lịch thật | chưa kiểm | controller điều hòa được đổi lịch |
| Bằng chứng | mô phỏng | log có sẵn | cluster thật và mô phỏng, khóa trước |

## 8. What has been retained, modified and removed
- **Giữ:** cơ chế dùng chung, tập thế giới khả dĩ, bộ giải SAT, kết quả #0053–#0055.
- **Sửa:** phép đọc; lịch phản thực; điều kiện an toàn khi ghi bản sửa (T15, theo Codex).
- **Bỏ:** trễ cố định, "chờ lâu hơn", và giữ nguyên số phiên bản trong phản thực.

### Khi nào chờ lắng là đủ
Khi mọi thứ phía sau đều điều hòa liên tục, phương pháp này **không hơn** "sửa nguồn rồi chờ". Chi phí chờ là vài giây. Phần không tự phục hồi là các giá trị đã chốt: biến môi trường của pod trong thí nghiệm này. Kubernetes cũng ghi rõ biến môi trường lấy từ ConfigMap [không tự cập nhật](https://kubernetes.io/docs/tutorials/configuration/updating-configuration-via-a-configmap).

### Core Methodological Contribution
- **Mức 1, phát hiện (có bằng chứng trên một cluster):** đọc trễ quan sát được trực tiếp; nó tự hết ở controller điều hòa và để lại hậu quả ở latch.
- **Mức 2, lý thuyết (có chứng minh; mới được Codex phản biện, chưa có người kiểm):** T11 và T12 là phần đáng giữ. T8, T9, T14 là áp dụng ý đã có. T12 dùng phép quy chuẩn.
- **Mức 3, thuật toán (chưa đạt):** có thuật toán đúng và chạy được, nhưng các bước là gộp trạng thái và SAT quen thuộc, và chưa được dùng trên bài toán thật cần tới nó.
- **Gần nhất:** [dò race dự đoán](https://fsl.cs.illinois.edu/publications/huang-meredith-rosu-2014-pldi.pdf) xét mọi lịch khả thi nhưng đã biết ai đọc gì; [Aire](https://dspace.mit.edu/handle/1721.1/91473) phục hồi bằng chạy lại; [Anvil](https://www.usenix.org/conference/osdi24/presentation/sun-xudong) chứng minh phần hội tụ; [Sieve](https://www.usenix.org/conference/osdi22/presentation/sun) tìm lỗi đọc cũ bằng kiểm thử. Tôi chưa thấy bài nào chứng nhận hành động phục hồi khi vị trí đọc ẩn, nhưng chưa rà đủ để nói là mới.
- **Tiến bộ khoa học hay engineering:** chủ yếu là formulation và phát hiện.

### Phản biện Codex (năm lượt hoàn tất: giải độc lập, viết oracle, phản biện lý thuyết, phản biện thí nghiệm, rà báo cáo; một lượt hết giờ, đã chia đôi và chạy lại)
| Phản biện | Xử lý |
|---|---|
| T15 thiếu: phải chờ cả lần ghi còn bay, và cả các lần ghi đọc giá trị trung gian bị nhiễm | Đúng, đã siết điều kiện hai lần; bản cuối chưa được rà lại |
| T11, T12 thiếu lượng từ và tiền đề log nhất quán; một số cộng nhầm | Đúng, đã sửa |
| 170 lượt đọc không phải số đã đọc thật | Đúng, đã ghi rõ; dữ liệu và quyết định không đổi |
| Trễ cố định bị khóa ở 1 | Đã thử mọi độ trễ, chọn tốt nhất sau khi biết kết quả: vẫn sai 48–57 ở ba điều kiện |
| "Chạy lại" dùng giá trị từ thế giới phản thực mô phỏng | Đúng; tức là giả sử các latch phía trên đã được sửa đúng, có lợi cho baseline. Nó vẫn sai 782 |
| T12, T13c thiếu giả định | Đã thêm: hàm cố định, ngoại sinh có đủ trong log |
| Nhãn "ReplicaSet mới nhất" không khớp mã | Mã chọn ReplicaSet có template khớp Deployment; đã sửa cách gọi ở đây, không sửa tệp khóa |

## 9. Remaining scientific challenges
- Một cluster, một loại latch, giá trị có nhãn duy nhất. Khi latch là hàm nhiều-về-một của nguồn (T10), chưa có bằng chứng thật.
- Cận Λ và δ do khai báo. Cửa sổ [gán node, Running] đúng 720/720 nhưng chưa được chứng minh cho mọi kubelet.
- Lịch của latch có thể đổi do tải hoặc hàng đợi; ngoài phạm vi.
- Chưa cài chặn lần ghi còn bay. Chưa nối vào runtime STRATUS.
- Tần suất agent ghi sai trùng lúc pod khởi động trong thực tế: chưa biết. Lịch thí nghiệm được chọn để hai việc này gần nhau.

## 10. Next concrete method-development iteration
**Câu hỏi:** có latch thật nào mà đọc lại không đủ để biết giá trị đúng (trường hợp T10) không? Nếu không có, "sửa nguồn, chờ, rồi đọc từng latch" là đủ, và bộ giải chỉ còn giá trị giảm lượt đọc.

1. Liệt kê các trường chỉ đặt một lần trong Kubernetes và operator phổ biến, phân loại theo T10b. Chỉ cần đọc mã nguồn và tài liệu.
2. Nếu có, khóa protocol cho một trường như vậy, so với "đọc mọi latch" và chạy lại.
3. Nếu không có, ghi nhận giới hạn và thu hẹp tuyên bố về việc chọn đọc ít latch nhất.

**Tái lập** (từ `K`): `sha256sum -c lock_live.sha256 lock_sim.sha256`; `analyze_live.py` trên `.pilot56/c56-*`; `exp56.py decide s56-0 40`; `test56.py t56-0 45 oracle`; `theory56.py h0 40`. `posthoc56.py` là hậu nghiệm.
