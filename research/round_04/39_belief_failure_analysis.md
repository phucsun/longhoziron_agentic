# 39 · Vì sao belief qua truy vấn trung tính, phần nào giữ, phần nào sửa
Theo `RESEARCH_DIRECTIVE_FAILURE.md`. Dữ liệu: log E2, 14K token, 3–5 chunk/câu. **Thăm dò** = câu 0–140. **Xác nhận** = câu 140–256, chỉ mở sau khi khoá [tiêu chí](supporting/belief/CRITERIA.md). Bản đầu của tài liệu này, viết trước khi có xác nhận, ở `supporting/belief/v3/`.

## Tóm tắt
1. **Sổ đoạn đã trích là phần có giá trị thật**, lặp lại trên dữ liệu độc lập.
2. **Belief về *vị trí* bằng chứng không giúp ở 14K**, cũng lặp lại. Lý do chính là hết dư địa: 83/88 vòng đã trúng ngay chunk đầu.
3. **Dư địa nằm ở việc biết khi nào đã đủ bằng chứng**, không nằm ở thứ tự đọc. Nhưng bản sửa rẻ đầu tiên (số vòng, độ giống truy vấn) **trông như chưa lấy được dư địa đó** (mục G); tài liệu 40 cho thấy lỗi chủ yếu ở thước đo.
4. Hai lời giải thích hấp dẫn tôi rút ra từ phần thăm dò **không lặp lại**. Chúng bị rút lại (mục D).
5. Bản trước của tài liệu này ghi REJECT hẹp cho belief vị trí. Codex lượt 43 chỉ ra điều đó trái tiêu chí đã khoá. Nay là **HOLD**.

## A. Giả thuyết gốc
Nhớ chunk đã đọc mà không thấy gì sẽ giúp chọn chunk tốt hơn ở truy vấn sau.

## B. Kết quả theo tiêu chí đã khoá
| | Thăm dò | Xác nhận | Phán quyết |
|---|---|---|---|
| C1a belief cho thứ tự đọc (chunk) | 0,00 | 0,00 | **không có lợi đáng kể** |
| C1b lịch sử cho việc dừng (AUC) | +0,018 [0,003; 0,034] | +0,008 [−0,006; 0,024] | chưa kết luận |
| C2 đẩy chunk im lặng xuống cuối (chunk) | +0,46 | +0,41 [0,29; 0,53] | **có hại** |
| C3 bỏ sổ (chunk) | +0,13 [0,07; 0,19] | +0,17 [0,08; 0,27] | **sổ có lợi** |
| C4 ngưỡng 0,1 so với cố định 2 chunk | tỉ lệ 0,70 (1,40 chunk/vòng); giữ +0,9 điểm | tỉ lệ 0,70 [0,60; 0,81]; giữ −1,6 [−4,6; 1,5] | chưa kết luận |
| C5' im lặng có tin riêng (log-loss) | — | +0,004 [0,001; 0,008], tức kém đi | **chưa thấy tin riêng** |
| C6 bộ lọc có đổi mục tiêu (chi phí) | −2,4% [−7,8; 3,5] | −4,6% [−12,7; 3,7] | chưa kết luận |
| C8 đổi câu chữ thì trúng lại nhiều hơn | 39/74 so với 14/62 | 35/61 so với 21/41, chênh +0,07 [−0,11; 0,23] | chưa kết luận |

## C. Phần chạy đúng, và vì sao
- **Sổ (bằng chứng dương).** Đoạn đã trích thì không cần tìm nữa. Bỏ nó khỏi điểm làm lộ chunk chứa phần còn thiếu.
- **Lịch sử có thông tin dự đoán.** Thêm "chunk này từng im lặng / từng có tin, nhân độ giống truy vấn" vào điểm BM25 giảm log-loss ở cả hai tập: −0,033 [−0,048; −0,019] và −0,034 [−0,047; −0,021]. *Đây là phép mô tả, không nằm trong phán quyết đã khoá.*
- **Nhưng log-loss tốt hơn chưa thành chi phí thấp hơn.** Chính mô hình lịch sử đó đổi số chunk +18,1% ở thăm dò và −12,7% ở xác nhận, cả hai khoảng đều chứa 0.
- *Giả thuyết, chưa chứng minh:* thông tin này nói về "đã đủ bằng chứng chưa" hơn là về vị trí. C5' phù hợp với điều đó, nhưng C5' dùng biến kiểm soát khác nên không đủ để kết luận.

## D. Phần không chạy, và lời giải thích bị bác
| Lời giải thích | Thăm dò | Xác nhận | Kết luận |
|---|---|---|---|
| Im lặng còn giá trị khi truy vấn chỉ sửa một phần (tỉ số trúng thật/dự đoán) | 0,51 [0,23; 0,86] | 1,08 [0,64; 1,60] | không lặp lại, rút lại |
| Im lặng còn giá trị khi cùng nhu cầu (oracle) | 0,60 [0,40; 0,87] | 0,96 [0,66; 1,32] | không lặp lại, rút lại |
| Đổi câu chữ là thứ quyết định | mạnh | yếu, chưa kết luận | HOLD |

## E. Nguyên nhân gốc
| Giả thuyết | Trạng thái | Bằng chứng |
|---|---|---|
| H6/H9 chạm trần | **được ủng hộ, lặp lại** | trúng ngay chunk đầu 85/95 rồi 83/88; Codex tính riêng oracle thứ tự chỉ tiết kiệm 2,2% |
| H8 dùng sai chỗ | **được ủng hộ, lặp lại** | thay "đã đủ bằng chứng chưa" bằng oracle: −20% [−28; −12] rồi −23% [−31; −14] số chunk. Biết vòng nào đọc cũng vô ích: −40% rồi −42% |
| H3 mục tiêu đổi | có thật, chưa phải nút thắt | nhu cầu chỉ giữ ở 92/193 rồi 63/144 bước. Cho bộ lọc biết đúng lúc nhu cầu đổi cũng không cứu được nó: phạt đủ mức thì +59,0% [36,0; 102,8] rồi +16,0% [−10,5; 49,8]; giới hạn mức phạt ở 0,6 (mức sàn tốt nhất trong ba) thì −1,7% rồi −2,7%, khoảng chứa 0. "Nhu cầu" ở đây là đoạn vàng còn thiếu có hạng BM25 tốt nhất, chỉ là xấp xỉ |
| H1 không có tin về vị trí | phù hợp ở 14K | C1a, C5' |
| H4, H5, H10 | chưa tách được | cần đọc lại cùng chunk bằng truy vấn cũ và mới |

**Vì sao dữ liệu giả lại cho lợi ích lớn?** Hai lý do, đều kiểm được bằng giả lập:
1. *Belief thắng nhờ cộng dồn điểm tra cứu cũ, không nhờ các lần hụt* (Codex lượt 42). Khi mọi chunk đều được đọc, hụt không đổi thứ hạng.
2. *Giữ lần hụt mà quên điểm cũ là quên có chọn lọc.* Chunk được đọc vì từng có điểm cao; bỏ nửa đó mà giữ nửa "đã hụt" làm belief lệch.

| Giả lập: 28 chunk, đọc 2 chunk/vòng, đổi cách hỏi mỗi vòng | Tra cứu mạnh | Tra cứu yếu |
|---|---|---|
| Quên hẳn | 86% tìm được | 56% |
| Chỉ giữ lần hụt | 81% | 49% |
| Chỉ giữ điểm cũ | 94% | 69% |
| Giữ cả hai | 95% | 72% |

Trên log thật, cộng điểm cũ **không** giúp ở 14K (+1,0% [−1,3; 3,2], thăm dò). Giả lập coi điểm mỗi vòng (kể cả khi câu chữ không đổi) là một lần đo mới, độc lập, của cùng một mục tiêu. Truy vấn thật thì do agent viết lại sau khi thấy kết quả, nên *có thể* đã chứa phần lịch sử đáng kể. Đây là giả thuyết, chưa kiểm.

## F. Chẩn đoán thành phần
| Thành phần | Trạng thái | Quyết định |
|---|---|---|
| Sổ đoạn đã trích | hoạt động, đã xác nhận | **KEEP** |
| Điểm theo truy vấn hiện tại | hoạt động, gần trần ở 14K | **KEEP** |
| Luật "chunk đã đọc thì thôi" | có hại, đã xác nhận | **REJECT** |
| Belief vị trí, 14K | biến thể Bayes đã thử không giúp thứ tự đọc (C1a); phần dừng chưa kết luận (C1b, C6) | **HOLD**, ưu tiên thấp vì gần trần |
| Belief vị trí ở kho lớn, chỉ đọc vài chunk | chưa đo | **HOLD** |
| Ngưỡng đọc thích nghi | rẻ hơn ~30%, chưa chắc giữ đủ | **REFINE** |
| Biết "đã đủ bằng chứng chưa" bằng số vòng, độ giống | xếp hạng tốt, chưa tiết kiệm ổn định | **HOLD** bản này; giữ đại lượng, đổi tín hiệu |

## G. Bản sửa đã thử, và vì sao chưa đủ
**Ý tưởng:** đổi đại lượng cần tin, từ P(bằng chứng ở chunk c) sang P(đọc dưới truy vấn này còn cho đoạn mới cần). Khớp gộp một mô hình; không nhân hai xác suất, vì nhân sẽ tính trùng (Codex lượt 43).

Đây là phép thử **phát triển**: cả hai nửa dữ liệu đều đã mở. Khớp trên nửa này, đo trên nửa kia. Nền so sánh là "chỉ điểm sau sổ".
| Số chunk/vòng để giữ 90–99% vòng trúng | Đo trên 140–256 | Đo trên 0–140 |
|---|---|---|
| + số vòng | −12,6% [−24,4; −1,5] | +1,0% [−12,2; 16,0] |
| + số vòng, độ giống truy vấn | −9,0% [−25,9; 4,4] | +2,3% [−10,8; 21,9] |
| Đủ tín hiệu rẻ | −8,5% [−25,3; 5,0] | +3,8% [−10,3; 23,0] |
| Mốc: bỏ vòng khi truy vấn lặp lại | +9,1% [−14,6; 34,5] | +3,9% [−10,2; 47,5] |
| *Oracle: đã đủ bằng chứng* | −22,7% [−33,2; −12,8] | −20,1% [−27,6; −11,4] |
| *Oracle: vòng nào đọc cũng vô ích* | −42,3% [−52,8; −29,2] | −39,6% [−48,4; −29,7] |

**Kết quả: chưa chứng minh được tiết kiệm ổn định.** Các khoảng chồng nhau, nên cũng chưa thể nói hai nửa thật sự khác nhau. Chọn ngưỡng trên nửa này rồi áp sang nửa kia cũng vậy: trong 8 phép so (4 biến thể × 2 chiều, không tính mốc), 7 phép có số chunk và tỉ lệ giữ đổi cùng chiều, tức chủ yếu dịch dọc đường đánh đổi. Ngoại lệ duy nhất là "độ giống truy vấn" đo trên 0–140: chunk −5,9% [−11,4; 0,7], giữ +0,4; đo ở chiều kia thì chunk +23,7%.

**Vì sao xếp hạng tốt (AUC cấp vòng ≥2: 0,85 → 0,91 và 0,83 → 0,92) mà không tiết kiệm rõ?**
- *Đã quan sát:* con số nhạy với từng câu. Có 192 và 224 vòng trúng, nên giữ 97% là chỉ được hụt 5 và 6 vòng. Bỏ một câu là mức của "đủ tín hiệu rẻ" chạy từ −12,7% đến −5,1% ở nửa sau, từ −1,2% đến +8,3% ở nửa đầu. Oracle "đã đủ" thì ổn định: −24,0% đến −20,1%, và −20,5% đến −17,3%.
- *Biểu diễn (giả thuyết):* số vòng và độ giống chỉ đếm hành vi, không cho biết sổ đã trả lời được câu hỏi chưa. Vài vòng khó có điểm BM25 thấp, ví dụ "Babylon dynasty king father death location", nhưng có vòng đạt 0,98. Chưa đo độ lệch từ ngữ nên chưa kết luận.

**Đính chính ([tài liệu 40](40_stopping_reformulation.md), mục 5): kết quả "chưa ổn định" ở bảng trên chủ yếu do thước đo.** Bảng tính "giữ được" theo vòng còn ≥1 đoạn mới. Đếm từng chunk trúng thì cùng bộ ước lượng cho −15,5% và −21,6%, khoảng đều dưới 0. Các bảng C4, C6 và mục E của tài liệu này cũng dùng thước cũ; phán quyết đã khoá giữ nguyên, nhưng mức "giữ" bị nói cao hơn thật. Oracle "đã đủ" ở đây chỉ nghĩa là đã trích được một mảnh từ mỗi đoạn vàng.

**Sửa nhỏ nhất tiếp theo:** một tín hiệu đọc *nội dung* sổ, tức hỏi mô hình "các đoạn đã có đủ trả lời câu gốc chưa, còn thiếu gì". Cần GPU, nên chỉ chạy sau hàng đợi, trên log có sẵn, một lượt gọi mỗi vòng.
- *Dự đoán:* nếu giả thuyết biểu diễn đúng thì giảm số chunk ở **cả hai** nửa.
- *Bỏ nếu:* gộp hai nửa, cận dưới của khoảng tin cậy > −5% (tức loại được mức giảm 5%), hoặc chi phí gọi thêm lớn hơn phần đọc tiết kiệm được.
- *Khoảng rộng chứa cả 0 và −5%* thì HOLD, không phải bác.
- *Đã có người làm gần:* BeliefRAG, Stop-RAG, cổng dừng của CGDP. **Chưa thấy điểm mới ở mức thuật toán**; đây là các mốc bắt buộc.

## H. Phép thử tiếp theo
1. **Log 112K (P7), CPU.** Xét chạm trần trước, và cần ≥20 vòng trúng thuộc ≥10 câu. Còn dư địa thì so quên hẳn / chỉ giữ hụt / chỉ giữ điểm cũ / giữ cả hai, ở chế độ chỉ đọc 2–4 chunk mỗi vòng. Giả lập dự đoán: giữ cả hai ≥ chỉ điểm cũ > quên > chỉ giữ hụt.
2. **Tín hiệu đọc nội dung sổ ở mục G**, phát triển trên 256 câu E2 (nay đều là tập phát triển), kiểm trên câu chưa dùng.
3. **Trước hết phải qua P8.** Nếu đưa thẳng đoạn BM25 không kém reader thì ở 14K không còn chỗ đánh giá chính sách đọc nào.

## I. Quyết định
**REFORMULATE** cho mục tiêu của thuật toán: từ "bằng chứng ở đâu" sang "đã đủ chưa". **HOLD** cho belief vị trí.
- *Vì sao không REJECT:* tiêu chí khoá đòi cả C1a và C1b đều "không có lợi đáng kể". C1b chưa kết luận.
- *Đã bác, trong phạm vi hẹp:* biến thể Bayes đã thử có lợi đáng kể (≥ 0,05 chunk) cho thứ tự đọc ở HotpotQA/2Wiki 14K.
- *Còn dùng được:* sổ, điểm theo truy vấn hiện tại, lịch sử như tín hiệu ứng viên, chưa xác nhận.
- *Đã xét cách sửa:* học hệ số giữ lại, lọc theo độ giống, lọc theo nhu cầu oracle, sàn phạt 0,4–0,8, cộng điểm cũ. Không cách nào cho lợi ích phân biệt được với 0.
- *Rút lại:* câu "112K không lợi thì bỏ hẳn". Nếu 112K chạm trần thì kết quả đó không nói gì về belief.
- *Belief vị trí được xét tiếp khi:* log 112K không chạm trần theo quy tắc đã khoá (quên hẳn > 1,1 lần mức tối thiểu).

## Giới hạn
- Log đọc mọi chunk; ngưỡng ở các đường chi phí được quét trên chính tập đánh giá, nên chỉ so thứ hạng, không phải chi phí triển khai (Codex lượt 42).
- Bộ lọc ở C6 chọn mức phạt "im lặng" và "có tin" bằng nhau, nên thực chất phạt việc *đã đọc ở điểm cao*, không phải việc *đọc hụt*. Nền P0 của nó cũng khớp khác M0.
- Lịch sử giả định chunk nào cũng đã được đọc. Chính sách chỉ đọc vài chunk sẽ có lịch sử khác.
- Các oracle ở mục E chạy với khớp chéo và nền hơi khác nền chính. Bản ở mục G tính lại hai oracle dừng trên cùng một nền và cho số gần như cũ; oracle "nhu cầu đổi" chưa được tính lại.
- Một reader, một cấu hình (penalty 1,5); chưa đo độ đúng cuối cùng.
