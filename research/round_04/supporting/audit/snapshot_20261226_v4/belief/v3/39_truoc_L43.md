# 39 · Vì sao belief qua truy vấn trung tính, phần nào giữ, phần nào sửa
Theo `RESEARCH_DIRECTIVE_FAILURE.md`. Dữ liệu: log E2, 14K token, 3–5 chunk/câu. **Thăm dò** = câu 0–140. **Xác nhận** = câu 140–256, chỉ mở sau khi khoá [tiêu chí](supporting/belief/CRITERIA.md). Bản đầu của tài liệu này, viết trước khi có xác nhận, ở `supporting/belief/v3/`.

## Tóm tắt
1. **Sổ đoạn đã trích là phần có giá trị thật**, lặp lại trên dữ liệu độc lập.
2. **Belief về *vị trí* bằng chứng không giúp ở 14K**, cũng lặp lại. Lý do chính là hết dư địa: 83/88 vòng đã trúng ngay chunk đầu.
3. **Lịch sử vẫn có ích, nhưng cho câu hỏi khác:** không phải "bằng chứng ở đâu" mà "còn gì mới để tìm không". Đây là hướng sửa.
4. Hai lời giải thích hấp dẫn tôi rút ra từ phần thăm dò **không lặp lại**. Chúng bị rút lại (mục D).

## A. Giả thuyết gốc
Nhớ chunk đã đọc mà không thấy gì sẽ giúp chọn chunk tốt hơn ở truy vấn sau.

## B. Kết quả theo tiêu chí đã khoá
| | Thăm dò | Xác nhận | Phán quyết |
|---|---|---|---|
| C1a belief cho thứ tự đọc (chunk) | 0,00 | 0,00 | **không có lợi đáng kể** |
| C1b lịch sử cho việc dừng (AUC) | +0,018 [0,003; 0,034] | +0,008 [−0,006; 0,024] | chưa kết luận |
| C2 đẩy chunk im lặng xuống cuối (chunk) | +0,46 | +0,41 [0,29; 0,53] | **có hại** |
| C3 bỏ sổ (chunk) | +0,13 [0,07; 0,19] | +0,17 [0,08; 0,27] | **sổ có lợi** |
| C4 ngưỡng 0,1 so với cố định 2 chunk | 0,70 chunk; giữ +0,9 điểm | 0,70 [0,60; 0,81]; giữ −1,6 [−4,6; 1,5] | chưa kết luận |
| C5' im lặng có tin riêng (log-loss) | — | +0,004 [0,001; 0,008], tức kém đi | **chưa thấy tin riêng** |
| C6 bộ lọc có đổi mục tiêu (chi phí) | −2,4% [−7,8; 3,5] | −4,6% [−12,7; 3,7] | chưa kết luận |
| C8 đổi câu chữ thì trúng lại nhiều hơn | 39/74 so với 14/62 | 35/61 so với 21/41, chênh +0,07 [−0,11; 0,23] | chưa kết luận |

## C. Phần chạy đúng, và vì sao
- **Sổ (bằng chứng dương).** Đoạn đã trích thì không cần tìm nữa. Bỏ nó khỏi điểm làm lộ chunk chứa phần còn thiếu.
- **Lịch sử có thông tin dự đoán.** Thêm "chunk này từng im lặng / từng có tin, nhân độ giống truy vấn" vào điểm BM25 giảm log-loss ở cả hai tập: −0,033 [−0,048; −0,019] và −0,034 [−0,047; −0,021]. *Đây là phép mô tả, không nằm trong phán quyết đã khoá.*
- **Thông tin đó nói về "đã đủ chưa", không về vị trí.** Khi chỉ xét vòng còn thiếu bằng chứng, "im lặng" không thêm gì (C5'). Ở phần thăm dò, Codex đạt mức giảm log-loss gần bằng (−0,030) chỉ với số vòng và độ giống truy vấn, không cần biết reader trả gì. Các ca được giúp là vòng 8–14, khi agent hỏi lại điều đã có.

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
| H3 mục tiêu đổi | có thật, chưa phải nút thắt | nhu cầu chỉ giữ ở 92/193 rồi 63/144 bước. Nhưng cho biết đúng lúc đổi cũng không giúp: −1,7% rồi −2,7%, khoảng đều chứa 0 |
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

Trên log thật, cộng điểm cũ **không** giúp ở 14K (+1,0% [−1,3; 3,2], thăm dò). Giả lập coi điểm mỗi vòng là một lần đo mới, độc lập, của cùng một mục tiêu. Truy vấn thật thì do agent viết lại sau khi thấy kết quả, nên *có thể* đã chứa phần lịch sử đáng kể. Đây là giả thuyết, chưa kiểm.

## F. Chẩn đoán thành phần
| Thành phần | Trạng thái | Quyết định |
|---|---|---|
| Sổ đoạn đã trích | hoạt động, đã xác nhận | **KEEP** |
| Điểm theo truy vấn hiện tại | hoạt động, gần trần ở 14K | **KEEP** |
| Luật "chunk đã đọc thì thôi" | có hại, đã xác nhận | **REJECT** |
| Belief vị trí để xếp thứ tự, 14K | không lợi, đã xác nhận | **REJECT hẹp** |
| Belief vị trí ở kho lớn, chỉ đọc vài chunk | chưa đo | **HOLD** |
| Ngưỡng đọc thích nghi | rẻ hơn ~30%, chưa chắc giữ đủ | **REFINE** |
| Dùng lịch sử để biết "còn gì mới không" | có tín hiệu lặp lại | **REFORMULATE** |

## G. Bản sửa đề xuất
**Đổi đại lượng cần tin, giữ nguyên phần đã chạy.** Trước: P(bằng chứng ở chunk c). Sau: P(đọc dưới truy vấn này còn cho đoạn mới cần).
```
u(c) = P(trúng | điểm c sau khi bỏ đoạn trong sổ)              # giữ nguyên
m    = P(còn đoạn mới để tìm | số vòng, độ giống truy vấn cũ, sổ vừa có thêm gì)   # phần mới, một xác suất cho cả vòng
đọc c theo u giảm dần khi m · u(c) ≥ ngưỡng;   không chunk nào đạt: báo agent "đã đọc phần này, chưa có gì mới"
```
- *Vì sao nhắm đúng nút thắt:* oracle cho đúng đại lượng này giảm 20–23%.
- *Dự đoán:* bộ ước lượng rẻ lấy được 1/4–1/2, tức giảm 5–12% số chunk ở cùng mức giữ. Dưới 5% thì không đáng thêm thành phần.
- *Bác bỏ khi:* trên câu mới, khoảng tin cậy của mức giảm chứa 0, hoặc thua mốc "dừng khi truy vấn lặp lại".
- *Lỗi mới có thể sinh ra:* dừng sớm ở mắt xích cuối; agent lặp vô hạn nếu phản hồi không rõ.
- *Đã có người làm gần:* BeliefRAG (xác suất tra thêm có đổi được câu trả lời), Stop-RAG, cổng dừng của CGDP. **Chưa thấy điểm mới ở mức thuật toán.** Các bài này là mốc bắt buộc.

## H. Phép thử tiếp theo
1. **Log 112K (P7), CPU.** Xét chạm trần trước. Còn dư địa thì so quên hẳn / chỉ giữ hụt / chỉ giữ điểm cũ / giữ cả hai, ở chế độ chỉ đọc 2–4 chunk mỗi vòng. Giả lập dự đoán: giữ cả hai ≥ chỉ điểm cũ > quên > chỉ giữ hụt.
2. **Bản sửa ở mục G**, phát triển trên 256 câu E2 (nay đều là tập phát triển), kiểm trên câu chưa dùng. Lấy 24 câu P7 làm sàng lọc.
3. **Trước hết phải qua P8.** Nếu đưa thẳng đoạn BM25 không kém reader thì ở 14K không còn chỗ đánh giá chính sách đọc nào.

## I. Quyết định
**REFORMULATE.** Bác hẹp: belief về vị trí để xếp thứ tự đọc ở HotpotQA/2Wiki 14K, vì không lợi trên hai tập độc lập và oracle cho thấy gần hết dư địa.
- *Còn dùng được:* sổ, điểm theo truy vấn hiện tại, lịch sử như tín hiệu "đã đủ".
- *Đã xét cách sửa:* học hệ số giữ lại, lọc theo độ giống, lọc theo nhu cầu oracle, sàn phạt 0,4–0,8, cộng điểm cũ. Không cách nào cho lợi ích phân biệt được với 0.
- *Rút lại:* câu "112K không lợi thì bỏ hẳn". Nếu 112K chạm trần thì kết quả đó không nói gì về belief.
- *Mở lại belief vị trí khi:* quên hẳn phải đọc ≥ 1,3 lần mức tối thiểu ở kho lớn.

## Giới hạn
- Log đọc mọi chunk; ngưỡng ở các đường chi phí được quét trên chính tập đánh giá, nên chỉ so thứ hạng, không phải chi phí triển khai (Codex lượt 42).
- Bộ lọc ở C6 chọn mức phạt "im lặng" và "có tin" bằng nhau, nên thực chất phạt việc *đã đọc ở điểm cao*, không phải việc *đọc hụt*. Nền P0 của nó cũng khớp khác M0.
- Lịch sử giả định chunk nào cũng đã được đọc. Chính sách chỉ đọc vài chunk sẽ có lịch sử khác.
- Một reader, một cấu hình (penalty 1,5); chưa đo độ đúng cuối cùng.
