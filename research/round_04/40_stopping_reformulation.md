# 40 · Từ "bằng chứng ở đâu" sang "đọc thêm có đáng không"
Dữ liệu: 256 quỹ đạo PARSER (E2), HotpotQA + 2Wiki, 14K token, 998 vòng. **Mọi số ở đây là thăm dò**: các câu này đều đã mở. Mã và kết quả ở [supporting/stopping/](supporting/stopping/).

## 1. Kết luận
1. **Kết luận cũ "bộ ước lượng không ổn định" phần lớn do thước đo.** Thước cũ tính "giữ được" khi một vòng còn ≥1 đoạn mới, nên bỏ qua đoạn thứ hai bị mất. Nhưng lợi ích thật cũng **khiêm tốn hơn** con số đẹp nhất:

| Ba tín hiệu so với chỉ điểm BM25, số chunk phải đọc | 0–140 | 140–256 | Gộp |
|---|---|---|---|
| Giữ 90–99% từng chunk trúng | −15,0% [−24,7; −1,6] | −23,6% [−33,8; −13,7] | −20,3% [−25,4; −11,5] |
| Giữ 95–98% độ phủ đoạn vàng cuối cùng (có bù ở vòng sau; từng nửa: 95–99%) | −3,1% [−25,0; 16,1] | −30,5% [−39,0; −12,8] | −17,8% [−27,8; −2,0] |
| Buộc giữ 90–99% chunk trúng *từ vòng hai*, tính mọi chi phí | +17,8% | −5,6% | — |
| như trên, chỉ tính chi phí từ vòng hai | −4,8% | −23,2% | — |

   Hai dòng cuối (phản ví dụ của Codex) cho biết **lợi ích đến từ đâu**: 288/477 chunk trúng đến ở vòng đầu. Ba tín hiệu dồn ngân sách đọc về vòng đầu và siết các vòng sau. Chúng *chưa* cho thấy biết chọn đúng vòng muộn nào còn đáng đọc.
2. **Ba tín hiệu là đủ trong các đặc trưng đã thử:** điểm BM25 sau khi bỏ đoạn đã có, số vòng, độ giống truy vấn cũ. Thêm hai biến lịch sử của chunk chỉ đổi +0,1% [−1,4; 1,1].
3. **Oracle đó không đo "đủ bằng chứng".** Nó đo "đã trích được một mảnh từ mỗi đoạn vàng".
4. **Dư địa dừng toàn cục đến từ lead bị lặp:** 24/256 câu chạy hết lượt chiếm 36% số vòng. PARSER cộng ép trả lời khi hết lượt được +3,5 điểm [1,6; 6,2] mà không đọc thêm.
5. **Tất cả là thăm dò trên quỹ đạo cố định.** Chưa có bằng chứng về độ đúng khi chạy khép kín, và chưa có điểm mới ở mức thuật toán.

## 2. Ba niềm tin khác nhau
| | Câu hỏi | Trạng thái |
|---|---|---|
| Vị trí | dữ kiện ở đoạn nào? | HOLD; gần trần ở 14K, chờ log 112K |
| Đủ | những gì đã có đủ trả lời chưa? | có tín hiệu; trùng hướng với HALT, SIM-RAG, S2G-RAG |
| Đáng đọc | đọc thêm có tăng xác suất đúng nhiều hơn chi phí? | là đại lượng đúng để quyết định, nhưng cần tín hiệu phân loại câu |

**Khi nào "đủ" và "đáng đọc" cho cùng quyết định?** Gọi p là xác suất đã đủ. Nếu đọc khi đã đủ là vô ích, và đọc khi thiếu luôn tăng xác suất đúng một lượng b cố định, thì giá trị đọc thêm là b(1−p) − c. Khi đó hai câu hỏi trùng nhau tại ngưỡng p = 1 − c/b. Chúng tách nhau khi b thay đổi theo trạng thái:
| Tình huống | "Đủ chưa?" | "Đáng đọc?" |
|---|---|---|
| Thiếu, kho không có dữ kiện | đọc tiếp | dừng |
| Có vẻ đủ, còn nhập nhằng thực thể | dừng | đọc để phân biệt |
| Thiếu, mắt xích sau vẫn tìm được | đọc tiếp | đọc tiếp |
| Đáp án đúng, model kém tự tin | đọc tiếp | dừng |
| Model tự tin, bằng chứng thiếu | dừng (nếu dựa vào tự tin) | đọc tiếp |

**Kết quả lý thuyết** ([theory.py](supporting/stopping/theory.py), quy hoạch động chính xác, 48 cấu hình, 0 ngoại lệ). Một dữ kiện có trong kho với xác suất r, mỗi lần đọc thấy với xác suất d, chi phí c. Sau n lần hụt:

r_n = r(1−d)^n / (1 − r + r(1−d)^n), và nên đọc tiếp khi r_n·d > c.

r_n chỉ giảm, nên luật tối ưu là *bỏ sau một số lần hụt cố định*. Đây là trường hợp đơn điệu cổ điển của bài toán dừng, không phải kết quả mới. **Hệ quả, trong mô hình này:** nếu mọi câu có cùng r và d thì đếm số lần hụt đã tối ưu. Luật phức tạp hơn có thể thắng khi quan sát được r hoặc d khác nhau giữa các câu. *Mô hình sai khi* cần nhiều dữ kiện (lượt đầu chưa có lợi ngay nhưng hai lượt thì có), khi đổi truy vấn làm d tăng, hoặc khi các lần đọc không độc lập. Ví dụ, nửa số câu có r = 0,95 và nửa có r = 0,1 (d = 0,5; c = 0,03): chỉ hỏi "đủ chưa" được 0,280; đếm hụt 0,407; biết loại câu 0,449.

## 3. Bốn mức dừng, và log trả lời được gì
| Mức | Log E2 trả lời được? | Hiện biết |
|---|---|---|
| A. Dừng đọc trong một truy vấn | **Không trọn vẹn:** bỏ chunk làm lead thấy thứ khác | bộ ước lượng ba tín hiệu −20,3% [−25,4; −11,5]; oracle −24,3% [−29,3; −17,9], trên quỹ đạo cố định |
| B. Dừng cả quá trình | **Được:** chỉ cắt cụt quỹ đạo, trạng thái trước đó đúng như thật. Thiếu đáp án tại lúc cắt | mục 5; cần ST-1 |
| C. Bằng chứng nhất quán | Chưa đo | 198/405 vòng "đã đủ" có mảnh không nêu tên đối tượng; chưa thấy tác động nhất quán giữa các loại câu |
| D. Giá trị tính toán thêm | Một phần | mục 5, 6 |

Bớt chunk trong một truy vấn **không** suy ra bớt chi phí toàn trình hay giữ được độ đúng.

## 4. Oracle lấy lợi ích từ đâu
Oracle dùng nhãn vàng, không nhìn phản hồi tương lai (ngưỡng thì chọn trên chính tập đo).
- **Tập trung:** 10/256 câu tạo hơn nửa phần tiết kiệm (Codex). 80% số vòng thừa nằm ở 32 câu. Câu chạy hết lượt chiếm 61%. Loại "compositional" của 2Wiki chiếm 45%.

| Trong 405 vòng oracle gọi là "đã đủ" | Số vòng | Đọc là |
|---|---|---|
| Chuỗi đáp án đã tới lead, lead vẫn hỏi | 258 (64%) | có thể dừng, nhưng khớp chuỗi chưa chứng minh lead hiểu |
| Mảnh trích thiếu đáp án, đoạn nguồn có | 76 (19%) | **không nên dừng**; nên mở đoạn nguồn |
| Câu so sánh, không xét được bằng chuỗi | 61 (15%) | chưa rõ |
| Đoạn vàng không chứa chuỗi đáp án | 10 (2%) | nhãn hoặc bí danh |

Ví dụ: hỏi nơi sinh của đạo diễn Hamilton MacFadden. Reader trích ngày sinh. Oracle tính là "đủ"; lead hỏi thêm 14 vòng.

**Dừng toàn cục**, tính theo số vòng bớt được. Các luật có mức hại khác nhau, nên *không* trừ trực tiếp hai dòng cho nhau; phải so ở cùng độ đúng (ST-1):
| | Bớt vòng | Câu mất bằng chứng tới sau | Triển khai được? |
|---|---|---|---|
| PARSER | 0% | 0% | có |
| Trần 6 vòng | 27% | 3,5% | có |
| Đếm hụt 3 vòng | 28% | 5,5% | có |
| "Cạn nguồn", hụt ≥2 | 27% | 4,3% | có |
| Oracle: đủ mảnh và có chuỗi đáp án (không phải cận trên) | 30% | 0% | không, cần nhãn |
| Oracle: biết vòng nào còn đem về đoạn mới | 40% | 6% | không, nhìn tương lai |

**Dừng cục bộ: từ mốc tới oracle.** Số chunk/vòng để giữ 95% chunk trúng, đo trên 0–140 và 140–256. PARSER đọc khoảng 3,8.
| | 0–140 | 140–256 |
|---|---|---|
| Chỉ điểm BM25 sau sổ | 1,48 | 1,55 |
| Cắt hẳn sau vòng 6 | 1,34 | 1,28 |
| **Ba tín hiệu quan sát được** | **1,19** | **1,10** |
| Oracle "đã đủ mảnh" (cần nhãn) | 1,14 | 1,19 |

Trên thước này, tín hiệu rẻ lấy được phần lớn mức giảm của oracle. Oracle này *không phải cận trên*, và phần còn thiếu là nhận ra vòng muộn còn đáng đọc; đó là chỗ một tín hiệu đọc nội dung (S3) có thể có ích.

## 5. Vì sao bộ ước lượng đầu tiên trông yếu
*Giới hạn của con số 9%: chỉ đo sáu vòng đầu, sổ dựng lại, và cách đọc vét khác nhánh RA thật; không so trực tiếp với 95,9% của thước cũ.*

**Chuỗi phát hiện.** Codex lượt 47 đề nghị đếm số lần đoạn vàng mới nằm trong chunk bị loại. Phép đếm cho thấy ngưỡng 0,7 mất 9% số lần đó, trong khi thước cũ báo giữ 95,9% số vòng. Hai số lệch vì thước cũ chỉ cần một đoạn mỗi vòng. Đổi sang đếm từng chunk trúng thì kết quả ổn định hẳn. Thước mới được chọn vì lý do này, *trước* khi biết nó làm bộ ước lượng tốt lên. Dù vậy đây là phân tích sau khi xem dữ liệu, nên mục 1 báo cả ba thước, kể cả thước bất lợi.

| Giả thuyết | Phép thử (thước mới, chia chéo theo câu) | Kết quả | Đánh giá |
|---|---|---|---|
| H1 thiếu mẫu | trong mẫu so với ngoài mẫu; học trên ít câu | −20,6% so với −20,0%; chỉ 30 câu đã được −15 đến −19% | chưa thấy là nút thắt |
| H2 thiếu thông tin | so với oracle; gộp thêm đặc trưng | −20,3% so với −24,3%; thêm đặc trưng không lợi | chưa thấy là nút thắt trên thước này; ở các vòng muộn thì **chưa loại trừ** |
| H3 biểu diễn | bỏ bớt còn ba tín hiệu | −20,3% | chưa thấy là nút thắt |
| H4 mô hình | cây tăng cường | ngoài mẫu −18,5%; trong mẫu −23,6% | logit đủ dùng |
| H5 đích dự đoán | học "còn thiếu" rồi nhân điểm | −14,1% [−18,8; −6,8] | đích trực tiếp (chunk sẽ trúng) tốt hơn về điểm số |
| **Thước đo** | đếm vòng so với đếm chunk | −6,0% [−14,2; 5,6] thành −20,0% [−25,5; −11,4] | giải thích phần lớn sự đổi kết quả; không loại trừ các nguyên nhân khác |
| H6 hiệu chuẩn | — | đường đo không đổi khi biến đổi tăng nghiêm ngặt toàn cục | không giải thích được |
| H7 ngưỡng | chọn ở nửa này, áp sang nửa kia | nhắm 95%, đạt 94,5–95,5%; 1,16 và 1,14 chunk/vòng, so với 1,50 và 1,53 của mốc | chuyển được |
| H8 lệch phân phối | hai chiều giữa hai nửa | cùng dấu, đều dưới 0 | chưa thấy; cả hai nửa cùng nguồn |
| H9 độ phức tạp | theo loại câu | vòng thừa dồn vào "compositional" | mô tả |
| H10 đủ ≠ đúng | độ đúng khi từng đủ mảnh | 75% so với 60% | có thật: "đủ mảnh" vẫn sai 25% |

Kết luận cũ "chắc chắn do mẫu nhỏ" và bản nháp trước của tài liệu này ("thiếu thông tin") **không có đủ bằng chứng**, đã rút lại.

**Belief vị trí ở 14K, đo lại.** Dùng riêng, lịch sử của từng chunk giảm 16,4% [−22,9; −7,0]. Khi đã có số vòng và độ giống truy vấn, nó thêm +0,1% [−1,4; 1,1]. Cách giải thích hợp lý là nó mang thông tin "đã đi được bao xa" hơn là "ở đâu"; phép này chưa chứng minh điều đó, và mới thử hai biến. Phán quyết đã khoá ở tài liệu 39 giữ nguyên; đây là bằng chứng bổ sung.

**Mốc rẻ hơn,** "cắt hẳn sau vòng 6": ba tín hiệu so với nó là −6,8% [−11,0; 3,0] theo chunk trúng, −14,3% [−19,6; −0,1] theo độ phủ cuối (chỉ 70% số mẫu bootstrap đủ mức để so). Có thể có lợi thế, chưa chắc.

**Tín hiệu "cạn nguồn"** (mọi đoạn điểm cao đã có trong sổ): sau đúng một vòng hụt, còn nhận đoạn vàng 66/87 nếu chưa cạn, 9/49 nếu đã cạn. Làm luật dừng toàn cục thì chưa thấy hơn trần ở cùng số vòng (+0,8 điểm [−1,2; 2,3]).

## 6. Các phương pháp dừng gần nhất
Theo phần đã đọc. "Không" nghĩa là *không mô hình hoá tường minh*, không phải chắc chắn thiếu.
| | Đại lượng quyết định | Tín hiệu | Xét khả năng tìm được? | Xét reader sai? | Giới hạn từ kiến trúc |
|---|---|---|---|---|---|
| [Stop-RAG](https://arxiv.org/abs/2510.14337) (workshop NeurIPS 2025; đã đọc mã) | **giá trị** dừng so với tiếp, Q(λ), thưởng = chất lượng đáp án | toàn văn trạng thái | ngầm, qua giá trị học được | ngầm | phải chạy hết lượt để tạo dữ liệu; huấn luyện mạng riêng |
| [BeliefRAG](https://arxiv.org/abs/2609.39139) (preprint) | xác suất trả lời được, và p_flip: tra thêm có đổi được không | độ đủ, mâu thuẫn, thông tin mới | **có** | một phần | bộ hiệu chuẩn nhỏ (300 câu); 100 câu mỗi tập; chưa thấy mã |
| [HALT](https://arxiv.org/abs/2608.02009) (preprint) | **đủ**, theo từng mắt xích | bộ kiểm 3B xét từng khẳng định | không | không | khẳng định cố định từ đầu; mức −20 đến −45% vòng là khi dùng khẳng định vàng |
| [SIM-RAG](https://arxiv.org/abs/2505.02811) (SIGIR 2025) | **đủ** | bộ phê bình học từ đường đi đúng/sai | không | ngầm | gắn với một hệ |
| [S2G-RAG](https://arxiv.org/abs/2604.23783) (preprint) | **đủ** + còn thiếu gì | bộ phán xét có cấu trúc | không | không | phần thiếu thành truy vấn mới |
| [Bản S2G trên Search-R1](https://arxiv.org/abs/2608.13237) (preprint) | đủ, đánh giá theo lần dừng đầu | bộ phán xét 2B | không | không | **chỉ bớt 3,7% lượt tra**, đúng −0,6 điểm |
| [TASR](https://arxiv.org/abs/2606.13814) (preprint) | ổn định đáp án + biên logit | đáp án lặp lại | không | không | cần sinh đáp án mỗi vòng |
| [VOI cho agent tìm kiếm](https://arxiv.org/abs/2605.05701) (preprint) | giá trị trên chi phí, chấm bằng luật | bộ chấm + cấu trúc | một phần | không | điểm heuristic, không phải kỳ vọng Bayes |
| [Sufficient Context](https://arxiv.org/abs/2411.06037) (ICLR 2025) | đủ, để từ chối trả lời | LLM chấm | không | không | không dừng vòng lặp |

- Gold Panning và MemReread không giải bài toán dừng: bài đầu chọn chỗ cho một truy vấn cố định, bài sau quyết định đọc lại theo câu hỏi con.
- Phát lại quỹ đạo để đo dừng **đã có** ở 2608.13237. Phân biệt "đủ" với "đáng" **đã có** ở Stop-RAG và BeliefRAG. Ta không nhận hai điều này là mới.
- **Khác biệt kiến trúc đáng khai thác:** phần lớn các hệ này giữ đoạn văn tra được. PARSER chỉ giữ *mảnh trích theo truy vấn lúc đó*. Khi nhu cầu đổi sang thuộc tính khác của cùng thực thể, dữ kiện đã bị bỏ, dù đã đọc tới đúng đoạn. (S2G-RAG cũng nén ở mức câu, nên đây không phải nhược điểm của riêng PARSER.)

## 7. Phiên bản cải tiến
| | |
|---|---|
| Cơ chế gốc | mỗi truy vấn, reader đọc mọi chunk; hết 16 vòng thì không trả lời |
| Giới hạn đã đo | reader đọc ~3,8 chunk/vòng trong khi ~1,1–1,2 đủ giữ 95% chunk trúng; 24 câu hết lượt không câu nào đúng (0/24, chấm theo thẻ trả lời) |
| Nguyên nhân gốc | không có đại lượng nào nói "đọc chunk này, lúc này, còn đáng không"; không có đường lui khi lặp |
| Giả thuyết sửa | xác suất trúng của chunk tăng theo điểm, giảm theo số vòng và mức lặp truy vấn; dồn ngân sách đọc theo xác suất đó bớt chi phí mà không mất bằng chứng |

```
trạng thái: sổ L (đoạn đã trích), vòng t, các truy vấn cũ
với mỗi truy vấn q:
    x_c = max BM25(q, đoạn ∈ c, đoạn ∉ L) / max BM25(q, mọi đoạn)
    g   = độ giống từ ngữ lớn nhất của q với truy vấn cũ
    u_c = σ(w0 + w1·x_c + w2·min(t,8)/8 + w3·g)          # học từ ~60 câu có nhãn đoạn
    đọc mọi chunk có u_c ≥ θ;  không chunk nào đạt: báo "không còn gì mới cho truy vấn này"
    cập nhật L
hết lượt mà chưa trả lời: ép trả lời từ mọi mảnh đã nhận
```
- *Quyết định:* đọc c khi u_c·b ≥ chi phí một lượt đọc, tức θ = chi phí/b. Đây là giá trị nhìn một bước, với *giả định* mỗi đoạn mới có cùng lợi ích b. Đoạn cầu nối vi phạm giả định này: tự nó chưa trả lời được gì nhưng mở đường cho đoạn sau.
- *Chi phí thêm:* BM25 và một phép nhân; không thêm lượt gọi model, trừ một lượt ép trả lời ở câu hết lượt.
- *Gần nhất:* cắt thích nghi theo điểm (Adaptive-k), dừng theo giá trị (Stop-RAG), thông tin mới thấp thì đổi hướng (BeliefRAG). **Khác biệt chỉ là** quyết định ở mức chunk cho reader và có số vòng. **Chưa đủ để gọi là thuật toán mới**; hiện là bản sửa có căn cứ và là mốc mạnh.

**Mở đoạn đã biết: để riêng, chưa gộp.** Có 59 vòng (19 câu) lead hỏi lại khi sổ có mảnh của đoạn đáp án nhưng thiếu dữ kiện; đọc lại lấy được 17, mở đoạn sẽ trúng 52 **theo khớp chuỗi**. *Đính chính 26/12 (tài liệu 41 mục 3): đọc nghĩa thì chỉ 10 vòng (7 câu) có dữ kiện thật, 45 vòng là khớp giả.* Nhưng luật "chỉ đọc chunk điểm ≥0,7" đi kèm làm mất 9% lần nhận đoạn vàng mới, chạm 23 câu đang đúng; đọc vét khi rỗng hầu như không cứu được (22 câu). Nhánh RA của P8 dùng cùng ngưỡng này, nên **P8 có thể đánh giá thấp ý tưởng đó**. Không đổi P8; chỉ ghi trước để đọc kết quả cho đúng. K3 của ST-1 chỉ đo phần mở đoạn lúc trả lời.

**Phép xác nhận tối thiểu (ST-2, chưa viết mã):** vòng khép kín trên câu chưa từng dùng; bốn nhánh: đọc hết + ép trả lời; cắt sau vòng 6 + ép trả lời; chỉ điểm BM25; bản cải tiến. Khoá θ và hệ số từ 256 câu này.
**Bác bỏ khi:**
1. P8 cho thấy đưa thẳng đoạn BM25 (R5) không kém: reader không cần ở 14K trong cấu hình đó. P8 chưa tách riêng reader và cổng đọc, nên chưa nói được cổng thừa.
2. Độ đúng kém nhánh đọc hết quá 3 điểm (cận trên < −3), hoặc
3. không bớt được ≥10% token so với "cắt sau vòng 6" ở độ đúng tương đương.

## 8. Phép thử đã khoá: ST-1
[Tiêu chí](supporting/stopping/CRITERIA.md). Phát lại tại mỗi vòng: trả lời từ mảnh (E), hỏi LLM đã đủ chưa (J), trả lời khi mở đoạn (P). Chạy sau toàn bộ hàng đợi hiện có, khoảng 3.000 lượt gọi ngắn.
| Mốc (tên riêng, không trùng B1) | |
|---|---|
| S0 | trần k vòng |
| S1 | đếm vòng hụt |
| S2 | đáp án lặp lại |
| S3 | LLM xét đủ chưa, **mốc phải vượt** |
| SA / SB | cùng đặc trưng, học "đủ" / học "giá trị đọc tiếp" |
| Oracle | vòng đúng đầu tiên |

SA so với SB trả lời trực tiếp câu hỏi "hai cách phát biểu có khác nhau trong thực tế không". Test với dữ liệu có đáp án biết trước đều qua: khi có tín hiệu phục hồi, SB hơn SA 4,4 điểm; khi mọi câu như nhau, chênh 0; khi chỉ có nhiễu, không có lợi giả. Cùng đối chứng đó, SB chỉ hơn trần cố định 0,7 điểm, nên ngưỡng +2 của K1 là khó đạt.

Một phần K0 đã có từ dữ liệu E2: ép trả lời ở vòng 16 so với PARSER là +3,5 [1,6; 6,2].

## 9. Belief vị trí ở 112K: kiểm dư địa trước
[p7_room.py](supporting/stopping/p7_room.py) in năm đại lượng người dùng yêu cầu, rồi mới áp quy tắc đã khoá. Số ở 14K để đối chiếu:
| | 0–140 | 140–256 |
|---|---|---|
| Vòng ≥2 trúng ngay chunk hạng 1 | 85/95 | 84/88 |
| Quyết định tra cứu khó (ngoài top 2) | 5/224 | 4/192 |
| Truy vấn lặp lại (giống ≥0,6) | 45% | 39% |
| Vẫn cần cùng chunk như vòng trước | 65% | 58% |
| Vòng mà lịch sử *có thể* giúp | 42/193 | 21/144 |

Ở 14K, cơ hội để lịch sử giúp chỉ có 15–22% số vòng còn thiếu. Đây là **thiếu cơ hội cải thiện**, chưa phải bằng chứng cơ chế hỏng.

## 10. Giới hạn
- "Chuỗi đáp án đã tới lead" là khớp chữ, bỏ bí danh dưới 4 ký tự; có thể khớp nhầm hoặc sót.
- Trần 6, thước đo mới và mọi luật ở mục 4–7 được chọn sau khi xem dữ liệu. Chưa có tập xác nhận.
- Đo cục bộ trên quỹ đạo cố định: bỏ một chunk thì lead sẽ hỏi khác đi, log không cho biết.
- Ngưỡng của đường 90–99% quét trên chính tập đo; cột "áp sang nửa kia" thì không.
- PARSER được chấm bằng đáp án nó viết trong thẻ, bỏ quy tắc cứu đáp án in đậm dựa vào vàng của mã gốc (182 thay vì 183 câu đúng).
- Một model, một cấu hình (penalty 1,5), 14K token. Tỉ lệ lặp của lead có thể khác hẳn với PARSER đã huấn luyện RL.
