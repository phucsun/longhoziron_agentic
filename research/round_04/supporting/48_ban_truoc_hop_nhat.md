# Architecture Research Proposal · Giao dịch chỉ được giữ khi tác dụng của hành động đã nhận dạng được

Ngày 27/12/2026. Parent: STRATUS (NeurIPS 2025). Tên tạm: *effect-identified transactions*.

**Quyết định: HOLD, chưa triển khai.** Luật giữ/hoàn tác của STRATUS có một lỗ hổng cấu trúc thật. Nhưng chưa có phép thử nào cho thấy cơ chế đề xuất hơn các đối chứng rẻ. Mục H nêu một phép thử để quyết định có đáng dựng nguyên mẫu không.

## A. Chọn parent

| Ứng viên | Trạng thái | Vì sao chọn hoặc bỏ |
|---|---|---|
| **STRATUS** ([arXiv 2506.02009](https://arxiv.org/abs/2506.02009), [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/47a6e9e2c3019f13ad94a0f259fe4970-Abstract-Conference.html)) | Main track, đã kiểm | **Chọn.** Agent sửa hệ thống thật, có toán, có mã, có luật giữ/hoàn tác rõ ràng |
| ACON ([ICML 2026](https://proceedings.mlr.press/v306/kang26b.html)) | Đã kiểm | Bỏ. EXEC-1 không ủng hộ giả thuyết "nén làm giảm đọc lại", và [PAIR 2609.36526](https://arxiv.org/abs/2609.36526) đã sửa điểm yếu gần nhất bằng nhánh phản thực |
| Contract2Tool ([2606.07904](https://arxiv.org/abs/2606.07904)) | Preprint | Không làm parent, giữ làm đối thủ: học tác dụng công cụ từ chênh lệch trước–sau |

## B. Kiến trúc gốc và nguyên lý

```
phát hiện → chẩn đoán → [ghi trạng thái trước → chạy ≤K lệnh → đo trạng thái sau] → giữ / hoàn tác → thử lại
```

- Môi trường: `R: S × A_write → S ∪ {⊥}`. Mức nghiêm trọng `μ(s) = w1|cảnh báo| + w2|vi phạm SLA| + w3|nút hỏng|`.
- Luật R3: giữ khi `s_sau ≠ ⊥` và `μ(s_sau) ≤ μ(s_trước)`; ngược lại hoàn tác.
- Giả định: A1 chỉ một agent ghi tại một thời điểm; A2 hoàn tác trả lại đúng trạng thái cũ; A3 giới hạn số lệnh (K = 20).
- Bảo đảm (Bổ đề 3.1): mức nghiêm trọng nhìn thấy không vượt mức ban đầu.

**Mã phát hành khác bài báo.** Trong bản GitHub `4fc9a5b`, vòng lặp chính chạy các bộ kiểm "đã khoẻ chưa" ở trạng thái sau. Đạt thì nộp; không đạt thì vòng sau được chỉ dẫn hoàn tác toàn bộ rồi làm lại. Tôi không tìm thấy phép so μ(sau) với μ(trước). Phê bình dưới đây nhắm vào hình thức hoá trong bài báo.

## C. Phê bình kiến trúc

`R` không có chỗ cho thay đổi không do agent gây ra. A1 khoá các agent khác, không khoá tải, phần cứng hay bộ điều khiển nền.

**Mệnh đề (Claude và Codex suy ra độc lập).** Cho `μ_sau − μ_trước = τ + d`, với `τ` là tác dụng của hành động, `d` là biến động nền. Nếu lớp môi trường cho phép cả `(τ, d) = (20, −20)` và `(−20, 20)`, hai môi trường cho cùng cặp quan sát (chênh lệch 0) nhưng cần quyết định trái nhau. Luật tất định chỉ dùng hai đầu mút và buộc phải chọn giữ hoặc bỏ sẽ sai ở một trong hai.

**Lỗi theo từng chiều.** Tải tự giảm 30, bản vá làm hại 20 → STRATUS giữ bản vá hại. Tải tự tăng 30, bản vá giúp 20 → STRATUS bỏ bản vá tốt.

**Bổ đề 3.1.** Bước quy nạp cho hành động đọc dùng `s_{i+1} = s_i`. Nếu tải tăng giữa hai lần đọc, bước này không còn đúng, nên bổ đề không đúng tổng quát trong môi trường tự đổi. Ngược lại, STRATUS chỉ hứa chặn mức nghiêm trọng quan sát được, không hứa hành động có tác dụng tốt. EXEC-5 đo điều thứ hai, nên không phải bằng chứng STRATUS vi phạm bảo đảm của chính nó.

Lỗi này không do model yếu hay cài sai. Nhưng nó thuộc về **luật hai đầu mút**, không thuộc mọi agent: agent được quan sát thêm có thể tránh.

## D. Bằng chứng

| Phép thử | Kết quả | Ý nghĩa |
|---|---|---|
| EXEC-5, luật bằng mã | Tải phẳng 100%; tải dao động 70,8%; thêm dồn tải 66,0% | Luật R3 sai được dù cài đúng |
| EXEC-5, đối chứng "so nhịp ngay trước và ngay sau" (Codex đề xuất) | **100% cả ba chế độ** | Trong mô phỏng này không cần cơ chế mới |
| EXEC-5 và 6, Opus không nhắc | Tải dao động 6/6; dồn tải 4/6, rồi 9/9 trên hạt giống mới | Opus tự giữ nhóm đối chứng; không còn dư địa rõ |
| EXEC-4, Opus đọc nhật ký có thay đổi trùng thời điểm | Hoàn thành an toàn 56%; suy luận nhiều hơn 42% | Opus không gây hại, nhưng bỏ không làm 44–58% lệnh |
| EXEC-4, bảng đếm có/không dùng công cụ | 67%, thua câu nhắc riêng 33 điểm [−50; −17] | **Bác** cơ chế bảng tương phản |
| EXEC-4 và 6, câu nhắc | Riêng 100%; chung 47% | Câu nhắc chung không đủ. Câu nhắc riêng vừa cho thông tin vừa chỉ chiến lược, chưa tách được phần nào có tác dụng |

**Đọc kết quả EXEC-4.** Trong các vết đã đọc, Opus dừng vì cho rằng tác dụng phụ "varies from order to order" nên không đủ lượt đọc để hoàn tác an toàn. Điều này phù hợp với cách hiểu "thận trọng trước bằng chứng mơ hồ": 8 đơn với dữ liệu như "2/3 khi có công cụ, 1/5 khi không" chưa loại được tác dụng có điều kiện. Nguyên nhân **chưa được xác định**, và chưa có hàm mất mát để nói từ chối là quyết định tối ưu.

Mỗi ô model có 6–9 ca trong môi trường tự dựng. Đây là sàng lọc; không có số nào nói lên tần suất ngoài thực tế.

## E. Thiết kế lại

```
Gốc:      kế hoạch → chạy → so hai đầu mút → giữ | hoàn tác
Đề xuất:  kế hoạch → tập giả thuyết còn hợp với lịch sử M(h)
             ↑                    │
             │     dấu tác dụng đã rõ? ── có → giữ | hoàn tác
             │                    │ không
             └── phép thử hoàn tác được, làm M(h) hẹp nhất trong ngân sách
                                  │ hết ngân sách → hoàn tác, báo "chưa nhận dạng được"
```

Đơn vị giao dịch đổi từ *chuỗi lệnh* thành *chuỗi can thiệp nhằm phân biệt tác dụng*. Runtime giữ quyền ghi và quyền kết thúc giao dịch. LLM đề xuất kế hoạch và giả thuyết.

**Ba câu hỏi bắt buộc**
1. *Thay cơ chế tính toán nào?* Luật giữ/hoàn tác: từ hàm của hai trạng thái thành hàm của tập tác dụng còn khả dĩ, kèm bước chọn can thiệp.
2. *Vì sao bản gốc sai dù cài đúng?* Hai đầu mút không xác định được dấu của `τ` khi có biến động nền.
3. *Còn gì sau khi bỏ prompt, heuristic, luật dự phòng?* Ngữ nghĩa giao dịch cộng bài toán chọn can thiệp tuần tự. Phần thống kê bên trong là kiến thức đã có. Đóng góp chỉ đứng vững nếu dựng được M(h) **không cần người viết khai trước dạng biến động**. Phần này chưa có lời giải.

## F. Thuật toán

`τ_m = E_m[μ_H(áp dụng) − μ_H(không áp dụng)]`, `I(h) = {τ_m : m ∈ M(h)}`.

```
h ← quan sát ban đầu;  B ← ngân sách (thời gian, thiệt hại)
lặp:
  M ← {m : m chưa bị lịch sử h bác ở mức α}
  nếu M rỗng: HOÀN TÁC, trả "lớp giả thuyết không khớp"
  nếu sup I(h) ≤ 0: triển khai toàn bộ, GIỮ
  nếu inf I(h) > 0: HOÀN TÁC
  E ← {e hoàn tác được, chi phí(e) ≤ B, thiệt hại xấu nhất ≤ giới hạn}
  nếu E rỗng: HOÀN TÁC, trả "chưa nhận dạng được"
  e* ← argmin_{e∈E} max_{m∈M} E_m[độ rộng I(h ⊕ (e, Y))]
  chạy e*, thêm kết quả vào h, trừ B
```

- **Bảo đảm có điều kiện:** nếu mô hình thật nằm trong lớp giả thuyết và bị loại nhầm với xác suất ≤ α *đồng thời trên mọi bước*, xác suất giữ một thay đổi có **tác dụng kỳ vọng** xấu ≤ α. Nó không chặn thiệt hại thực tế của từng lần chạy. Kiểm định mức α ở từng bước riêng lẻ chưa đủ; cần kiểm soát sai số theo chuỗi. Mô hình thật nằm ngoài lớp thì không còn bảo đảm.
- **Đây là bảo đảm khác với STRATUS.** Nó nói về tác dụng của agent, không chặn mức nghiêm trọng tuyệt đối. Giới hạn thiệt hại phải giữ riêng.
- **Độ phức tạp** mỗi bước O(|M|·|E|·n), với n là số lần mô phỏng; không tính lượt gọi LLM.
- **Giới hạn không vượt được:** nếu cho biến động nền tuỳ ý thì M(h) có thể chứa cả hai dấu mãi mãi.

## G. Công trình gần nhất và rủi ro novelty

| Công trình | Đã có | Mức đọc |
|---|---|---|
| [FUNNEL](https://netman.aiops.org/wp-content/uploads/2015/11/FUNNEL_TSC2016.pdf) | Chênh lệch kép để quy biến động cho thay đổi phần mềm | Codex: abstract và đoạn DiD |
| [Kayenta](https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69), [Aegis](https://www.microsoft.com/en-us/research/wp-content/uploads/2022/12/seip23_ageis_cameraReady.pdf) | So với đối chứng hoặc phản thực rồi quyết định dừng | Codex: trích đoạn |
| [Thí nghiệm switchback](https://arxiv.org/abs/2009.00148) | Lịch bật–tắt có xét tác dụng còn lưu | Codex: abstract |
| [Fast Proxy Experiment Design](https://arxiv.org/abs/2407.05330) | Chọn can thiệp rẻ để nhận dạng tác dụng | Codex: abstract |
| [Exogenous MDP, ICML 2018](https://proceedings.mlr.press/v80/dietterich18a.html) | Tách phần trạng thái không do hành động gây ra | Claude: abstract |
| [Contract2Tool](https://arxiv.org/abs/2606.07904) | Học tác dụng công cụ từ vết; tự nêu vết thật có thể nhiễu | Claude: phương pháp và giới hạn |
| [Cordon](https://arxiv.org/abs/2606.17573) | Giao dịch cấp nhiệm vụ cho agent LLM | Codex: abstract |
| [AgentRewind](https://arxiv.org/abs/2608.14380) | Checkpoint ngữ cảnh cùng môi trường | Claude: abstract |

**Rủi ro novelty: cao.** Từng thành phần đều đã có. Chưa tìm thấy giao dịch cho agent LLM bắt buộc tự nhận dạng tác dụng trước khi giữ, nhưng việc rà còn chưa đủ để nói là chưa ai làm. Bản rút gọn thành "phát hiện dồn tải thì đổi cách thử" không phải đóng góp.

## H. Phép thử tối thiểu kế tiếp

Chỉ làm **một** phép, và chưa cần dựng kiến trúc. Câu hỏi: có môi trường thực tế nào mà mọi đối chứng rẻ đều thất bại không?

- **Môi trường:** cơ sở dữ liệu SQLite cục bộ có trigger và tiến trình nền thật, sao lưu và khôi phục được. Tác dụng của hành động đến **trễ**, có lúc **có điều kiện**, xen với tiến trình nền. Quan hệ giữa các tín hiệu phụ và đáp án được ngẫu nhiên hoá để không lộ nhãn.
- **Đối chứng:** luật STRATUS; so ngay trước/ngay sau; canary; switchback chuẩn; Opus effort low và high không nhắc; Opus với câu nhắc chung. Câu nhắc riêng và oracle chỉ để chẩn đoán.
- **Đối chứng thích nghi có sẵn:** ít nhất một phương pháp thiết kế thí nghiệm tuần tự chuẩn, cài đủ như bản gốc.
- **Khoá trước khi chạy:** quyền quan sát của mỗi nhánh, cách tính thiệt hại và lượt đọc, số ca theo tính toán công suất, và một bộ sinh thứ hai chỉ mở khi xác nhận.
- **Thước đo:** hoàn thành an toàn, tính cả thiệt hại trong lúc thử và lượt đọc.
- **Oracle:** nhận đúng các quan sát mà agent được phép có, chỉ biết thêm lớp mô hình. Oracle biết nhãn hay phương trình không chứng minh được bài toán giải được từ dữ liệu.
- **Dựng nguyên mẫu khi:** mọi đối chứng không dùng thông tin đặc quyền ≤ 75%, và oracle với cùng ngân sách ≥ 95%.
- **Bỏ khi:** một đối chứng rẻ hoặc Opus high đạt ≥ 90%. Oracle không đạt thì phép thử không dùng được, không phải bằng chứng bài toán bất khả thi.
- **Sau khi có nguyên mẫu:** bỏ nếu M(h) chỉ hẹp lại khi được cho biết phương trình sinh.
- **Ở giữa hai ngưỡng:** chưa phân định, giữ HOLD.

## I. Phản biện Claude–Codex

| Điểm | Kiểm chứng | Xử lý |
|---|---|---|
| Codex: một luật một nhịp có thể đủ cho EXEC-5 | Đúng, 100% ở cả ba chế độ | Hạ từ "có bằng chứng cần cơ chế" xuống HOLD |
| Codex: lưu lượng làm lộ đáp án | Đúng, 100% ở chế độ dồn tải | EXEC-5 dồn tải không dùng làm bằng chứng cho đề xuất |
| Codex: EXEC-4 không kiểm lệnh có đúng yêu cầu | Lỗ hổng có thật. Kiểm lại: 173/173 lệnh đã làm có lệnh đầu đúng công cụ và giá trị (chưa kiểm trạng thái cuối phiên một) | Kết quả giữ nguyên |
| Codex: Bổ đề 3.1 không còn đúng tổng quát khi môi trường tự đổi | Đúng ở bước quy nạp cho hành động đọc | Đưa vào mục C |
| Codex lượt 82: phản biện bản này, sáu điểm (số đếm sai, mệnh đề và ví dụ, phạm vi bảo đảm, diễn giải EXEC-4, oracle, nói quá) | Đúng cả sáu | Đã sửa; quyết định HOLD được giữ |
| Claude: mã phát hành không cài R3 như bài báo | Codex không được giao mã nên chưa kiểm | Ghi ở mục B |

## J. Quyết định nghiên cứu

**HOLD**, vì hai lý do:
1. Lỗ hổng cấu trúc có thật, nhưng chưa chứng minh được lợi thế của cơ chế đề xuất. EXEC-5 có đối chứng rẻ đạt 100%. EXEC-4 thì Opus còn thất bại, nhưng mới thử một cơ chế thay thế và nó không đạt.
2. Phần có thể là đóng góp, dựng M(h) không cần khai trước dạng biến động, chưa có lời giải.

**Đã loại trong vòng này:** bảng tương phản thống kê; "nén làm giảm đọc lại"; DESIGN (canary rồi chuyển switchback).

**Giữ lại làm insight:** khi nhật ký trộn tác dụng của mình với thay đổi nền, Opus thất bại theo hướng *bỏ không làm*, không phải làm hại (Haiku thì làm hại 33%). Suy luận thêm và câu nhắc chung đều không giúp. Câu nhắc riêng thì có, chưa rõ nhờ thông tin hay nhờ chiến lược.

### Phân loại các phép thử thực thi

| Phép | Loại |
|---|---|
| EXEC-1 | Giả thuyết phương pháp không được ủng hộ |
| EXEC-2 | Không có dư địa với Opus khi được đọc thoải mái |
| EXEC-3 | Cài sai (bộ chấm), INVALID, đã thay bằng EXEC-4 |
| EXEC-4 | Hạn chế quan sát được; cơ chế thay thế không được ủng hộ |
| EXEC-5 | Luật gốc sai được; không có dư địa do đối chứng một nhịp |
| EXEC-6 | Theo tiêu chí khoá: **chưa phân định**. Dồn tải: Opus 9/9 không nhắc. Nhật ký nhiễu: câu nhắc chung không đủ |

Mã, dữ liệu thô, tiêu chí đã khoá: `supporting/exec1/`. Phản biện: `supporting/codex_raw/L80_answer.md`, `L81_answer.md`, `L82_answer.md`.
