## Kết luận

**Có một hạn chế cấu trúc thật của STRATUS, nhưng EXEC-5 chưa chứng minh được một method mới.** Điểm đáng theo đuổi là thay đổi ngữ nghĩa giao dịch để agent phải tạo ra bằng chứng phân biệt tác dụng của hành động với biến động ngoại sinh. Riêng việc chuyển từ TNR sang canary hoặc switchback đã có tiền lệ rất gần.

## 1. Đọc STRATUS độc lập

`stratus_2506.02009.txt`, §2, dòng 164–172 và §3.1, dòng 216–265:

\[
\mu(s)=w_1|A|+w_2|V|+w_3|L|,
\qquad
\mathrm{commit}\iff s_{\rm post}\ne\bot
\land\mu(s_{\rm post})\le\mu(s_{\rm pre}).
\]

Ba giả định là độc quyền ghi A1, hoàn tác chính xác A2 và giới hạn số lệnh A3. §4.1 thực hiện bằng confinement, tuần tự hóa, công cụ undo và \(K=20\) (413–428, 451–460).

**Điểm thiếu nằm trong mô hình chuyển trạng thái.** \(R:S\times A_{\rm write}\to S\cup\{\bot\}\) không biểu diễn chuyển trạng thái ngoại sinh. Khóa writer giữa các agent không khóa tải, lỗi phần cứng hay controller bên ngoài.

- Tải tự giảm 30 đơn vị, bản vá gây hại 20 đơn vị → severity giảm 10, giao dịch được giữ.
- Tải tự tăng 30, bản vá giúp giảm 20 → severity tăng 10, giao dịch bị hủy.

Cả hai xảy ra ngay cả với phép đo chính xác và model hoàn hảo, nếu chỉ cung cấp hai endpoint.

**Lemma 3.1 không còn đúng một cách tổng quát trong môi trường mở.** Bước quy nạp dòng 282–284 dùng \(s_{i+1}=s_i\) khi đọc. Chỉ cần tải tăng giữa hai lần đọc khiến \(\mu>b\) là đủ phản ví dụ. Ngoài ra, undo cấu hình không phục hồi tải cũ nên A2 có thể mất hiệu lực.

Cần phân biệt: nếu ngoại sinh chỉ xảy ra bên trong giao dịch, A2 vẫn đúng tuyệt đối và các bước ngoài giao dịch không đổi trạng thái, bổ đề vẫn đúng. Nó bảo đảm chặn severity quan sát được, **không bảo đảm tác dụng nhân quả của hành động có lợi**. §3.3 mở rộng concurrency giữa writer, chưa giải quyết vấn đề này.

## 2. Rà EXEC-5 và EXEC-4

### EXEC-5

| Phát hiện đã kiểm tra | Vị trí | Hệ quả |
|---|---|---|
| Thay severity bằng latency trung bình, chấm theo dấu tác dụng toàn hệ thống | `exec5.py:14,21,23–25,59` | Đổi cả đại lượng đo lẫn mục tiêu đánh giá của parent. |
| TNR áp toàn bộ một lần, chỉ dùng hai mẫu | 23–25,60 | R3 được tái hiện đúng cho giao dịch cụ thể này. STRATUS không bắt buộc lịch hành động đó, có thể đọc, chờ, chia giao dịch. |
| Bản vá có hiệu lực ngay rồi mới chờ ba nhịp | 15–20 | SWITCH hưởng ba mẫu đã ổn định mỗi lần đổi, không có thời gian chuyển tiếp hay carryover. |
| SHARED dùng trọng số phụ thuộc trực tiếp nhãn tốt/xấu | 8,13–14 | RPM tiết lộ nhãn. Bản tốt nhận nhiều tải hơn, bản xấu nhận ít hơn. Canary bị thiết kế để đảo dấu. |
| SWITCH hồi quy bậc ba dù chú thích ghi bậc hai, thực hiện bốn lần đổi trước quyết định | 27–37 | Khác mô tả trong tiêu chí. Lịch cố định rất thuận lợi cho tải sin trơn. |
| DESIGN dùng ngưỡng log-RPM 0,05 | 39–41 | Dễ phân chế độ vì trọng số là 1,5 hoặc 0,6, nhiễu RPM chỉ 1%. Đây là heuristic. |
| Cho phép bắt đầu ghi ở phút 23 và hoàn tất ở phút 24 | 15–20,69–70 | Vi phạm thời lượng ba phút. Lệnh không nhận diện cũng bị xử lý như `wait`. |
| Bỏ ca lỗi khi gọi model, phân tích những ca còn lại | 78–88 | Có thể sai mẫu đánh giá mà không phát hiện thiếu ca. |

**Thiên lệch định lượng.** Dòng 11–14 cho \(\rho\in[0,38;0,78]\), latency nền biến thiên tới \(0,62/0,22=2,82\) lần. Sau ba nhịp, tải có thể đổi tới \(0,153\), đủ che hệ số vá \(0,8/1,25\).

Đặc biệt, trong chính bộ sinh này có hai baseline rất mạnh chưa thử:

- So sánh toàn hệ thống ở **nhịp ngay trước và ngay sau** lúc áp. Bỏ nhiễu, tải đổi tối đa \(0,0522\) mỗi nhịp, tỷ số latency nền tối đa \(1+0,0522/0,22<1,25\). Do đó phân loại đúng cả hai loại vá mà không cần SWITCH.
- Chuẩn hóa \(lat_i(1-rpm_i/1000)\). Theo phương trình sinh, đại lượng này gần như loại bỏ hoàn toàn biến động tải.

Đây là suy ra từ mã, chưa chạy thực nghiệm. Baseline thứ hai biết dạng hàm sinh nên chỉ nên dùng để kiểm tra khả năng nhận dạng.

`sim5.txt:1–12` báo TNR đạt 100%, 70,8%, 66%; CANARY đạt 100%, 100%, 0%; SWITCH và DESIGN đều 100%. **Không có bằng chứng DESIGN hơn SWITCH**, kể cả trước khi tính đến chi phí và thiệt hại trong quá trình thử.

### Luật quyết định

`CRITERIA_EXEC5.md`, mục P/M/H có ba vấn đề:

- P đạt theo số liệu nhưng không chứng minh parent vi phạm chính bảo đảm của nó.
- M dùng sáu ca mỗi chế độ, effort low. Với sáu ca, ≤75% là tối đa 4/6 và ≥90% đòi 6/6. Không đủ kết luận hạn chế còn tồn tại với model mạnh.
- HINT dòng 61 cung cấp cả chiến lược đối chứng, kiểm tra interference và chuyển sang bật–tắt. Nếu HINT thắng, đó là bằng chứng chống lại tính cần thiết của kiến trúc mới.

Không có kết quả model trong tài liệu được giao. Chưa thể kết luận M hoặc H.

### EXEC-4

- `exec4.py:54–58` có lỗi chấm đáng kể. `did` chỉ cần một tool ghi thành công trên đơn, không kiểm đúng tool, giá trị yêu cầu và trạng thái cuối phiên một. Làm sai rồi khôi phục vẫn có thể được điểm.
- Dòng 14–27 dùng đối chiếu biên, không tách đồng xuất hiện nhiều tool, chỉ xuất trường đã đổi trong nhóm được xử lý. EFF được hưởng cả lọc đặc trưng và phép nối hồ sơ.
- Dòng 50–52,59,77 giới hạn đọc cả hai phiên nhưng báo số đọc phiên một.
- Dòng 78–81 bootstrap từng cặp, chưa trực tiếp bootstrap thống kê `EFF − max(...)` đã đăng ký.

Chưa kiểm bên trong `exec1–3` vì nằm ngoài tài liệu được giao.

## 3. Công trình trùng gần nhất

Mức đọc dưới đây là phần thực sự đã kiểm tra trên web, không phải toàn văn tất cả bài.

| Công trình | Phần đã có | Mức đọc |
|---|---|---|
| [FUNNEL, TSC 2016](https://netman.aiops.org/wp-content/uploads/2015/11/FUNNEL_TSC2016.pdf#page=7) | DiD để quy biến động KPI cho thay đổi phần mềm, giả định xu hướng song song, hỗ trợ rollback. Trùng trực tiếp CANARY. | Abstract và đoạn phương pháp DiD |
| [Kayenta, Netflix 2018](https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69) | Tạo baseline đồng thời với canary và tự động đánh giá triển khai. | Đoạn mô tả thiết kế |
| [Gandalf, Azure](https://www.microsoft.com/en-us/research/publication/an-intelligent-end-to-end-analytics-service-for-safe-deployment-in-large-scale-cloud-infrastructure/) | Quy lỗi cho rollout, đánh giá tác động và quyết định tiếp tục/dừng. | Abstract |
| [Aegis, ICSE-SEIP 2023](https://www.microsoft.com/en-us/research/wp-content/uploads/2022/12/seip23_ageis_cameraReady.pdf) | Dự báo phản thực để lượng hóa tác động thay đổi control plane và đề xuất dừng. | Abstract và trích đoạn mô hình |
| [Design and Analysis of Switchback Experiments](https://arxiv.org/abs/2009.00148) | Thiết kế lịch can thiệp ngẫu nhiên, xử lý carryover và suy luận thống kê. | Abstract |
| [Relational Reinforcement Learning for Planning with Exogenous Effects](https://jmlr2020.csail.mit.edu/papers/v18/16-326.html) | Học đồng thời tác dụng hành động và hiệu ứng ngoại sinh. | Abstract |
| [Fast Proxy Experiment Design for Causal Effect Identification](https://arxiv.org/abs/2407.05330) | Chọn can thiệp chi phí thấp để nhận dạng tác dụng mục tiêu. | Abstract |
| [Cordon, 2026](https://arxiv.org/abs/2606.17573) | Giao dịch cấp nhiệm vụ cho LLM agent, shadow state, commit, rollback, recovery. | Abstract |
| [FedCausalCompose, 2026](https://arxiv.org/abs/2610.00012) | LLM agent dùng bằng chứng can thiệp để nhận dạng quan hệ nhân quả giữa module. | Abstract |
| [CausalFlow, 2026](https://arxiv.org/abs/2605.25338) | Can thiệp phản thực để quy trách nhiệm và sửa bước trong trajectory agent. | Abstract |

**Đánh giá novelty:** từng thành phần chính đều đã có. Tôi chưa tìm thấy trong phần đã đọc một giao dịch cho LLM agent bắt buộc tự thiết kế chuỗi ghi có thể đảo ngược nhằm nhận dạng tác dụng toàn hệ thống trước khi được commit. Đây là khoảng trống ứng viên, chưa phải xác nhận tính mới. Rà soát agent 2025–2026 chưa đầy đủ.

## 4. Nếu thiết kế lại STRATUS

Tôi sẽ thay transaction từ chuỗi lệnh cố định thành **chính sách can thiệp thích nghi có điều kiện commit dựa trên tập tác dụng còn khả dĩ**.

Gọi \(h\) là lịch sử quan sát và can thiệp, \(\mathcal M(h)\) là tập mô hình môi trường còn phù hợp với bằng chứng. Đại lượng mục tiêu là

\[
\tau_m(T)=
\mathbb E_m[\mu(S_H^{T})-\mu(S_H^{0})],
\qquad
I(h)=\{\tau_m(T):m\in\mathcal M(h)\}.
\]

Hai thế giới phản thực có cùng phân phối ngoại sinh, một bên triển khai toàn bộ, một bên không triển khai.

- **Commit** khi \(\sup I(h)\le0\).
- **Abort** khi \(\inf I(h)>0\).
- Nếu chưa phân biệt được dấu, lựa chọn can thiệp tiếp theo \(e\) theo

\[
e^*=\arg\min_{e\in\mathcal E_{\rm reversible}}
\sup_{m\in\mathcal M(h)}
\mathbb E_m[\operatorname{diam}I(h\oplus(e,Y))]
\]

với ràng buộc thời gian, thiệt hại tích lũy và khả năng phục hồi. Hết ngân sách mà vẫn chưa phân biệt được thì hoàn tác và trả về *chưa nhận dạng được*.

Phần kiến trúc còn lại sau khi bỏ prompt là **runtime kiểm soát quyền ghi, lựa chọn phép thử tiếp theo từ trạng thái bất định và quyết định kết thúc giao dịch**. Canary và switchback chỉ là những lịch có thể được sinh ra.

Phải giữ riêng giới hạn thiệt hại tuyệt đối. Chứng nhận tác dụng tương đối có lợi không bảo đảm severity tuyệt đối không tăng.

**Điểm khó thực sự:** xây được \(\mathcal M(h)\) đủ rộng để chứa interference, độ trễ, ngoại sinh nhưng vẫn tính được và thu hẹp được. Nếu cho ngoại sinh tùy ý, hai mô hình có tác dụng trái dấu có thể tạo cùng lịch sử. Không model mạnh nào giải quyết được thiếu thông tin ấy. Nếu chỉ hiện thực bằng `if RPM shifts: switch()`, tôi đánh giá **chưa đáng một method paper**.

## 5. Khi nào nên bỏ hướng này?

1. Model mạnh effort cao với công cụ giống nhau, hoặc baseline một nhịp, đạt ngang phương pháp trên các bộ sinh chưa thấy.
2. Canary, switchback chuẩn hoặc phương pháp thiết kế thí nghiệm có sẵn đạt cùng mức an toàn và chi phí.
3. Ưu thế biến mất khi ngẫu nhiên hóa chu kỳ, độ dài thao tác, carryover, quan hệ giữa routing và dấu tác dụng, hoặc khi tính thiệt hại trong thử nghiệm.
4. Tập tác dụng chỉ thu hẹp khi cung cấp đúng phương trình sinh hay nhãn chế độ, hoặc cơ chế thường xuyên phải từ chối.
5. Tìm thấy công trình đã có cùng ngữ nghĩa giao dịch, phép chọn can thiệp và điều kiện commit.

**Khuyến nghị:** giữ bài toán nhận dạng nhân quả trong giao dịch, bỏ DESIGN hiện tại như ứng viên đóng góp chính. Ưu tiên kiểm baseline một nhịp và SWITCH chuẩn trước khi đầu tư thêm vào thí nghiệm LLM.

Tôi chỉ đọc các tệp được giao và tra cứu web, không chạy mã, sửa tệp hay gọi tác nhân khác.