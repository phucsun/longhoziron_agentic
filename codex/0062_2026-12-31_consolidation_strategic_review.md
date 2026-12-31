# #0062 · 31/12/2026 · Hợp nhất goal #0058–#0062, phản biện đối kháng và strategic review

Chỉ offline. Không dùng API trả phí, không chạm cluster, kernel, ledger, EXEC-27, runtime hay protocol đã khóa. Không commit. Không mở vòng #0063.

- Lý thuyết của vòng này: [THEORY62.md](../research/round_04/codex_recovery/async62/THEORY62.md).
- Kế thừa: [THEORY58](../research/round_04/codex_recovery/async58/THEORY58.md), [THEORY59](../research/round_04/codex_recovery/async59/THEORY59.md), [THEORY60](../research/round_04/codex_recovery/async60/THEORY60.md), [#0061](0061_2026-12-31_controlled_confirmation.md).

**Codex.**
- Lượt 1: giải độc lập các câu hỏi chiến lược và kiểm toán ETH.
- Lượt 2: reviewer đối kháng. Xác nhận P2, kiểm toán ETH/SETH và cách chấm #0061. Bác cận P4 tổng quát; yêu cầu thu hẹp P3, bổ sung con số n=30 của E2 và hạ mức khẳng định cho record/replay và venue. Đã sửa cả năm điểm.

## 1. Current method and remaining limitations

Phương pháp hiện hành cho log thiếu:
- **S′:** liệt kê Z, rồi giải lõi theo clone (Karr nếu F ⊆ L, lo/hi nếu F ⊆ M), chi phí 2^{k_c}·poly.
- **COMMON-SAFE:** một lệnh gọi SAT.
- **Chọn log (MINLOG):** IHS.

Hạn chế:
- phần thuật toán là chuyên biệt hóa của cutset/backdoor, test cover và IHS;
- SAT thắng mọi bộ giải cấu trúc trên mọi phân phối đã thử;
- chưa có workload thật trong vùng khó.

## 2. Root-cause analysis

Độ khó không đến từ họ hàm mà từ **ghi log giá trị một phần**: quan sát giá trị của một latch ràng buộc ngược lên các lần đọc ẩn của tổ tiên nó (H; P1). Đây là quyết định kiến trúc *phía thu thập* (logging), không phải phía suy luận. Vì thế cải tiến bộ giải không chạm được nguyên nhân gốc.

## 3. Proposed architectural improvement (đánh giá, chưa phải đóng góp đã xác lập)

**Bất biến recovery I:** ghi provenance (phiên bản đã đọc) ở mọi lần đọc mơ hồ, trước khi nó hết hạn. Tính chất:
- giữ k_c = 0 cho mọi failure và mọi truy vấn trong tương lai (P3);
- không bao giờ làm tăng độ phức tạp hay giảm thông tin (P2);
- chi phí bằng số lần đọc mơ hồ.

## 4. Why the improvement should work

P2 và P3 có chứng minh ngắn và đã kiểm bằng máy (thăm dò, không có protocol khóa). Bất biến biến bài toán coNP-đầy đủ (H) thành một bài toán CC duy nhất; nếu ghi provenance cho mọi lần đọc nhiều phương án thì chỉ còn là phát lại.

## 5. Mathematical formulation and algorithm

Xem THEORY62, P1–P6.

## 6. Experimental evidence

| Nguồn | Kết quả | Loại |
|---|---|---|
| #0061 E1 | IHS = tối ưu 247/247; xong 320/320 so với ENUM 247/320; P3 không đánh giá được | khóa trước |
| #0061 E2 | trùng 199/199; SAT nhanh hơn SCR 100/100 ở n=30 và 99/99 ở n=60 (khoảng 350 lần ở n=60) | khóa trước; giả thuyết Codex bị bác |
| regimes62 | R0 / Rc / Rb / Ra: k_c > 0 ở 0 / 31,8 / 0 / 0%; nhận dạng 41,5 / 62,4 / 77,7 / 94,6% | thăm dò |
| mono62 | ghi giá trị làm tăng k_c 7,8%; ghi provenance 0% | thăm dò |
| TRACKC61 | 0/135 lần đọc mơ hồ khi δ ≤ 1 s | trace có sẵn, proxy |

## 7. Comparison with previous versions (#0037–#0039, #0060, #0061)

| | #0037–#0039 | #0060 IHS | #0061 | #0062 |
|---|---|---|---|---|
| Mục tiêu | đủ thông tin cho truy vấn tương lai | đủ thông tin cho một hành động | xác nhận | khả giải cộng đủ thông tin |
| Cơ chế | đọc trước khi bị ghi đè; phủ cặp thế giới | IHS trên cặp thế giới ẩn | — | provenance; bất biến I |
| Kết quả | KEEP nguyên lý "thông tin sắp mất"; learner hòa luật cố định | chính xác, Σ₂ | IHS chính xác; SAT thắng SCR | k_c không đơn điệu theo log giá trị; provenance an toàn |
| Phần chung | cận dưới đối kháng online (#0039: 50% / không bị chặn) | | | P4 cùng loại |

#0062 thêm *chiều tính toán* mà #0037–#0039 không xét. Kết luận "đọc trước khi mất" vẫn đúng, nhưng #0062 chỉ ra rằng **đọc giá trị một phần có thể làm recovery khó hơn**, còn đọc provenance thì không.

## 8. What has been retained, modified and removed

- **Giữ:** D, H, S′, E (đã kiểm toán), IHS, SAT làm bộ giải mặc định.
- **Sửa:** phát biểu E (mục 9 dưới); "k_c chặt" sửa thành "2^{Θ(k_c)}".
- **Bỏ:** SCR; mọi tuyên bố về lợi thế runtime của k_c.

## 9. Remaining scientific challenges

- Độ khó Σ₂ của MINLOG.
- Phân loại bài toán chọn log giá trị theo cấu trúc.
- θ chưa biết.
- Cơ số dưới SETH cho F ⊆ M.
- Mô hình xác suất cho truy vấn tương lai.
- Workload khó thật.

## 10. Next concrete method-development iteration

Không mở #0063 khi chưa có quyết định của người dùng (mục "Quyết định chiến lược").

---

## Strategic review theo yêu cầu bổ sung

**1. k_c có định lượng được recovery complexity ngay trong execution không?**
Một phần.
- k_c(O_t) tính được tại mọi thời điểm từ O_t. Nhưng *giá trị tương lai* của nó có thể đổi khi O′ mở rộng (Hc lớn thêm), và thay đổi đó không đơn điệu (P1).
- Đại lượng online đúng là U_t = số lần đọc mơ hồ chưa được giải quyết. U_t đơn điệu không giảm theo thời gian, và k_c(O′) ≤ |U_t| với mọi O′ trong tương lai, nên U_t là cận trên không phụ thuộc truy vấn.
- k_c **không** dự báo runtime SAT (câu 7).

**2. Agent nên chọn observation nào trước khi thông tin biến mất?**
- *Provenance* tại các lần đọc mơ hồ: an toàn theo cả hai chiều (P2).
- *Giá trị* trước khi bị ghi đè: cần cho đủ thông tin (#0038), nhưng có thể làm tăng k_c (P1).
- Không ghi: chỉ khi receipt, GET/LIST hoặc trạng thái còn lại đã đủ (#0038–#0039).

**3. Có duy trì được recovery invariant mà chưa biết failure hay truy vấn không?**
- Có. Bất biến I (P3) giữ k_c = 0 không phụ thuộc truy vấn; bản đầy đủ giữ cả thông tin.
- Muốn đủ thông tin với chi phí nhỏ hơn thì cần khai báo tập truy vấn hợp đồng Q_t (Codex).
- Cận dưới (P4, đã sửa): cận |U| − K tổng quát bị Codex bác. Chỉ còn giữ: tồn tại họ instance không có tỷ số cạnh tranh hữu hạn.

**4. Có approximation, online competitive hoặc parameterized guarantee không?**
- Tĩnh với vũ trụ tường minh: greedy O(log |U|) theo set cover.
- Vũ trụ ẩn: không tự động có cận.
- Online đối kháng: tồn tại họ instance không có tỷ số cạnh tranh hữu hạn (P4 đã sửa; #0039).
- Theo tham số: duy trì k_c ≤ K là tầm thường khi dùng provenance (P5).
- Chưa có bảo đảm phi tầm thường nào.

**5. Bài toán có mới về cấu trúc không?**
Phần lớn là không.
- Provenance là record/replay (ghi nguồn bất định).
- S′ là backdoor/cutset; MINLOG là test cover cộng IHS.
- Chọn quan sát là sensor placement / diagnosability.
- Phần có thể riêng: cầu nối từ ngữ nghĩa đọc bất đồng bộ tới (H, E, P1, P2). Đặc biệt là nhận xét "log giá trị một phần là nguồn độ khó, provenance thì không". Nhận xét này gọn nhưng gần hiển nhiên đối với người làm CSP (thêm ràng buộc có thể làm khó). Tính mới chưa được kiểm bằng literature review riêng.

**6. Có trường hợp thực tế nào trong trace hiện có cho thấy duy trì recoverability có giá trị không?**
- *Đủ thông tin*: có, trong các pilot #0037–#0039. Preimage bị ghi đè chỉ khôi phục được nhờ GET trước khi ghi; meter làm số khóa xung đột giảm từ 10 xuống 2.
- *Độ phức tạp*: không. Trace DeathStarBench cho 0 lần đọc mơ hồ ở thang RPC.

**7. Giảm k_c có lợi thế trước SAT hiện đại không?**
Không có bằng chứng.
- SAT thắng trong #0057, #0060 và #0061 E2 (khoảng 350 lần).
- Lợi ích còn lại là *cận xấu nhất có bảo đảm* (đa thức với M/L), chưa đo được trên instance nào mà SAT thua.
- Memory và latency đuôi chưa đo.

**8. Đủ thông tin khác khả giải.**
Xem P6, có bốn kiểu quan hệ và ví dụ xung đột: 819/29.890 lần một mục log giá trị làm tăng đồng thời thông tin và k_c.

## Kiểm toán ETH (Định lý E)

- **Phát biểu đúng.** Dưới ETH, không có 2^{o(k_c)}·poly(|I|). Bản CC đúng với F = {id} và {id, NOT}. Bản async đơn-writer chỉ đúng với {copy, OR, AND} và {copy, NOT, XOR}; không có bản async cho F = {id} thuần (Codex bắt được).
- **E không chứng minh cơ số 2 tối ưu.** E không loại thuật toán 1,9^{k_c}. Kết hợp với S′, độ phức tạp là 2^{Θ(k_c)}.
- **Cơ số dưới SETH.**
  - Ở mức CC với F = {id, NOT} (⊆ L, lõi Karr đa thức) và số phương án mỗi nút không bị chặn: k_c ≤ n + 1, nên không có (2−ε)^{k_c}. Cơ số 2 tối ưu trong trường hợp này.
  - Với F ⊆ M: chỉ được cơ số √2.
  - Ở mức async: chưa có kết luận về cơ số, vì G-L thêm O(m) nút lựa chọn.
- Đã sửa THEORY59, báo cáo #0059 và METHOD.

## Đánh giá phương án paper lý thuyết độc lập

**Nội dung có thể có:**
1. mô hình cộng điều kiện chữ nhật cho L1;
2. D (hệ quả của công cụ có sẵn);
3. H nhúng async cho cả M và L;
4. S′ cộng E, 2^{Θ(k_c)}, cơ số tối ưu ở CC/SETH;
5. P1–P3 (log giá trị so với provenance, bất biến);
6. MINLOG ∈ Σ₂P cộng IHS.

**Điểm reviewer sẽ tấn công:**
- các phép rút gọn chuẩn;
- D không mới;
- S′ là backdoor;
- P2/P3 gần với record/replay;
- thiếu độ khó Σ₂;
- θ chưa biết;
- không có workload thật nào khó.

**Đánh giá.** *Chưa đủ* cho main track (ICML/NeurIPS/ICLR); Codex đồng ý độc lập. *Ước lượng dè dặt:* có thể đủ cho workshop hoặc short paper (ví dụ KR hoặc workshop về reasoning under uncertainty, agent reliability). Lên KR hoặc IJCAI main thì cần thêm ít nhất:
- (a) Σ₂-completeness của MINLOG;
- (b) một phân loại chọn log giá trị theo cấu trúc đồ thị quan sát;
- (c) trường hợp θ chưa biết.

**Không cần solver mới.**

## Trả lời 13 câu của báo cáo cuối goal

1. **Bài toán thuật toán chính xác.** Cho log factual (có thể thiếu) của một thực thi bất đồng bộ, với vị trí đọc ẩn trong cửa sổ δ và θ đã biết, quyết định VERIFY / IDENTIFY / COMMON-SAFE trên giá trị phản thực khi xóa các write của agent. Kèm bài toán chọn log MINLOG.
2. **Parent methods gần nhất.**
   - Karr / Müller-Olm–Seidl (affine);
   - Müller-Olm–Rüthing và lưới Post (độ khó);
   - cutset conditioning / backdoor (Dechter; Williams–Gomes–Selman);
   - implicit hitting set / test cover;
   - record/replay;
   - STRATUS là parent ở cấp hệ thống.
3. **Kế thừa gì.** Bao affine, lo/hi, liệt kê separator, hitting set, SAT.
4. **Phát triển thêm gì.**
   - Cầu nối từ ngữ nghĩa đọc bất đồng bộ tới choice circuit (L1 cộng điều kiện chữ nhật);
   - H đã nhúng async;
   - tham số k_c với 2^{Θ(k_c)};
   - P1–P3.
5. **Vì sao hoạt động.** Gán giá trị cho Z khôi phục cấu trúc tích. Bao affine giao hoán với ảnh affine. Provenance chỉ thu nhỏ tập phương án.
6. **Assumptions tối thiểu.** θ đã biết; miền Boolean hữu hạn; cửa sổ đọc biết trước; mỗi biến một writer (async); lựa chọn đọc dùng chung giữa factual và phản thực; truy vấn có lời hứa log nhất quán.
7. **Theoretical result mới có ý nghĩa không.** Có ý nghĩa nhưng khiêm tốn:
   - H (log thiếu làm khó ngay trong vùng M và L) cộng E: giới hạn chặt;
   - P1/P2: phân biệt log giá trị với log provenance;
   - D không mới.
8. **Lợi thế so với phương pháp chuẩn.** Cận đa thức có bảo đảm cho M/L khi k_c = 0. **Không có lợi thế runtime đo được trước SAT.**
9. **Kết quả nào bảo vệ được trước reviewer A*.** Không kết quả nào đủ đứng một mình ở main track A*. Phần vững nhất là H và E (đã kiểm bằng oracle độc lập) cùng P2.
10. **Phần nào chỉ là engineering.** SCR, ve57, SAT encoding, bộ chọn greedy, script thực nghiệm.
11. **Bằng chứng workload thực tế.** Yếu. Chỉ có proxy trên một trace tải thấp (0 lần đọc mơ hồ) và ánh xạ định tính các cơ chế k8s.
12. **Hạn chế nghiêm trọng nhất.** Không có workload thật nằm trong vùng khó, và SAT đã đủ trên mọi instance đã thử. Ý nghĩa thực tiễn của các kết quả khó chưa được chứng minh.
13. **Có nên tiếp tục đầu tư không.**
   - Không nên tiếp tục đầu tư vào *solver*.
   - Có thể đầu tư có giới hạn vào *paper lý thuyết*: 2–3 vòng cho (a)–(c).
   - Hoặc vào *nguyên lý logging provenance* như một thành phần kiến trúc của STRATUS. Hướng này cần bằng chứng workload, nghĩa là cần quyền chạy Kubernetes, nằm ngoài phạm vi goal này.

## Quyết định chiến lược (chờ người dùng)

Điều kiện kết thúc goal:
- **C đạt:** đủ 5 vòng thực chất, mỗi vòng có strategic review.
- **B đạt một phần:** H, E có chứng minh và đã kiểm; cơ số và Σ₂ còn mở.
- **A chưa đạt.**

Ba phương án:
- **(i)** Paper lý thuyết: (a) Σ₂-completeness của MINLOG, (b) phân loại chọn log giá trị, (c) θ chưa biết.
- **(ii)** Đưa bất biến provenance vào STRATUS và đo trên workload k8s thật. Cần cấp phép chạy cluster.
- **(iii)** Dừng hướng này.

Tôi đề xuất **(i) có giới hạn 2 vòng, rồi đánh giá lại**. Không tự mở #0063.

## Core Methodological Contribution

- **Học được:** ranh giới khả giải của recovery phản thực bất đồng bộ do *cách ghi log* quyết định. Log giá trị một phần là nguồn độ khó (H, P1); provenance không bao giờ làm khó thêm (P2).
- **Hạn chế kiến trúc nhắm tới:** agent ghi log giá trị theo thói quen mà không xét hệ quả tính toán của recovery.
- **Cơ chế:** bất biến I.
- **Khác công trình gần nhất:**
  - record/replay ghi nguồn bất định để phát lại. *Giả thuyết, chưa kiểm literature:* nó không phân tích độ phức tạp của log thiếu;
  - backdoor/CSP cho khung chung;
  - #0037–#0039 chỉ xét đủ thông tin.
- **Đánh giá:** chủ yếu là tiến bộ lý thuyết dạng giới hạn và làm rõ khái niệm. Chưa có đóng góp thuật toán mới.
