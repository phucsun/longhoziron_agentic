# Tài liệu 46 · Vì sao nối bằng mã 2/16 còn model đọc bảng 12/16

*26/12/2026. Chẩn đoán trên 16 câu MuSiQue phát triển, Claude Opus 5.5 mức thấp. Có dùng nhãn vàng để can thiệp, nên đây không phải kết quả phương pháp. Tập 397 câu vẫn đóng.*

## Kết luận

1. **Chấm lại bằng một luật chung, khoảng cách là 2 và 14 câu** (thay cho 2 và 12), mỗi bên thêm một câu đúng một phần.
2. **Trong 12 câu chênh, 3–5 câu suy được từ bảng.** Claude đếm 5 (3, 6, 8, 9, 15), Codex đếm 3 (bỏ 8 và 9). Phép nối hụt vì tên khác nhau, tham số nằm sai ô, hoặc cần hiểu nghĩa.
3. **7–9 câu còn lại không có đủ căn cứ trong bảng.** Model trả đúng nhờ kiến thức ngoài hoặc vì chặng cuối chỉ có một ứng viên.
4. **Nửa bộ thử thiếu căn cứ ngay trong văn bản.** Ở 8/16 câu, ít nhất một chặng chỉ được gợi ý, không được nói ra.
5. **Bản vá một phía sửa hai thứ khác nhau.** 4 câu là lỗi khớp tên hoặc cách ghi. 6 câu là câu thiếu căn cứ, nơi model thường trả địa danh đứng gần.
6. **Quyết định: A, chỉnh biểu diễn, như một phép chẩn đoán có điều kiện dừng.** Về mặt công bố, kiến trúc vẫn HOLD (E).

## 1. Hai phương pháp có cùng đầu vào không

| Yếu tố | Nối bằng mã | Model đọc bảng |
|---|---|---|
| Đoạn văn, đầu ra worker, kế hoạch | giống | giống, từ cùng một lần chạy đã đóng băng |
| Bảng | đã bỏ bộ "NONE" và phần trong ngoặc | bảng thô |
| Câu hỏi gốc | không thấy | **có thấy** |
| Kiến thức của model | không | **có** |

- Bỏ câu hỏi gốc, model vẫn đúng 13/16 theo luật chấm cũ. Vậy câu hỏi gốc không phải nguyên nhân chính.
- Khác biệt lớn nhất là kiến thức và quyền đoán.

## 2. Từng câu

Claude và Codex chú giải độc lập 52 chặng, trùng nhau 47. Cả hai đều gán 12 chặng là "chỉ được ngụ ý" và không gán chặng nào là "worker bỏ sót điều đã nói rõ". Một ca gần ranh giới là câu 11: văn bản ghi "Zaragoza, Aragon", worker chỉ nộp Zaragoza.

S: có, khớp tên. A: có, khác cách ghi. I: văn bản không nói rõ. W: sai chủ thể. Cột "model lấy từ đâu" dựa trên lượt chạy buộc ghi nguồn từng chặng.

| Câu | Chặng | Nối đứt vì | Model đọc bảng | Lấy từ đâu |
|---|---|---|---|---|
| 1 Violante | S I S | thiếu nơi mất của Titian | đúng | kiến thức |
| 2 Southeast Library | S I S S | thiếu nơi mất của Rapson | đúng | kiến thức, một ứng viên cuối |
| 3 Governor of Vatican | S A A | "Saint Peter" và "St. Peter's Basilica" | đúng | bảng |
| 4 Falling Out | S I I | thiếu Toronto, Casa Loma | đúng | kiến thức, **đáp án không có trong bảng** |
| 5 Don Werner | S I I I | thiếu ba chặng | đúng | kiến thức, **đáp án không có trong bảng** |
| 6 Vatican độc lập | S A S | như câu 3 | đúng | bảng |
| 7 Genesis | A A S S | bản cũ nối được nhờ khớp lỏng | đúng | bảng |
| 8 Jordan | A S S | câu con mất chữ "Jordan" (lỗi kế hoạch) | đúng | bảng |
| 9 Mushkil | S A A | "Partition of India", "Hind" và "Hindu" | đúng | bảng, một phần kiến thức |
| 10 RX 350 | S S A | bản cũ nối được nhờ khớp lỏng | một phần (chỉ có năm) | bảng |
| 11 Palau | A I A | thiếu nơi mất của Martin | đúng | kiến thức, một ứng viên cuối |
| 12 Bridge of Sighs | S I A | thiếu nơi mất của Gabrieli | đúng | kiến thức, một ứng viên cuối |
| 13 Gold rush | S W I I | sai và thiếu | sai | đoán |
| 14 Greyhound | S S S | không đứt | đúng | bảng |
| 15 Juicy Lucy | A S S | "Jucy" và "juicy" | đúng | bảng |
| 16 Merkel | S I A | thiếu quốc tịch | đúng | kiến thức |

Lượt ghi nguồn được chạy riêng. Trong 14 câu nó được chấm đúng lúc đó, chỉ 7 câu có dòng cho mọi chặng, 7 câu phải dùng kiến thức ngoài.

**Kiểm nhân quả** trên 4 câu có chặng giữa bị thiếu (1, 2, 11, 12), mỗi điều kiện 12 lượt:

| Bảng | Đúng | Từ chối | Khác |
|---|---|---|---|
| Tên thật | 12 | 0 | 0 |
| Tên hư cấu | 12 | 0 | 0 |
| Tên thật + một ứng viên cạnh tranh ở chặng cuối | 10 | 0 | 2 |
| Tên hư cấu + một ứng viên cạnh tranh | **4** | **8** | 0 |

Khi mất cả kiến thức lẫn lối tắt "một ứng viên", model không còn ghép được và phần lớn là từ chối. Đã chấm lại lời từ chối theo tiêu chí bổ sung; bộ chấm đầu tính nhầm vài lượt là đúng.

## 3. Kiến trúc hay cách hiện thực hỏng

| Khả năng | Kết luận |
|---|---|
| A. Trích song song hỏng về bản chất | Chưa thấy trong mẫu này, trừ ca ranh giới ở câu 11 |
| B. Biểu diễn thiếu thông tin | **Có.** 14–15/52 chặng có đủ dữ kiện nhưng ghi sai ô hoặc khác tên |
| C. Thuật toán ghép hỏng | Chưa thấy dấu hiệu, nhưng cũng chưa thử đủ. Mẫu gần như không có ứng viên cạnh tranh, mâu thuẫn hay trùng tên |
| D. Cài đặt hoặc nhận diện thực thể sai | **Có.** Lỗi đã sửa, và lời nhắc cũ khiến worker ghi "Governor of Vatican City" thay vì "Vatican City" |
| E. Model dùng thông tin mã không có | **Có, 7–9 trong 12 câu chênh** |

## 4. Can thiệp từng thành phần

Nối theo luật chặt mới, bảng đóng băng, không gọi model. Mỗi dòng cộng thêm vào dòng trước. "Thêm thông tin" nghĩa là có dùng giá trị vàng không nằm trong bảng.

| Can thiệp | Thêm thông tin? | Đúng /16 |
|---|---|---|
| Gốc | – | 1 |
| + bí danh đúng | không | 3 |
| + chuyển tham số về đúng ô | không | 5 |
| + đồng nhất theo nghĩa ("Partition of India" với lúc Pakistan ra đời) | không, nhưng cần hiểu nghĩa | **7** |
| + sửa Zaragoza thành Aragon | có | 7 |
| + cạnh giữa bị thiếu | có | 12 |
| + cạnh cuối | có, **chính là đáp án** | 15 |

Câu 10 đúng một phần từ dòng thứ ba trở đi.

- Mức cao nhất khi chỉ sửa tay cách biểu diễn là **7 câu**, cộng một câu đúng một phần. Đó cũng là tất cả câu đủ căn cứ theo Claude. Nếu theo Codex, câu 8 và 9 không tính, còn 5.
- Ba dòng cuối dùng nhãn vàng. Chúng chỉ cho biết chỗ thiếu nằm ở đâu, không chứng minh phép nối tốt.
- Bản gốc còn 1 thay vì 2 vì luật mới không cho khớp tập con như "Germany" với "East Germany".
- Độ phủ chặng: 25/52 khớp ngay, 39/52 có mặt trong bảng. Câu đủ mọi chặng: 8/16.
- Không can thiệp nào cho đáp án sai. Mẫu ít cạnh tranh nên chưa kết luận được tỷ lệ nối sai.
- Chưa đo độ chính xác của toàn bộ 321 bộ trích, vì chưa chú giải các bộ ngoài đường vàng.

## 5. Mất gì khi chuyển văn bản thành bảng

Giả định cần kiểm: *văn bản có thể được từng worker chuyển độc lập thành quan hệ đủ chính xác và đầy đủ*.

**Đúng với điều được nói rõ. Sai với điều chỉ được gợi ý.** Các loại mất mát đã thấy:

| Loại | Ví dụ |
|---|---|
| Danh tính thực thể | "Jucy Lucy", "Hind" |
| Tham số lọt vào tên | "Governor of Vatican City", "Lexus RX 350" |
| Mức địa lý | Zaragoza thay cho Aragon |
| Chi tiết kèm theo | "(over the Rio di Palazzo)" là đáp án nhưng bị bỏ cùng dấu ngoặc |
| Độ chắc chắn | "Ali, dù một số người tranh cãi" thành một bộ như mọi bộ khác |

Chưa thấy ca nào do phủ định hay điều kiện. Mẫu này không đủ để nói về hai loại đó.

### Bằng chứng yếu: một kết quả suýt bị hiểu nhầm

Với 13 chặng ngụ ý hoặc sai, cùng văn bản:

| Cách hỏi | Bắt được /13 |
|---|---|
| Để ngỏ, trích mọi quan hệ, cho phép ghi "gợi ý" | 2 |
| Để ngỏ, từng quan hệ một (tên hư cấu) | 2 |
| Để ngỏ, buộc xét mọi thực thể (tên hư cấu) | 3 |
| Đã biết chủ thể, cho phép suy đoán (tên hư cấu) | **10** |
| Đã biết chủ thể, bỏ đoạn nguồn | trả NONE 12/13 |

Đọc tới đây, dễ kết luận "bằng chứng yếu chỉ nhận ra được khi đã gắn biến", và đó sẽ là một ý hay. **Đối chứng tiếp theo làm yếu hẳn cách hiểu này.** Hỏi cùng người đó về nơi sinh, nơi mất, nơi an táng, nơi học đại học: ở 16 lần hỏi mà nhãn không gán, model vẫn trả cùng địa danh 13 lần. Câu trả lời gần như không đổi theo quan hệ được hỏi, nên không thể coi nó là bằng chứng cho quan hệ đó. Cách giải thích hợp nhất là đoán theo tên đứng gần. Mẫu mới có 5 người, và chưa thử với địa danh cạnh tranh.

## 6. Bản vá một phía đã sửa điều gì

Nhóm chia theo chú giải của Claude. Codex xếp câu 8 và 9 sang nhóm không đủ căn cứ.

Một luật chấm cho mọi cột, trên câu trả lời đầy đủ, kèm danh sách đáp án tương đương do Claude duyệt tay cho 5 câu (3, 7, 10, 12, 15). Danh sách này được lập sau khi thấy kết quả. "+½" là một câu đúng một phần.

| Nhóm câu | Đọc hết | Tuần tự | Nối | Model đọc bảng | Nối + vá một phía | Nối + vá hai phía |
|---|---|---|---|---|---|---|
| Đủ căn cứ (8) | 8 | 6 | 2 +½ | 7 +½ | 6 +½ | 6 +½ |
| Không đủ căn cứ (8) | 8 | 6 | **0** | 7 | 6 | 5 |
| Tổng (16) | 16 | 12 | 2 +½ | 14 +½ | 12 +½ | 11 +½ |

Điểm từng câu nằm trong [bảng chấm lại](supporting/strong/gap/rescore.txt). Các bảng ở tài liệu 45 dùng luật cũ.

- Ở nhóm đủ căn cứ, bản vá thêm 4 câu (3, 6, 9, 15). Cả bốn là lỗi khớp tên hoặc cách ghi. **Biểu diễn tốt hơn có thể tránh được.**
- Ở nhóm thiếu căn cứ, bản vá thêm 6 câu, phù hợp với việc đoán theo tên đứng gần.
- Phép nối không trả lời câu nào thiếu căn cứ. Thước đo hiện tại phạt hành vi đó.

**Kiểm độc lập từ bên ngoài:** [một preprint tháng 12/2026](https://arxiv.org/abs/2612.10746) rà 1.650 cặp MuSiQue-Full và loại 288 cặp vì đoạn văn thiếu dữ kiện cần thiết. Họ dùng tiêu chí chặt hơn (năm model cùng đồng ý), nên 17% của họ và 8/16 của chúng tôi không so trực tiếp được.

**Ảnh hưởng tới các phép trước:** mọi so sánh trên MuSiQue thưởng cho phương pháp chịu đoán và phạt phương pháp đòi căn cứ. Các phép đang xếp hàng giữ nguyên tiêu chí khoá, nhưng khi đọc phải báo riêng nhóm đủ căn cứ.

## 7. Thử sửa ngay ở khâu trích

Bắt worker điền đúng ô biến, không chuẩn hoá tay. Dự đoán ≥ 5 câu trong 8 câu suy ra được. **Chỉ được 2** (thêm khớp tên lỏng: 3). Tham số đã về đúng ô ("Vatican City", "Peter"), nhưng tên vẫn lệch ("Saint Peter" và "Peter"), và lần trích mới sót vài bộ mà lần cũ có. Sửa lời nhắc là chưa đủ.

## 8. Thay phép nối cứng thì sao

| Hướng | Đã có gì | Đánh giá |
|---|---|---|
| Nối theo nghĩa | [LOTUS](https://arxiv.org/abs/2407.11418), [FDJ](https://arxiv.org/abs/2512.05399): lọc rẻ trước, chỉ hỏi LLM khi chưa chắc | kế thừa được, không mới |
| Trích rồi khớp | [Stretto](https://arxiv.org/abs/2602.04430) | gần với khâu của ta |
| Giữ ngữ cảnh khi trích | [SocraticKG](https://arxiv.org/abs/2601.10003), [Wikontic](https://arxiv.org/abs/2512.00590) | đã nêu đúng loại mất mát này |
| Gắn biến theo xác suất | Scallop, DSR-LM | chỉ có ích khi có nhiều ứng viên cạnh tranh; mẫu này gần như không có |

LOTUS đã đọc từ trước. Các bài còn lại trong bảng mới đọc tóm tắt hoặc trích đoạn.

**Chưa có lý do làm phép nối mềm.** Model đọc bảng, một lượt gọi, đã đúng 7 câu và một câu đúng một phần trong 8 câu đủ căn cứ. Phương pháp mới phải hơn nó ở nơi nó hỏng: bảng quá dài cho một lượt đọc, hoặc cần biết câu nào không có căn cứ.

## 9. Tính công cho worker (nhánh chẩn đoán)

Mô phỏng trên CPU, có đáp án chuẩn. p: tỷ lệ sót. a: tỷ lệ tên lệch. d: tỷ lệ dữ kiện trùng.

| Điều kiện | Câu có tín hiệu | Worker có ích được công > 0 | Shapley |
|---|---|---|---|
| Không lỗi | 100% | 100% | 100% |
| Có trùng (d = 0,5) | 89% | **40%** | 90% |
| Có sót (p = 0,25) | 42% | 53% | 53% |
| Phép nối hỏng tên (a = 0,27) | 39% | **39%** | 39% |
| Nhiều lỗi cùng lúc (p, a, d = 0,25, 0,27, 0,5) | 32% | **23%** | 31% |

- Công dương luôn rơi vào worker có ích trong mô phỏng này, do quan hệ là một-một. Không suy rộng.
- **Phép nối sai thì công sai theo.** Khi chỉ có lỗi tên, 61% worker có ích bị công 0 oan. Khi nhiều lỗi cùng lúc, riêng phép nối gây ra 32%.
- Bỏ-một không chia được công khi hai worker thay thế nhau. Shapley sửa được chỗ đó, không sửa được cạnh thiếu.
- p và a lấy từ tỷ lệ chặng thiếu và chặng khác tên trong mẫu; d là giả định.
- Chỉ từ con số công 0, không biết được lỗi do trích hay do nối.

→ Độ nhạy 23% dưới ngưỡng 80% đã khoá. **Không dùng để huấn luyện ở dạng này.**

## 10. Mục tiêu tối ưu thật sự

| Cách làm | Tổng token vào | Token trên đường dài nhất (ước lượng) | Số vòng |
|---|---|---|---|
| Đọc hết 16K | 24,6K | 24,6K | 1 |
| Truy xuất tuần tự | **6,2K** | **6,2K** | 3,25 |
| Trích song song + model đọc bảng | 29,2K | khoảng 8,4K | 2 |
| Trích song song + nối + vá | 30,5K | khoảng 9,7K | 2,44 |

Ước lượng giả sử bốn worker đều nhau, chạy cùng lúc.

- **Ở 16K, đọc song song không thắng truy xuất tuần tự ở cột nào ngoài số vòng.** Giảm số vòng không đồng nghĩa nhanh hơn.
- Dữ liệu hư cấu, 40 dữ kiện cạnh tranh, token mỗi câu: đọc-nối 9,3K, MapReduce đã sửa 13,2K, CoA khoảng 14K, đọc hết 3,7K.
- Chưa đo thời gian thực và bộ nhớ đỉnh.
- **Nơi có thể có lợi, đều chưa kiểm:** văn bản vượt cửa sổ model; truy xuất từ khoá kém; câu hỏi đếm hoặc tổng hợp phải đọc hết; nhiều câu hỏi dùng chung một lần trích.

## 11. Kiểm mã

- Hai bản nối viết từ cùng đặc tả. Codex được yêu cầu không xem mã của Claude trước khi viết.
- Trùng nhau trên 19 ca Codex soạn, 3 ca lấy từ lỗi thật, 5.000 bảng ngẫu nhiên không bí danh, và 14 bảng thật × 8 can thiệp (hai câu bảng lớn chưa so được với bản vét cạn).
- Còn lệch 41/20.000 bảng ngẫu nhiên khi bí danh đi cùng tên có dấu phẩy, do đặc tả mơ hồ. Không gặp trên bảng thật đã so.
- Bản nối cũ (jr1b) còn lỗi: cắt ở 20.000 đường, bộ trùng thành phiếu, khớp "Germany" với "East Germany". Điểm 2/16 cũ giữ để đối chiếu; kết luận dựa trên bản mới.

## 12. Quyết định

| Phương án | Hiểu biết khoa học | Tính mới | Bằng chứng | Khả thi | Tiềm năng bài top |
|---|---|---|---|---|---|
| **A. Chỉnh biểu diễn** | vừa | thấp | 1 → 7 khi sửa tay mà không thêm thông tin | cao | thấp nếu đứng một mình |
| B. Làm lại phép ghép | thấp | thấp | chưa có: mẫu này không gây áp lực lên phép ghép | cao | thấp |
| C. Lai ký hiệu và model | vừa | thấp–vừa | 2 trong 7 câu cần hiểu nghĩa; nhưng model đọc bảng đã gần trần | vừa | chưa thấy |
| D. Tính công | vừa | vừa, sát Scallop | chống lại: độ nhạy 23% | thấp | thấp lúc này |
| E. HOLD cả kiến trúc | – | – | không có lợi thế ở 16K | – | – |

**Chọn A, có giới hạn.** Kiến trúc như một đề tài công bố vẫn HOLD. Lý do chọn A thay vì bỏ: nguyên lý chưa bị bác, và chỗ hỏng thật đã được khoanh.

**Phép quyết định tiếp theo.** Bộ hư cấu, mọi quan hệ nói rõ, có nhiều tên gọi cho một thực thể, có thực thể cạnh tranh ở mọi chặng, một phần câu cố ý thiếu một cạnh.

- Chạy cả độ dài ngắn, nơi bảng vừa một lượt đọc, lẫn độ dài lớn.
- Model đọc bảng được chia bảng, tra bảng, ghi nguồn và từ chối, **cùng ngân sách token** với nhánh nối.
- Thêm đọc hết và truy xuất tuần tự.
- **Tiếp tục nếu** nhánh nối hơn model đọc bảng ≥ 10 điểm ở câu đủ căn cứ, hoặc không kém hơn quá 3 điểm mà trả lời bừa ít hơn ≥ 15 điểm ở câu thiếu cạnh. Với chênh lệch dùng để quyết định, tính theo từng cặp câu, cận dưới khoảng tin cậy 95% phải trên 0.
- **Bỏ (REJECT) nếu** không đạt điều kiện tiếp tục, và model đọc bảng ngang hoặc hơn về độ đúng ở mọi độ dài.
- **Các trường hợp còn lại:** giữ HOLD, không thêm vòng tinh chỉnh.

**Cơ hội đáng theo dõi, chưa phải tuyên bố:** phép nối tự tách "có đường căn cứ" với "không có". Model đọc bảng thường trả lời cả hai như nhau, nhưng khi buộc ghi nguồn thì nó tự khai phần dùng kiến thức. Buộc ghi nguồn vì vậy là đối chứng rẻ phải vượt qua.
