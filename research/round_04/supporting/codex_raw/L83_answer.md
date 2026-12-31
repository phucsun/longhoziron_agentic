# Từ STRATUS đến kiến trúc thực thi có khả năng phục hồi phản thực

## Kết luận chính

**Có thể phát triển một thế hệ kế tiếp có ý nghĩa khoa học bằng cách nới A2 — Faithful Undo.** Tôi đề xuất thay đổi chính đối tượng mà kiến trúc thực thi phải phục hồi.

STRATUS giả định rằng khi một transaction thất bại, có thể đưa hệ thống trở về trạng thái trước transaction:

\[
U(s_{\mathrm{post}})=s_{\mathrm{pre}}.
\]

Trong một hệ thống đang vận hành, đối tượng phục hồi hợp lý hơn là **trạng thái mà hệ thống đáng lẽ đạt tới tại thời điểm hiện tại nếu agent không thực hiện transaction đó**, trong khi các hoạt động hợp lệ của những thành phần khác vẫn tiếp diễn.

Khó khăn căn bản là trạng thái này không quan sát được trực tiếp. Thậm chí, có thể tồn tại nhiều trạng thái phản thực cùng phù hợp với toàn bộ bằng chứng mà agent thu thập được.

Từ đó, tôi đề xuất một nguyên lý tính toán duy nhất:

> **Tổng hợp chính sách phục hồi trên tập các cặp thế giới thực và phản thực còn khả dĩ, rồi dùng sự tồn tại của chính sách đó để quyết định agent được phép thực hiện hành động nào.**

Tạm gọi phương pháp này là **Counterfactual Recoverability (CR)** — khả năng phục hồi phản thực.

Đây là hướng phát triển từ transaction execution sang **trò chơi phục hồi dưới quan sát không đầy đủ** (*partial-observation recovery game*). Nó thay đổi cả đơn vị biểu diễn trạng thái, điều kiện cho phép thực thi, ngữ nghĩa abort và nội dung của bảo đảm an toàn.

Tôi đánh giá đây là một giả thuyết nghiên cứu đáng theo đuổi. Tuy nhiên, selective undo, phục hồi phản thực và tổng hợp chiến lược trên tập trạng thái đều có tiền lệ. Phần mới tiềm năng nằm ở sự kết hợp chặt chẽ của chúng thành ngữ nghĩa thực thi cho agent sử dụng công cụ có tác dụng chưa biết đầy đủ.

---

# 1. Dựng lại STRATUS từ bài báo và mã nguồn

## 1.1. Phạm vi kiểm tra

Tôi chỉ sử dụng hai nguồn nội bộ được giao:

- `research/round_04/supporting/stratus/paper.txt`
- `research/round_04/supporting/stratus/src/`

Các đường dẫn mã dưới đây được viết tương đối với `supporting/stratus/src/src/stratus/`.

Bản mã được cung cấp không có Git metadata mà tôi có thể dùng để xác minh `HEAD`. Do đó, tôi sử dụng định danh `4fc9a5b` theo thông tin người dùng cung cấp. Đây là kiểm tra tĩnh mã nguồn và đối chiếu văn bản, chưa chạy benchmark hay triển khai cluster.

Tôi phân biệt ba mức phát biểu:

- **Đã kiểm** — có căn cứ trực tiếp trong bài hoặc mã.
- **Suy luận** — hệ quả của kiến trúc hoặc phản ví dụ do tôi xây dựng.
- **Đề xuất** — thiết kế mới, chưa có kết quả thực nghiệm.

## 1.2. Kiến trúc hình thức trong bài

**Đã kiểm.** STRATUS có ba lớp có thể tách biệt.

### Lớp thứ nhất — Điều phối agent

Bài phân chia công việc thành detection, diagnosis, mitigation và undo. Diagnosis bao gồm localization và có thể bao gồm RCA. RCA không nhất thiết nằm trên đường thực thi quan trọng của mitigation.

Các agent được điều phối bằng máy trạng thái, với control plane tách khỏi data plane.

Định vị: `paper.txt:152–182, 190–222, 397–408`.

### Lớp thứ hai — Giao diện hành động

Agent sử dụng công cụ để:

- Quan sát logs, metrics, traces và trạng thái tài nguyên.
- Chuyển yêu cầu ngôn ngữ tự nhiên thành lệnh cụ thể.
- Kiểm tra và thực hiện lệnh.
- Ghi nhận thông tin cần thiết để rollback.
- Đánh giá kết quả thông qua oracle.

Định vị: `paper.txt:413–448, 469–495`, Phụ lục A và D, đặc biệt `1601–1610, 1873–1888`.

### Lớp thứ ba — Ngữ nghĩa transaction

Đây là phần mang đóng góp lý thuyết chính.

Hệ thống có trạng thái \(s\in S\), trạng thái crash \(\bot\), và độ nghiêm trọng:

\[
\mu(s)=w_1|A(s)|+w_2|V(s)|+w_3|L(s)|,
\qquad w_i>0,
\]

trong đó \(A,V,L\) tương ứng với alert, vi phạm SLA và tổn thất năng lực hệ thống. Quy ước:

\[
\mu(\bot)=\infty.
\]

Định vị: `paper.txt:166–172`.

Một transaction \(T=(a_1,\ldots,a_k)\) được thực thi như sau:

```text
Acquire A-Lock
    checkpoint s_pre
    execute a1 ... ak
    observe s_post

    if s_post != crash and μ(s_post) <= μ(s_pre):
        commit
    else:
        U(s_post) = s_pre
Release A-Lock
```

Định vị: `paper.txt:233–265`.

Đặt \(b=\mu(s_{e0})\). Bổ đề 3.1 khẳng định:

\[
\forall s\in\operatorname{VisibleTrace},\quad \mu(s)\le b.
\]

Định vị: `paper.txt:268–293`.

Điểm quan trọng là **VisibleTrace được định nghĩa riêng**. Trạng thái trung gian trong transaction thuộc hidden path. Chúng không tham gia mệnh đề của bổ đề.

---

## 1.3. Kiến trúc thực thi trong mã

**Đã kiểm.** Luồng thực thi mitigation được thể hiện gần đúng bằng sơ đồ sau.

```text
StratusAgent.run()
    │
    ├── Thu thập reflection và kết quả validation trước
    │
    └── Crew.kickoff()
          │
          ├── Rollback task
          │     └── RollbackTool → ActionStack.pop()
          │
          ├── Initial analysis task
          │     └── Logs / metrics / traces / alerts
          │
          └── Mitigation task
                └── NL2Kubectl
                      ├── Sinh command
                      ├── Kiểm tra và dry-run
                      ├── Chuẩn bị rollback information
                      ├── Execute
                      └── ActionStack.push()
    │
    ├── Chờ validation_wait_time
    ├── Chạy oracle
    │
    ├── Thành công → submit
    ├── Hết lượt → submit kết quả thất bại
    └── Còn lượt → vòng tiếp theo
```

Trong cấu hình mitigation của AIOpsLab và ITBench, rollback task nằm ở đầu crew. Vì vậy, tác vụ rollback cho lần thử trước thường được thực hiện khi bắt đầu lần thử kế tiếp.

Định vị:

- `agent/base.py:177–216, 243–289`
- `crew.py:290–314`
- `config/tasks.yaml:32–39`
- `config/tasks-asiopslab.yaml:36–43`

Đây là một khác biệt kiến trúc đáng kể so với R3.

## 1.4. Bảng đối chiếu bài và mã

| Thành phần | Có trong bài | Có trong mã | Đánh giá khác biệt |
|---|---|---|---|
| Điều phối đa agent | Máy trạng thái, detection/diagnosis/mitigation/undo, `paper:397–408` | `crew.py:290–314` | Crew tuần tự, thành phần agent phụ thuộc benchmark và task. |
| A1 — Writer exclusivity | Readers-writer lock, `paper:236–238,414–418` | `crew.py:296–312` | Tuần tự hóa các tác vụ trong crew. Chưa thấy cơ chế khóa toàn bộ hệ thống bên ngoài. |
| Reader confinement | Detection/diagnosis không được thay đổi trạng thái, `paper:415–416,1603–1610` | `crew.py:157–189,261–287` | Initial analysis trong mitigation có bộ công cụ quan sát. Một số diagnosis task khác được cấp `NL2KubectlCustomTool`. |
| Kiểm tra command | Sandbox, dry-run, `paper:414–423` | `nl2kubectl.py:137–169,328–385` | Có kiểm tra cú pháp và dry-run. Một số kiểm tra phụ thuộc cấu hình. |
| Checkpoint R1 | Ghi nhận \(s_{\rm pre}\), `paper:251` | `nl2kubectl.py:192–210,212–300` | Chủ yếu lưu YAML của resource liên quan từng lệnh. Không tương đương snapshot nguyên tử hệ thống. |
| Sinh undo | Mọi action được chấp nhận đều có undo, `paper:421–428` | `nl2kubectl.py:234–289` | Phân nhánh theo kết quả dry-run, tạo lệnh đảo hoặc lưu YAML. Chưa chứng minh inverse đúng về ngữ nghĩa. |
| Lưu action | Stack-based rollback, `paper:435–445` | `action_stack.py:16–47` | Stack singleton trong bộ nhớ, không có transaction ID hoặc durable commit record trong lớp này. |
| Thứ tự journal | R1 trước execution, `paper:251–253` | `nl2kubectl.py:170–184` | Chuẩn bị undo trước lệnh, nhưng push sau execution. Có khoảng trống giữa thay đổi thật và ghi stack. |
| Cơ chế undo | Undo agent đi qua stack, `paper:439–445` | `rollback_tool.py:258–309`, `config/tasks.yaml:32–39` | Tool pop một node mỗi lần. Việc lặp đến hết stack được mô tả trong task cho agent. |
| Phục hồi resource | Reconcile về trạng thái ghi nhận, `paper:425–442` | `rollback_tool.py:86–179,213–235` | Apply YAML theo thứ tự loại tài nguyên, có xử lý riêng deployment. |
| Xác minh undo | A2 yêu cầu bằng nhau chính xác, `paper:239–240` | `rollback_tool.py:280–303` | Validation tùy chọn, ghi diff ra file. Diff không phải điều kiện bắt buộc để công nhận rollback. |
| A3 — Bounded window | \(k\le K\), chọn \(K=20\), `paper:241–243,451–452` | `crew.py:118,132,146` | `max_iter=20` cho một số agent, rollback là 25. Số iteration của agent chưa đồng nhất với số command trong định nghĩa. |
| Hàm severity | Tổng có trọng số, `paper:166–172` | `tools/oracle/oracle.py:7–19`, `agent/base.py:243–259` | Đường thực thi đã kiểm dùng `success` và `issues`. Chưa thấy phép so sánh tổng trọng số trước/sau theo R3. |
| Commit/abort | So sánh \(\mu_{\rm post}\le\mu_{\rm pre}\), `paper:254–256` | `agent/base.py:243–289`, `crew.py:294–312` | Validation quyết định submit hoặc retry. Rollback xảy ra ở đầu crew kế tiếp. |
| Oracle | Kết hợp ba họ oracle, tất cả pass thì kết thúc, `paper:487–495` | `agent/aiopslab.py:160–178`, `agent/itbench.py:47,99–105` | AIOpsLab có thể dừng ngay khi một oracle `passable` thành công. ITBench sử dụng alert oracle. |
| Tác dụng trễ | Có validation sau procedure, `paper:487–495` | `agent/base.py:245–250`, `get_alert.py:13–27` | Chờ theo thời gian cấu hình và lấy mẫu lặp. Không có mô hình nhân quả của delayed effects. |
| Kết thúc khi hết retry | Transaction thất bại phải abort theo R3 | `agent/base.py:266–274` | Nhánh hết lượt ghi thất bại và submit. Không thấy rollback bắt buộc ngay tại nhánh này. |

Bảng trên đối chiếu hành vi thể hiện trong các đường mã đã kiểm. Nó không khẳng định rằng mọi cấu hình hoặc mọi bản triển khai STRATUS đều có hành vi hoàn toàn giống nhau.

---

## 1.5. Các chi tiết mã quan trọng cho nghiên cứu kế tiếp

### A. `nl2kubectl.py` tạo một chương trình bù trừ theo loại thao tác

**Đã kiểm.**

| Kết quả dry-run | Undo được chuẩn bị |
|---|---|
| `created`, `exposed` | Xóa resource vừa tạo |
| `deleted` | Lưu YAML trước khi xóa |
| `autoscaled` | Xóa HPA và phục hồi resource liên quan |
| Các trường hợp còn lại | Lưu YAML resource |

Định vị: `tools/kubectl/nl2kubectl.py:226–289`.

Các quy tắc này hữu ích trong một tập thao tác Kubernetes quen thuộc. Tuy nhiên, thông tin chúng tạo ra chỉ cho biết một cách thực hiện compensation dự kiến.

Chúng không xác lập:

\[
U(a(s))=s
\]

cho mọi trạng thái có thể xảy ra.

Cũng cần lưu ý `DryRunStatus.NOEFFECT` dẫn đến execution trực tiếp ở dòng 153–154. Nhánh kiểm thử `verify_dry_run` còn có khả năng thực thi command dù dry-run trả lỗi ở dòng 158–167. Cờ này mặc định tắt tại `agent/config.py:36–39`.

### B. `action_stack.py` không phải transaction log đầy đủ

**Đã kiểm.**

- Khóa `threading.Lock()` được sử dụng trong khởi tạo singleton, dòng 20–26.
- `push`, `pop`, `peek`, `clear` nằm ở dòng 29–47.
- Không có transaction boundary trong cấu trúc stack này.
- `NL2Kubectl` gọi execute trước khi push, dòng 170–184.

**Suy luận.** Nếu command thay đổi hệ thống thành công nhưng process bị gián đoạn trước khi push, stack có thể thiếu hành động cần phục hồi.

Đó là hạn chế cài đặt của journal. Có thể cải thiện bằng write-ahead logging, song việc đó vẫn chưa giải quyết được ngữ nghĩa Faithful Undo.

### C. `rollback_tool.py` cho thấy khoảng cách giữa restore và inverse

**Đã kiểm.**

Các resource được apply theo tầng phụ thuộc định trước, dòng 120–169.

Đối với deployment, tool:

1. Chuyển strategy thành `Recreate`.
2. Apply.
3. Phục hồi strategy được đọc từ YAML.
4. Apply lần nữa.

Định vị: `rollback_tool.py:173–179`.

Ngoài ra, có logic tùy chọn xóa những ReplicaSet đang có số replica bằng 0, dòng 181–211.

Hai hành vi này cho thấy chính quá trình rollback có thể tạo ra một chuỗi chuyển trạng thái mới.

Một chi tiết quan trọng khác:

- Node bị pop ở dòng 269.
- Command hoặc YAML được xử lý ở dòng 272–278.
- Hàm apply có thể trả thông báo lỗi dạng chuỗi tại dòng 227–230.
- Đường gọi bên ngoài không sử dụng đầy đủ giá trị trả về đó để quyết định thành công.
- Validation tùy chọn chỉ ghi diff, dòng 280–303.

**Suy luận.** Một rollback đã được gọi, hoặc thậm chí trả về thông báo hoàn thành, chưa đủ để làm bằng chứng rằng A2 được thỏa mãn.

### D. Các oracle không triển khai trực tiếp hàm \(\mu\) của bài

**Đã kiểm.**

`tools/oracle/oracle.py:7–19` định nghĩa kết quả chủ yếu bằng:

```python
success: bool
message: dict
```

`OracleBase` mặc định có `passable=False`. Mã còn ghi nhận giả định về tính sound của oracle ở dòng 13.

- `cluster_state.py:14–19` gọi `validate_cluster_status`.
- `workload.py:113–151` chạy workload và kiểm tra kết quả, bao gồm phản hồi ngoài nhóm 2xx/3xx.
- `get_alert.py:13–27` kiểm tra firing alerts qua nhiều lần, với khoảng chờ 60 giây.
- `agent/aiopslab.py:165–178` có thể `break` ngay khi một oracle `passable` thành công trong mitigation.

Hệ quả là có ba khái niệm cần tách riêng:

\[
\begin{aligned}
&\text{Transaction acceptable} &&\mu(s_{\rm post})\le\mu(s_{\rm pre}),\\
&\text{Task solved} &&\text{mục tiêu benchmark đã đạt},\\
&\text{Oracle passed} &&\text{một kiểm tra cụ thể thành công}.
\end{aligned}
\]

Chúng không tương đương về logic.

---

## 1.6. Thực nghiệm và phụ lục thực sự hỗ trợ điều gì?

**Đã kiểm.**

- Phần chính, `paper.txt:680–691`, cho thấy undo-and-retry giúp giải những bài AIOpsLab khó.
- Phụ lục B, `1752–1764`, khảo sát step limit 3, 5, 10, 15, 20, 30 và báo cáo hiệu quả có xu hướng bão hòa sau khoảng 15 bước.
- Phụ lục C, `1808–1826`, cho thấy trên ITBench cấu hình bỏ undo vẫn giải được 9/18 bài, ngang cấu hình được so sánh trong đoạn này.
- Phụ lục E, `1914–1928, 2003–2006`, minh họa tình huống cluster có vẻ khỏe nhưng workload còn 115 phản hồi lỗi.
- Phụ lục I, `3446–3467`, minh họa agent gọi rollback tool lặp đến khi stack trống.

**Suy luận.** Các kết quả này hỗ trợ giá trị thực dụng của retry, undo và oracle đa dạng. Chúng chưa trực tiếp kiểm định tính đúng của \(U(s_{\rm post})=s_{\rm pre}\), tính nhân quả của cải thiện hay sự bảo toàn cập nhật của bên khác.

Chính bài báo cũng thừa nhận khó khăn của perfect undo với application state và external interactions, `paper.txt:455–460`. Vì vậy, đây là điểm xuất phát nghiên cứu được tác giả gốc nhận biết.

---

# 2. Phân tích A1, A2, A3 và các giả định ngầm

## 2.1. Bổ đề 3.1 thực sự sử dụng những gì?

Viết lại chứng minh theo quan hệ chuyển trạng thái.

Với một trạng thái visible \(s_i\), trạng thái visible kế tiếp thỏa mãn một trong ba trường hợp:

\[
s_{i+1}=
\begin{cases}
s_i & \text{read},\\
T(s_i) & \text{commit},\\
U(T(s_i)) & \text{abort}.
\end{cases}
\]

Do read không thay đổi trạng thái liên quan, commit có điều kiện R3 và abort có A2:

\[
\mu(s_{i+1})\le\mu(s_i).
\]

Suy ra bằng quy nạp:

\[
\mu(s_n)\le\cdots\le\mu(s_0)=b.
\]

**Nhận xét quan trọng:** Với ngữ nghĩa được định nghĩa trong bài, tôi không tìm thấy lỗi đại số trong bước quy nạp này.

Vấn đề là việc ánh xạ từ một hệ thống đám mây đang vận hành sang quan hệ chuyển trạng thái trên có hợp lệ hay không.

## 2.2. Bảng phân loại

| Giả định | Vai trò trong chứng minh | Khi bị vi phạm | Phần hỏng | Phân loại | Có thể nới? |
|---|---|---|---|---|---|
| A1 — Writer Exclusivity | Đảm bảo transaction bắt đầu đúng từ \(s_i\), không có writer agent khác chen vào | Nhiều agent, người vận hành, controller khác cùng thay đổi state | Mất quan hệ tuần tự giữa trạng thái trước và sau | Phạm vi hẹp, hạn chế kiến trúc | Có, bằng serializability hoặc mô hình hóa interference |
| A2 — Faithful Undo | Bước quy nạp abort sử dụng \(s_{i+1}=s_i\) | External effects, update xen kẽ, thay đổi không đảo được | Abort không còn bảo toàn invariant | Hạn chế kiến trúc, phạm vi hẹp | Có, đây là hướng tôi chọn |
| A3 — Bounded Risk Window | Giới hạn độ dài transaction | Một command chạy lâu hoặc gây tác dụng kéo dài | Mất giới hạn số bước, chưa trực tiếp phá bất đẳng thức quy nạp | Hạn chế kiến trúc | Có, thay bằng hạn mức tài nguyên hoặc điều kiện khả phục hồi |
| Hệ thống đóng tại visible boundary | Mọi bước visible đều thuộc read/commit/abort | Load, fault, reconciliation hoặc retry bên ngoài tự tiến triển | Quan hệ chuyển trạng thái không đầy đủ | Phạm vi áp dụng hẹp | Có, bằng mô hình động lực môi trường |
| Quan sát đủ để tính \(\mu\) | R3 quyết định chính xác | Alert trễ, workload thiếu phạm vi, telemetry mất dữ liệu | Commit một trạng thái thực sự xấu hơn | Phạm vi hẹp, hạn chế cài đặt | Có, bằng tập trạng thái khả dĩ |
| Không còn tác dụng chưa hoàn tất | Post-state đủ đại diện hậu quả | Deferred jobs, controller, timeout, cache, queue | Commit an toàn tức thời nhưng gây suy thoái sau đó | Hạn chế kiến trúc | Có, bằng mô hình chuyển trạng thái theo thời gian |
| Hidden path không thuộc đối tượng cần bảo vệ | Loại các trạng thái trung gian khỏi bổ đề | Request thực chịu downtime trong transaction | Bảo đảm không phản ánh tổn thất người dùng | Lệch mục tiêu | Có, thêm ràng buộc trên trajectory |
| Severity vô hướng đại diện đúng an toàn | Cho phép dùng một quan hệ thứ tự toàn phần | Một chiều cải thiện che khuất chiều khác bị phá hỏng | Bổ đề vẫn đúng nhưng mục tiêu mong muốn không đạt | Lệch mục tiêu | Có, bằng preorder hoặc vector |
| Undo luôn thực thi được, kể cả sau crash | R3 phải hoàn tất abort | Control plane, log hoặc credential không còn khả dụng | Không có bước abort hoàn thành như mô hình | Phạm vi hẹp, hạn chế cài đặt | Có điều kiện |
| Trạng thái trước transaction là tham chiếu hợp lệ | Dùng \(s_{\rm pre}\) cho cả đánh giá và phục hồi | Hệ thống có thể tự hồi phục hoặc cần tiếp tục tiến triển | Quy trách nhiệm và phục hồi sai đối tượng | Lệch mục tiêu, hạn chế kiến trúc | Có, bằng tham chiếu phản thực |

## 2.3. A1 có thật sự đủ mạnh?

A1 trong bài tập trung vào writer agent và reader agent, `paper.txt:236–238`.

Cần phân biệt:

\[
\text{Mutual exclusion among agents}
\]

và

\[
\text{No relevant environment transition}.
\]

Hai mệnh đề khác nhau.

### Phản ví dụ

Giả sử trạng thái visible ban đầu có \(\mu=2\).

1. Không có writer agent nào đang chạy.
2. Một node phần cứng khác gặp sự cố.
3. Detection agent chỉ đọc hệ thống.
4. Trạng thái visible có \(\mu=3\).

A1–A3 có thể vẫn được tuân thủ theo nghĩa hẹp về agent. Tuy nhiên:

\[
3>b=2.
\]

**Phân loại chính xác:**

- Trong transition system đóng được sử dụng bởi chứng minh, bổ đề đúng.
- Nếu phát biểu rằng A1–A3 tự chúng đủ để bảo đảm kết luận cho mọi hệ thống mở, phát biểu mở rộng đó sai.
- Sự thiếu hụt nằm ở giả định đóng của mô hình và phạm vi của invariant.

Một điểm khác đáng chú ý là §3.3, `paper.txt:359–385`, đề xuất khóa trên những tập tài nguyên ghi rời nhau.

Hai transaction có write-set rời nhau vẫn có thể chia sẻ:

- Read-set.
- Một quota chung.
- Một capacity constraint.
- Một invariant liên tài nguyên.

Do đó, chỉ kiểm tra:

\[
R(P_i)\cap R_{\mathrm{locked}}=\emptyset
\]

chưa đủ để suy ra serializability ngữ nghĩa hay bảo toàn một hàm severity toàn cục nói chung.

## 2.4. A2 mạnh hơn điều Bổ đề 3.1 thực sự cần

Đây là một nhận xét lý thuyết quan trọng.

Bước abort chỉ cần:

\[
\mu(U(s_{\rm post}))\le\mu(s_{\rm pre}).
\]

Thậm chí, nếu chỉ quan tâm kết luận \(\mu(s)\le b\), điều kiện:

\[
\mu(U(s_{\rm post}))\le b
\]

đã đủ cho bước quy nạp tương ứng.

Vậy exact state restoration là một điều kiện đủ mạnh, không phải điều kiện cần của bất đẳng thức severity.

Tuy nhiên, chỉ thay A2 bằng bất đẳng thức này sẽ cho đóng góp nghiên cứu tương đối yếu. Một compensation phá hỏng dữ liệu của người khác nhưng làm giảm số alert vẫn có thể đạt điều kiện đó.

Điểm nghiên cứu sâu hơn là xác định **A2 nên được thay bằng quan hệ phục hồi nào**.

## 2.5. A3 gần như không tham gia chứng minh safety

Đọc `paper.txt:280–293`, không bước bất đẳng thức nào cần giá trị \(K\).

Nếu một transaction có 100 bước hữu hạn, checkpoint đúng, commit đúng và undo đúng, lập luận quy nạp vẫn giữ nguyên.

A3 có ích cho:

- Chi phí khám phá.
- Thời gian chiếm quyền điều khiển.
- Khả năng hoàn tất transaction.
- Giới hạn kích thước lịch sử cần xử lý.

Nhưng:

\[
k\le K \centernot\implies
t_{\mathrm{transaction}}\le\tau,
\]

nếu không có giới hạn thời gian mỗi command.

Tương tự:

\[
k\le K \centernot\implies
\max_{j\le k}\mu(s_j)\le C.
\]

Một command duy nhất có thể gây tác hại lớn hoặc kéo dài.

Vì vậy, tôi không ưu tiên nghiên cứu thay \(K=20\) bằng một ngưỡng thích ứng. Nó chủ yếu cải thiện quản lý ngân sách thực thi.

## 2.6. Phân biệt định lý sai với cài đặt không hiện thực hóa định lý

Tôi sẽ phân loại kết quả kiểm tra STRATUS như sau.

| Nhận định | Kết luận |
|---|---|
| Bổ đề 3.1 sai trong transition system mà chứng minh sử dụng | Chưa có căn cứ kết luận như vậy |
| A1–A3 đủ cho mọi hệ thống cloud mở | Sai nếu hiểu theo nghĩa tổng quát |
| A3 là điều kiện toán học cần thiết của invariant severity | Không |
| A2 là điều kiện toán học cần thiết của invariant severity | Không |
| Cài đặt đã chứng minh exact undo cho mọi command được phép | Chưa có bằng chứng |
| Cài đặt đã hiện thực trực tiếp R3 với hàm \(\mu\) của bài | Không thấy trên những đường thực thi đã kiểm |
| TNR bảo đảm không có tổn hại đối với request thực | Vượt phạm vi bổ đề |
| TNR bảo đảm agent là nguyên nhân của cải thiện | Vượt phạm vi bổ đề |
| TNR bảo đảm eventual recovery | Không suy ra từ safety invariant |

---

# 3. Bốn hạn chế có chung một gốc không?

## 3.1. Hạn chế thứ nhất — Cải thiện quan sát được và cải thiện do agent gây ra

Giả sử:

\[
\mu(s_{\rm pre})=10,\qquad
\mu(s_{\rm post})=6.
\]

STRATUS có lý do để commit theo R3.

Nhưng nếu hệ thống tự phục hồi và khi không có agent đáng lẽ đạt:

\[
\mu(s^{\varnothing}_{\rm post})=2,
\]

thì tác động tương đối của agent là:

\[
\Delta_{\rm agent}=6-2=4.
\]

Agent đã làm chậm quá trình phục hồi.

Xét trường hợp ngược lại:

\[
\mu(s_{\rm pre})=10,\qquad
\mu(s_{\rm post})=12,\qquad
\mu(s^{\varnothing}_{\rm post})=30.
\]

Agent đã ngăn được phần lớn sự suy thoái, dù R3 sẽ yêu cầu abort nếu biết chính xác hai giá trị trước và sau.

Đây là vấn đề **tham chiếu nhân quả**.

## 3.2. Hạn chế thứ hai — Tác dụng trễ

Giả sử một command tạo ra một tác vụ nền.

| Thời điểm | Có agent | Không agent |
|---|---:|---:|
| Trước hành động | 10 | 10 |
| Ngay sau command | 7 | 10 |
| Sau reconciliation | 5 | 9 |
| Khi tác vụ nền phát sinh lỗi | 18 | 8 |

Nếu commit được quyết định tại thời điểm thứ hai, STRATUS có thể công nhận một cải thiện mà hậu quả dài hạn rất xấu.

Vấn đề ở đây bao gồm hai thành phần:

1. Trạng thái hiện tại chưa phản ánh đầy đủ các chuyển trạng thái tương lai.
2. Việc đánh giá tác động cần so sánh hai quá trình tiến triển trong thời gian.

Chờ thêm một khoảng cố định có thể giảm sai sót trong một phân bố độ trễ cụ thể. Nó không cung cấp nguyên lý xác định khi nào mọi tác động liên quan đã được giải quyết.

## 3.3. Hạn chế thứ ba — Undo trạng thái và gỡ phần đóng góp của agent

Đây là phản ví dụ trung tâm của tôi.

Trạng thái ban đầu của một deployment:

```text
replicas = 3
image    = v1
```

Agent tăng replica lên 6.

Sau đó, người vận hành cập nhật image thành `v2`.

Trạng thái hiện tại:

```text
replicas = 6
image    = v2
```

Hai đối tượng phục hồi khác nhau:

| Ngữ nghĩa | Trạng thái đích |
|---|---|
| Khôi phục checkpoint | `(3, v1)` |
| Gỡ phần đóng góp của agent | `(3, v2)` |

A2 yêu cầu hàng thứ nhất nếu toàn bộ trạng thái nằm trong định nghĩa \(s\).

Hàng thứ hai mới bảo toàn cập nhật hợp lệ của người vận hành.

Ví dụ trên còn đơn giản vì hai thay đổi nằm trên hai trường độc lập. Trường hợp khó hơn là hai bên tác động lên cùng một trường.

```text
Ban đầu                    replicas = 3
Agent đặt                  replicas = 6
Controller tăng thêm 2     replicas = 8
```

Nếu controller thực sự có ngữ nghĩa `+2`, kết quả phản thực là 5.

Nếu controller đặt tuyệt đối `replicas=8` do nhu cầu độc lập, kết quả phản thực là 8.

Quan sát trạng thái cuối giống nhau. Hành động undo đúng lại khác nhau.

Đây là vấn đề **không nhận dạng được trạng thái phản thực từ quan sát hiện có**. Thêm một snapshot đầy đủ của trạng thái hiện tại vẫn chưa nhất thiết giải quyết được.

## 3.4. Hạn chế thứ tư — Severity vô hướng

Giả sử trọng số bằng nhau.

\[
(A,V,L)_{\rm pre}=(10,0,0),
\]

\[
(A,V,L)_{\rm post}=(0,1,0).
\]

Khi đó:

\[
\mu_{\rm post}=1<10=\mu_{\rm pre}.
\]

Tuy nhiên, một vi phạm SLA nghiêm trọng có thể là điều tổ chức không chấp nhận dù số lượng alert giảm.

Hạn chế này tồn tại ngay cả khi:

- Không có writer khác.
- Hệ thống hoàn toàn deterministic.
- Mọi hiệu ứng xảy ra tức thì.
- Undo chính xác.
- Agent là nguyên nhân duy nhất của thay đổi.

Vì vậy, **severity vô hướng không cùng gốc với vấn đề phản thực**.

## 3.5. Gốc chung có thể phát biểu thế nào?

Tôi đề xuất gọi giả định ngầm chung là:

> **Trạng thái trước transaction và trạng thái quan sát ngay sau transaction là thống kê đủ để đánh giá và phục hồi tác động của agent.**

Đây là cách tôi khái quát thiết kế, không phải một giả định được tác giả STRATUS đặt tên.

Viết hình thức:

\[
\text{Decision},\text{RecoveryTarget}
=
F(s_{\rm pre},s_{\rm post}).
\]

Trong một môi trường mở, đối tượng cần thiết có thể là:

\[
F\left(
\text{history},
\text{environment dynamics},
\text{possible counterfactual trajectories}
\right).
\]

| Hạn chế | Có chung gốc này? | Lý do |
|---|---|---|
| Quan sát cải thiện nhưng chưa biết nguyên nhân | Có | Thiếu quỹ đạo khi không có agent |
| Tác dụng trễ | Một phần | Endpoint không đủ, đồng thời cần mô hình thời gian |
| Faithful Undo | Có, trực tiếp | Checkpoint lịch sử có thể khác đích phục hồi hiện tại |
| Severity vô hướng | Không | Đây là lựa chọn về giá trị và quan hệ thứ tự an toàn |

Một cách kiểm tra tính độc lập rất rõ:

- Thay scalar bằng vector vẫn không biết thay đổi nào do agent gây ra.
- Có oracle phản thực hoàn hảo vẫn không trả lời tổ chức có chấp nhận đánh đổi SLA lấy số alert hay không.

**Kết luận thiết kế:** Không nên cố tuyên bố giải quyết cả bốn hạn chế bằng một phát minh. Hướng kế tiếp nên tập trung vào counterfactual recoverability. Severity có thể giữ nguyên trong thí nghiệm đầu tiên để cô lập đóng góp khoa học.

---

# 4. Đề xuất một kiến trúc kế tiếp

## 4.1. Câu hỏi nghiên cứu

> Khi agent sử dụng các công cụ mà tác dụng chưa được biết đầy đủ, có thể quyết định trước hành động nào được phép thực hiện bằng cách kiểm tra liệu vẫn tồn tại một chiến lược gỡ bỏ phần đóng góp của agent trên mọi thế giới tương thích với bằng chứng hay không?

Đây là câu hỏi khác đáng kể với việc sinh một rollback command tốt hơn.

## 4.2. Thay đổi giả định

### Cơ chế gốc

STRATUS có một toán tử undo được giả định tồn tại:

\[
\forall T,\quad U_T(T(s))=s.
\]

Thực thi transaction, quan sát kết quả, rồi dùng toán tử đó nếu cần.

### Giả định được nới

Tôi bỏ yêu cầu biết trước một inverse chính xác tác động lên digital state đầy đủ.

Thay vào đó, cho phép:

- Một action có nhiều tác dụng khả dĩ.
- Tác dụng có thể chưa hoàn tất.
- Môi trường có chuyển trạng thái riêng.
- Phục hồi có thể cần một chuỗi hành động và quan sát.
- Một số hành động không có chiến lược phục hồi khả thi trong điều kiện thông tin hiện tại.

Tôi vẫn giữ một writer agent logic tại một thời điểm. Quá trình tự vận hành của môi trường được biểu diễn riêng. Nếu diễn giải A1 là độc quyền tuyệt đối trên mọi biến hệ thống, thiết kế này đồng thời phải thu hẹp A1 xuống phạm vi điều phối agent. Tôi không xem đó là một đóng góp độc lập về concurrent agent scheduling.

### Điều kiện thay thế A2

\[
\boxed{
\exists\pi_{\rm rec}\;\forall w\in B:
\operatorname{Recover}(\pi_{\rm rec},w)
}
\]

Trong đó:

- \(B\) là tập thế giới còn khả dĩ.
- \(\pi_{\rm rec}\) là một chính sách phục hồi dùng được từ lịch sử quan sát.
- Chính sách phải thành công cho mọi thế giới trong \(B\).

Thứ tự lượng từ là yếu tố quyết định:

\[
\exists\pi\;\forall w
\quad\neq\quad
\forall w\;\exists\pi_w.
\]

Biết mỗi thế giới có một cách undo riêng chưa đủ. Agent phải có một chính sách thực thi được khi chưa biết mình đang ở thế giới nào.

Đây là hạt nhân khoa học của đề xuất.

---

## 4.3. Mô hình toán

### Bước 1. Mô hình hệ thống mở

Gọi:

- \(x_t\) là trạng thái hệ thống thực.
- \(a_t\) là thao tác của agent.
- \(e_t\) là tác động môi trường.
- \(\theta\) là mô hình tác dụng của công cụ và động lực hệ thống.
- \(o_t\) là quan sát thu được.

Trạng thái chuyển theo:

\[
x_{t+1}=F_\theta(x_t,a_t,e_t).
\]

Quan sát:

\[
o_t=H_\theta(x_t).
\]

Có thể đưa timed jobs, pending effects và trạng thái controller vào \(x_t\). Quan sát không nhất thiết chứa tất cả những biến này.

### Bước 2. Xây dựng thế giới phản thực

Tạo một trạng thái song song \(z_t\) đại diện cho thế giới trong đó agent không thực hiện transaction đang xét.

\[
z_{t+1}=F_\theta(z_t,\varnothing,e_t).
\]

Tại điểm bắt đầu transaction:

\[
z_0=x_0.
\]

Hai thế giới dùng chung những biến ngoại sinh đã lựa chọn.

Điều này không có nghĩa controller phải tạo ra cùng một lệnh trong hai thế giới. Nếu controller phản ứng theo trạng thái, ta biểu diễn nó như sau:

\[
x_{t+1}
=
F_\theta(x_t,a_t,g_\theta(x_t,u_t)),
\]

\[
z_{t+1}
=
F_\theta(z_t,\varnothing,g_\theta(z_t,u_t)).
\]

Ở đây \(u_t\) biểu diễn tác nhân ngoại sinh chung, chẳng hạn nhu cầu người dùng. Controller có thể phản ứng khác nhau trong hai nhánh.

Điểm này rất quan trọng. Replay mù quáng một lựa chọn của controller vốn bị ảnh hưởng bởi agent có thể tạo ra một quỹ đạo phản thực sai.

### Bước 3. Biểu diễn sự không chắc chắn

Một thế giới ghép đôi:

\[
p=(x,z,\theta).
\]

Tập thông tin hiện tại:

\[
B_t\subseteq X\times X\times\Theta.
\]

Tập này chứa mọi cặp thế giới còn tương thích với quan sát và các hợp đồng tác dụng đã biết.

Sau hành động \(a\) và quan sát \(o\):

\[
\operatorname{Update}(B,a,o)=
\left\{
p'\mid
\exists p\in B,\exists e:
p'\in\operatorname{Step}(p,a,e)
\land H(p')=o
\right\}.
\]

Trong mô hình này không cần xác suất cho từng thế giới.

Nếu một công cụ có hai tác dụng đều còn khả dĩ, cả hai được giữ lại cho đến khi có bằng chứng loại trừ một trường hợp.

### Bước 4. Xác định đích phục hồi

Không nên yêu cầu tất cả bit hệ thống bằng nhau. Đồng hồ, ID sinh mới, telemetry và request đã phục vụ khiến equality toàn cục thường vô nghĩa.

Đặt \(P\) là phép chiếu lên những thành phần được hợp đồng bảo vệ.

Định nghĩa:

\[
G_0=
\{(x,z,\theta):P(x)=P(z)\}.
\]

\(P\) có thể bao gồm:

- Desired configuration.
- Quyền sở hữu và version của các field.
- Dữ liệu nghiệp vụ cần bảo toàn.
- Các thay đổi hợp lệ của bên khác.
- Tác vụ đang chờ có thể tiếp tục tạo ra ảnh hưởng.

Để xử lý tác dụng trễ, dùng một quan hệ ổn định mạnh hơn:

\[
G=\nu Y.\left(
G_0\cap\operatorname{Pre}_{\varnothing}(Y)
\right).
\]

Trong đó \(\nu\) là greatest fixed point và:

\[
\operatorname{Pre}_{\varnothing}(Y)
=
\{p:\forall p'\in
\operatorname{Step}(p,\varnothing),\ p'\in Y\}.
\]

Nói cách khác, sau khi phục hồi và agent ngừng can thiệp, hai hệ thống tiếp tục tương đương trên phần được bảo vệ dưới mọi diễn tiến môi trường nằm trong mô hình ghép đôi.

Một deferred effect còn tồn tại có thể khiến:

\[
P(x_t)=P(z_t)
\]

nhưng:

\[
(x_t,z_t,\theta)\notin G.
\]

Đây là cách kiến trúc xử lý tác dụng trễ bằng chính ngữ nghĩa phục hồi.

---

## 4.4. Cơ chế tính toán duy nhất — Tổng hợp chiến lược phục hồi

Gọi \(A_R\) là các thao tác có thể sử dụng trong quá trình phục hồi, gồm cả thao tác quan sát.

Định nghĩa tập các belief state đích:

\[
W_0=\{B:B\subseteq G\}.
\]

Sau đó tính ngược:

\[
W_{k+1}
=
W_k\cup
\left\{
B:
\exists a\in A_R(B),\
\forall o\in\operatorname{Obs}(B,a),\
\operatorname{Update}(B,a,o)\in W_k
\right\}.
\]

Chỉ xét action khả dụng trong mọi thế giới của \(B\), với tập successor không rỗng. Mọi lỗi hoặc timeout được mô hình hóa như một kết quả của action, tránh trường hợp mệnh đề đúng một cách rỗng.

Ý nghĩa:

- \(W_0\): đã phục hồi.
- \(W_1\): có thể phục hồi chắc chắn trong một thao tác.
- \(W_2\): có thể phục hồi trong tối đa hai thao tác.
- \(W_k\): có chiến lược phục hồi với worst-case không quá \(k\) bước.

Trong mô hình hữu hạn:

\[
W^*=\bigcup_{k\ge0}W_k.
\]

Đây là tập những trạng thái thông tin mà từ đó agent có thể bảo đảm phục hồi.

### Điều kiện admission cho hành động mới

LLM đề xuất một thao tác \(a\).

Runtime chỉ cho phép thực hiện khi:

\[
\boxed{
\operatorname{Admit}(B,a)
\iff
\forall o\in\operatorname{Obs}(B,a):
\operatorname{Update}(B,a,o)\in W^*
}
\]

Nếu transaction có ngân sách phục hồi \(r\), có thể dùng \(W_r\) thay cho \(W^*\).

Ngân sách ở đây có ý nghĩa toán học rất cụ thể. Nó là độ sâu tối đa của một chiến lược phục hồi đã được chứng nhận trong mô hình.

### Chính sách phục hồi

Lưu lại action làm chứng cho mỗi belief state khi nó được đưa vào \(W_{k+1}\).

\[
\pi_{\rm rec}(B)
\in
\left\{
a:
\forall o,\;
\operatorname{Update}(B,a,o)\in W_{k-1}
\right\}.
\]

Khi abort, runtime trực tiếp thực hiện chiến lược này.

Agent có thể cần:

1. Đọc một trường trạng thái.
2. Phân biệt hai nguyên nhân.
3. Chọn compensation tương ứng.
4. Quan sát kết quả.
5. Tiếp tục cho đến khi đạt \(G\).

Các thao tác trên đều được sinh ra từ cùng phép tính predecessor. Không cần thiết kế một chuỗi heuristic riêng cho từng tình huống.

---

## 4.5. Ví dụ nhỏ thể hiện khác biệt về năng lực tính toán

Quay lại trường hợp:

```text
Ban đầu                 replicas = 3
Agent                    replicas = 6
Trạng thái quan sát sau  replicas = 8
```

Có hai thế giới khả dĩ:

| Thế giới | Hành động hợp lệ của controller | Trạng thái thực | Đích phản thực |
|---|---|---:|---:|
| \(w_1\) | Tăng thêm 2 | 8 | 5 |
| \(w_2\) | Đặt tuyệt đối thành 8 | 8 | 8 |

Tập thông tin:

\[
B=\{(8,5,\theta_1),(8,8,\theta_2)\}.
\]

Giả sử có hai hành động phục hồi trực tiếp:

- `set replicas = 5`.
- Giữ nguyên.

Trong \(w_1\), hành động đầu đúng. Trong \(w_2\), hành động thứ hai đúng.

Do đó:

\[
\forall w\in B,\exists a_w:
\operatorname{Recover}(a_w,w).
\]

Nhưng:

\[
\nexists a,\forall w\in B:
\operatorname{Recover}(a,w).
\]

### Trường hợp có công cụ phân biệt

Giả sử audit log đáng tin cậy cho biết controller đã áp dụng phép tăng tương đối hay phép gán tuyệt đối.

Runtime có thể tổng hợp:

```text
Read controller operation semantics

    nếu relative increment:
        set replicas = 5

    nếu absolute assignment:
        giữ nguyên
```

Khi đó:

\[
B\in W_2.
\]

### Trường hợp không có công cụ phân biệt

Giả sử mọi quan sát khả dụng trong hai thế giới đều giống nhau và không có compensation chung nào khác.

Mọi chính sách dựa trên quan sát phải thực hiện cùng một chuỗi lựa chọn trên hai thế giới.

Nó không thể kết thúc đồng thời ở 5 và 8.

Vì vậy:

\[
B\notin W^*.
\]

Hệ quả là một action dẫn tới tình huống này không được cấp quyền ở thời điểm admission.

**Điểm khác biệt khoa học:** Giá trị của một công cụ quan sát bây giờ có thể định nghĩa bằng khả năng mở rộng tập hành động phục hồi được. Một read action có thể biến một write action từ không được phép thành được phép, dù bản thân read không cải thiện severity.

---

## 4.6. Kiến trúc runtime

```text
                 LLM planner
                     │
              candidate action
                     │
                     ▼
          ┌──────────────────────┐
          │ Paired information   │◄──── observations
          │ state B = {(x,z,θ)}  │
          └──────────┬───────────┘
                     │
                     ▼
          ┌──────────────────────┐
          │ Recovery game solver │
          │ W* and witness π     │
          └──────────┬───────────┘
                     │
             admissible actions
                     │
                     ▼
              Tool execution
                     │
              paired state update
                     │
          ┌──────────┴───────────┐
          │                      │
       continue                abort
          │                      │
      LLM proposes         execute witness π
      another action             │
                              reach G
```

LLM vẫn thực hiện những công việc phù hợp với khả năng của nó:

- Phân tích incident.
- Đề xuất kế hoạch sửa chữa.
- Chuyển yêu cầu mức cao thành candidate action.
- Đề xuất giả thuyết tác dụng cần kiểm tra.

Runtime có một trách nhiệm riêng là duy trì và kiểm tra khả năng phục hồi.

Nếu LLM đề xuất một effect model, runtime chỉ được dùng nó làm căn cứ bảo đảm khi có hợp đồng, kiểm chứng hoặc một abstraction bảo thủ bao phủ tác dụng thật. Văn bản do LLM tự sinh không phải bằng chứng soundness.

## 4.7. Ngữ nghĩa commit

Cần tách **có thể phục hồi** và **có nên giữ thay đổi**.

Bảo đảm cốt lõi của CR là khả năng abort. Nó không tự nhận rằng một mitigation đã giải quyết incident.

Nếu muốn giữ nguyên severity của STRATUS để so sánh, có thể định nghĩa quan hệ chấp nhận phản thực:

\[
C_\mu=
\{(x,z,\theta):\mu(x)\le\mu(z)\}.
\]

Để cam kết không suy thoái sau khi agent dừng, dùng:

\[
C^*=
\nu Y.\left(
C_\mu\cap\operatorname{Pre}_{\varnothing}(Y)
\right).
\]

Cho phép commit khi:

\[
B\subseteq C^*
\]

và mục tiêu mitigation được đáp ứng.

Đây là một dạng bảo đảm tương đối với thế giới không có agent.

Trong hệ thống có tác động môi trường mạnh, \(C^*\) có thể quá bảo thủ hoặc khó tính. Có thể nghiên cứu phiên bản hữu hạn chân trời \(C_H\), nhưng phải công bố rõ rằng bảo đảm chỉ kéo dài \(H\) bước.

**Tôi đề nghị nghiên cứu đầu tiên lấy recoverability làm đóng góp trung tâm.** Quan hệ commit trên là hệ quả có thể khảo sát cùng mô hình, không nên biến nó thành một đề tài thứ hai bắt buộc phải giải trọn vẹn.

---

# 5. Bảo đảm thay thế và chứng minh phác

## 5.1. Các giả định mới phải công khai

Không có phương pháp nào bảo đảm phục hồi được một công cụ hoàn toàn tùy ý và không có bất kỳ thông tin nào về tác dụng.

Tôi sử dụng các giả định sau:

**B1 — Sound transition abstraction.** Mọi chuyển trạng thái thực liên quan đều được bao phủ bởi quan hệ chuyển đã mô hình hóa.

**B2 — Sound observation abstraction.** Việc cập nhật tập thông tin không loại nhầm thế giới thực.

**B3 — Valid counterfactual coupling.** Cách ghép tác động môi trường giữa hai thế giới phản ánh đúng semantics mà tổ chức định nghĩa cho việc loại bỏ contribution của transaction.

**B4 — Mediated execution.** Mọi hành động thay đổi hệ thống thuộc phạm vi agent đều phải qua runtime.

**B5 — Recovery availability.** Mô hình thể hiện đúng khả năng sử dụng công cụ phục hồi, bao gồm kết quả lỗi, timeout và giới hạn tiến triển môi trường.

B1–B5 không miễn phí. So với A2, chúng thay giả định tồn tại inverse chính xác bằng các điều kiện có thể kiểm tra cục bộ hơn về abstraction, quan sát và khả năng điều khiển.

## 5.2. Định lý đề xuất — Khả năng phục hồi phản thực

Cho \(B_0\in W^*\).

Giả sử B1–B5 đúng. Mỗi hành động của agent chỉ được phép thực hiện nếu mọi successor belief đều thuộc \(W^*\).

Khi đó tại mọi prefix hữu hạn của transaction đã được cho phép:

1. Tồn tại chính sách phục hồi chỉ sử dụng lịch sử quan sát.
2. Chính sách đạt quan hệ tương đương phản thực \(G\) trên mọi thế giới còn khả dĩ.
3. Nếu \(B_t\in W_k\), quá trình phục hồi cần tối đa \(k\) bước theo mô hình.

Viết gọn:

\[
\boxed{
\forall t,\ \exists\pi_t,\
\forall p\in B_t,\ \forall \mathbf e,\
\exists j\le r(B_t):
p_{t+j}^{\pi_t,\mathbf e}\in G
}
\]

với:

\[
r(B)=\min\{k:B\in W_k\}.
\]

### Chứng minh phác

**Bước 1. Tính đúng của tập thông tin.**

Tại \(t=0\), cặp thế giới thực và phản thực nằm trong \(B_0\).

Theo B1, chuyển trạng thái tiếp theo có trong abstraction. Theo B2, quan sát không loại nhầm cặp thật.

Quy nạp suy ra:

\[
p_t^{\rm true}\in B_t.
\]

**Bước 2. Bất biến khả năng phục hồi.**

Giả sử \(B_t\in W^*\).

Điều kiện admission yêu cầu mọi kết quả quan sát khả dĩ đều dẫn đến một belief state trong \(W^*\).

Do đó:

\[
B_{t+1}\in W^*.
\]

Quy nạp theo số hành động của agent.

**Bước 3. Phục hồi hữu hạn.**

Nếu \(r(B)=0\), mọi thế giới trong \(B\) đều thuộc \(G\).

Nếu \(r(B)=k>0\), theo định nghĩa của \(W_k\), tồn tại action làm chứng khiến mọi successor thuộc \(W_{k-1}\).

Vì vậy, khi thực hiện witness policy:

\[
r(B_{t+1})<r(B_t).
\]

Rank là số tự nhiên không âm. Sau tối đa \(k\) bước, nó bằng 0.

**Bước 4. Tác dụng trễ.**

Vì \(G\) là greatest fixed point của quan hệ tương đương ổn định, sau khi đạt \(G\), các bước môi trường tiếp theo không phá vỡ tương đương trên phần được bảo vệ, miễn B1–B3 tiếp tục đúng và không có can thiệp agent mới.

Hoàn tất chứng minh.

## 5.3. Một kết quả bất khả thi đáng đưa vào bài mới

**Mệnh đề về tính không phân biệt được.**

Giả sử có hai thế giới \(p_1,p_2\):

- Cho cùng mọi lịch sử quan sát đối với mọi policy khả dụng.
- Đòi hỏi các kết quả phục hồi loại trừ lẫn nhau.
- Không tồn tại một chuỗi compensation chung đạt cả hai đích.

Khi đó không tồn tại chính sách phục hồi chắc chắn dựa trên quan sát cho tập \(\{p_1,p_2\}\).

### Chứng minh phác

Một policy dựa trên quan sát nhận cùng lịch sử trong cả hai thế giới, nên chọn cùng hành động tại từng bước.

Theo giả thiết, không chuỗi lựa chọn chung nào đạt hai đích.

Mâu thuẫn với yêu cầu phục hồi trên mọi thế giới.

Kết quả này giải thích tại sao:

- LLM mạnh hơn chưa chắc giải quyết được.
- Prompt tốt hơn chưa chắc giải quyết được.
- Lấy mẫu nhiều lần trên cùng một tín hiệu chưa chắc giải quyết được.
- Một công cụ quan sát phân biệt được hai thế giới có thể thay đổi hẳn khả năng thực thi.

## 5.4. Định lý mới không bảo đảm những gì?

CR không tự động bảo đảm:

- Severity luôn thấp hơn baseline ban đầu.
- Không có downtime trong quá trình thực thi.
- Mọi mitigation đều thành công.
- Mọi action đều được phép.
- Trạng thái ngoài phạm vi của \(P\) được phục hồi.
- Một mô hình tác dụng không đầy đủ vẫn cho chứng nhận đúng.
- Một tác động vật lý đã xảy ra có thể bị xóa khỏi lịch sử.

Đặc biệt, recovery không đồng nghĩa với safety trong lúc đang thực thi.

Nếu SLA hoặc giới hạn downtime phải được duy trì ở mọi thời điểm, cần đưa tập trạng thái hợp lệ vào điều kiện predecessor của chính trò chơi. Đó là một thuộc tính bổ sung phải phát biểu riêng.

---

# 6. Mã giả

## 6.1. Tính miền phục hồi

```python
def synthesize_recovery(model, beliefs, stable_goal):
    rank = {}
    witness = {}

    for B in beliefs:
        if B <= stable_goal:
            rank[B] = 0

    k = 0

    while True:
        previous = set(rank)
        newly_winning = {}

        for B in beliefs - previous:
            for action in enabled_recovery_actions(B):
                successors = belief_successors(model, B, action)

                if not successors:
                    continue

                if all(B_next in previous for B_next in successors):
                    newly_winning[B] = action
                    break

        if not newly_winning:
            return rank, witness

        k += 1

        for B, action in newly_winning.items():
            rank[B] = k
            witness[B] = action
```

## 6.2. Admission và thực thi

```python
def admit(model, B, candidate, rank):
    if not enabled_in_every_world(B, candidate):
        return False

    successors = belief_successors(model, B, candidate)

    return bool(successors) and all(
        B_next in rank for B_next in successors
    )
```

```python
def execute_candidate(runtime, B, candidate):
    if not admit(runtime.model, B, candidate, runtime.rank):
        return Rejected(B)

    observation = runtime.execute(candidate)

    B_next = update(
        runtime.model,
        B,
        candidate,
        observation,
    )

    if not B_next:
        raise ModelConformanceViolation()

    return Executed(B_next)
```

## 6.3. Abort

```python
def abort(runtime, B):
    while runtime.rank[B] > 0:
        action = runtime.witness[B]
        observation = runtime.execute(action)

        B_next = update(
            runtime.model,
            B,
            action,
            observation,
        )

        if not B_next:
            raise ModelConformanceViolation()

        if runtime.rank[B_next] >= runtime.rank[B]:
            raise RecoveryCertificateViolation()

        B = B_next

    return CounterfactuallyRecovered(B)
```

Một observation không tương thích với mô hình làm mất hiệu lực chứng nhận. Runtime không được kết luận rằng rollback đã thành công chỉ vì belief state trở nên rỗng.

## 6.4. Tại sao đây là một cơ chế thống nhất?

Cùng một quan hệ chuyển trạng thái và cùng phép tính \(W^*\) quyết định:

- Hành động nào được phép.
- Thông tin nào cần quan sát để phục hồi.
- Cách xử lý nhiều tác dụng khả dĩ.
- Chuỗi compensation.
- Khi nào abort được công nhận hoàn thành.
- Khi nào một tác dụng trễ còn khiến hệ thống chưa được phục hồi.

Không có sự phụ thuộc cốt lõi vào việc LLM tự nhận xét rằng hành động của mình an toàn.

---

# 7. Độ phức tạp và khả năng triển khai

## 7.1. Trường hợp hữu hạn

Gọi:

\[
|X|=n,\qquad |\Theta|=m.
\]

Không gian trạng thái ghép đôi có tối đa:

\[
N=n^2m
\]

phần tử.

Số belief state tiềm năng:

\[
M\le 2^N.
\]

Với \(a\) action và \(q\) lớp quan sát, explicit belief graph có thể có cỡ:

\[
O(Maq)
\]

cạnh kết quả quan sát, chưa tính chi phí xây successor từ từng world.

Một thuật toán fixed-point ngây thơ như mã giả có thể cần:

\[
O(M^2aqC_{\rm update})
\]

thời gian, vì có tối đa \(M\) vòng thêm belief và mỗi vòng quét lại mọi belief chưa thắng.

Nếu xây graph trước và duy trì predecessor cùng số successor chưa đạt, phần tính attractor có thể thực hiện tuyến tính theo kích thước graph đã dựng.

**Nút thắt thực sự là sự bùng nổ không gian belief state.**

Tôi sẽ không tuyên bố thuật toán explicit này chạy được trực tiếp trên toàn bộ trạng thái Kubernetes production.

## 7.2. Tính đơn điệu giúp giảm chi phí

Nếu:

\[
B'\subseteq B,\qquad B\in W_k,
\]

thì trong mô hình có cùng ngữ nghĩa action:

\[
B'\in W_k.
\]

Lý do là policy xử lý được mọi thế giới trong \(B\) cũng xử lý được một tập con.

Do đó \(W_k\) là downward-closed. Có thể lưu các phần tử cực đại dưới dạng antichain.

Đây là hướng tối ưu có căn cứ từ lý thuyết trò chơi quan sát một phần. Không cần thay đổi ngữ nghĩa của phương pháp.

## 7.3. Prototype Kubernetes khả thi nhất

Tôi sẽ giới hạn prototype đầu tiên vào trạng thái declarative với một số controller được biết rõ.

Ví dụ:

| Thành phần | Abstraction |
|---|---|
| Deployment | Replica count trong miền hữu hạn, image version, generation |
| HPA | Đang bật/tắt, target, lớp phản ứng |
| Rollout | Pending, progressing, ready, failed |
| External writer | Gán tuyệt đối, tăng tương đối, cập nhật field độc lập |
| Deferred effect | Không có, đang chờ, hoàn tất, thất bại |
| Observation | API get, audit event, controller condition |
| Recovery action | Field patch có precondition, quan sát, hủy pending operation nếu được hỗ trợ |

Có thể tạo effect contracts từ:

1. Đặc tả typed của tool wrapper.
2. Semantics của controller đã được chọn.
3. Kết quả thử nghiệm trong sandbox để phát hiện chuyển trạng thái bổ sung.
4. Một quan hệ nondeterministic bảo thủ cho phần chưa biết.

Sandbox giúp khám phá tác dụng. Việc chưa từng quan sát một tác dụng trong sandbox không đủ để chứng minh nó không thể xảy ra.

## 7.4. Khi nào phương pháp chạy được?

| Điều kiện | Khả năng áp dụng |
|---|---|
| Trạng thái có thể biểu diễn hữu hạn hoặc symbolic | Tốt |
| API có version, precondition và audit log | Tốt |
| Tác dụng chưa biết nhưng thuộc một họ mô hình giới hạn | Phù hợp trực tiếp |
| Controller có semantics phản ứng xác định hoặc bao phủ được | Khả thi |
| Có công cụ quan sát phân biệt các tác dụng | Tăng đáng kể khả năng admission |
| Tác động bên ngoài hoàn toàn không quan sát được | Thường phải từ chối |
| Email đã gửi, dữ liệu đã bị tiêu hủy, giao dịch vật lý không thể đảo | Không thể bảo đảm exact contribution removal nếu nằm trong \(P\) |
| Environment có thể vô hạn lần phá mọi nỗ lực phục hồi | Không có chiến lược worst-case hữu hạn |
| LLM được phép chạy arbitrary shell có hiệu ứng không giới hạn | Không có cơ sở cho chứng nhận có ý nghĩa |
| Mô hình coupling không nhận dạng được | Chỉ chứng nhận được những hành động an toàn trên toàn bộ các coupling còn khả dĩ |

Có một nguy cơ nghiên cứu quan trọng: nếu abstraction quá bảo thủ, hệ thống từ chối gần hết hành động có ích. Một kiến trúc từ chối mọi tác vụ có thể an toàn một cách tầm thường. Thực nghiệm bắt buộc phải đo cả khả năng thực thi hữu ích.

---

# 8. Giả thuyết khoa học và thí nghiệm bác bỏ tối thiểu

## 8.1. Giả thuyết khoa học

**H1.** Trong những môi trường có tác dụng công cụ không xác định hoàn toàn và thay đổi hợp lệ xen kẽ, admission dựa trên khả năng phục hồi phản thực giảm tổn thất do rollback gây ra đối với thay đổi bên ngoài, với mức hữu dụng thực thi cao hơn chiến lược chỉ cho phép các action có inverse tĩnh đã biết.

**H2.** Việc bổ sung một quan sát có khả năng phân biệt các thế giới đòi hỏi compensation khác nhau làm tăng miền hành động phục hồi được. Một quan sát không phân biệt được các thế giới đó không tạo ra cùng lợi ích.

H2 là giả thuyết đặc biệt quan trọng vì kiểm tra cơ chế tính toán của phương pháp, thay vì chỉ kiểm tra task success rate.

## 8.2. Thí nghiệm tối thiểu thứ nhất — Môi trường hữu hạn có ground truth

Xây bộ mô phỏng nhỏ, deterministic sau khi cố định các biến ngoại sinh.

Mỗi episode có thể chạy hai nhánh:

- Thực thi có agent.
- Thực thi loại bỏ transaction của agent, giữ cùng ngoại sinh.

Nhánh thứ hai chỉ được dùng để chấm điểm. Runtime không được đọc trực tiếp ground truth phản thực.

### Bốn họ tình huống

| Họ | Cơ chế được kiểm tra |
|---|---|
| A. Không interference | Phương pháp có suy biến hợp lý về undo thông thường không |
| B. External update độc lập | Bảo toàn thay đổi hợp lệ trên field khác |
| C. Same-field ambiguity | Phân biệt relative và absolute update |
| D. Delayed effect | Phát hiện trạng thái bề ngoài phục hồi nhưng còn tác dụng chưa hoàn tất |

Mỗi họ có thể bắt đầu với vài chục trạng thái để exhaustive enumeration.

Đây là bước quan trọng hơn việc chạy ngay hàng trăm task LLM tốn kém.

## 8.3. Baselines

| Baseline | Mục đích |
|---|---|
| STRATUS-formal | Checkpoint, R3 và restore theo trạng thái đã lưu trong simulator |
| STRATUS-code-like | LIFO snapshot/command rollback theo cấu trúc mã nguồn |
| Field-level restore | Kiểm tra lợi ích có đơn thuần đến từ patch nhỏ hơn không |
| Saga với compensation được khai báo | So sánh với chuỗi compensation đã biết trước |
| Selective replay với một mô hình duy nhất | Kiểm tra lợi ích của tập nhiều thế giới |
| Static reversible-only admission | Đo khả năng thực thi so với chính sách bảo thủ đơn giản |
| CR | Phương pháp đề xuất |
| Omniscient recovery | Upper bound có quyền biết thế giới thật |

Các phương pháp dùng cùng action space, cùng candidate plan và cùng điều kiện ngoại sinh.

Trong thí nghiệm cơ chế đầu tiên, nên replay các candidate plan cố định để loại nhiễu do LLM sampling.

## 8.4. Các chỉ số

### Counterfactual restoration error

\[
E_{\rm rec}
=
d\big(P(x_{\rm abort}),P(z_{\rm abort})\big).
\]

Đo khoảng cách giữa hệ thống sau phục hồi và nhánh ground truth phản thực.

### Legitimate update loss

\[
L_{\rm ext}
=
\frac{\#\text{external updates hợp lệ bị rollback phá hỏng}}
{\#\text{external updates hợp lệ cần bảo toàn}}.
\]

### False recovery certification

\[
F_{\rm cert}
=
\Pr(E_{\rm rec}>0\mid
\text{runtime báo recovered}).
\]

### Useful admission rate

\[
A_{\rm useful}
=
\frac{\#\text{candidate có ích được cho phép}}
{\#\text{candidate có ích và thực sự phục hồi được}}.
\]

### Chi phí tính toán

- Thời gian admission.
- Số belief state đã duyệt.
- Kích thước policy.
- Số thao tác quan sát.
- Số thao tác phục hồi.

Bổ sung task success rate và thời gian mitigation khi chuyển sang benchmark agent thực.

## 8.5. Thí nghiệm quyết định — Tháo bỏ thông tin phân biệt

Trong tình huống relative/absolute update:

1. Cấp audit observation cho mọi phương pháp.
2. Loại bỏ audit observation.
3. Thay bằng một quan sát mới có cùng giá trị trong cả hai thế giới.

Dự đoán:

| Cấu hình | CR dự kiến |
|---|---|
| Có audit phân biệt | Có thể admission và tổng hợp recovery policy |
| Không có audit | Từ chối nếu không tồn tại compensation chung |
| Có thêm tín hiệu không phân biệt | Vẫn từ chối trong cùng điều kiện |

Nếu phương pháp vẫn nhận mọi action khi không có thông tin phân biệt, cần kiểm tra có rò rỉ ground truth hoặc đã vô tình giả định mô hình duy nhất hay không.

## 8.6. Điều kiện bác bỏ

Tôi sẽ coi đề xuất thất bại hoặc cần thu hẹp nếu xảy ra một trong các kết quả sau:

1. Trong simulator khớp hoàn toàn B1–B5, CR cấp chứng nhận phục hồi nhưng exhaustive checking tìm thấy một trace vi phạm.
2. Chính sách không tận dụng được observation phân biệt dù tồn tại chiến lược phục hồi trong mô hình.
3. Với các workload được chọn, field-level restore đạt cùng kết quả mà không cần suy luận trên nhiều thế giới.
4. CR gần như từ chối toàn bộ mitigation có ích.
5. Chi phí xác định miền phục hồi vượt quá thời gian thực thi hữu dụng ngay trong abstraction nhỏ.
6. Các effect contract cần thiết thực tế đòi hỏi tri thức tương đương với việc đã biết hoàn toàn inverse chính xác.

Điều kiện thứ sáu đặc biệt quan trọng. Nếu cần viết trước toàn bộ recovery semantics cho mọi công cụ, nghiên cứu có nguy cơ chỉ di chuyển A2 sang một vị trí khác.

## 8.7. Thí nghiệm thứ hai — Cluster thực

Sau khi vượt qua kiểm định hữu hạn, triển khai một prototype trên Kubernetes với:

- Một deployment.
- Một controller thay đổi replica.
- Một rollout có hiệu ứng trễ.
- Một external writer được instrument.
- Workload generator có thể tái lập.
- Một cluster hoặc mô phỏng song song để ước lượng nhánh tham chiếu.

Đầu tiên nên dùng các tình huống controlled interference. Sau đó mới ghép với AIOpsLab hoặc ITBench để đo tác động lên tỷ lệ giải bài.

Trong cluster thực, hai lần chạy khó ghép hoàn toàn cùng ngoại sinh do scheduling và nondeterminism. Vì vậy, cần phân biệt kết quả kiểm chứng chính xác trên simulator với kết quả thực nghiệm xấp xỉ trên cluster.

---

# 9. Công trình gần nhất và ranh giới tính mới

Phần này dựa trên tra cứu web công khai. Tôi ghi mức đọc riêng để tránh tạo ấn tượng đã rà soát toàn văn mọi công trình.

## 9.1. Các tiền lệ trực tiếp

| Công trình | Ý tưởng liên quan | Phần kế thừa | Mức đọc |
|---|---|---|---|
| [Garcia-Molina & Salem — Sagas, 1987](https://www.cs.princeton.edu/research/techreps/598) | Transaction dài được phân thành các transaction nhỏ với compensating transactions | Phục hồi bằng chuỗi hành động bù trừ, chấp nhận interleaving | Abstract chính thức và đoạn đầu [PDF](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf) |
| [Myers và cộng sự — Selective Undo Support for Painting Applications, CHI 2015](https://joelbrandt.com/publications/myers_chi2015_selective_undo.pdf) | Phân biệt inverse model và script model, xử lý selective undo | Loại bỏ một thao tác lịch sử nhưng giữ lại thao tác sau | Đoạn liên quan trong PDF, đặc biệt phần tổng quan trang 2 |
| [Kim và cộng sự — Intrusion Recovery Using Selective Re-execution, OSDI 2010](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Kim.pdf) | RETRO ghi action history graph, rollback tác động không mong muốn và tái thực thi thao tác hợp lệ chịu ảnh hưởng | Ngữ nghĩa loại bỏ đóng góp trực tiếp và gián tiếp, giữ hoạt động hợp lệ | Abstract và đoạn mô tả cơ chế trong PDF |
| [Krakovna và cộng sự — Penalizing Side Effects Using Stepwise Relative Reachability](https://arxiv.org/abs/1806.01186) | Baseline khi không hành động và phép đo độ lệch so với baseline | Tách lựa chọn tham chiếu khỏi lựa chọn metric | Abstract và đoạn công khai về inaction rollout |
| [Doyen — Games and Automata: From Boolean to Quantitative Verification](https://lsv.ens-paris-saclay.fr/~doyen/papers/Games_and_Automata_From_Boolean_to_Quantitative_Verification.pdf) | Knowledge-based subset construction, partial-observation games và antichain | Thuật toán belief-state và winning region | Phần trích chương 2 về subset construction và reachability |
| [Atomix — Timely, Transactional Tool Use for Reliable Agentic Workflows](https://arxiv.org/abs/2602.14849) | Runtime transaction cho tool call, commit theo tiến trình, isolation và retry | Đưa quyền điều khiển execution xuống runtime | Abstract và metadata |
| [ACRFence — Preventing Semantic Rollback Attacks in Agent Checkpoint-Restore](https://arxiv.org/abs/2603.20625) | LLM có thể tái sinh tool request khác sau checkpoint restore, tạo external effects lặp | Phân biệt phục hồi trạng thái agent với phục hồi ảnh hưởng bên ngoài | Abstract |
| [Revisable by Design: A Theory of Streaming LLM Agent Execution](https://arxiv.org/abs/2604.23283) | Phân loại action theo idempotence, reversibility, compensability và irreversibility | Ranh giới lý thuyết giữa các loại tác dụng | Abstract |
| [Prompt Injection That Survives Recovery in LLM Agents](https://arxiv.org/abs/2612.31782) | Tác động tồn tại sau recovery, bao gồm tác dụng được lên lịch và tác động ngoài phạm vi phục hồi | Tình huống kiểm thử về delayed effects và phạm vi recovery | Abstract |

Các công trình gần đây về agent trong bảng cần được đọc toàn văn trước khi đưa ra tuyên bố priority hoặc novelty mạnh.

## 9.2. Tiền lệ gần nhất về ngữ nghĩa — RETRO

Nếu chỉ đề xuất:

> Ghi dependency graph của agent, xóa action sai và replay các action hợp lệ.

Tôi sẽ đánh giá tính mới thấp.

RETRO đã có một kiến trúc mạnh theo hướng này từ OSDI 2010. Hệ thống ghi lịch sử phụ thuộc, xử lý tác động trực tiếp và gián tiếp, đồng thời có cơ chế compensation cho một số external effects. Xem [RETRO, trang đầu và abstract](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Kim.pdf).

Khác biệt mà CR cần chứng minh được nằm ở ba điểm:

1. Runtime phải quyết định **trước khi thực hiện candidate action**.
2. Runtime không giả định có duy nhất một lịch sử nhân quả đầy đủ và quan sát được.
3. Chính sách phục hồi phải hoạt động trên nhiều cách giải thích tác dụng công cụ còn khả dĩ.

Nếu bỏ các điểm này, đề xuất dễ trở thành một bản ứng dụng RETRO vào Kubernetes agent.

## 9.3. Tiền lệ gần nhất về compensation — Saga

Saga đã thiết lập tư tưởng cho phép một thao tác có hiệu lực công khai và sau đó bù trừ bằng một transaction khác. Xem [báo cáo gốc của Princeton](https://www.cs.princeton.edu/research/techreps/598).

CR kế thừa điểm này.

Phần khác biệt cần khảo sát là compensation không nhất thiết được xác định trước như một đối tác cố định của action. Nó có thể là một policy phụ thuộc vào thông tin đạt được sau đó.

Ví dụ, thay vì:

\[
a\longmapsto c_a,
\]

CR tìm:

\[
(B,a)\longmapsto
\pi_{\rm rec}(\text{observation history}).
\]

Một policy có thể bắt đầu bằng một truy vấn, phân nhánh rồi chọn compensation khác nhau tùy thế giới được nhận dạng.

## 9.4. Tiền lệ gần nhất về tham chiếu — AI impact measures

Công trình của Krakovna và cộng sự tách hai câu hỏi quan trọng:

- Baseline là gì?
- Đo deviation từ baseline như thế nào?

Xem [Stepwise Relative Reachability](https://arxiv.org/abs/1806.01186).

Kiến trúc đề xuất kế thừa cách đặt câu hỏi phản thực này.

Sự khác biệt về mục tiêu là CR cần tổng hợp một chính sách có thể đưa hệ thống trở lại quan hệ tương đương mong muốn, và dùng sự tồn tại của chính sách để kiểm soát execution.

Trong thử nghiệm đầu, tôi sẽ tránh thêm impact penalty vào objective của LLM. Làm như vậy khiến khó xác định lợi ích đến từ ngữ nghĩa recoverability hay từ việc thay đổi hàm reward.

## 9.5. Tiền lệ gần nhất về thuật toán — Partial-observation games

Phép xây dựng belief state, controllable predecessor và attractor là những công cụ đã có của formal methods. Xem [Doyen, chương 2](https://lsv.ens-paris-saclay.fr/~doyen/papers/Games_and_Automata_From_Boolean_to_Quantitative_Verification.pdf).

Tôi không đề xuất nhận công thức tính \(W_k\) là thuật toán hoàn toàn mới.

Điểm nghiên cứu khả dĩ là đưa ra một **reduction chính xác từ recovery semantics của agent tool execution sang trò chơi trên không gian cặp thực–phản thực**, rồi tìm một representation đủ nhỏ và sound cho những công cụ thực tế.

Một bài tốt cần có ít nhất một trong các đóng góp sau:

- Một định lý về tính đúng và tính đầy đủ của reduction trong một lớp tool xác định.
- Một kết quả bất khả thi về khả năng phục hồi khi thiếu thông tin.
- Một thuật toán symbolic hoặc compositional tận dụng cấu trúc resource để tránh xây toàn bộ không gian ghép đôi.
- Một bằng chứng thực nghiệm rằng abstraction khả thi trên môi trường cloud thực.

## 9.6. Những công trình agent gần đây làm hẹp không gian novelty

[Atomix](https://arxiv.org/abs/2602.14849) khiến tuyên bố chung chung rằng xây transactional runtime cho LLM tool use thiếu sức thuyết phục.

[ACRFence](https://arxiv.org/abs/2603.20625) cho thấy checkpoint-restore của agent và external effects cần được phân biệt rõ.

[Revisable by Design](https://arxiv.org/abs/2604.23283) cho thấy việc phân loại reversibility và compensation của agent action cũng đã trở thành đối tượng lý thuyết hóa.

Các abstract đã kiểm chưa cho tôi đủ căn cứ để kết luận rằng những công trình này đã hoặc chưa bao phủ toàn bộ CR. Vì vậy, phần mới dưới đây phải xem là **giả thuyết novelty**, chưa phải kết quả rà soát literature hoàn tất.

---

# 10. Phần nào thực sự có triển vọng mới?

## 10.1. Những điều không nên nhận là đóng góp mới

- Mỗi tool call có một inverse hoặc compensation.
- Dùng stack để undo.
- Ghi log và replay lịch sử.
- Selective undo.
- So sánh với thế giới không có agent.
- Dùng một simulator song song.
- Sử dụng belief state.
- Dùng backward reachability.
- Dùng runtime để kiểm soát LLM.
- Chuyển severity scalar thành vector.

Tất cả đều có tiền lệ hoặc là thay đổi tương đối trực tiếp.

## 10.2. Phần mới tiềm năng

Tôi sẽ phát biểu đóng góp dự kiến như sau:

> Một ngữ nghĩa thực thi cho agent sử dụng công cụ có tác dụng chỉ được biết một phần, trong đó quyền thực hiện một hành động phụ thuộc vào sự tồn tại của một chiến lược quan sát–phục hồi thống nhất, có thể loại bỏ đóng góp của transaction trên mọi cặp quỹ đạo thực và phản thực còn tương thích với bằng chứng.

Điểm cần bảo vệ trong phản biện là tổ hợp ba thuộc tính:

\[
\boxed{
\text{Counterfactual target}
+
\text{partial effect knowledge}
+
\text{pre-execution strategy synthesis}
}
\]

Ba thuộc tính này được thực hiện bằng một phép tính trên cùng một mô hình.

## 10.3. Vì sao LLM agent là một trường hợp đáng nghiên cứu riêng?

Tôi không cho rằng toán học của recovery game chỉ áp dụng cho LLM.

Đặc tính đáng chú ý của agent LLM là:

1. Action được sinh động trong quá trình giải bài.
2. Tập hợp các chuỗi action có thể lớn hơn nhiều so với workflow được lập trình trước.
3. Cùng một ý định ngôn ngữ có thể được biên dịch thành tool call khác nhau.
4. Agent có thể sử dụng công cụ quan sát để giảm bất định trước khi thay đổi hệ thống.
5. Agent có thể đề xuất một thao tác mới mà runtime chưa có inverse được đăng ký trực tiếp.

Những đặc tính này khiến một thư viện inverse cố định khó bao phủ toàn bộ hành vi có ích.

Cơ hội nghiên cứu nằm ở khả năng **tổng hợp recovery policy từ semantics từng phần có thể kết hợp**, thay vì yêu cầu lập trình sẵn mọi cặp action–inverse.

Nếu prototype chỉ hỗ trợ một danh sách nhỏ thao tác với compensation được lập trình thủ công theo từng tình huống, đóng góp đối với LLM execution sẽ yếu.

---

# 11. Đánh giá cuối cùng với vai trò người phát triển phương pháp

| Tiêu chí | Đánh giá |
|---|---|
| Có xuất phát từ giả định nền tảng của STRATUS? | Có, trực tiếp từ A2 |
| Có thay đổi ngữ nghĩa transaction? | Có, nhất là admission và abort |
| Có một nguyên lý tính toán rõ ràng? | Có, tổng hợp chiến lược thắng trên belief state ghép đôi |
| Có bảo đảm thay thế chứng minh được? | Có điều kiện trên sound abstraction và coupling |
| Có giải thích được trường hợp bất khả thi? | Có, qua indistinguishability |
| Có xử lý được external legitimate updates? | Có trong phạm vi mô hình hóa được |
| Có xử lý được tác dụng trễ? | Có nếu pending effects nằm trong transition abstraction |
| Có giải quyết severity vô hướng? | Không, đây là vấn đề độc lập |
| Có nguy cơ trùng công trình trước? | Đáng kể, đặc biệt RETRO, Saga và partial-observation games |
| Có nguy cơ không triển khai được? | Đáng kể, do state explosion và chi phí tạo effect contracts |
| Có thí nghiệm nhỏ đủ phân biệt đóng góp? | Có, cùng trạng thái quan sát nhưng khác đích phản thực |
| Có thể khẳng định novelty ngay? | Chưa, cần rà soát toàn văn thêm những công trình gần nhất |

**Khuyến nghị của tôi là theo đuổi hướng này với một phạm vi ban đầu hẹp và một phát biểu lý thuyết mạnh.**

Tên bài tạm thời có thể là:

> **Beyond Faithful Undo: Counterfactual Recoverability for Tool-Using Agents under Partial Effect Knowledge**

Câu hỏi trung tâm nên là:

> *Can an agent safely exercise an action whose inverse is unknown, provided that a uniform recovery strategy exists across all observationally consistent counterfactual executions?*

STRATUS đặt khả năng undo vào tập giả định ban đầu rồi chứng minh invariant của quá trình thực thi. Thế hệ kế tiếp có thể đưa chính khả năng undo trở thành **đối tượng phải được tính toán và chứng nhận trước khi trao quyền hành động**.

Đó là thay đổi kiến trúc mà tôi cho rằng có triển vọng khoa học lớn nhất từ bài và mã đã kiểm.