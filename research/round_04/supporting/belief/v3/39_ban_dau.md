# 39 · Vì sao belief qua truy vấn trung tính, và sửa thế nào
Theo `RESEARCH_DIRECTIVE_FAILURE.md`. Số trên log là thăm dò (câu 0–140 của E2, 14K token, 3–5 chunk). Tiêu chí và dự đoán cho câu 140–256 và cho log 112K đã khoá ở [CRITERIA.md](supporting/belief/CRITERIA.md) trước khi mở.

## Tóm tắt
Belief **không vô ích**. Nó chứa thông tin thật, nhưng bản đầu (a) giả định mục tiêu đứng yên, (b) được dùng cho *thứ tự đọc*, chỗ gần hết dư địa. Bản sửa cho mục tiêu khả năng đổi. Nó hết gây hại ở đuôi, nhưng ở 14K lợi ích còn nhỏ.

## A. Giả thuyết gốc
Nhớ những chunk đã đọc mà không thấy gì sẽ giúp chọn chunk tốt hơn ở truy vấn sau.

## B. Kết quả
Trên dữ liệu giả có mục tiêu đứng yên: giảm mạnh số chunk phải đọc. Trên log thật: chênh −0,01 [−0,05; 0,02] chunk.

## C. Phần chạy đúng
**Lần im lặng trước có thông tin, tuỳ kiểu chuyển truy vấn.** Tỉ số trúng thật / mức mà mô hình chỉ dùng BM25 dự đoán, trên chunk vừa im lặng ở vòng trước (1 = không có tin):
| Chuyển truy vấn | Tỉ số | Số câu |
|---|---|---|
| Sửa một phần | **0,51** [0,23; 0,86] | 30 |
| Quay lại truy vấn cũ | **0,55** [0,24; 0,93] | 16 |
| Đổi hẳn | 0,97 [0,72; 1,22] | 73 |
| Thêm từ / bớt từ / y hệt | 0,48 / 0,58 / 0,00 | 7 / 11 / 3, quá ít |
| Cùng nhu cầu (nhãn oracle) | **0,60** [0,40; 0,87] | 40 |
| Khác nhu cầu (nhãn oracle) | 0,88 [0,64; 1,15] | 84 |
| Sau vòng không chunk nào có tin | **0,40** [0,25; 0,65] | 10 |

Bốn dòng đầu nhận ra được lúc chạy, chỉ từ chữ trong truy vấn. Tỉ số dưới 1 cũng có thể do câu vốn khó, không riêng do lần hụt.

**Ca được giúp:** các vòng 8–14, agent hỏi đi hỏi lại sau khi đã đủ bằng chứng; belief hạ đúng xác suất từ 0,43 xuống 0,01–0,04.

## D. Phần không chạy
- **Ca bị làm hỏng:** chunk khớp rất mạnh bị dìm vì từng im lặng, dù truy vấn vừa đổi sang thực thể khác (ví dụ từ "Innerspace… executive producer" sang "Shusett executive producer") hoặc diễn đạt lại rồi mới đọc ra.
- Hệ quả: lịch sử thô giúp ở mức giữ 90% vòng trúng (0,74 so với 0,76 chunk/vòng) nhưng hại ở mức 97% (1,37 so với 1,02).

## E. Nguyên nhân gốc
| Giả thuyết | Kết luận tạm | Bằng chứng |
|---|---|---|
| H1 không có thông tin | **bác bỏ** (thăm dò) | bảng ở C; AUC vòng ≥ 2: 0,935 → 0,95 |
| H3 mục tiêu đổi | **ủng hộ mạnh** | nhu cầu (oracle) chỉ giữ nguyên ở 92/193 bước; thang giả lập: đổi ở 50% bước thì belief đứng yên thua quên hẳn |
| H6/H9 chạm trần | **ủng hộ mạnh cho thứ tự** | 85/95 vòng trúng ngay chunk đầu; oracle thứ tự chỉ bớt 0,12 chunk. Codex tính riêng: 2,2% |
| H8 dùng sai chỗ | **ủng hộ** | dư địa ở việc dừng: đang đọc 1,40 chunk/vòng, oracle 0,41 |
| H7 chỉ có ích ở một số chuyển tiếp | **ủng hộ** | bảng ở C |
| H4 reader bỏ sót | góp phần | độ nhạy 50%; nhưng trên giả lập, d = 0,2 không làm belief mất lợi |
| H5 tính hữu ích đổi | góp phần; Codex coi quan trọng hơn H3 | chunk vẫn chứa đoạn cần, nhưng reader chỉ nhận ra dưới truy vấn mới. Log không tách được H3 với H5 |
| H2 biểu diễn kém | một phần | độ giống từ ngữ nhận nhầm "đổi người, giữ chủ đề" là cùng nhu cầu |
| H10 quan sát tương quan | chưa phải nút thắt | 30% câu không đọc được trên giả lập: belief vẫn lợi |

**Thang từ giả lập tới thật** (belief biết đúng tham số; số chunk tới khi gặp đoạn cần, vòng ≥ 2):
| Điều kiện | Quên hẳn | Mục tiêu đứng yên | Lọc có đổi mục tiêu |
|---|---|---|---|
| Đứng yên, 4 chunk | 1,70 | 1,38 | 1,38 |
| Đổi ở 25% bước | 1,70 | 1,59 | 1,57 |
| Đổi ở 50% bước | 1,67 | **1,72** | 1,62 |
| Tra cứu mạnh | 1,04 | 1,00 | 1,00 |
| Giống 14K | 1,11 | **1,38** | 1,09 |
| Giống 112K (28 chunk) | 2,06 | **3,42** | 1,78 |

Hai yếu tố giết lợi ích: *mục tiêu đổi* làm belief cũ có hại, *tra cứu mạnh + ít chunk* xoá dư địa. "Giống 14K" do tôi đặt tham số cho khớp thô (mức đọc 1,11 và tỉ lệ đổi 50%), không phải ước lượng từ log.

## F. Chẩn đoán thành phần
| Thành phần | Trạng thái | Quyết định |
|---|---|---|
| Sổ đoạn đã trích | hoạt động (−0,13 chunk [0,07; 0,19]) | KEEP |
| Điểm theo truy vấn hiện tại | hoạt động, gần trần ở 14K | KEEP |
| Bằng chứng âm khi truy vấn gần như cũ | có thông tin | CONDITIONAL USE |
| Bằng chứng âm khi truy vấn đổi hẳn | chưa thấy thông tin | để hết hiệu lực |
| Giả định mục tiêu đứng yên | sai trên log | REPAIR |
| Dùng belief để xếp thứ tự ở 3–5 chunk | hết dư địa | dừng trong phạm vi này |
| Dùng belief để dừng | dư địa lớn, mới khai thác được rất ít | REFINE |

## G. Bản sửa
Một thay đổi: thêm khả năng nhu cầu đổi vào cập nhật.
```
p(c) = P0(trúng | điểm c dưới truy vấn hiện tại) · F(c)
sau khi đọc:            F(c) ← F(c) · (1 − δ·d(điểm c))
khi sang truy vấn mới:  s = 1 − γ·(độ giống hai truy vấn);  F(c) ← s + (1−s)·F(c)
```
s = 1: quên hẳn. s = 0: belief cũ. Mức phạt không bao giờ thấp hơn s, nên chunk khớp mạnh dưới truy vấn mới không bị dìm.
**Nền tảng:** đây là bộ lọc Bayes cho mục tiêu di chuyển, đã có từ thập niên 1960 ([Klein 1968](https://ntrs.nasa.gov/api/citations/19680014458/downloads/19680014458.pdf)). Phần khác là chuyển động do *sự đổi truy vấn của agent* gây ra và quan sát được một phần. Dạng nhân p = P0·F là xấp xỉ: không chuẩn hoá giữa các chunk và gộp H3 với H5.

**Kết quả thăm dò** (chunk/vòng để giữ số vòng trúng; tham số chọn ngoài mẫu):
| | 90% | 95% | 97% | 99% | Trung bình 90–99% so với quên | AUC vòng ≥ 2 |
|---|---|---|---|---|---|---|
| Quên hẳn | 0,76 | 0,97 | 1,02 | 1,64 | — | 0,935 |
| Lịch sử thô | 0,74 | 1,04 | 1,37 | 1,72 | +11,0% [−0,4; +30,7] | 0,948 |
| Mục tiêu đứng yên | 0,79 | 0,98 | 1,34 | 1,64 | +8,9% [−3,1; +28,7] | 0,951 |
| **Lọc có đổi mục tiêu** | **0,71** | **0,93** | 1,07 | **1,57** | **−2,4%** [−7,8; +3,5] | **0,953** |

- Dự đoán "hết hại ở đuôi, giữ lợi ở phần đông" đúng về hướng. Lợi ích chưa phân biệt được với 0.
- So với mục tiêu đứng yên: −10,4% [−22,5; +1,3].
- **Lỗi còn lại:** log-loss kém hơn quên hẳn (+0,010 [0,001; 0,019]), vì P0 chỉ khớp ở vòng đầu. Xếp hạng tốt, xác suất chưa dùng trực tiếp làm ngưỡng được.
- Với riêng thứ tự đọc nó vẫn không giúp (+0,03 [0,00; 0,07]).

## H. Phép thử bác bỏ
1. Câu 140–256, C5–C7: tự chạy khi E2 xong. Dự đoán: thông tin có điều kiện giữ; lợi ích token không đáng kể ở 14K.
2. Log 112K: dự đoán lọc giảm ≥ 10% số chunk phải đọc, belief đứng yên thua quên hẳn. Đây là phép thử quyết định, vì ở đó còn dư địa.
3. Tách H3 với H5: đọc lại *cùng chunk* bằng truy vấn cũ và mới, có lặp. Cần mô hình, chưa xếp lịch; chỉ làm nếu (2) đạt.

## I. Quyết định
**REFINE** cho belief có đổi mục tiêu; **REJECT hẹp** cho belief "mục tiêu đứng yên".
- *Bác đúng điều gì:* mang nguyên bằng chứng âm sang mọi truy vấn mới, ở HotpotQA/2Wiki 14K.
- *Chưa bác:* bằng chứng âm khi nhu cầu giữ nguyên; belief ở kho lớn; belief cho việc dừng.
- *Rút lại câu trước đây của tôi:* "112K không lợi thì bỏ hẳn". Thay bằng: nếu ở 112K còn dư địa mà lọc vẫn không lợi thì hạ xuống CONDITIONAL USE; nếu lại chạm trần thì kết quả đó không nói gì về belief.
- *Mở lại khi:* có bộ nhận ra "nhu cầu đã đổi" tốt hơn độ giống từ ngữ, hoặc kho nơi quên hẳn đọc nhiều hơn rõ rệt so với oracle.
- *Dừng khi:* 112K còn dư địa, lọc không lợi, và oracle "biết đúng cùng nhu cầu" cũng không lợi.

**Nghĩa với đóng góp:** ở 14K chưa có. Đóng góp chỉ có cơ sở nếu bộ lọc thắng ở kho lớn, với mốc quên hẳn + sổ, và cải thiện độ đúng hoặc token ở vòng khép kín.
