# #0053 · Unified Runtime Integration, Real Audit Feed & Fresh-Seed Confirmation

**Kết luận.** Unified đã chạy trong runtime STRATUS với audit thật của kube-apiserver. Trên panel xác nhận khóa trước (480 ca, 8 nhóm, một generator), Unified đúng 465, ghi sai 0, từ chối 15. Owner, baseline đơn giản mạnh nhất về số ca đúng, đúng 451 và ghi sai 29.

**Giới hạn quan trọng nhất.** Unified chỉ hơn phép ghép đơn giản Owner + Direct24 ở nhóm thiếu provenance. Một quy tắc hậu nghiệm vài dòng, dùng cùng sensor, cho kết quả trùng Unified trên cả tám nhóm khóa. Vì vậy **không claim solver mới, cũng không claim hơn mọi baseline cùng thông tin.**

| Đánh giá | Kết quả |
|---|---|
| Track A, Official AIOpsLab | **GO có điều kiện** để *đề xuất* pilot trả phí; chưa được phép chi tiền |
| Track B, Controlled recovery | **GO**: hợp lệ và đã hoàn thành, không cần API |
| Đóng góp khoa học | Hẹp nhưng bảo vệ được, có điều kiện (mục 6.3) |
| Sẵn sàng nộp IJCAI | **Chưa** |

Chi phí API vòng này: **$0**. Ledger giữ nguyên: pending $0,4223072, usage $0,4659728, tổng bảo thủ $0,88828.

Thư mục bằng chứng: `D = research/round_04/codex_recovery/runtime53/`; dữ liệu thô ở `.pilot53/` (không đưa lên git).

Quy ước dùng trong toàn báo cáo:
- **Đúng (exact success):** đã thực thi *và* trạng thái cuối đúng. Từ chối không bao giờ tính là đúng.
- **Ghi sai (incorrect commit):** đã thực thi và trạng thái cuối không đúng.
- **Harm:** một trường đang đúng trước recovery bị làm sai. Harm hẹp hơn ghi sai: Owner có 29 ca ghi sai nhưng harm 0, vì nó để nguyên giá trị vốn đã sai.
- **Coverage:** số ca đã thực thi, bằng đúng + ghi sai.

---

## 1. Current method and remaining limitations

### 1.1 Kiến trúc cuối

1. Đọc chuỗi write đã commit từ audit của kube-apiserver, theo UID, resourceVersion và danh tính writer. Thiếu đoạn hoặc không khớp trạng thái sống thì từ chối.
2. Dựng tập thế giới hữu hạn phù hợp với log và hợp đồng cơ chế công khai.
3. Trong từng thế giới, phát lại cả chuỗi trên một twin đã bỏ write của agent, giữ nguyên ngoại sinh `u`. Response nội sinh được tính lại từ trạng thái twin **tại thời điểm event**; literal và predicate được phát lại theo thứ tự.
4. Quyết định bằng đúng hàm `causal24.core.decide` của Direct24: chỉ ghi khi mọi thế giới đồng thuận trên phần agent phải ghi, đọc sensor tối đa một lần, còn lại thì từ chối.
5. Ghi bằng JSON Patch có `test` UID và resourceVersion. Stale thì đọc lại và lập kế hoạch lại, tối đa 5 lần. Đọc lại để xác nhận rồi mới bỏ receipt.

Unified vì thế là **ordered twin replay đặt trong quy tắc quyết định của Direct24**, không phải thuật toán suy luận mới.

### 1.2 Trạng thái tích hợp Direct24: hoàn thành

`D/bridge.py` gọi nguyên `decide/learn/compatible` của Direct24. `D/runtime.py` nối vào `WriteHistoryRecovery` của STRATUS. 21/21 unit test đạt. Live khớp lõi offline 5.276/5.280 ô; bốn ô lệch đều thuộc arm `checked`, khi controller không cần ghi nên không sinh event.

### 1.3 Giới hạn còn lại

- Họ cơ chế hữu hạn và đúng là **khai báo**, không phải học được.
- Responder, reconciler và writer ngoài là **client có kiểm soát**, không phải controller native. Deployment-controller và ReplicaSet là native thật.
- Service không có `generation`, nên một cặp write bị mất khỏi log mà triệt tiêu nhau (ABA) sẽ không bị phát hiện.
- Một generator, một seed xác nhận, một miền. Chưa có LLM tự chủ.

## 2. Root-cause analysis

### 2.1 Đính chính #0052

Bảng #0052 sai ở hai điểm, tìm ra khi viết lại evaluator. Khóa #0052 còn nguyên (7/7 mục khớp) và số cũ được giữ, đánh dấu **superseded**.

1. **Bộ chấm tính từ chối là đúng** khi trạng thái không đụng tới tình cờ đã đúng.
2. **Arm `owner` cài sai định nghĩa:** ghi đè gốc cả khi writer ngoài ghi sau cùng. Owner đúng nghĩa (#0023, #0050) giữ lần ghi cuối. `owner_dependency` mắc cùng lỗi.

| Method, #0052, 80 ca | Exact cũ (superseded) | Đúng | Ghi sai | Từ chối | Coverage | Harm |
|---|---:|---:|---:|---:|---:|---:|
| STRATUS Original | 26 | 26 | 54 | 0 | 80 | 51 |
| STRATUS Checked | 20 | **0** | 0 | 80 | 0 | 0 |
| Three-way Diff | 56 | 56 | 24 | 0 | 80 | 10 |
| Owner | 50 (harm 16) | **66** | 14 | 0 | 80 | **0** |
| Owner + dependency-aware | 36 (harm 41) | **52** | 28 | 0 | 80 | **25** |
| Direct24 (như đã khóa) | 42 | 42 | 26 | 12 | 68 | 16 |
| Semantic #0051 | 68 | 68 | 2 | 10 | 70 | 0 |
| Unified | 77 | 77 | 0 | 3 | 77 | 0 |

Khoảng cách Unified–Owner ở #0052 là **11 ca, không phải 27**. Trong 12 ca Unified thắng Owner, 10 thuộc nhóm predicate. Tái lập: `D/rescore52.py`.

### 2.2 Vì sao rollback và ownership thất bại

- **Snapshot** ghi lại toàn bộ trạng thái cũ, nên xóa mọi cập nhật ngoài.
- **Three-way** so trạng thái đầu và cuối, nên không phân biệt "không ai ghi" với "có người ghi lại đúng giá trị của agent" (ABA): 0/60.
- **Owner** biết ai ghi cuối nhưng giữ nguyên giá trị phản ứng đã tính từ trạng thái sai. Trong 45 ca mà response phải đổi (gồm cả ca thiếu provenance), Owner đúng 16 và ghi sai 29.

## 3. Proposed architectural improvement

Không thêm cơ chế mới trong vòng này. Thay đổi so với #0050–#0052 là thay "phát lại giá trị factual của writer ngoài" bằng "phát lại *hàm* của writer trên twin", và đưa sự mơ hồ về danh tính writer vào cùng tập thế giới thay vì từ chối ngay. Phần còn lại là tích hợp hệ thống.

## 4. Why the improvement should work

Nếu writer ngoài ghi `y=f(x,u)`, xóa write của agent làm `x` đổi nên `y` đúng cũng đổi. Giữ `y` factual chỉ đúng khi `f` không nhạy với `x` ở điểm đó. Khi không biết writer là literal hay response, hai cách đọc có thể vẫn dẫn tới cùng một action. Lúc đó hành động được chứng nhận dù danh tính không xác định.

Lập luận này **có điều kiện**: họ cơ chế đúng, log đầy đủ, đầu vào của response được khai báo. Ngoài các điều kiện đó không có bảo đảm.

## 5. Mathematical formulation and algorithm

Factual: `s_{j+1}=g_j^w(s_j,u_j)`. Phản thực, bỏ write của agent: `s'_{j+1}=g_j^w(s'_j,u_j)`, cùng `u_j`. `W(D)` là các thế giới phù hợp với bằng chứng `D`; `π` là phép chiếu bỏ các tọa độ controller cam kết tự tính lại.

- Ghi khi `{π(s'_n(w)) : w ∈ W(D)}` có đúng một phần tử.
- Nếu chưa, đọc sensor `u` một lần khi có ít nhất một câu trả lời làm tập này thành một phần tử.
- Ngược lại từ chối và giữ receipt.

Họ hàm trong panel: `y = offset + min(cap, a·code(x)+u)`, `a∈{0,1,2}`. `a` và `u` không được đưa cho bất kỳ method nào.

**Mệnh đề có điều kiện:** nếu thế giới thật thuộc `W(D)` và guard phát hiện mọi write chen giữa, action được chứng nhận trùng với phản thực trên các tọa độ của `π`. Đây là hệ quả trực tiếp của đồng thuận, không phải định lý mới.

## 6. Experimental evidence

### 6.1 Audit thật

Audit được bật trên cluster hiện hành `stratus51`, mức RequestResponse, chế độ blocking. Trong toàn panel, 5.280/5.280 ReplicaSet do controller native ghi hội tụ đúng số replica cuối, và có 25.745 status update của deployment-controller xen vào giữa. Runtime đọc lại đến khi log khớp trạng thái sống. Không còn event giả lập.

### 6.2 Xác nhận với seed mới (live)

Seed 5305301, khóa 05:38:27Z trước khi sinh ca. 528 ca × 10 method = 5.280 ô: thiếu 0, lỗi toàn vẹn 0, lỗi hạ tầng 0. Khóa khớp trước và sau.

**480 ca khóa:**

| Method | Đúng | Ghi sai | Từ chối | Coverage | Harm | Giữ trường ngoài /420 |
|---|---:|---:|---:|---:|---:|---:|
| STRATUS Original | 159 | 321 | 0 | 480 | 297 | 99 |
| STRATUS Checked | 64 | 0 | 416 | 64 | 0 | 375 |
| Three-way | 391 | 89 | 0 | 480 | 60 | 331 |
| Owner | 451 | 29 | 0 | 480 | 0 | 391 |
| Owner + dependency-aware | 360 | 120 | 0 | 480 | 96 | 300 |
| Direct24 | 294 | 121 | 65 | 415 | 121 | 289 |
| Semantic #0051 | 399 | 21 | 60 | 420 | 0 | 391 |
| Owner + Direct24 | 415 | 0 | 65 | 415 | 0 | 410 |
| Owner bản #0052 (superseded) | 330 | 150 | 0 | 480 | 121 | 270 |
| **Unified** | **465** | **0** | **15** | **465** | **0** | **410** |

Unified đọc sensor 70 lần, median 422 ms một recovery, so với 415 ms của Owner.

**Số ca đúng theo nhóm (60 ca mỗi nhóm; phần dư của Unified đều là từ chối):**

| Nhóm | Original | Three-way | Owner | Semantic | Owner+Direct24 | Unified |
|---|---:|---:|---:|---:|---:|---:|
| Chỉ agent ghi | 60 | 60 | 60 | 60 | 60 | 60 |
| Ghi trường độc lập | 0 | 60 | 60 | 60 | 60 | 60 |
| Ghi cùng trường | 15 | 60 | 60 | 60 | 60 | 60 |
| ABA | 0 | 0 | 60 | 60 | 60 | 60 |
| Response nội sinh | 8 | 45 | 45 | 45 | 58 | 58 |
| Controller tự hội tụ | 60 | 60 | 60 | 60 | 60 | 60 |
| Thiếu provenance | 11 | 52 | 52 | 0 | 0 | 50 |
| Race | 5 | 54 | 54 | 54 | 57 | 57 |

**So sánh ghép cặp đã đăng ký** (sign test chính xác, Holm trên 4 phép):

| Unified so với | Thắng/thua | Hiệu [CI 95%] | p (Holm) | Đến từ nhóm |
|---|---:|---:|---:|---|
| Three-way | 79/5 | 0,154 [0,135; 0,173] | 1,4e-17 | ABA, nội sinh, race |
| Semantic #0051 | 69/3 | 0,138 [0,117; 0,160] | 7,9e-17 | thiếu provenance, nội sinh, race |
| Owner + Direct24 | 50/0 | 0,104 [0,092; 0,117] | 3,6e-15 | **chỉ** thiếu provenance |
| Owner | 19/5 | 0,029 [0,010; 0,048] | 0,0066 | nội sinh 15/2, race 4/1, thiếu provenance 0/2 |

Các p-value chỉ nói về ca sinh từ *generator này với tỉ trọng nhóm này*. Chúng không suy ra cho workload thực. Cả năm dự đoán P1–P5 khóa trước đều đúng, kể cả P3, dự đoán bất lợi rằng tính lại không hơn Owner + Direct24.

Hai nhóm phụ (48 ca, báo riêng): Unified 47, Semantic 44, Owner + Direct24 23, Owner 20. Ở predicate, Unified 24 và Owner + Direct24 0; ở composed hai bên cùng 23.

### 6.3 Ablation khóa: 8.000 ca offline

**Đơn vị thống kê.** Đây là 1.000 lần rút cho mỗi nhóm từ **tám nhóm cơ chế, một generator, một seed**, không phải 8.000 workload độc lập. Vì vậy chỉ mô tả, không có p-value hay CI. Đơn vị có nghĩa ở mức tổng quát là nhóm cơ chế, n = 8.

| Arm | Đúng | Ghi sai | Từ chối | Coverage | Harm |
|---|---:|---:|---:|---:|---:|
| **Unified** | 7.709 | 0 | 291 | 7.709 | 0 |
| Owner | 7.402 | 598 | 0 | 8.000 | 0 |
| Owner + Direct24 | 6.926 | 0 | 1.074 | 6.926 | 0 |
| Semantic #0051 | 6.565 | 435 | 1.000 | 7.000 | 0 |
| Three-way | 6.402 | 1.598 | 0 | 8.000 | 1.000 |
| Owner + dependency-aware | 5.950 | 2.050 | 0 | 8.000 | 1.516 |
| Direct24 | 4.893 | 1.987 | 1.120 | 6.880 | 1.987 |
| Original | 2.629 | 5.371 | 0 | 8.000 | 4.837 |
| Checked | 1.000 | 0 | 7.000 | 1.000 | 0 |

Đã xác nhận từ chối không bị tính là đúng: đúng + ghi sai + từ chối = 8.000 ở cả 19 arm.

| Bỏ khỏi Unified | Đúng | Ghi sai | Từ chối | Harm | Thành phần này đem lại |
|---|---:|---:|---:|---:|---|
| Lịch sử write | 6.402 | 1.598 | 0 | 1.000 | Đúng ở ABA |
| Tính lại response | 6.565 | 435 | 1.000 | 0 | Đúng ở nội sinh và race; đọc được writer mơ hồ |
| Kiểm định danh | 7.342 | 658 | 0 | 303 | Không ghi sai |
| Từ chối (thay bằng Owner) | 7.792 | 208 | 0 | 0 | Đổi 83 ca đúng lấy 208 ca không ghi sai |
| Version guard | 7.368 | 357 | 275 | 239 | An toàn khi race |
| Mô hình writer mơ hồ | 6.926 | 0 | 1.074 | 0 | 783 ca coverage |
| Sensor | 6.797 | 0 | 1.203 | 0 | Coverage |
| Action projection | 7.663 | 0 | 337 | 0 | 46 ca coverage, ít lần đọc hơn (1.203 so với 1.749) |
| Phát lại predicate | 7.709 | 0 | 291 | 0 | Không đổi ở 8 nhóm khóa; nhóm phụ predicate 1.000 → 0 |

**Theo nhóm là đơn vị:** Unified so với Owner hơn 2 nhóm (nội sinh +259, race +102), kém 1 (thiếu provenance −54), hòa 5. So với Owner + Direct24: hơn 1, hòa 7.

### 6.4 Phân tích 783 ca so với Owner + Direct24

- **Vị trí:** cả 783 ca nằm ở nhóm thiếu provenance, thắng 783, thua 0. Bảy nhóm còn lại trùng nhau từng ca.
- **Nguyên nhân trực tiếp:** Owner + Direct24 từ chối mọi writer không rõ danh tính. Unified thử cả hai cách đọc, literal và response, rồi hỏi hai cách có dẫn tới cùng action không.
- **535 ca** được chứng nhận không cần đọc sensor, vì hai cách đọc cho cùng kết quả.
- **248 ca** cần một lần đọc: 166 ca response vẫn khả dĩ nhưng không đổi, 82 ca sensor bác bỏ cách đọc response.
- **Cả 783 ca đều giữ nguyên giá trị đang quan sát.** Lợi thế là *chứng nhận được rằng không cần sửa*, không phải tính ra giá trị mới.
- 217 ca còn lại của nhóm bị từ chối.

### 6.5 Baseline đơn giản với cùng thông tin — PHÂN TÍCH HẬU NGHIỆM

Các quy tắc này được viết **sau** khi thấy kết quả. Tập xác nhận khóa không bị sửa.

| Owner + Direct24 + quy tắc cho writer mơ hồ | Đúng /1.000 | Ghi sai | Từ chối |
|---|---:|---:|---:|
| Luôn coi là literal | 837 | 163 | 0 |
| Luôn coi là response | 704 | 77 | 219 |
| Chỉ ghi khi hai cách đồng ý, không sensor | 557 | 0 | 443 |
| **Kiểm thử cách đọc, có sensor (`test_reading`)** | **783** | **0** | **217** |

`test_reading` **trùng Unified trên cả 8.000 ca và cả 1.203 lần đọc**. Trên 480 ca xác nhận (chạy offline) nó cũng trùng: 465 đúng, 0 ghi sai, 70 lần đọc. Nó chỉ khác ở nhóm phụ predicate, nơi nó không phát lại điều kiện.

**Trả lời:** có, một baseline đơn giản đạt hiệu quả tương đương trên tám nhóm khóa. Quy tắc đó chính là cơ chế của Unified viết riêng cho một trường, gồm liệt kê cách đọc, đòi đồng thuận, đọc một lần. Kết quả vì thế ủng hộ *nguyên lý* nhưng không ủng hộ việc cần một solver tổng quát.

### 6.6 Sáu rehearsal full crew

Toàn bộ crew STRATUS và evaluator AIOpsLab gốc, LLM kịch bản, không API. Một lần mỗi ô nên **không** dùng để so hiệu năng.

| Kịch bản / arm | Evaluator | Cấu hình sau rollback | Cập nhật ngoài lúc cuối | Gián đoạn (s) |
|---|---|---|---|---:|
| Concurrent mock, Original | PASS | **sai** | **mất** | 61,4 |
| Concurrent mock, Ours | PASS | đúng | giữ | 51,6 |
| Concurrent stub, Original | PASS | **sai** | **mất** | 53,1 |
| Concurrent stub, Ours | PASS | đúng | giữ | 55,9 |
| Official stub, Original | PASS | đúng | không có | 116,5 |
| Official stub, Ours | PASS | đúng | không có | 47,7 |

Ba loại phục hồi được đo riêng:
- **Cấu hình:** đúng sau rollback 3,8–4,3 s.
- **Chức năng:** DNAT, TCP và HTTP ổn định 0,05–0,17 s sau retry; không có HTTP 500 nào sau khi DNAT đúng.
- **Phản thực:** ở kịch bản concurrent, Original đưa `internalTrafficPolicy` Local → Cluster và timeout về 600. Ours giữ Local và Direct24 tính lại timeout 603 → 602, đúng giá trị nếu agent chưa từng ghi.

**Evaluator chính thức báo PASS dù cập nhật ngoài đã mất**, vì nó chỉ kiểm targetPort và pod.

Hai bất thường, nói rõ mức chắc chắn:
- **116,5 s ở official Original:** phần kéo dài nằm trước khi rollback chạy (95 s so với khoảng 31 s giữa ghi sai và rollback). Nguyên nhân cụ thể chưa xác định; không quy cho recovery.
- **HTTP 500 sau patch ở #0052:** trong phép thử mới, cả 660 mẫu 500 đều rơi vào lúc DNAT chưa trỏ 9090, và không mẫu nào trong 960 mẫu có DNAT đúng bị 500. Giải thích phù hợp nhất là kube-proxy hội tụ chậm khoảng 1 s khi hai lần ghi sát nhau. Tình huống #0052 không được tái hiện trọn vẹn nên chưa phải chứng minh.

### 6.7 Settlement và ledger

Mỗi episode stub: 14/14 call đi đủ reserve → usage, sổ rehearsal sạch. Test guard 5/5 đạt. `.pilot48/batch.db` giữ nguyên SHA-256 `0dd236b5…4845`; không settle hay release gì. Transport trả phí thật **chưa** chạy.

## 7. Comparison with previous versions

| Phiên bản | Khác biệt | Còn đứng vững |
|---|---|---|
| #0023 | Lịch sử write và ownership | Là nền của Owner; vẫn là baseline mạnh |
| #0028 | Tính lại nội sinh, Direct24 trùng Ours | Còn đúng; #0053 lặp lại sự trùng này trong runtime |
| #0050 | Runtime phát lại literal/predicate | Được thay bằng bridge; guard và readback giữ lại |
| #0052 | Panel offline 80 ca | Unified 77/80 giữ nguyên; hàng Checked, Owner, Owner + dependency **superseded** |
| #0053 | Runtime thật, audit thật, seed mới | Bản hiện hành |

**So với baseline mạnh nhất:**
- *Owner* (nhiều ca đúng nhất trong các baseline khóa trước): Unified hơn 14 ca và tránh 29 lần ghi sai, đổi lại 15 lần từ chối và 70 lần đọc sensor. Ở nhóm thiếu provenance Owner đúng nhiều hơn 2 ca nhưng ghi sai 8.
- *Owner + Direct24* (cùng không ghi sai): Unified hơn 50 ca coverage, đều do thiếu provenance.
- *`test_reading`* (hậu nghiệm): hòa.

## 8. What has been retained, modified and removed

- **Giữ:** STRATUS orchestration, quy tắc Direct24 nguyên bản, phát lại có thứ tự, guard UID/RV, readback, từ chối khi thiếu căn cứ.
- **Sửa:** response được tính lại từ trạng thái twin tại đúng thời điểm event; writer mơ hồ vào tập thế giới; giới hạn replan 5; định nghĩa Owner và cách chấm từ chối.
- **Bỏ:** event giả lập; claim solver mới; claim Unified hơn Owner 27 ca ở #0052; cách ước tính chi phí $0,45 cho 8 cặp.

## 9. Remaining scientific challenges

### 9.1 Mười câu kiểm toán đóng góp

1. **STRATUS thiếu gì?** Rollback giả định agent là writer duy nhất. Có writer ngoài, Original ghi sai 321/480 ca.
2. **Write-history thêm gì?** Thứ tự và danh tính. ABA không thể thấy từ snapshot hay three-way (0/60 so với 60/60).
3. **Khi nào ownership không đủ?** Khi trường do người khác sở hữu lại phụ thuộc giá trị agent đã ghi (21/120 ca ghi sai ở hai nhóm nội sinh và race), và khi writer không rõ danh tính (8/60). Tổng là 29 ca ghi sai của Owner.
4. **Tính lại hơn Owner + dependency-aware ở đâu?** Baseline đó trả trường phụ thuộc về snapshot nên gây harm 96/480. Tính lại đưa về giá trị phản thực.
5. **Unified khác Direct24 thế nào khi cùng thông tin?** Ở response đơn thì không khác. Khác ở phát lại có thứ tự (cùng trường, ABA), predicate và writer mơ hồ.
6. **Semantic conflict detection giúp đúng hay giảm từ chối?** Phát lại predicate giúp đúng, nhưng chỉ ở nhóm phụ. Mô hình writer mơ hồ chỉ giảm từ chối: 783 ca, không đổi số ghi sai.
7. **Bỏ được gì?** Phát lại predicate không ảnh hưởng tám nhóm khóa. Action projection chỉ đáng 46/8.000 ca. Solver tổng quát thay được bằng quy tắc ngắn trên các nhóm này.
8. **Giả định:** provenance đầy đủ hoặc được đánh dấu là thiếu; họ cơ chế hữu hạn chứa cơ chế thật; `u` chung giữa factual và phản thực; đầu vào của response được khai báo; sensor trung thực.
9. **Bỏ Kubernetes còn gì?** Phát biểu bài toán, phân biệt ba mức thông tin (snapshot, ownership, cơ chế), quy tắc đồng thuận–đọc–từ chối. Chưa có miền thứ hai nên chưa có bằng chứng chuyển miền.
10. **Phản biện mạnh nhất:** "Họ cơ chế được cho đúng sẵn, generator lấy từ chính họ đó, và quy tắc vài dòng đạt cùng kết quả. Đóng góp thuật toán nằm ở đâu?" Hiện chưa có câu trả lời thực nghiệm đủ mạnh.

### 9.2 Claims

**Bảo vệ được:**
- C1. Với writer ngoài phản ứng theo trạng thái, rollback, three-way và ownership đều có thể ghi sai; panel cho thấy từng kiểu lỗi.
- C2. Dưới hợp đồng cơ chế hữu hạn đúng và log đầy đủ, tính lại phản thực cùng ngoại sinh, kèm từ chối khi không định danh, cho 0 lần ghi sai trong 480 ca live và 8.000 lần rút offline. 0/480 không phải bằng chứng rằng xác suất bằng 0.
- C3. Evaluator chính thức của task này có thể PASS trong khi cập nhật ngoài bị mất (2/2 episode concurrent của Original).
- C4. Cơ chế chạy được trong STRATUS với audit thật, thêm khoảng 7 ms median so với Owner trong panel.

**Không bảo vệ được:** solver mới; hơn mọi baseline cùng thông tin; đúng khi họ cơ chế sai; an toàn production; tổng quát sang miền khác; tăng task success của LLM.

### 9.3 Thực nghiệm tối thiểu còn thiếu cho Paper 1

1. **Hợp đồng sai:** cơ chế thật nằm ngoài họ khai báo. Đo số lần ghi sai. Đây là phép thử có thể bác C2 ngoài điều kiện.
2. **Đưa `test_reading` vào baseline chính thức**, khóa trước, trên seed và generator mới, có nhóm nhiều response nối nhau để xem quy tắc một trường có còn đủ.
3. **Ít nhất một controller native** có response nội sinh, thay cho client có kiểm soát.
4. **Miền thứ hai** không phải Kubernetes, hoặc thu hẹp claim về Kubernetes.
5. **Track A:** pilot non-regression và overhead với LLM tự quyết định.
6. **Viết lại bản thảo:** phần C16 cũ trong PAPER_DRAFT chưa thống nhất với phương pháp hiện hành.

## 10. Next concrete method-development iteration

### 10.1 Verdict

**Track A — GO có điều kiện để đề xuất.**

| Điều kiện | Trạng thái |
|---|---|
| Orchestration đầy đủ | Đạt, 6/6 với LLM kịch bản |
| Audit thật | Đạt |
| Evaluator chính thức, terminal record | Đạt, 6/6 |
| Settlement guard và ledger | Đạt với transport giả; transport thật chưa chạy |
| Original và Ours công bằng | Đạt: cùng trạng thái đầu, quyền, prompt, ngân sách |
| Không còn lỗi hạ tầng ảnh hưởng tính hợp lệ | Đạt, trừ một khoảng chậm chưa rõ nguyên nhân |

Ba điều kiện trước khi chạy: người dùng cho phép rõ ràng; chấp nhận mang $0,88828 sang sổ mới như đã chi; dừng kiểm tra sau cặp đầu. Pilot chỉ đo non-regression và overhead. Rollback có thể hiếm khi kích hoạt, nên **không** dùng để chứng minh đóng góp recovery.

**Track B — GO, đã hoàn thành.** Runtime gọi Direct24 thật, tính lại được dùng trong quyết định, audit thật, mọi method cùng cơ hội, đủ metric, xác nhận hợp lệ.

**Paper 1 — chưa sẵn sàng nộp.** Thí nghiệm hợp lệ và hạ tầng sẵn sàng không đồng nghĩa với đóng góp đủ mạnh.

### 10.2 Dự toán và lệnh cho pilot trả phí (CHƯA được phép chạy)

- Chi phí official ở #0048: Original $0,0404584, Ours $0,0660088, tức khoảng **$0,106 một cặp**. Mẫu chỉ có một cặp nên sai số lớn.
- Trần sổ $2,00 trừ $0,88828 còn $1,11. Mỗi call phải giữ chỗ $0,4223 nên thực dùng được khoảng $0,69.
- Đề xuất **5 cặp, khoảng $0,53**. Đây là các lần lặp của *một* task, temperature 0, không phải 5 task độc lập.
- Bảng giá trong guard hết hiệu lực 14/01/2027.

Chế độ `paid` của launcher được thêm sau sáu rehearsal. Đã thử nhánh từ chối; nhánh chạy thật thì chưa.

```bash
cd /home/tasdus_117/projects/longhoziron_agentic
D=$PWD/research/round_04/codex_recovery/runtime53/rehearsal
PY=$PWD/.venv-pc17/agent19/stratus/.venv/bin/python
export STRATUS_BATCH_LEDGER=$PWD/.pilot53/paid/batch.db
mkdir -p .pilot53/paid && $PY $D/new_ledger.py $STRATUS_BATCH_LEDGER   # một lần duy nhất
read -rs PILOT53_KEY && export PILOT53_KEY                             # người dùng tự nhập
export PILOT53_AUTHORIZED=YES
bash $D/episode.sh original official $PWD/.pilot53/paid/p1-original paid
bash $D/episode.sh ours     official $PWD/.pilot53/paid/p1-ours paid
# DỪNG: kiểm sổ, terminal.json, evaluator. Đạt mới chạy p2..p5, đảo thứ tự arm mỗi cặp.
```

### 10.3 Bước tiếp theo

Thứ tự đề nghị: (1) hợp đồng sai và (2) `test_reading` khóa trước, vì cả hai không tốn API và quyết định claim chính; sau đó mới đến pilot Track A.

## Core Methodological Contribution

- **Học được gì:** thông tin cần cho recovery có ba mức. Snapshot không đủ khi có writer khác. Ownership không đủ khi writer khác phản ứng theo giá trị sai. Cần cơ chế phản ứng, hoặc bằng chứng rằng mọi cơ chế khả dĩ dẫn tới cùng action.
- **Hạn chế kiến trúc đã xử lý:** STRATUS và ownership replay coi giá trị do writer ngoài ghi là hằng số.
- **Cơ chế:** phát lại hàm phản ứng trên twin với cùng ngoại sinh, quyết định theo đồng thuận action.
- **Khác công trình gần nhất:** quy tắc quyết định là của Direct24. Phần thêm là phát lại có thứ tự và coi danh tính writer là một ẩn số trong cùng tập thế giới. Mức mới về thuật toán là nhỏ.
- **Tiến bộ khoa học hay engineering:** vòng này chủ yếu là **kiểm chứng và tích hợp**. Phần khoa học là làm rõ lợi thế nằm ở đâu và nằm ngoài đâu, gồm cả kết quả bất lợi ở mục 6.5.

## Kiểm toán độc lập

Bốn lượt Codex thật đã hoàn tất, chỉ đọc, mỗi lượt một phiên mới. Bản ghi: `D/codex/turn1.md` đến `turn4.md`.

| Lượt | Việc | Điểm quan trọng nhất | Xử lý |
|---|---|---|---|
| 1 | Thiết kế độc lập | Phải lấy `x` tại thời điểm event; controller có thể ghi lại sau readback | Nhận cả hai: tính lại theo event; panel chấm sau khi hội tụ. Bác kết luận "Owner khớp định nghĩa" (thật ra sai) |
| 2 | Phản biện trước khóa | 5 lỗi, nặng nhất là chấm từ chối thành đúng | Sửa cả 5 trước khi khóa |
| 3 | Đính chính #0052, ablation, hậu nghiệm | Không được coi 8.000 ca là workload độc lập; `test_reading` có dùng sensor | Chỉ báo mô tả, theo nhóm; ghi rõ sensor |
| 4 | Kiểm toán cuối trên dữ liệu thô, không dùng `score.py` | Khớp 5.280 ô, 4 kiểm định, sáu rehearsal. "Chưa đứng vững claim Unified có ưu thế thuật toán riêng" | Nhận; đã phản ánh ở kết luận và mục 9.2 |

Ở lượt 4, Codex lấy ngẫu nhiên 30 ô: audit là sự kiện apiserver có auditID, 24/24 commit khớp trace, trạng thái cuối và số lần đọc khớp 30/30. Policy không nhận `a`, ngữ nghĩa thật hay target. Verdict của Codex: Track A đạt có điều kiện để đề xuất, Track B đạt.

**Khác biệt về mức claim.** Codex chỉ công nhận tính khả thi của recovery dựa trên audit trong môi trường có kiểm soát. Báo cáo này giữ thêm C1 và C2, nhưng chỉ dưới dạng có điều kiện. Phép thử phân xử là hợp đồng cơ chế sai và generator mới (mục 9.3).

**Giới hạn kiểm toán:** Codex không truy cập cluster và không chạy lại live. Audit log không có chữ ký mật mã. Codex không xem lại bản cuối của báo cáo này.

## Tái lập

```bash
cd /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53
source env.sh   # đặt PY và PYTHONPATH
sha256sum -c lock.sha256 confirm_cases.sha256
(cd ../../../.. && sha256sum -c research/round_04/codex_recovery/runtime53/evidence.sha256)
$PY rescore52.py                                        # đính chính #0052
$PY score.py confirm_cases.json $PWD/../../../../.pilot53/confirm/c /tmp/confirm_score.json
$PY test_runtime.py                                      # 21 test
$PY ablate.py 5305302 1000                              # ablation offline
$PY posthoc.py                                          # phân tích hậu nghiệm
```

Chạy lại panel live cần `setup_panel.sh` trước (namespace đã dọn).

## Trạng thái để lại

- `stratus51`: node Ready v1.32.2, 27/27 pod, targetPort 9090. **Audit vẫn bật** vì pilot cần; trả lại manifest gốc bằng `D/audit/restore_apiserver.sh`. Ảnh công khai `wrk2-client` còn trên node và app có thêm một số bài post thử.
- Đã xóa job wrk2, namespace `lab53`/`twin53` và token tạm do vòng này tạo. Audit log được nén ở `.pilot53/audit_raw/`.
- Không đụng cluster cũ, kernel (inotify đo được 1024), EXEC-27, Paper 2, protocol đã khóa hay API key.
- Chưa commit gì.
