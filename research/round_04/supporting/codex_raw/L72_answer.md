# Đề xuất phương pháp — Trạng thái có thể kiểm chứng và phục hồi

**Tôi chọn Argus và π-CoT làm hai phương pháp gốc.** Hướng triển vọng nhất là thay cơ chế điều phối tìm kiếm của Argus bằng tối ưu khả năng phục hồi của phương án thực thi khi bằng chứng bị vô hiệu hóa.

## A. Dựng lại π-CoT

### 1. Kiến trúc và thực thi

**[Bài gốc nói]** [π-CoT](https://arxiv.org/abs/2506.20642), Mục 4, Thuật toán 1, Phụ lục B.

LLM biên dịch câu hỏi \(x\) thành ba thành phần.

- \(Q=(q_1,\ldots,q_T)\) là hội các truy vấn Prolog có chung biến.
- \(\tau\) là biến đích.
- \(D\) chứa hai khuôn ngôn ngữ tự nhiên cho mỗi predicate, dùng để hỏi và xác minh.

Trạng thái thực thi đầy đủ có thể viết thành

\[
Z_t=(Q,\tau,D,DB_t,S_t,P_{\le t},N_{\le t},t).
\]

Trong đó \(DB_t\) tích lũy facts, \(P\) lưu đoạn nguồn, \(N\) lưu facts diễn đạt lại thành ghi chú. Riêng \(S_t\) là tập phép gán thỏa mãn tiền tố truy vấn.

\[
S_0=\varnothing,\qquad
S_t=\operatorname{Ans}_{DB_t}(q_1\land\cdots\land q_t).
\]

Mỗi bước SLICE thay biến bằng giá trị từ \(S_{t-1}\), lấy top-k đoạn hoặc toàn bộ context, rồi thực hiện một trong hai phép.

| Trường hợp | Thông điệp sang LLM | Thông điệp về Prolog |
|---|---|---|
| Còn biến tự do | Câu hỏi trích xuất | Danh sách giá trị được chuyển thành facts |
| Đã gắn hết biến | Mệnh đề cần xác minh | True thêm fact, False bỏ qua |

Prolog chạy lại toàn bộ tiền tố. Điều khiển đi theo thứ tự cố định. Nếu nghiệm giữa rỗng, hệ thống tiếp tục khi có thể với biến chưa gắn. Parser trích xuất có đường xử lý phụ, còn lỗi parse xác minh làm dừng câu hỏi.

Cuối cùng, kể cả khi có nghiệm,

\[
y=\operatorname{LLM}(x,P,N,\pi_\tau S_T).
\]

LLM được yêu cầu sao chép nghiệm nếu có. Quyền quyết định cuối vẫn thuộc LLM.

### 2. Vì sao nghiệm rỗng?

**[Bài gốc nói]** Bảng 12, tỷ lệ trên toàn bộ 500 câu mỗi tập.

| Nguyên nhân | Hotpot | 2Wiki | MuSiQue |
|---|---:|---:|---:|
| Parse truy vấn và phản hồi | 1,6% | 0% | 1,6% |
| Thiếu thông tin ở predicate giữa | 16,2% | 19,8% | 37,4% |
| Predicate cuối không thỏa | 9,2% | 0,2% | 0,6% |
| Tổng không trả nghiệm | 27% | 20% | 39,6% |

Phụ lục F.3, Bảng 19 cho thấy xác suất lỗi predicate khi hụt/thu được bằng chứng vàng lần lượt là 56/12%, 70/17%, 53/34%. Bảng 5 cho thấy F1 MuSiQue khi lấy đủ/một phần/không lấy được đoạn vàng là 56,4/28,1/12,7. Đây là phân tầng quan sát, nhãn nguồn cũng không đầy đủ.

**[Suy luận]** Phải tách năm tầng.

- **Biểu diễn.** Chuỗi không mang định danh, phạm vi hay quan hệ phân cấp.
- **Trích xuất.** Quan hệ cần thiết có thể không được đưa vào DB.
- **Hình thức hóa.** Bảng 16 dùng đẳng thức cho hai cấp tổ chức RAF. Bảng 17 có dấu hiệu chọn nhầm tác phẩm cùng tên. Chuẩn hóa chuỗi chưa đủ.
- **Thủ tục.** Gắn biến sai làm thay đổi bằng chứng được tìm ở bước sau. Không có phép chủ động sửa tiền tố.
- **Engine.** Không có bằng chứng Prolog tính sai trên DB đã nhận.

**[Chưa xác minh]** Bảng 12 không phân rã được tỷ trọng nhân quả của năm tầng. Ngay cả nhóm lấy đủ đoạn vàng cũng chưa chứng minh trích xuất là nguyên nhân duy nhất.

### 3. Vì sao quay về LLM?

**[Bài gốc nói]** Mục 4.3 và 6 giải thích rằng ghi chú định hướng suy luận, đoạn gốc bổ sung phần thiếu, LLM có thể khớp tên gần đúng. Khi Prolog rỗng, tỷ lệ trả đúng có điều kiện vẫn đạt 29,6/8/4%.

Bảng 6 loại thành phần **tích lũy**. F1 MuSiQue giảm từ 25,7 xuống 23,3 rồi 22,5 rồi 4,2 khi lần lượt bỏ passages, notes và nghiệm. Không thể suy ra hiệu ứng độc lập từ bảng này.

Bảng 18 ghi nhận LLM ghi đè nghiệm đúng ở 1,2/3,8/0,2% toàn bộ câu. Bảng này chỉ phân loại dự đoán sai theo nguyên nhân đầu tiên, khác mẫu đếm Bảng 12.

**[Suy luận]** Bước cuối cứu đầu ra nhưng không sửa DB, khôi phục binding hay tạo chứng minh mới có thể tái sử dụng. Hệ thống mất bảo đảm rằng đáp án xuất phát từ phép thực thi.

Ngay cả với model mạnh và parser hoàn hảo, DB chỉ chứa facts dương vẫn không phân biệt chưa quan sát với đã bác bỏ. Một kế hoạch cố định vẫn thiếu cơ chế sửa giả định. Nếu giả thiết thêm oracle cung cấp đầy đủ mọi fact và kế hoạch đúng, các lỗi này có thể không biểu hiện trên QA tĩnh.

## B. Hai phương pháp gốc

| | π-CoT | [Argus](https://arxiv.org/abs/2605.16217) |
|---|---|---|
| Bài toán | Thực thi suy luận nhiều bước | Nghiên cứu dài hạn bằng nhiều trajectory |
| Cơ chế | Hội predicate, gắn biến, chạy tiền tố | Searcher chạy ReAct, Navigator cập nhật DAG và điều phối tìm kiếm |
| Giả định | Facts đã xác nhận đủ làm trạng thái chuyển tiếp | DAG cùng trạng thái claim đủ để chọn tìm kiếm tiếp theo |
| Hạn chế tôi chọn | Không biểu diễn các cách hoàn thiện trạng thái còn khả dĩ | Không biểu diễn trực tiếp chi phí phục hồi một quyết định |

**[Bài gốc nói]** Argus §2.1–2.2 lưu \(G=(E,C,A)\), cạnh hỗ trợ/phản bác, khử trùng URL, gán ba trạng thái bằng policy học được, phát các truy vấn theo lô và tổng hợp từ \(q,G\). Bảng 3 cho 69,3 → 72,0 → 74,5 khi chuyển từ văn bản sang đồ thị thô rồi DAG đầy đủ trên cùng rollout.

**[Suy luận]** Hai claim đều có hai nguồn hỗ trợ nhưng cả bốn dẫn xuất có thể phụ thuộc một tiền đề chung. Số nguồn và trạng thái từng claim không xác định khả năng sống sót của toàn bộ kế hoạch. DAG có thể chứa đủ manh mối để LLM suy ra điều này, song kiến trúc không quy định phép tính ấy.

## C. Hai thiết kế lại

### 1. Argus → lập kế hoạch phục hồi có giới hạn

**Insight.** Giá trị của một lượt tìm kiếm là mức giảm công việc phải làm lại nếu một tiền đề hiện tại bị rút.

Thay verify-and-dispatch bằng tối ưu hai giai đoạn. Trạng thái là siêu đồ thị AND/OR của chứng minh và hành động, có nguồn gốc chung, chi phí thực thi và kết quả còn dùng lại được.

Gọi \(P\) là kế hoạch hiện tại, \(F\) là tập nguồn bị rút, \(c(P'\setminus P)\) là chi phí các thao tác phải thực hiện mới.

\[
R_k(G)=\min_{P}\max_{|F|\le k}
\min_{P'\in\mathcal P(G-F)}
c(P'\setminus P).
\]

Kế hoạch thay thế phải hoàn thành cùng mục tiêu. Không có kế hoạch thì chi phí vô hạn. Với tập tìm kiếm khả dụng \(U\), chọn lô \(B\) trong ngân sách để tối thiểu hóa tổn thất kỳ vọng sau quan sát, dùng mức phạt hữu hạn cho thất bại khi lập lịch.

```text
G ← đồ thị dẫn xuất ban đầu
while còn ngân sách:
    P, R, F ← giải bài toán phục hồi(G)
    sinh truy vấn tìm đường thay thế tránh F
    mô phỏng kết quả mỗi lô khả thi
    B ← lô giảm tổn thất kỳ vọng nhiều nhất
    G ← cập nhật bằng kết quả thực của B
khi nguồn bị rút:
    trả kế hoạch hợp lệ ít việc mới nhất
```

**Độ phức tạp.** Với \(p\) kế hoạch, \(s\) nguồn, \(m\) thao tác, vét cạn \(O(p^2ms^k)\) cho \(k\) cố định, chưa tính mô phỏng lô. Có thể bắt đầu bằng \(k=1\), sinh phản ví dụ và kế hoạch thay thế theo nhu cầu.

**Gần nhất.** [Resilience of conjunctive queries](https://arxiv.org/abs/1507.00674) tính số tuple tối thiểu cần xóa để phá kết quả. [Recoverable Robust Shortest Path](https://arxiv.org/abs/2403.20000) đã tối ưu phương án thay thế sau nhiễu. Phần cần chứng minh mới là **chủ động thu thập bằng chứng để thay đổi không gian phương án phục hồi**, trên dẫn xuất AND/OR có kết quả thực thi tái sử dụng.

**Phép bác bỏ.** 32 nhiệm vụ tổng hợp 8–12 bước, nguồn sao chép và đường thay thế tốn phí khác nhau. Model 7B đọc tài liệu, sau đó rút một nguồn. So Argus, tìm nguồn độc lập và tối đa số đường rời nhau, cùng token. Đo tỷ lệ hoàn thành có căn cứ và chi phí làm lại. Bỏ hướng nếu heuristic đường rời nhau ngang ở cả hai.

**Phản bác mạnh nhất.** Đây có thể chỉ là robust optimization áp vào agent, còn dự báo kết quả tìm kiếm quá khó. Bỏ heuristic vẫn còn mục tiêu minimax và phép tái sử dụng. Navigator hoàn hảo có thể tự tính cùng chính sách nếu được cung cấp cùng mục tiêu. Đóng góp phải nằm ở thuật toán giải và hiệu quả ngân sách.

### 2. π-CoT → thực thi trên tập trạng thái khả dĩ

**Insight.** Agent có thể hành động khi mọi cách giải thích còn hợp lệ cho phép cùng một hành động, dù chưa xác định chính xác thế giới nào đúng.

Thay \(S_t\) bằng tập thế giới \(W_t\) phù hợp với quan sát, gồm các giả thuyết định danh, quan hệ và giá trị chưa biết. Gọi \(A(w)\) là hành động hợp lệ trong thế giới \(w\).

\[
A_{\rm safe}(W)=\bigcap_{w\in W}A(w).
\]

Nếu giao rỗng, chọn phép quan sát có chi phí tệ nhất nhỏ nhất tới khi giao khác rỗng.

\[
V(W)=\min_e[c_e+\max_o V(W_{e,o})].
\]

Điều kiện biên \(V=0\) khi có hành động chung. Không còn phép phân biệt hữu ích thì báo chưa xác định.

```text
W ← các cách diễn giải phù hợp với nguồn
while chưa hoàn thành:
    nếu có hành động chung:
        thực hiện và chuyển trạng thái từng thế giới
    nếu không:
        e ← phép quan sát tối ưu theo V
        nếu không tồn tại e: trả chưa xác định
        W ← lọc theo quan sát thực
trả kết quả kèm điều kiện chứng minh
```

**Độ phức tạp.** \(h\) giả thuyết nhị phân tạo tối đa \(2^h\) thế giới. Quy hoạch động tổng quát trên \(n\) thế giới tốn \(O(2^n|E|bn)\) với \(b\) kết quả mỗi phép thử.

**Gần nhất.** [Decision Region Determination](https://arxiv.org/abs/1402.5886) đã giải nhận diện miền quyết định chồng lấn. QGR giải bất định tuple bằng provenance và oracle. [MESReduce](https://arxiv.org/abs/2603.08612) xét cả nhãn sai. Phần khác cần phát triển là xen kẽ hành động làm biến đổi thế giới với quan sát, bảo toàn các giả thuyết sau chuyển trạng thái.

**Phép bác bỏ.** 32 cặp nhiệm vụ có bí danh, hai thực thể cạnh tranh, một cạnh bị che, một nửa vẫn có hành động chung. So với xác minh từng binding, hỏi khi mơ hồ và LLM đọc bảng có nguồn. Đo hành động sai, số lần hỏi và tiến độ hợp lệ. Bỏ nếu hỏi khi mơ hồ ngang.

**Phản bác mạnh nhất.** Có thể quy về contingent planning cổ điển. Tập giả thuyết thiếu thế giới thật làm mất bảo đảm. Phần còn lại khi bỏ heuristic là giao miền hành động và Bellman minimax. Baseline trích hoàn hảo vẫn gặp bất định nếu nguồn thực sự thiếu.

## D. Có một giả định chung không?

**[Suy luận] Có một phần.** Giả định chung là trạng thái đã biên dịch đủ cho mọi quyết định tương lai. Nó giải thích mất thông tin, cam kết định danh quá sớm và đồng nhất chưa biết với không có.

Thiếu dữ kiện ngay trong nguồn thuộc quá trình quan sát. Trả lời thiếu căn cứ thuộc mục tiêu quyết định. Fallback là lựa chọn kiến trúc. Ba hiện tượng này không tất yếu cùng nguyên nhân.

Tài liệu 46 đặc biệt quan trọng. Trong 12 câu chênh lệch chỉ 3–5 câu suy được từ bảng. Khi đổi tên và thêm đối thủ, kết quả giảm từ 12/12 xuống 4/12. Điều này phù hợp với phân biệt của [Sufficient Context](https://arxiv.org/abs/2411.06037). Không nên lấy EM đơn thuần làm mục tiêu phục hồi.

## E. Xếp hạng

| Hạng | Hướng | Xác suất thành paper top |
|---|---|---:|
| 1 | Tối ưu khả năng phục hồi | 20–30% |
| 2 | Hành động chung trên nhiều thế giới | 10–18% |

**[Chưa xác minh]** Đây là ước lượng chủ quan từ giai đoạn ý tưởng, chưa có thực nghiệm hoặc rà soát đầy đủ tính mới.

**Chọn hướng 1.** Ưu tiên chứng minh rằng tối đa độ tin cậy hiện tại có thể dẫn tới chi phí phục hồi lớn tùy ý, rồi xây thuật toán thu thập bằng chứng có bảo đảm trong một lớp đồ thị hạn chế. Thử trên cả QA và quy trình gọi công cụ có phụ thuộc. Nếu chỉ tăng EM hoặc thua heuristic tìm đường độc lập, dừng hướng này.