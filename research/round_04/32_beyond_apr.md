# 32 · Sau PARSER và APR: hạn chế gốc, cơ chế ứng viên và cách bác bỏ

26/12/2026. Trạng thái: **REVISE, chưa chọn phương pháp chính**. Số E2 lấy ở 83–85/256 câu, nên còn đổi. Mọi số trong tài liệu này là thăm dò, chưa phải xác nhận.

## Kết luận tạm thời
1. APR chữa một lỗi có thật nhưng hiếm trên tập đang dùng. Không nên chọn làm phương pháp chính lúc này.
2. Lỗi thường gặp hơn trong trace là **bế tắc**: hỏi tiếp mà không nhận thêm bằng chứng mới. 9/20 câu sai từng có hai truy vấn liên tiếp như vậy; 8/20 kết thúc như vậy. Chưa chứng minh đây là nguyên nhân gây sai.
3. Cơ chế nên thử tiếp: dùng bế tắc làm tín hiệu để **đổi cách đọc** (mở nguồn hoặc liệt kê ứng viên), không chỉ để dừng. Số câu có dấu hiệu cứu được hiện ít và có yếu tố gây nhiễu, nên phải qua cổng bác bỏ ở mục 6 trước.

## 1. Nguyên lý: quyết định đặt đúng chỗ chưa?
Agent đọc chọn bằng chứng khi chỉ biết một truy vấn và một chunk. Có ba mức mất thông tin (Codex lượt 17 tách, Claude đồng ý):

| Mức | Ví dụ | Khôi phục được không |
|---|---|---|
| Mất trong tin nhắn | bỏ ứng viên thứ hai, bỏ tên chủ thể | Không, nếu chỉ nhìn tin nhắn |
| Còn trong tài liệu | hỏi lại bằng tên đầy đủ | Có, nếu lead biết cần hỏi |
| Mất với cả giao thức | hết lượt, lead không có dấu hiệu để hỏi | Không |

Phát biểu phòng thủ được: *PARSER không báo cho lead biết điều gì đã bị bỏ, nên lead không biết lúc nào phải hỏi khác đi.* Đây là hạn chế có điều kiện. Phản bằng chứng: 151/168 đoạn vàng (90%, đo ở 79 câu) từng được trích ở một lượt nào đó.

- Chốt tại chỗ: khi thuộc tính phân biệt có trong truy vấn và trong chunk.
- Hoãn: khi nó ở chunk khác, ở mắt xích sau, hoặc lead đã làm rơi khỏi truy vấn. Ca 2wiki-10937 thuộc loại cuối: câu hỏi ghi "Wild Geese (Film)", lead hỏi "Wild Geese film director".

## 2. Lỗi APR nhắm tới phổ biến đến đâu
Quy tắc văn bản, không dùng kết quả của phương pháp nào để định nghĩa.

| Đo | Kết quả |
|---|---|
| 2Wiki 14K: câu có đoạn khác trùng tên với đoạn vàng | 9/128 (7%); tính cả lồng tên 26/128 |
| 2Wiki 112K | 14/128 (11%); tính cả lồng tên 35/128 |
| Cùng câu 112K, rút ngẫu nhiên còn 100 đoạn | 3/128; tính cả lồng tên 6/128 |
| E2: câu có ≥2 tiêu đề cùng khớp tên trong truy vấn, ngay trong một chunk | 9/83 |
| Trong 9 câu đó, PARSER trả lời sai | 1 |

Vậy độ dài làm tăng tên cạnh tranh, nhưng PARSER thường vẫn trả lời đúng. Quy tắc này bỏ sót bí danh và tên viết khác và lồng tên cũng gây báo nhầm, nên đây chỉ là ước lượng thô, không phải cận dưới. Nếu P4 đạt mà điểm cuối không tăng, đó là trường hợp "chữa được nhưng hiếm".

## 3. Bế tắc: lỗi lớn hơn
"Lượt đứng" = một **truy vấn** không mang về câu trích nào mới. Đơn vị là truy vấn, vì một lượt của lead có thể gồm nhiều truy vấn. "Mới" đo bằng độ trùng từ (≥80% là cũ), nên chỉ là xấp xỉ.

| | Số câu | PARSER đúng | Bắt trả lời (F) đúng | Đưa đoạn vàng (G) đúng |
|---|---|---|---|---|
| Có ≥3 lượt đứng liên tiếp | 13 | 4 | 7 | 10 |
| Có ≥2 lượt đứng liên tiếp | 19 | 10 | 13 | 15 |
| Không có 2 lượt đứng liên tiếp | 66 | 55 | – | – |

49% số lượt (167/339) là lượt đứng. Ba kiểu nguyên nhân nhìn thấy trong trace:
- **Mất chủ thể:** 2wiki-12374, lead nhận "He was born in Tehran…" nhiều lần mà phần lớn không kèm tên người. 53/380 câu trích mở đầu bằng đại từ hoặc danh từ trống.
- **Nhầm thực thể:** 2wiki-10447, thông tin về một Atma Ram khác (bộ trưởng) tới lead 7 lần.
- **Đủ bằng chứng mà không chốt:** 2wiki-7612.

**Bảng trên bị lệch nặng theo độ dài.** Ở 88 câu, mọi câu có từ 6 truy vấn trở lên đều từng đứng, nên vùng đó không có nhóm đối chứng. So các câu đã tới cùng một mốc (Codex lượt 18, Claude chạy lại khớp):

| Đã có ít nhất | Hai truy vấn gần nhất đứng: A đúng | Không đứng: A đúng |
|---|---|---|
| 3 truy vấn | 3/6 | 17/24 |
| 4 truy vấn | 4/8 | 10/16 |
| 5 truy vấn | 1/7 | 7/11 |

Cùng chiều ở cả ba mốc nhưng mẫu quá nhỏ để kết luận.

**Số câu có dấu hiệu cứu được, đo trước khi sửa lỗi "unknown"** (không phải trần chặt: G đúng không cần cũng không đủ để S thắng; riêng hqa-29 PARSER đã đúng, chỉ F sai; câu 8702 có nhãn đáng ngờ)**:** 4/87 câu (4,6%) vừa bế tắc, vừa F sai, vừa G đúng: 2wiki-2184, hqa-29, 2wiki-10937, 2wiki-8702. Câu 8702 bị xoá nhiều phản hồi do lỗi "unknown", nên sau khi sửa con số có thể xuống sát hoặc dưới 3%. Ca duy nhất của APR (10937) cũng nằm trong nhóm này. Chỉ 27/342 truy vấn lặp y nguyên: lead thường đổi câu chữ mà vẫn nhận lại bằng chứng cũ.

**Yếu tố gây nhiễu, phải kiểm trước khi tin:** (a) agent đọc của ta chạy temperature 0, bài gốc 0,7, nên hỏi lại dễ nhận câu cũ; (b) một phần lượt đứng do lỗi "unknown", nhánh B1 sẽ cho biết còn bao nhiêu; (c) model 4B lượng tử hoá và chưa RL có thể lặp nhiều hơn bản RL; (d) Claude đã đọc các câu này khi lập giả thuyết.

## 4. APR nếu coi là phương pháp đã công bố

| Hạn chế | Bằng chứng hiện có |
|---|---|
| Vẫn để agent đọc quyết định thế nào là "khớp" | suy luận |
| Trả giá token ở mọi lượt, dù tín hiệu trùng tên chỉ xuất hiện ở 23/1304 lượt đọc | đo trên E2 |
| Danh sách dài làm lead 4B nhiễu, chuyển lỗi sang bước chọn | giả thuyết, P4 và 2×2 sẽ đo |
| Không chữa bế tắc, truy vấn sai, chunk trả Unknown sai | trace |
| Gom theo tên có thể nhập hai người hoặc tách bí danh | suy luận |

## 5. Các cơ chế vượt APR

| | Cơ chế | Nền tảng | Giữ / sửa | Rủi ro chính | Ưu tiên |
|---|---|---|---|---|---|
| **S** | **Đổi cách đọc khi bế tắc** | HALT (Findings EMNLP 2026), CGDP (preprint), β-GRPO (EMNLP 2025) | giữ tín hiệu "không có gì mới"; đổi hành động từ *dừng* sang *mở nguồn / liệt kê* | "bắt trả lời" đã lấy phần lớn lợi ích | 1 |
| G1 | Học lúc nào nên chuyển quyết định cho lead | Learning to Defer (ICML 2020) | giữ mục tiêu tối ưu lợi ích chuyển giao; sửa cho nhiều bước, có chi phí token | agent không thú nhận mơ hồ | 2, chỉ khi S có dư địa |
| T | Báo số ứng viên trước, chi tiết sau | top-k deferral (ICLR 2026), ReadAgent (ICML 2024) | giữ mở theo yêu cầu; thêm tín hiệu về phần bị bỏ | như trên | gộp vào S |
| G2 | Phân giải thực thể chung bằng đồ thị | Ganea & Hofmann (EMNLP 2017) | thêm cạnh có nguồn và truy vấn phân biệt | thiếu cạnh đúng | 3 |
| G3 | Chọn tập bằng chứng theo độ phủ trên mỗi token | Lin & Bilmes (ACL 2011) | thêm yếu tố phân biệt giả thuyết | bằng chứng hai bước chỉ có ích khi đi cùng nhau | 3 |

S và G1 gặp nhau ở một ý. Phản biện mạnh nhất của Codex với G1 là: *agent đã giấu mơ hồ thì ai báo?* S trả lời bằng tín hiệu nằm ngoài agent đọc, tính từ lịch sử, không cần thêm lời gọi model.

**Thuật toán S**
```
ledger = []                                   # câu trích đã tới lead, kèm số đoạn nguồn
mỗi lượt t:
  F = đọc song song như PARSER (đã sửa lỗi unknown)
  new = các câu trích trong F chưa có trong ledger
  nếu new rỗng hai lượt liên tiếp và chưa leo thang ở trạng thái này:
     C = tối đa m đoạn nguồn của các câu trích khớp nhất với câu hỏi gốc + truy vấn
     gửi lead: nguyên đoạn C (kèm tiêu đề) + danh sách ứng viên từ các chunk chứa C
  nếu vẫn bế tắc sau khi leo thang: bắt lead trả lời
```
**Thử trên trace, S cứu được loại nào?**
- *Có thể cứu:* 2wiki-10937, nếu liệt kê lại cả chunk. Chỉ mở đoạn đã trích thì vẫn sai phim. Vậy phần **liệt kê** quan trọng hơn phần mở nguồn ở ca này.
- *Không cứu bằng mở nguồn đã trích:* 2wiki-2184, vì đáp án nằm ở đoạn khác. Cần truy vấn mới.
- *Không cần S:* 2wiki-7612, bắt trả lời là đủ. *Quá sớm:* 2wiki-12374, hai lượt đầu rỗng nên chưa có nguồn để mở.

Phần gần nhất đã có: ReadAgent (ICML 2024) mở nguyên văn từ bản tóm lược khi cần; CANOPY (2610.00923, preprint) nén bằng chứng ở nhiều độ chi tiết và truy hồi thêm khi bộ phê bình thấy thiếu; phát hiện bế tắc bằng độ mới của quan sát (CGDP), dừng theo độ phủ bằng chứng (HALT). Phần có thể còn lại là dùng bế tắc để chọn *độ chi tiết của tin nhắn* trong hệ đọc phân tán. Chưa khẳng định là chưa ai làm.

Bối cảnh lý thuyết: bài information bottleneck (2607.16133) cho rằng hệ đa agent có lợi khi tin chuyển tiếp gần đủ và giảm hoặc đảo chiều khi mất tin, nhất là với model mạnh. ExtAgents (ACL 2026) đồng bộ tri thức giữa agent để mở rộng ngoài cửa sổ ngữ cảnh. Bài Inference-Time Budget Control (2605.05701, preprint) chấm điểm hành động theo giá trị thông tin trên mỗi đơn vị ngân sách; đây là đối thủ gần của G1. Các bài này mới đọc abstract, trừ khi ghi khác.

## 6. Bác bỏ rẻ nhất (khoá tiêu chí trước khi có kết quả B1)
**P4 giữ nguyên.** Thêm hai phép kiểm, không sửa E2/B1/P4:
- **P5a (CPU, khi nhánh B1 xong):** đếm câu có ≥2 lượt đứng liên tiếp, B1f sai và đoạn vàng (G) cho đáp án đúng. **< 3% tổng số câu → bỏ S trên hai tập này.** Đây là ngưỡng vận hành, không phải ước lượng lợi ích. 8/256 câu có CI95 khoảng 1,6–6,0%, nên phải báo kèm khoảng tin cậy.
- **P5b (GPU nhỏ, chỉ khi P5a đạt):** câu mới, agent đọc temperature 0,7 như bài gốc. Nếu số câu bế tắc giảm hơn một nửa → bế tắc chủ yếu do cấu hình của ta, bỏ S.

Sau đó mới so S với: B1f (dừng rồi trả lời), bắt trả lời ngay lúc báo bế tắc, leo thang ngẫu nhiên tại **cùng tiền tố, cùng ngân sách còn lại**, và luôn mở nguồn. S phải thắng cả bốn mới có đóng góp.

## 7. Thiết kế 2×2 và các nhánh cùng ngân sách

| | Không nguồn | Có nguồn |
|---|---|---|
| Một ứng viên | M00 | M01 |
| Nhiều ứng viên | M10 | M11 |

- Mọi nhánh dùng cùng kho ứng viên do một lượt đọc sinh ra, chỉ khác phần gửi đi. "Nguồn" = tiêu đề + số đoạn, cùng quy tắc cho mọi nhánh. M10 không được lén mang tên đầy đủ mà M00 không có.
- Bản phát lại chỉ đo tác dụng của khâu truyền. Lỗi sinh ứng viên và phản ứng của lead phải đo riêng bằng chạy đầu–cuối.
- Thêm: thích nghi (S), top-k cố định, giữ tất cả, và **đối chứng cùng token**: M00 được bù bằng các câu lân cận của câu trích cho tới bằng số token M11.
- Thêm nhánh rẻ dễ bị quên: **gửi kèm câu hỏi gốc cho agent đọc**.
- Chạy đủ bốn ô, đo tương tác M11 − M10 − M01 + M00. Bản trước định bỏ M01, M10 khi M11 không thắng; cách đó có thể che hai tác dụng ngược chiều nhau.
- Câu lân cận có thể tự tiết lộ chủ thể, nên đối chứng bù token là đối chứng mạnh, không phải token rỗng. Tính token của cả khâu sinh danh sách, đọc lại, lead và lịch sử.
- 2×2 này chưa kiểm việc mở nguyên đoạn của S; đó là nhánh riêng.

**Chỉ số báo riêng, không thay tiêu chí P4:** độ phổ biến; tỉ lệ cứu có điều kiện; tỉ lệ làm hỏng câu vốn đúng; recall bằng chứng; recall ứng viên; độ đúng khi chọn (chỉ tính khi ứng viên đúng đã tới lead); điểm cuối; token thêm; đường cong theo ngân sách.

| Cứu có điều kiện | Độ phổ biến | Kết luận |
|---|---|---|
| thấp | bất kỳ | cơ chế sai, bỏ |
| cao | thấp | cơ chế đúng, tập không phù hợp: đánh giá thêm trên tập độc lập, **vẫn báo tập gốc** |
| cao | cao | đi tiếp |

Tập độc lập ứng viên, chốt trước khi có kết quả: RAMDocs (COLM 2025, có dữ liệu công khai, nhưng không phải multi-hop tài liệu dài) và DeepAmbigQA (preprint, 3.600 câu, một nửa mơ hồ; chưa thấy dữ liệu công khai).

**Đánh giá đã kiểm:** một câu chỉ bị loại khi đoạn vàng không chứa đáp án, nhãn mâu thuẫn với đoạn vàng, hoặc câu hỏi thiếu thông tin. Người kiểm chỉ thấy câu hỏi, nhãn và đoạn vàng, không thấy đầu ra của phương pháp nào, và kiểm **mọi** câu chứ không chỉ câu sai. Điểm chính thức luôn báo cạnh bên.

## 8. Chọn chunk
- **Im lặng có thừa không?** Chưa kết luận được. Ở 79 câu, 736/1153 lượt đọc im lặng, trong đó 195 ở chunk có đoạn vàng (có thể vì truy vấn hỏi mắt xích khác).
- **Đoán trước được không?** Với chính truy vấn của lead ở 14K, BM25 top-2 giữ 92%, top-3 giữ 99%. Nhưng mỗi tài liệu chỉ có khoảng 3,6 chunk nên con số này gần như hiển nhiên.
- **Ở 112K (25,6 chunk), chỉ dùng câu hỏi gốc:** top-8 giữ 72% đoạn vàng, top-14 giữ 83%; đủ mọi đoạn vàng ở top-14 chỉ 63%. Chưa có truy vấn từng lượt ở độ dài này nên đây là đối chứng yếu.
- **Khôi phục khi chọn sai:** bế tắc cũng là tín hiệu để đọc lại mọi chunk. Đây là chỗ hai hướng ghép được.
- **So với APR:** hướng này tiết kiệm tính toán, không trực tiếp tăng điểm. Có KV cache thì phần tiết kiệm nhỏ đi. Để sau.

## 9. Trả lời chín câu hỏi
1. **Hạn chế gốc của PARSER?** Agent đọc bỏ thông tin mà không báo; lead không có cách biết. Có điều kiện, chưa chứng minh gây thiệt hại lớn sau khi sửa lỗi.
2. **APR giải quyết gì?** Chỉ phần nhiều đối tượng cùng khớp trong một chunk.
3. **Hạn chế của APR?** Trả giá mọi lượt cho lỗi hiếm; không chữa bế tắc; đẩy lỗi sang bước chọn.
4. **Cái gì có thể vượt cả hai?** Đổi cách đọc khi bế tắc (S). Chưa có kết quả nào cho thấy nó thắng.
5. **Kế thừa gì?** Dừng theo độ mới của bằng chứng, learning to defer, mở nguồn theo yêu cầu.
6. **Mới ở đâu?** Dùng bế tắc để chọn độ chi tiết của tin nhắn. Mới hẹp, và chỉ là kết quả tìm kiếm tới nay.
7. **Vì sao có thể thắng?** Chỉ tốn thêm ở câu bế tắc. Nhóm đó PARSER đúng 10/19 so với 55/66, nhưng chênh lệch này lẫn với độ dài. Chưa có ca nào chứng minh S thực sự cứu được.
8. **Bác bỏ rẻ nhất?** P5a, chỉ CPU.
9. **Còn gì khi mọi lỗi code đã sửa?** Chính P5a trả lời: nó đo trên B1f, tức sau khi đã sửa. Dưới 3% thì không đáng theo tiếp S trên hai tập này. Điều đó không tự loại APR; APR do P4 quyết định.

## 10. Đồng thuận và bất đồng sau Codex lượt 18
- Codex tái lập được các số ở mục 2, 3 và giữ quyết định **REVISE**. Claude nhận: lệch độ dài, đơn vị truy vấn, bỏ chữ "trần", chạy đủ 2×2, thêm đối chứng cùng tiền tố.
- Thứ tự thống nhất: E2 → B1 → P4 → P5a và kiểm nhãn mù → P5b → phát lại ghép cặp tại lúc báo → 2×2 và chạy đầu–cuối trên câu mới.
- Chưa phân xử: lợi ích của S đến từ liệt kê hay mở nguồn. Phép phát lại ghép cặp sẽ tách hai phần này.
