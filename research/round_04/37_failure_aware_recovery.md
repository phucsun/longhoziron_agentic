# 37 · Phục hồi khi tra cứu hụt: có cần chẩn đoán không?
Bản nháp trước P7, P8, độ nhạy, P9, X2. **Quyết định tạm: REVISE.** Không phải phương pháp chính.

## 1. Kết luận
- **"Chẩn đoán lỗi rồi chọn cách sửa" không còn là chỗ trống.** Doctor-RAG, Skill-RAG, D2R-RAG, Trace Triage đều làm việc này trong năm 2026.
- **Bằng chứng của họ cho phần chẩn đoán lại yếu.** D2R-RAG không hơn cách cố định "lấy sâu hơn". Trace Triage chỉ hơn mốc theo miền 1,8 điểm, dù hơn hành động cố định tốt nhất 10,7 điểm (mục 3).
- **Về lý thuyết, chẩn đoán sau khi hụt chỉ có ích trong điều kiện hẹp** (mục 4). Nếu phản hồi chỉ là "thấy thì dừng / không thấy", mọi chính sách tất định đều tương đương một lịch đọc tính được từ đầu.
- **Trên HotpotQA/2Wiki gần như không còn dư địa.** BM25 top-20 đã đưa ra đoạn còn thiếu ở 96,7% trong 244 truy vấn; oracle hoàn hảo chỉ thêm được tối đa 3,3 điểm. NoLiMa là nơi còn phải đo (X2).

## 2. Ba bài toán
| | Đại lượng | Biết trước can thiệp? |
|---|---|---|
| Phát hiện hụt | P(chưa đủ \| X) | Một phần: khoảng cách điểm, AUC 0,80 [0,70; 0,90], thăm dò |
| Chẩn đoán | P(cơ chế Z \| X) | Phần lớn là không |
| Chọn hành động | E[lợi ích a − λ·chi phí a \| X] | Chỉ cần cái này để hành động |

X = truy vấn, điểm tra cứu, sổ đã gửi, phản hồi reader. Không có đáp án vàng.

**Loại lỗi, xếp theo lúc nhận ra được** (các loại chồng lên nhau):
- *Trước, rẻ:* từ truy vấn không có trong kho; điểm phẳng; BM25 và dense bất đồng (sau khi chạy cả hai); thực thể trùng tên.
- *Chỉ sau khi thử:* xếp hạng kém hay lấy chưa đủ sâu (đoạn hiện ra khi đào sâu); lệch từ (mở rộng thì trúng); thiếu cầu nối; reader bỏ sót.
- *Gần như không nhận ra được:* đáp án không có trong kho; cần suy luận ngầm. Nhiều cách cùng hụt không chứng minh được điều nào.
- Sửa thành công không chứng minh nguyên nhân: viết lại truy vấn đổi cùng lúc từ, thực thể và thứ hạng.

## 3. Công trình gần nhất (đọc toàn văn hoặc phần phương pháp + thí nghiệm)
| Bài | Phát hiện hụt | Xác định nguyên nhân | Chọn hành động | Ước lượng lợi ích từng hành động | Chi phí trong quyết định | Điểm yếu có bằng chứng |
|---|---|---|---|---|---|---|
| [Self-Route](https://arxiv.org/abs/2407.16833) (EMNLP 2024 Industry) | LLM tự nói không trả lời được | Không (có phân tích 4 loại lỗi, không dùng để quyết định) | Luôn đọc toàn văn | Không | Không | Một nấc duy nhất; k từ 50 trở lên thì ba cách gần bằng nhau |
| [Adaptive-k](https://aclanthology.org/2025.emnlp-main.1017/) (EMNLP 2025) | Không | Không | Cắt ở khoảng cách điểm lớn nhất, cộng 5 đoạn | Không | Không | Một lượt, một bộ tra; không có đường lui khi cả danh sách sai |
| [CRAG](https://arxiv.org/abs/2401.15884) (arXiv) | Bộ chấm T5 | Đúng / sai / lưng chừng | Luật gắn sẵn | Không | Không | Ba nhánh cố định |
| [Adaptive-RAG](https://arxiv.org/abs/2403.14403) (NAACL 2024) | Không, đoán trước | Độ phức tạp câu hỏi | Bộ phân loại 3 mức | Gián tiếp qua nhãn | Ưu tiên cách đơn giản khi hoà | Không sửa sau khi hụt |
| [Doctor-RAG](https://arxiv.org/abs/2604.00865) (arXiv) | **Biết trước là sai (EM=0)** | 4 loại, định vị bước sai | Bảng loại → cách sửa | Không | Không, chỉ đo thời gian | **Lúc suy luận nhận cả đáp án đúng** (phụ lục E, hình prompt "Student Inference") |
| [Skill-RAG](https://arxiv.org/abs/2604.15771) (arXiv) | Dò trạng thái ẩn | LLM viết một câu chẩn đoán | Prompt chọn 1 trong 4 kỹ năng | Không | Không | Không so với "luôn dùng một kỹ năng"; mã phát hành gọi thêm LLM cho bước chọn |
| [D2R-RAG](https://arxiv.org/abs/2606.29377) (Canadian AI 2026) | NLI + đồ thị tri thức | 4 loại | LinUCB | Có, tuyến tính | Có, độ trễ + VRAM | **Cách cố định "lấy sâu hơn" ngang hoặc hơn:** FEVER (ACC) 61,8 so với LinUCB 60,8 và Thompson 61,5; HotpotQA (EM) 40,6 so với 39,8 và 40,4 |
| [VOI budget control](https://arxiv.org/abs/2605.05701) (arXiv) | Tín hiệu bế tắc | Không | Điểm giá trị / chi phí | Có, **hệ số đặt tay** | Có, cốt lõi | Chỉ 3 hành động tìm / tách / trả lời; không chọn cách tra |
| [Trace Triage](https://arxiv.org/abs/2612.09291) (arXiv) | Biết trước là sai | 6 hành động | Rừng ngẫu nhiên | Không | Không | Hành động cố định tốt nhất 32,9; theo miền 41,8; bộ chọn 43,6, không kiểm định; nhãn người 45,1; oracle 54,9 |
| [Pandora's Router](https://arxiv.org/abs/2608.20316) (arXiv) | — | Không | Giá trị thông tin dạng đóng | Có | Có, cốt lõi | Chọn chuyên gia cho một câu hỏi; không tích luỹ bằng chứng văn bản cho QA nhiều bước |
| ITER, SCOUT | xem tài liệu 36 | | | | | |

**Bằng chứng ngược chiều với "cần chọn theo từng câu":**
- [Tra cứu tài chính](https://arxiv.org/abs/2608.00183) (arXiv): oracle trọng số lai dư 21,8%, ba bộ chọn không bộ nào hơn trộn đều có ý nghĩa.
- [RouteabilityBench](https://arxiv.org/abs/2611.34825) (bản PDF ghi NeurIPS 2026, track Evaluations and Datasets; chưa đối chiếu proceedings): dư địa oracle không đủ, phải kiểm có học được không. **Giao thức kiểm dư địa trước khi làm bộ chọn vì vậy cũng không phải đóng góp của ta.**
- [LLMRouterBench](https://arxiv.org/abs/2601.07206) (arXiv): nhiều bộ chọn không hơn mốc đơn giản.

**Điều chưa thấy trong các bài đã đọc** (chưa phải kết luận "chưa ai làm"): so chẩn đoán với chính sách trực tiếp cùng tín hiệu, cùng chi phí; tách phần lợi do chọn đúng với phần lợi do tốn thêm compute.

## 4. Khi nào chẩn đoán có giá trị
Ký hiệu U_g = thành công − λ·chi phí của lịch g; D = kết quả chẩn đoán, chi phí c_D.

1. **So với lịch cố định:** có ích khi và chỉ khi E_D[max_g E(U_g|D)] − max_g E(U_g) > c_D. Cần **đảo thứ hạng** hành động giữa các loại lỗi. Khác xác suất thành công thôi là chưa đủ. Ví dụ: đào sâu 0,9/0,5 và viết lại 0,6/0,4 trên hai loại lỗi → luôn đào sâu.
2. **So với chính sách trực tiếp:** nếu D tính từ X thì max trực tiếp trên X không bao giờ kém. Chẩn đoán chỉ thắng khi mua thêm thông tin, hoặc nhờ ít dữ liệu mà có cấu trúc tốt.
3. **Phản hồi nhị phân làm mất tính thích nghi.** Giả sử sau mỗi hành động chỉ biết "thấy → dừng" hoặc "không thấy". Mọi chính sách tất định khi đó chỉ có một nhánh chưa dừng, nên bằng đúng một lịch g(X) định từ đầu. Giả định: X ban đầu cố định, thành công luôn kết thúc, không quan sát được gì khác (kể cả chi phí thực, từ mở rộng, bằng chứng một phần). *Hụt vẫn đổi hành động tối ưu tiếp theo, nhưng đổi thế nào thì tính trước được. Muốn thích nghi hơn một lịch tốt, phản hồi phải nói nhiều hơn chữ hụt.*
4. **Chi phí cách bậc.** BM25 và dense gần như không tốn token LLM. Có thể chạy hết rồi trộn; chọn giữa chúng không tiết kiệm được bao nhiêu. Quyết định đáng giá là **đưa đoạn nào, bao nhiêu đoạn vào lượt đọc LLM, và khi nào dừng**.

Điểm 1, 2 hai bên suy ra độc lập (Codex lượt 34). Điểm 3 là của Claude, Codex lượt 36 bổ sung giả định.

## 5. Thuật toán nháp: đọc theo xác suất vị trí còn lại
Ý tưởng: không gán nhãn lỗi. Giữ phân phối về **vị trí của bằng chứng còn thiếu**; "loại lỗi" chỉ là trọng số của từng cách xếp hạng, tự đổi sau mỗi lượt đọc.

```
Vào: truy vấn q, kho đoạn P, sổ S, giá trị v, giá token λ
Với mỗi cách xếp hạng m ∈ {BM25, dense, [mở rộng], đều trên kho} và ∅ = "kho không có bằng chứng":
    p_m(j) = xác suất đoạn thứ r_m(j) là đoạn cần         # đường cong hạng→trúng, khớp trên câu huấn luyện
w = trọng số ban đầu theo tín hiệu quan sát được
Lặp:
    π(j) = Σ_m w_m p_m(j)                                    # w gồm cả w_∅; d = xác suất reader nhận ra khi đoạn có mặt
    A = tập đoạn mới có π cao nhất vừa một lượt đọc
    lợi = v·d·π(A);  phí = λ·token(A)
    lợi_mở = ước lượng tăng của lợi nếu trả một lượt mở rộng từ khoá, trừ phí lượt đó
    nếu max(lợi − phí, lợi_mở) ≤ 0: dừng, báo "không thấy", kèm khối xác suất còn lại
    làm hành động tốt hơn
    nếu thấy: ghi sổ, cập nhật q theo phần còn thiếu, tính lại
    nếu không: Z_m = 1 − d·p_m(A)  (Z_∅ = 1); p_m(j) ← p_m(j)(1 − d·1[j∈A]) / Z_m; w_m ← w_m Z_m / Σ w Z
```
- Công thức trên giả định **một** đoạn còn thiếu. Nhiều đoạn vàng: tính cho từng mắt xích, hoặc phải đổi công thức lợi ích. Bản nháp đầu cập nhật w mà không cập nhật p_m, sai từ vòng thứ hai (Codex lượt 36); bản này khớp phép liệt kê trên ví dụ số.
- **Trạng thái:** (q, p, w, ngân sách). **Bất định:** π và w. **Độ phức tạp:** O(|M|·|P|) mỗi vòng, không gọi LLM ngoài lượt đọc.
- **Kế thừa:** lý thuyết tìm kiếm tối ưu (cập nhật xác suất khi tìm hụt), trộn thứ hạng, giá trị thông tin, Self-Route, Adaptive-k. *(Nguồn cổ điển của lý thuyết tìm kiếm: theo trí nhớ, chưa kiểm.)*
- **Phần có thể là đóng góp:** một phân phối vị trí chung cho mọi cách tra và cho LLM đọc; mô hình hoá việc reader bỏ sót (d < 1); quy tắc dừng cho biết còn bao nhiêu xác suất chưa thấy.
- **Điểm yếu tự nhận:** theo mục 4.3, phần cập nhật khi hụt thực ra định trước được từ đầu. Vậy lợi ích chỉ đến từ (a) lịch tốt hơn trộn đều hay RRF, (b) quy tắc dừng, (c) lúc tìm được một phần. Nếu RRF + đọc theo lô 20 đạt cùng đường chất lượng–chi phí thì thuật toán này không đáng.

**Bác bỏ rẻ nhất:** phát lại trên CPU với thứ tự đầy đủ mà X2 lưu. Đường cong hạng→trúng khớp trên phần huấn luyện. So token đọc ở cùng mức phủ, cùng cỡ lô, tính cả lô cuối, truy vấn không tìm thấy và phí mở rộng, với (i) RRF theo lô, (ii) xen kẽ BM25/mở rộng/dense, (iii) BM25 theo lô, (iv) đọc hết. Không giảm được ≥20% token so với cách tốt nhất trong (i)–(iii) trên dữ liệu ngoài mẫu → bỏ. Phép này đặt d = 1 (reader hoàn hảo): nó chỉ bác bỏ lợi ích *xếp lịch*, chưa nói gì về việc xử lý reader bỏ sót.

## 6. Thí nghiệm
| | Trả lời | Trạng thái |
|---|---|---|
| P9 (khoá) | Mở rộng từ khoá có đủ thay việc đọc trên NoLiMa? | trong hàng đợi |
| **X2** `supporting/recov/` | Sáu cách tra ở cùng số đoạn, có dense (qwen3-embedding 0,6B) và dây chuyền cố định; dư địa; chính sách ngoài mẫu | test đạt, sau P9 |
| **X1** `supporting/cfgx/` | Tương tác phương pháp × cấu hình; nhiễu nền | test đạt, sau X2 |

**NoLiMa đại diện cho gì:** đoạn cần tìm không chia sẻ từ với câu hỏi và chỉ nối được bằng tri thức ngầm (ví dụ nhà hát ↔ thành phố). Đây là bài toán khoa học hẹp, kim tổng hợp, 58 câu từ 5 cặp khuôn. Kết quả ở đây chỉ là sàng lọc. Chọn nó vì cơ chế này, không phải vì BM25 kém; nếu dense giải được thì phải nói rõ.

## 7. Quy tắc quyết định cho strategic review
| Kết quả | Quyết định |
|---|---|
| Tra lai + một lượt đọc đạt ngưỡng trên NoLiMa (X2) | Bỏ chẩn đoán; D chỉ còn phần "đưa gì vào lượt đọc và khi nào dừng" |
| Dư địa nhỏ ở cả hai tập | Dừng hướng chọn hành động tra cứu |
| NoLiMa có dư địa và chính sách trực tiếp lấy được ≥1/3 | Mới cho phép đo tiếp trên tập lớn, nhiều khuôn hơn. X2 tự nó không đủ để GO |
| Có dư địa, không lấy được | Không làm bộ chọn; ghi nhận kết quả âm |
| Cấu hình đảo hạng reader và BM25 (độ nhạy, X1) | Mở lại các kết luận về reader trước khi chọn |
