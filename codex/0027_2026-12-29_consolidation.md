# #0027 · Robust and Transferable Counterfactual Recovery

29/12/2026 ICT · [Thuật toán và chứng minh](../research/round_04/METHOD.md) · [Tái lập và archive](../research/round_04/codex_recovery/consolidate27/README.md) · [36 ca drift](../research/round_04/codex_recovery/consolidate27/drift.csv) · [Native metrics](../research/round_04/codex_recovery/consolidate27/native.csv)

**Kết luận chiến lược.** Giữ ba đóng góp theo thứ tự formulation, transferable mechanism representation và uncertainty-aware recovery planning. Có bằng chứng rằng thông tin liên kết giúp phục hồi. Chưa có bằng chứng thuật toán đồ thị vượt cách giải độc lập có cùng thông tin. Trên admission thật, Direct dùng lại trạng thái đồng bộ đạt 16/16, bằng Plan27 và ít hơn hai lượt gửi lại. Không nên lấy độ phức tạp của solver làm trọng tâm paper.

## 1. Current method and remaining limitations

Đọc [model.py #0026](../research/round_04/codex_recovery/transfer26/model.py) cho thấy newfreq, newuniform, newall và ours đều lấy các cặp từ cùng constraints và pairs. newfreq và ours ở ngân sách hai còn đi cùng quy tắc simple. Đây là **solver ablation**. Key cũng dùng phép chiếu nhưng giới hạn hàng. Path dùng riêng các đẳng thức. Nhánh prob là replay của MAP với support được chuyển giao. Tác dụng của thông tin phải đo ở cùng ngân sách.

### Kiểm toán privileged information trước phát triển

Bảng dùng 96 ca thuộc lớp #0026 ở cùng quyền đọc tối đa, tổng 180 GET trên dữ liệu đã mở. Mỗi can thiệp thay một đầu vào so với 54 chứng nhận đúng, trừ khi ghi khác. Kết quả là số ca đúng có thể chứng nhận bằng phép ghi tuyệt đối. Tất cả tập đích trong các ablation giữ giá trị thật. Đây là exploratory, không sửa xác nhận.

|Đầu vào|Khai báo hoặc harness cung cấp|Khả năng thu thực tế|Thực sự học được|Can thiệp và đối chứng|
|---|---|---|---|---|
|Mechanism identity|Writer chọn profile, API cấp UID p. Chính sách không thấy bảng|UID có thật, ngữ nghĩa bất biến phụ thuộc interpreter|Không học identity|Tách p từng hàng còn 2. Vét cạn dùng cùng khóa|
|Component provenance|Interpreter truyền p,b của từng lần đọc|Có thể ghi trace liên kết, UID đơn lẻ chưa đủ|Không học provenance|Tách b từng hàng còn 9. Tách mọi nguồn còn 1|
|Dependency structure|Biết trước quan hệ giữa p,x,b,d,y và total|Cần code, trace hoặc can thiệp để suy ra|Không học DAG|Bảng chung không tách thành phần còn 38. Không có ablation DAG thuần|
|Transfer relationships|Quy tắc dùng lại cùng tọa độ khi trùng UID và input|Cần xác nhận mọi phụ thuộc có thể đổi|Suy cận qua liên kết đã cho|Chỉ dùng đúng cặp p,b còn 39. Path đạt 45|
|Historical grouping|Harness đưa 12 lần thực thi, khóa xác định nhóm|Cần nhật ký đủ bao phủ|Không học phân nhóm|Bỏ nhóm lịch sử còn 1. Cùng tập hàng có thể dùng enumeration|
|Exogenous variables|Tải cũ đo chính xác, tải hiện tại qua quyền sensor. Quy tắc lặp theo thời gian cho sẵn|Telemetry có thể thiếu, trễ hoặc sai|Suy tập tải hiện tại, không học luật tải|Ẩn tải cũ, cho nó dao động 0..3 còn 15|
|Additive structure|Hàm cộng, dấu và phép áp trần do thiết kế|Chỉ dùng khi kiểm chứng được cơ chế|Không học cấu trúc cộng|Bảng joint không dùng phân rã còn 38. Đây cũng làm mất liên kết chéo|
|Parameter domain|Bảng 0..4, offset 0..2, tải 0..3 cho sẵn|Cần schema hoặc bounds có căn cứ|Suy giá trị còn phù hợp trong miền|Nới hai miền thành −12..12, giữ tổng không âm còn 52. Không phải bỏ mọi cận|
|Hidden state bounds|Harness cấp e theo nhóm, kể cả e=1 báo hiệu hàng có nhiễu|Cần hợp đồng đo lường. Không mặc nhiên quan sát được|Không học e|Bỏ cận trên chặt cho hàng bất định, giữ dấu và miền còn 47. Bỏ hẳn hàng đó còn 46|
|Recovery action space|Biết ranh giới giao dịch và cho phép ghi x,y,total nguyên tử|Cần quyền và tính đảo được. Không ghi status tùy ý trên hệ thật|Không học action space|Giữ tiêu chuẩn nhận dạng cũ, chỉ cho sửa x còn 24 ca vừa đủ bằng chứng vừa khả thi. Owner đúng trạng thái 50 nhưng sai 46|

Không có trường nào trong bảng cho phép tuyên bố học được nguồn thật từ chính lịch sử. Phần được ước lượng là cận hiệu ứng từ các lần thực thi và tần suất tương thích. Dữ liệu #0026 được tạo bởi writer do nhóm điều khiển, Kubernetes cấp UID và thực thi lưu trữ. Không truyền twin, seed, tên nhóm hay bảng đáp ứng vào solve. Cách ly bằng giao diện Python, không có bảo đảm RBAC. Nếu được đọc hai ConfigMap gốc thì có thể tính trực tiếp đáp ứng, nên phải khai báo hạn chế quan sát này.

## 2. Root-cause analysis

[CSV 36 ca](../research/round_04/codex_recovery/consolidate27/drift.csv) ghi từng ID, số hàng theo từng thành phần, số hàng ở reference, tập đích khả thi và số đích sau từng can thiệp. full_gets là số đích còn lại khi đủ phép đo.

|Nhóm|ID|Nhận dạng|Dữ kiện quyết định|
|---|---|---:|---|
|Structural|24–35|0/12|Không có hàng nào của profile hiện hành. Lịch sử offset thu hẹp tập đích ở 3 ca, vẫn còn 2–5 giá trị|
|Parameter|36–47|5/12|Không có hàng nào của offset hiện hành. Các ca 37,39,40,41,47 giải được. Ca 36,38,42,44 thiếu hàng reference, 43,45,46 có hàng nhưng không đủ tương phản|
|Unseen|48–59|1/12|Không có hàng profile hiện hành. Ca 59 chỉ nhờ bão hòa. Lịch sử thu hẹp tập đích ở 8 ca|

Structural và unseen cùng thiếu profile, khác họ bảng. Không nên coi chúng là hai loại mất thông tin độc lập. Mọi đích thật thuộc lớp và phép ghi tương ứng khả thi. Các trường hợp từ chối vẫn có nhiều đích khi đọc hết. Không có bằng chứng solver quá bảo thủ trong lớp bảng cho trước. Miền bảng tự do không cho phép suy từ x sang 1 bằng một quy luật hình dạng chưa được kiểm chứng.

**Can thiệp chỉ dành cho evaluator.** Bổ sung hai hàng có cùng profile hiện tại ở 1 và x tại một offset phụ chung, hoặc biết trực tiếp đáp ứng ở reference hiện hành, đều nâng 6/36 lên 36/36. Với raw hiện tại, chỉ cần min(5,raw+P(1)−P(x)). Đó là phép đo có đặc quyền lấy từ bảng lưu trong trace, chưa phải khả năng agent tự thu được. Bỏ ràng buộc nguồn làm tập mục tiêu rộng thêm hoặc bằng cũ. Vì thế xử lý nguồn sai không thể tự chữa thiếu profile mới.

## 3. Proposed architectural improvement

Duy trì một kiến trúc. Formulation định nghĩa thế giới bỏ hành động agent và giữ các intent độc lập. Representation liên kết đúng tọa độ còn giá trị, tách riêng trạng thái thay đổi theo thời gian. Planner tìm plan chung, cho phép hành động hợp lệ có phản hồi khi chưa xác định duy nhất đích. Không đặt trước số nguồn sai.

Cụ thể, nguồn có thể dùng để chứng nhận khi có căn cứ về cả ngữ nghĩa lẫn khoảng thời gian. Một số đo cũ và mọi bản sao của nó có thể sai cùng nguyên nhân. UID không đổi vẫn có thể có biến động mức sử dụng. Khi khoảng trống sự kiện chưa được xác minh, giữ cả khả năng bỏ liên kết. Không đếm bản sao để xác nhận. Nếu mọi khả năng dẫn đến cùng plan, không cần truy nguồn đúng. Nếu chúng xung đột, đọc bằng chứng hiện hành, dùng phản hồi an toàn hoặc từ chối. Đây là suy luận độ phù hợp của nguồn với quyết định, chưa có mô hình học xác suất tin cậy.

## 4. Why the improvement should work

Trong ResourceQuota, hạ nhầm quota có thể làm yêu cầu CREATE hợp lệ nhận 403. Khôi phục quota không tự tạo lại đối tượng. Ngược lại, tạo lại mọi yêu cầu như thể chắc chắn đều thành công có thể bị từ chối thêm. Khi có quyền gửi lại và một lần từ chối không đổi trạng thái được bảo vệ, phản hồi native là một phép đo trong lúc thực hiện. Đây là trường hợp có thể biết cách phục hồi mà chưa biết chính xác trạng thái đích.

## 5. Mathematical formulation and algorithm

Gọi H là quota gốc, L là quota thấp bị ghi nhầm, n là số lượng ban đầu và m là số ý định. Với các yêu cầu đơn vị, không có thay đổi xen giữa ngoài chuỗi, số được nhận là a=min(m,max(0,L−n)), trong twin là k=min(m,H−n). Thêm cạnh n(t+1)−n(t)=1 hoặc 0 và bất đẳng thức theo chấp nhận hoặc từ chối. Dùng project của #0026. Sau khôi phục H, gửi theo thứ tự tối đa max(k)−a và dừng ở lần bị từ chối đầu. Với mỗi n, đúng k−a yêu cầu đầu thành công. Mọi yêu cầu thừa bị quota chặn mà không đổi tập đối tượng. Kết quả đúng theo tiêu chuẩn trạng thái, vẫn phải tính giá thao tác thừa.

Khi có từ chối, ngưỡng trên rút gọn thành min(m−a,H−L) nếu chỉ có mã, hoặc min(m−a,H−used) khi đủ biên nhận. Đã kiểm hậu nghiệm 11.484 cấu hình nguyên, không tính là episode mới. [METHOD §0027](../research/round_04/METHOD.md) ghi giả định, chứng minh và trường hợp hỏng. Không áp dụng cho yêu cầu có chi phí khác nhau, concurrent writes trong repair, consumer đã phản ứng với lỗi hoặc không có quyền replay.

## 6. Experimental evidence

**Native mới, khóa trước.** [Protocol](../research/round_04/codex_recovery/consolidate27/native.md) · [Kết quả hai nhánh](../research/round_04/codex_recovery/consolidate27/results.txt). Kubernetes kind v1.32.2 thực thi [ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) và cập nhật [status](https://kubernetes.io/docs/reference/kubernetes-api/core/resource-quota-v1/). Admission trả 201 hoặc 403 thực tế. Harness gửi yêu cầu, không lập trình kết quả. Chọn cơ chế này vì hậu quả tồn lưu và có thể tạo twin đáng kiểm tra. Deployment có thể tự hội tụ sau phục hồi nguồn, HPA cần kiểm soát cả chuỗi tải và cửa sổ lịch sử.

8 lịch là tích H∈{4,6}, L∈{2,3}, khoảng trống có hoặc không một CREATE ngoài. Hai giao diện quan sát chạy trực tiếp, một có thông tin used từ thông báo 403, một chỉ có mã. Đây là giới hạn có chủ ý trong Python. Dữ liệu status khi đồng bộ nằm ở executor. Không khẳng định nền tảng thực tế buộc phải che nó. Mọi phương pháp được đọc thêm cùng status. Fused dùng lại lần đọc đồng bộ đã có sau khi phục hồi. Mỗi namespace có hai ConfigMap ban đầu, một cập nhật ngoài độc lập vào settings và bốn CREATE theo thứ tự. Đối chiếu với namespace twin không hạ quota. 12 phương pháp × 16 lịch = 192 episode, thêm 16 twin. Không Qwen, API trả phí, AIOpsLab hoặc ITBench.

|Phương pháp|Đúng /16|Thực thi /16|Sai dự báo / có dự báo|GET thêm|Replay|403 khi replay|HTTP sau trigger|ms trung vị|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Owner|0|16|16/16|0|0|0|90|140,74|
|Historical lookup|16|16|8/16|0|44|8|138|150,57|
|MAP 0,90|10|10|0/10|0|22|0|88|96,27|
|Exact UID|12|12|4/12|0|32|4|106|102,24|
|Simple path|10|10|0/10|0|22|0|91|104,59|
|Frequency + stopping|16|16|0/16|6|36|0|133|146,90|
|Direct|16|16|0/16|8|36|0|136|151,01|
|Direct dùng lượt đồng bộ|16|16|0/16|0|36|0|129|152,32|
|Retry đến từ chối|16|16|—|0|48|12|142|150,87|
|Graph #0026 thụ động|10|10|0/10|0|22|0|92|125,66|
|Graph #0026 + đọc|16|16|0/16|6|36|0|133|147,92|
|**Plan #0027**|**16**|**16**|**0/10**|**0**|**38**|**2**|**128**|**146,27**|
|Oracle twin offline|16|—|0/16 theo định nghĩa|—|—|—|—|—|

Tất cả phương pháp có Harm 0/16 và bảo toàn cập nhật độc lập 16/16. Harm tính lỗi mới trên phần vốn đúng. Owner bỏ sót đối tượng đã thiếu nên sai trạng thái 16/16, selective risk 100%. Các hàng còn lại selective risk trạng thái 0% trên số đã thực thi. Coverage bằng cột thực thi chia 16. Sai dự báo không đồng nghĩa sai thực thi. Không xem 6 quyết định thích nghi của Plan27 là dự báo chính xác từ đầu. Direct đồng bộ dự báo muộn hơn. Oracle không phải policy đo trực tiếp.

**Hai giao diện.** Có used, Graph thụ động và Plan27 cùng 8/8. Chỉ có mã, Graph thụ động 2/8, Graph + đọc 8/8 với 6 GET, Plan27 8/8 với hai 403 thừa, Direct đồng bộ 8/8 không có GET bổ sung hay 403. Lookup sai dự báo 4/8 ở mỗi nhánh do tin mức dùng cũ. Quota chặn các thao tác thừa. Khác biệt tổng HTTP 128 so với 129 xuất phát từ số poll đồng bộ biến động. Không kết luận Plan27 nhanh hơn. CPU và độ trễ từng ca trong native.csv, CPU bao gồm client probe và không bao gồm phép trừ sau đồng bộ của Fused. Mỗi ô chỉ chạy một lần. Hai nhánh dùng lại cùng tám điều kiện, không phải 16 mẫu độc lập.

## 7. Comparison with previous versions

- **Representation.** Cùng 180 GET trên #0026, All không liên kết 1/96, Key 39, bảng joint 38, chuyển giao đầy đủ 54. Baseline mới chỉ liệt kê mọi offset và giao các tập giá trị từng ô bảng, không dùng graph hoặc closure. Tập cặp khớp cả 96 ca, 54 đúng, 54 thực thi, 0 sai, 0 Harm và 96 cập nhật được giữ. CPU hồi cứu cùng đầu vào, không I/O, trung vị 37,25 µs so với đồ thị 162,18 µs qua 10 pass đổi thứ tự. Không nhân cỡ mẫu lên 960.
- **Transfer inference.** Path 45, chỉ hàng chính xác 46, đầy đủ 54. Trong 15 ca vượt Key, 12 Path đã xử lý được, một ca do lan truyền cận và hai ca dùng hàng có nhiễu. Không có chiến thắng trước enumeration.
- **Query selection.** Cùng support, NewAll cần 180 GET, Uniform và Frequency cùng 43. Trên native, Frequency và GraphRead cùng 6 probe. Không chứng minh prior học tốt hơn Uniform.
- **Execution.** Trên native, phục hồi nguồn và phát lại intent mới giải quyết được hậu quả. Chênh giữa 10/16 và 16/16 có thể được giải quyết hoàn toàn bằng một lượt đọc lại đã có. Không quy lợi ích đó cho học biểu diễn.

## 8. What has been retained, modified and removed

Giữ STRATUS làm phương pháp gốc để phân tích, intervention ghép cặp, cận theo bằng chứng, điều kiện hành động chung và kiểm tra sau thực thi. Mở rộng plan sang phản hồi an toàn. Dùng quy tắc trực tiếp khi cấu trúc đã biết. Không nâng độ phức tạp solver, không dùng prior để loại sự thật, không giả định số nguồn sai, không mở rộng simulator. Đây là xác nhận giới hạn của biểu diễn trên một cơ chế native, không phải chạy full STRATUS agent.

## 9. Remaining scientific challenges

Sổ lịch sử ngắn, luật admission được khai báo, các yêu cầu đơn vị có thứ tự và được phép phát lại. Không có phụ tải điều khiển độc lập chen trong repair. Hậu quả ngoài trạng thái được chấm, chi phí client do 403 đầu tiên và tác dụng không đảo được chưa được bảo đảm. Không có cơ sở suy ra chuyển giao tự động từ UID hoặc học luật native. Một số thiết lập được giải bằng kiểm tra trạng thái trực tiếp rẻ hơn suy luận.

## 10. Next concrete method-development iteration

Đóng băng kiến trúc ba phần. Bước ưu tiên là đánh giá lại lợi ích biên trên workload thực nơi nguồn gốc, cost và quyền replay có thể xác minh, dùng Direct nhìn thấy toàn bộ phản hồi sẵn có và enumeration cùng thông tin. Chỉ tiếp tục phát triển thuật toán nếu còn ca bất đồng có thể kiểm chứng mà baseline chưa giải. Không đề nghị thêm họ bất định nhân tạo, solver lớn hơn hoặc đổi hướng.

## Independent implementation audit

Agent độc lập trước khóa chỉ ra quyền đọc thừa tại executor và đề xuất Fused. Đã thêm trước thu thập. Sau chạy, kiểm toán bằng stdlib tách khỏi scorer khớp 208 namespace, 192 dòng metric, UID, resourceVersion, thứ tự intent, trạng thái, chi phí và phép rút gọn. Không có lượt lỗi cần thay thế. Audit #0026 bằng lan truyền miền số nguyên độc lập khớp 9 ablation, 36 dòng và cả hai can thiệp. Hash lưu cục bộ, không có xác thực thời gian bên ngoài. Cụm stratus27quota đã dọn sau đóng gói và kiểm tra không có Job. Inotify vẫn 1024 do sudo cần xác thực. Người dùng chạy `sudo sysctl -w fs.inotify.max_user_instances=128` để khôi phục.

## Core Methodological Contribution

Bảy câu §21.2. (1) Phản thực với tác nhân ngoài và hậu quả đã xảy ra tồn tại ngoài Kubernetes. (2) Có thể mô tả bằng quan hệ chuyển, biến chung và tập plan khả thi. (3) Cùng nguyên nhân ngoại sinh và điều kiện thực thi là giả định chung. Admission đơn vị và status thuộc adapter. (4) Lõi suy cận hiệu ứng và tính bất biến của kế hoạch. Không học luật quota. (5) Vấn đề AI là phân biệt thông tin cần dự báo với thông tin cần để hành động. (6) Thay adapter khả thi nếu cung cấp được các hợp đồng này, chưa kiểm chứng ngoài Kubernetes. (7) Native cho thấy nguyên lý áp dụng được nhưng Direct thay được. So với snapshot STRATUS, giữ intent và tính lại hậu quả là khác biệt có ý nghĩa. So với solver ràng buộc và replay trực tiếp, chưa chứng minh ưu thế thuật toán tổng quát.

## Đánh giá chiến lược #0013–#0027

#0013–14 xác nhận vai trò phân hoạch và tái sử dụng cơ chế trong simulator. #0015–16 chủ yếu lưu trữ và bàn giao. #0017 tách lỗi snapshot và lỗi implementation. #0018–20 cho thấy cold-start có ích nhưng Direct, Static hoặc Lookup có thể đạt cùng kết quả. #0021–22 phơi bày khó khăn reproducibility, diagnosis và nhận diện tác động. #0023 xác lập Owner mạnh khi cập nhật độc lập. #0024 cho thấy Owner không giải được phản ứng nội sinh. #0025 chỉ ra lỗi loại cứng giả thuyết và giới hạn số đọc. #0026 đưa liên kết vào biểu diễn. #0027 xác định chính xác vai trò thông tin, đồng thời cho thấy luật đơn giản có thể thay solver trên hai miền đang đo.

1. **Thuật toán cuối cùng** ghép hai thế giới, xác lập liên kết đáng tin, suy tập hậu quả, chọn plan chung hoặc dùng phản hồi an toàn, ghi có điều kiện và kiểm tra lại. Các adapter hiện triển khai từng phần. Chưa có một agent duy nhất tự học mọi bước.
2. **Học thực sự** gồm phân hoạch trên simulator, tần suất và tập giá trị hiệu ứng tương thích với lịch sử. Không học được độ tin cậy nguồn hoặc luật native.
3. **Khai báo** gồm biến và vai trò, họ chuyển, cận, tính bất biến, semantics can thiệp, cảm biến, quyền ghi, quyền replay và thời điểm đánh giá.
4. **Độc lập Kubernetes** gồm phép ghép intent, phân biệt định danh trạng thái và kế hoạch, điều kiện chuyển giao, chứng minh phép chiếu và phản ví dụ về nguồn.
5. **Vượt đối thủ** trên controlled writer so với Key, Path và chỉ dùng hàng chính xác. Không vượt enumeration cùng thông tin. Native vượt Owner về trạng thái, không vượt Direct đồng bộ.
6. **Có thể thay bằng thuật toán đơn giản hơn không?** Có ở các thiết lập hiện có. Enumeration phụ thuộc tích số các miền offset, đồ thị đóng đa thức theo số nút, nhưng chưa có bằng chứng thực nghiệm về điểm đảo chiều trên workload thực.
7. **Generalization thực tế** có chuyển phép biểu diễn ràng buộc và plan sang admission native. Không có bằng chứng học hoặc chuyển cơ chế tự động ngoài hợp đồng.
8. **Main paper** nên gồm formulation, counterexample STRATUS, giả định liên kết, điều kiện bất khả, chứng minh phép chiếu, bảng controlled với enumeration, kết quả native và đối chứng âm. Ghi rõ phần hậu nghiệm, không trình bày như xác nhận ban đầu.
9. **Appendix** nên chứa simulator theo từng đời, ablation đầy đủ, audit, trace, chi phí, lỗi pipeline, pilot Qwen, chi tiết triển khai và các phép kiểm tổng hợp.
10. **Khoảng cách ICML** còn thiếu lợi thế khoa học so với baseline mạnh nhất, nguồn gốc có thể thu thập với chi phí thực, case có liên kết phức tạp xuất hiện tự nhiên, và đánh giá horizon dài có nhiều cơ chế. Không nên tuyên bố đã đủ bằng chứng.

## ICML-Level Scientific Contribution Assessment

1. Bài toán chung là phục hồi tác động của agent dưới can thiệp bên ngoài đồng thời.
2. Snapshot có thể xóa cập nhật hợp lệ, còn nguồn đúng trong quá khứ có thể sai ở thời điểm hiện tại.
3. Đóng góp ứng viên là suy hiệu ứng cần cho quyết định và điều kiện tồn tại plan chung khi trạng thái bất định.
4. Học cận từ quan sát và thống kê tần suất. Cấu trúc, cảm biến và hợp đồng hành động do con người cung cấp.
5. Phát biểu, phép chiếu và lập luận tính bất khả độc lập API.
6. Chỉ có bằng chứng giới hạn trên một cơ chế native và một số writer điều khiển.
7. Solver đơn giản thay được. Đối thủ mạnh hiện là enumeration và Direct đồng bộ.
8. Chứng minh và can thiệp có đối chứng hỗ trợ đóng góp khoa học về định danh. Chưa bác bỏ hoàn toàn phản biện rằng cài đặt hiện tại chủ yếu dựa vào tri thức miền.
9. Vấn đề mạnh nhất là privileged information, khó tổng quát hóa khi profile mới và thiếu lợi ích biên của phương pháp phức tạp.
10. Có thể bảo vệ tuyên bố có điều kiện về khả năng phục hồi và kết quả âm. Chưa thể bảo vệ tuyên bố vượt trội phổ quát hoặc chất lượng ICML hoàn chỉnh.
