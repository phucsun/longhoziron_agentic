# Architecture Research Proposal · Phục hồi phản thực khi chỉ biết một phần cơ chế

Ngày 27/12/2026. Kiến trúc gốc: STRATUS (NeurIPS 2025). Bản trước: `supporting/48_ban_truoc_hop_nhat.md`.

**Quyết định: REFINE.** Có một cơ chế chạy được và qua được phép xác nhận đã khoá (EXEC-13). Chưa đủ để viết bài: lớp giả thuyết còn hẹp, novelty của lõi chứng nhận chưa được chứng minh, và mới thử trong một môi trường tự dựng.

## 1. Bài toán

Nhiều bên cùng ghi vào một hệ thống. Agent ghi sai, các bên khác phản ứng theo. Ta có trạng thái đầu, nhật ký sự kiện và các ghi, nhưng không có mã của các bên. Cần:

1. suy ra trạng thái hiện tại *nếu agent chưa từng ghi*;
2. chỉ sửa những chỗ mà bằng chứng đủ để xác định;
3. nói rõ khi nào không đủ bằng chứng.

## 2. Kiến trúc gốc và giả định bị thay

STRATUS giữ hành động khi `μ(s_sau) ≤ μ(s_trước)`, ngược lại đưa về `s_trước`. Môi trường được mô hình hoá là `R: S × A_write → S ∪ {⊥}`.

| Giả định | Loại hạn chế | Hệ quả |
|---|---|---|
| Chỉ agent làm trạng thái đổi (`R` không có tham số cho bên khác) | Kiến trúc, phạm vi hẹp | Mốc `s_trước` không còn là "nếu agent không làm gì" |
| A1: một agent ghi tại một thời điểm | Phạm vi hẹp | Không khoá người dùng, tác vụ nền, tải |
| A2: hoàn tác trả đúng `s_trước` | Kiến trúc | Đúng theo nghĩa của nó vẫn xoá việc hợp lệ của bên khác |
| A3: K = 20 lệnh | Cài đặt | Gần như không dùng trong chứng minh |
| `μ` vô hướng | Lệch mục tiêu | Không thuộc gốc chung, để ngoài phạm vi |

Bổ đề 3.1 **không sai** trong hệ đóng của nó. Mã phát hành (`4fc9a5b`) không so μ trước/sau, mà lặp tới khi bộ kiểm đạt.

Bằng chứng: khi có bên khác ghi, khôi phục bản chụp đúng 0/8 và phá 581 trường hợp lệ (EXEC-8). Đây là môi trường ngoài giả định của STRATUS, nên không phải phản ví dụ cho định lý.

## 3. Ba mức nhận dạng

Gọi `V` là tập cơ chế trong lớp giả thuyết còn khớp lịch sử, `R(h)` là trạng thái phản thực theo cơ chế `h`.

| Mức | Phải duy nhất trên V | Phản ví dụ tách với mức dưới |
|---|---|---|
| Toàn cục | cả hàm chuyển trạng thái | Hai cơ chế chỉ khác nhau ở x = 2, truy vấn chỉ hỏi x = 1 |
| Theo truy vấn | `R(h)` | Hiện là 0; hai cơ chế cho 1 và 2: chắc chắn phải sửa, chưa biết sửa thành gì |
| Theo quyết định | `δ(R(h))` | — |

Ba điều có ích cho thuật toán:

- **Chỉ cần kiểm dọc một đường chạy.** Nếu tại mọi bước trên đường chạy của một `h ∈ V`, mọi thành viên của V cho cùng kết quả, thì cả V có cùng đường chạy (quy nạp). Không cần nhận dạng ngoài đường đó. Lập luận này cùng họ với phép ghép cặp ở Mệnh đề 8 của [2608.17956](https://arxiv.org/abs/2608.17956), nên không nhận là mới.
- **Hai quyết định không đối xứng.** Chứng minh "cần phục hồi" chỉ cần *một* ô chắc chắn khác hiện tại. Chứng minh "giữ nguyên" cần *mọi* ô.
- **Trùng nhau với một ô Boolean.** Biết ô đó có cần sửa là biết sửa thành gì. Với nhiều giá trị thì không.

Số đo trong EXEC-13, ở các ca mơ hồ mà cấu trúc không bị bác: 121/539 ô chưa rõ giá trị đích nhưng đã chắc cần hay không cần sửa. Khoảng cách này có thật nhưng nhỏ.

## 4. Chứng chỉ cũ: rút lại

Chứng chỉ của EXEC-11 so khoảng cách tới ngưỡng ở mỗi phép so sánh. **Mệnh đề đi kèm sai.** Codex 84 chỉ ra và mã đã xác nhận: chứng chỉ coi nhánh đã chạy là quan sát được, trong khi lịch sử chỉ cho thấy các ghi. Khi hai nhánh ghi giống nhau, chứng chỉ nhận nhầm.

Ví dụ: thật `y = x(x−2) nếu x>2, không thì 0`; chương trình dùng `x>−1`; lịch sử x = 0; phản thực x = 1. Chương trình trả −1, đúng là 0, chứng chỉ không cờ.

| Loại lỗi (`unit13.txt`) | Chứng chỉ cũ | Chạy theo tập (mục 5) |
|---|---|---|
| Nhánh đã biết, chưa thử | từ chối | từ chối |
| Ngưỡng sai | từ chối | từ chối |
| Hai nhánh ghi giống nhau trong lịch sử | **nhận nhầm** | từ chối |
| Loại điều kiện sai (`!=` thành `<`) | nhận nhầm | **nhận nhầm** |
| Tham số ở biểu thức trả về sai | nhận nhầm | **nhận nhầm** |
| Thiếu nhánh (ví dụ `x>100`) | nhận nhầm | **nhận nhầm** |
| Thiếu biến | nhận nhầm | **nhận nhầm** |
| Phụ thuộc sai | nhận nhầm | **nhận nhầm** |
| Cơ chế ngoài không ghi lại | nhận nhầm | **nhận nhầm** |

Vì vậy đây là **chứng nhận hình thức tương đối với một lớp hẹp**. Nó không phải chứng nhận thống kê, và không phải chứng nhận cho môi trường thật.

## 5. Cơ chế đề xuất: chạy theo tập

Ý lõi: **không tin chương trình LLM viết, chỉ mượn cấu trúc của nó.** Mỗi ngưỡng là một khoảng chưa biết, được thu hẹp bằng mọi nhật ký thật. Phản thực được chạy trên cả tập ngưỡng còn khả dĩ.

**Đầu vào.** Chương trình `P` cho từng bên; các nhật ký thật `H`; nhật ký thật của chính vết đang xét `H*`; tập sự kiện của agent cần bỏ.

**Lớp giả thuyết H0.** Mọi chương trình cùng cấu trúc với `P`, khác nhau ở độ dịch hằng của mỗi phép so sánh thứ tự. Với `min/max` hai ngôi, độ dịch chỉ đổi *việc chọn toán hạng nào*, không đổi giá trị toán hạng: đổi `min(x,60)` thành `min(x,70)` nằm ngoài lớp. Giả định thêm: các bên tất định và không sửa đầu vào, input ngoại sinh được giữ nguyên, trạng thái đọc được đầy đủ, nhật ký không ghi trùng ô trong một sự kiện.

```
HỌC(H):                                   # nhật ký → kho khoảng B[g] = (lo, hi]
  với mỗi sự kiện e, trạng thái thật s:
    chạy P(s,e); tại phép so sánh g có d = trái − phải:
       d ≤ lo → phía thấp;  d ≥ hi → phía cao;  còn lại → rẽ CẢ HAI, thu hẹp B[g] theo từng phía
    giữ các nhánh có GHI trùng với ghi thật
    không còn nhánh nào → cấu trúc BỊ BÁC
    B ← bao của các nhánh còn lại

TRUY VẤN(s0, H*, bỏ agent):               # tập (trạng thái, kho khoảng)
  chạy từng sự kiện như trên trên mọi phần tử; gộp phần tử có cùng trạng thái
  ô nào có cùng giá trị ở mọi trạng thái cuối → CHỨNG NHẬN, được phép sửa
  ô còn lại → giữ lại, báo bằng chứng còn thiếu
```

**Nghĩa vụ kiểm chứng sinh ra thế nào?** Chính là các chỗ rẽ gặp trên đường chạy phản thực. Phép so sánh không được chạy tới, hoặc đã rõ phía, thì không sinh nghĩa vụ. Hai nhánh dẫn về cùng trạng thái thì tự gộp.

**Sao biết đã xét hết điều kiện liên quan?** Trong H0 thì biết, vì mọi phép so sánh được chạy tới đều đi qua kho khoảng. Ngoài H0 thì không biết.

**Tính đúng (quy nạp theo sự kiện).** Nếu cơ chế thật thuộc H0, kho khoảng luôn chứa ngưỡng thật, và tập kết quả luôn chứa trạng thái phản thực thật. Vậy ô được chứng nhận là đúng. Phép lấy bao có thể làm tập rộng hơn cần thiết, nên thuật toán đúng nhưng không đầy đủ.

Mệnh đề này cần thêm một điều kiện: chỉ được gộp hai trạng thái nếu chúng hành xử giống nhau về sau. Codex 85 dựng ba phản ví dụ cho bản cài đầu (mất thứ tự ghi, mất thứ tự khoá, sai số số thực). Bản `setexec2.py` sửa cả ba về mặt mã; hai ca đầu và cuối đã chạy thử, ca thứ tự khoá thì chưa. Chạy lại đủ 1.500 ca, kết quả không đổi ca nào.

**Độ phức tạp.** Một ngưỡng gặp `m` giá trị mơ hồ trong một sự kiện có tối đa `m+1` cách tách, không phải `2^m`. Với nhiều ngưỡng là tích `∏(m_g+1)`, và số trạng thái có thể tăng theo số sự kiện. Trường hợp xấu vẫn là hàm mũ; vượt trần thì từ chối. Thực đo: 5, 19, 57 ms cho 60, 240, 480 sự kiện.

**Khi chương trình sai cấu trúc.** Nếu nhật ký `H*` chạm tới chỗ sai thì cấu trúc bị bác. Nếu không chạm tới thì hệ thống nhận nhầm mà không biết.

## 6. Bằng chứng

### 6.1 Tái phân tích 700 ca (dữ liệu phát triển)

Các con số của bạn đúng: 424 ca bị cờ, 322 cờ thừa, nhận 39,4%, 0/276 sai, độ chính xác của cờ 24,1%.

**322 ca đúng nhưng bị từ chối.** Cả 322 đều có nhân chứng cụ thể: một bộ ngưỡng khác khớp 100% lịch sử nguồn mà cho trạng thái phản thực khác. Đối chứng của bộ tìm: 0/41 báo giả.

- Do bất định không liên quan: 0. Do chứng chỉ quá bảo thủ so với H0: 0. Thật sự không xác định được từ vết nguồn: 322.
- Chương trình vẫn đúng vì LLM đoán theo số tròn (5, 60). Đó là tri thức nền của model, không phải bằng chứng trong nhật ký.
- Muốn tăng độ phủ an toàn thì phải thêm bằng chứng. Nới tiêu chí không giúp được.

**102 ca sai:**

| Nguyên nhân tại chỗ lệch đầu tiên | Số ca | Chương trình / vết nguồn | Cờ đúng chỗ |
|---|---|---|---|
| Nội dung nhánh chưa từng thấy (nhãn `backorder`) | 45 | 7 / 4 | 45 |
| Sai phụ thuộc ở biểu thức trả về (dùng `price` thay `cost`) | 33 | 2 / 1 | 29 |
| Ngưỡng tồn kho sai | 14 | 3 / 3 | 14 |
| Làm tròn sai | 10 | 1 / 1 | 5 |

Vậy "bắt 102/102" có phần may mắn: 9 ca được cờ ở chỗ khác, không phải ở chỗ gây lỗi.

### 6.2 So với đối chứng rẻ

"Khớp vết mới" = nhận khi chương trình chạy lại đúng nhật ký thật của chính vết mới. Phép này không tốn gì, vì lúc phục hồi ta luôn có nhật ký đó.

| Cách | Phát triển, 700 ca: nhận / sai | **Xác nhận EXEC-13, 800 ca: nhận / sai** |
|---|---|---|
| Luôn nhận | 700 / 102 | 800 / 640 |
| Khớp vết mới | 518 / 0 | 82 / 4 |
| Chứng chỉ cũ | 276 / 0 | 4 / 0 |
| Chứng chỉ cũ + khớp vết mới | 497 / 0 | 44 / 0 |
| Kiểm miền giá trị | 115 / 5 | 0 / 0 |
| Miền giá trị + khớp vết mới | 495 / 0 | 78 / 4 |
| Phủ nhánh | 560 / 43 | 540 / 414 |
| Nhận dạng toàn cục mọi ngưỡng | 40 / 0 | 0 / 0 |
| Chạy theo tập, chỉ vết nguồn | 276 / 0 | 9 / 1 |
| Học lại ngưỡng, chạy một nghiệm gần chương trình nhất † | 527 / 0 | 261 / 18 |
| Học lại ngưỡng, chạy nghiệm giữa khoảng † | 527 / 7 | 259 / 32 |
| **Chạy theo tập + vết mới** | **505 / 0** | **160 / 0** |

† Đối chứng do Codex 85 đề xuất, thêm **sau** khi xem kết quả, nên chỉ là thăm dò. Hàng "kiểm miền giá trị" dựng trạng thái phản thực bằng luật thật, tức đối chứng này được lợi thông tin mà phương pháp thực tế không có. Hai hàng phủ nhánh và nhận dạng toàn cục chỉ dùng vết nguồn.

**Đọc bảng này thế nào?** Hai cơ chế có hai công dụng khác nhau:

- *Học lại ngưỡng từ ghi quan sát được* tạo ra độ phủ: số ca đúng tăng từ 78 lên 243.
- *Giữ cả tập nghiệm* tạo ra độ an toàn: loại hết 18 ca sai, đổi lại từ chối 83 ca đúng. 16 trong 18 ca sai đến từ một cơ chế (908), nên mức rủi ro tránh được còn rất bất định: 6,9% [0; 22,8].

Luôn từ chối: nhận 0. Từ chối ngẫu nhiên ở cùng độ phủ có tỉ lệ sai kỳ vọng bằng "luôn nhận" (14,6% và 80%). LLM tự đánh giá và các phương pháp chứng nhận đã công bố: **chưa chạy**.

Trên dữ liệu phát triển, đối chứng rẻ **thắng nhẹ** (518 so với 505). Lợi thế chỉ xuất hiện khi ngưỡng không phải số tròn dễ đoán.

**Tiêu chí khoá của EXEC-13:**

- K1 đạt: 0 sai trong 160 lần nhận.
- K2 đạt theo điểm ước lượng: nhận đúng 20,0% so với 9,8%, hơn 10,2 điểm. Khoảng tin cậy theo cụm là **[−1,0; +23,6]**, chứa 0. Nói "hơn" ở mức tổng thể cơ chế là chưa chắc.
- K3 đạt: 179 ca chương trình trượt vết mới nhưng cấu trúc không bị bác; 122 ca (68%) cho trạng thái đúng mà không gọi lại model. Trong đó 115 ca thật sự sửa đáp án sai, 7 ca chương trình gốc vốn đã đúng phản thực.
- Theo từng ô, ở 101 ca mơ hồ: chứng nhận 18.062/18.601 ô, 0 sai.
- K4 (thăm dò, 200 truy vấn): hợp cấu trúc của bốn mẫu nhận 43, sai 0; bốn mẫu đồng ý nhau nhận 29, sai 1.
- 101 ca mơ hồ đó: 82 ca có hai bộ ngưỡng cụ thể cùng khớp cả hai nhật ký mà cho kết quả khác nhau. 19 ca chưa tìm được, có thể do phép lấy bao làm tập rộng thừa.
- Khi cấu trúc không bị bác, tập luôn chứa đúng trạng thái thật: 261/261 (phát triển: 527/527).

**Nút thắt mới: 539/800 ca bị bác cấu trúc.** Trong đó 305 ca lệch ở số lượng nhập hàng. Nguyên nhân khả dĩ nhất là thiếu trần số lượng, vì vết nguồn 60 sự kiện hiếm khi chạm tới; chưa đọc từng ca. Phần giới hạn chính giờ là cấu trúc, không còn là ngưỡng.

### 6.3 Đơn vị thống kê

| | 560 can thiệp cùng vết | 700 ca | 800 ca EXEC-13 |
|---|---|---|---|
| Cơ chế môi trường | **1** | **1** | 10 |
| Vết nguồn | 18 | 18 | 10 |
| Chương trình | 35 | 35 | 40 (4 mỗi cơ chế) |
| Vết đích | cùng vết nguồn | 20, dùng chung | 20 hạt giống, dùng lại cho mỗi cơ chế |
| Truy vấn mỗi chương trình | 16 | 20 | 20 |

0 lỗi không có nghĩa rủi ro bằng 0. EXEC-13 chỉ có 8/10 cơ chế có ca được nhận. Bốn lần sai của phép "khớp vết mới" đều là một truy vấn duy nhất, lặp trên bốn chương trình. Nếu coi mỗi cơ chế là một mẫu độc lập, cận trên 95% cho xác suất một cơ chế có lỗi vẫn khoảng 31%. 700 ca cùng một cơ chế nên không nói được gì về cơ chế khác.

### 6.4 Chi phí khấu hao

Trung bình mỗi ca, tính cả lượt sinh hỏng. USD quy đổi theo đơn giá suy từ số CLI báo; lần hỏi trực tiếp thứ hai trở đi được tính giá cache.

| N | Cách | Đúng | 1 can thiệp | 2 | 5 | 10 | 20 | 50 |
|---|---|---|---|---|---|---|---|---|
| 240 | Hỏi trực tiếp, high | 5/5 | $0,49 | 0,74 | 1,50 | 2,76 | 5,27 | 12,81 |
| 240 | Chương trình, high | 5/5 | $0,37 | 0,37 | 0,37 | 0,37 | 0,37 | 0,37 |
| 480 | Hỏi trực tiếp, high | 5/5 | $1,08 | 1,50 | 2,77 | 4,89 | 9,12 | 21,83 |
| 480 | Chương trình, high | 5/5 | $0,92 | 0,92 | 0,92 | 0,92 | 0,92 | 0,92 |

- Với một can thiệp, tổng token gần ngang nhau (N = 480: 104K so với 103K). Lợi thế một lần là nhỏ.
- Từ can thiệp thứ hai, lợi thế tăng tuyến tính. **Lợi thế kiến trúc nằm ở suy luận phản thực lặp lại, không nằm ở một lần phục hồi.**
- Các giới hạn: thời gian chạy đo trên một chương trình mỗi N; chưa tính tỉ lệ từ chối theo số can thiệp; đây là ngoại suy từ chi phí một lần hỏi, và chưa thử hỏi trực tiếp nhiều can thiệp trong một lượt. Đối chứng dùng lại chương trình mà không chứng nhận có chi phí model bằng hệt; phần hơn của chứng nhận là độ an toàn.
- Token vào của vài lượt N = 480 bị báo gấp đôi ở cả hai phía, chưa rõ nguyên nhân.

### 6.5 Vì sao token ra không tăng theo độ dài?

EXEC-9 (đạt tiêu chí khoá): khi N từ 240 lên 480, token ra của hỏi trực tiếp tăng 12.107 → 19.922, của chương trình cùng mức suy nghĩ 5.806 → 7.165.

Giả thuyết: hỏi trực tiếp phải mô phỏng từng sự kiện, còn chương trình chỉ mô tả cơ chế. Đối thuyết: hỏi trực tiếp chỉ tốn vì phải in nhiều chỗ sửa. EXEC-12 đang phân xử theo dự đoán đã khoá. <!--EXEC12-->

## 7. Công trình gần nhất

| Công trình | Đã có gì | Khác ở đâu |
|---|---|---|
| [Khani và cộng sự 2016](https://arxiv.org/abs/1606.06368), nguyên lý nhất trí | Chỉ trả lời khi mọi mô hình khớp dữ liệu cho cùng kết quả; kiểm bằng hai mô hình | **Gần nhất về luật nhận.** Họ xét ánh xạ tuyến tính, từng input riêng. Ta có chuỗi sự kiện, trong đó trạng thái đầu vào của bước sau do chính giả thuyết sinh ra |
| [El-Yaniv và Wiener 2010](https://jmlr2020.csail.mit.edu/papers/volume11/el-yaniv10a/el-yaniv10a.pdf) | Phân loại chọn lọc trên version space, rủi ro 0 | Lý thuyết nền của luật nhận. Ta không có gì mới ở đây |
| [2608.17956](https://arxiv.org/abs/2608.17956), [2607.14169](https://arxiv.org/abs/2607.14169) | Mô hình khớp mẫu vẫn sai; nhận dạng tương đối theo lớp; ghép cặp theo chỗ truy vấn chạm tới | Họ xác định tham số một lớp hình học định trước; ta suy lớp từ chương trình LLM và trả lời từng truy vấn |
| Sketch, SMT; [Jha và cộng sự 2010](https://doi.org/10.1145/1806799.1806833) | Chương trình có lỗ, tìm input phân biệt | Họ hỏi oracle thêm; ta chỉ có nhật ký thụ động nên phải từ chối |
| [Action model với bảo đảm](https://arxiv.org/abs/2404.09631) | Version space của mô hình hành động | Mô hình ký hiệu kiểu STRIPS |
| [WorldCoder](https://arxiv.org/abs/2402.12275), [PoE-World](https://arxiv.org/abs/2505.10819), [PatchWorld](https://arxiv.org/abs/2605.30880) | LLM viết mô hình thế giới, sửa bằng phản ví dụ khi chạy lại | WorldCoder chọn mô hình *lạc quan*; các bài này chạy một chương trình (hoặc tích các chuyên gia), không giữ tập và không từ chối theo truy vấn. PatchWorld đã nêu việc nhật ký không xác định được luật |
| [Program of Thoughts](https://arxiv.org/abs/2211.12588), [PAL](https://arxiv.org/abs/2211.10435) | LLM viết mã, máy chạy | Mã tính đáp án của bài toán đã cho đủ luật |
| RETRO (OSDI 2010), [Ultraverse](https://arxiv.org/abs/2211.05327) | Chạy lại có chọn lọc sau khi bỏ hành động | Cần chương trình thật hoặc mã ứng dụng |
| [Event-graph substrates](https://arxiv.org/abs/2605.15967), [AgentBlackBox](https://arxiv.org/abs/2612.13437) | Rẽ nhánh nhật ký để trả lời phản thực; học từ các nhánh chạy thật | Cần luật chạy lại có sẵn, hoặc môi trường khởi động lại được |

Mức đọc: STRATUS đọc kỹ. RETRO, Ultraverse, WorldCoder, PoE-World, 2608.17956, Khani: đọc các đoạn phương pháp liên quan. Các bài còn lại: abstract hoặc trích đoạn. Chưa kết luận được "chưa ai làm".

## 8. Trả lời phản biện

**"Đây chỉ là Program-of-Thoughts, hoặc tổng hợp chương trình + phủ nhánh + chạy lại."**

1. *Không phải phủ nhánh.* Phủ nhánh nhận 540/800 ca và sai 414.
2. *Không phải chạy chương trình LLM viết.* Khi chương trình trượt chính vết mới, học lại ngưỡng rồi chạy theo tập vẫn sửa đúng 115 ca mà chương trình gốc làm sai.
3. *Khác về đối tượng tính toán.* PoT chạy một chương trình. Ở đây ta chạy một tập cơ chế; tập này chịu ràng buộc chung từ thế giới thật và thế giới phản thực; kết quả quyết định ô nào được phép ghi.

**Chỗ câu trả lời còn yếu.** Một đối chứng rất đơn giản, học lại ngưỡng rồi chạy một nghiệm, đã đạt phần lớn độ phủ. Phần riêng của chạy theo tập là loại 18 ca sai. Luật nhất trí, rẽ nhánh ký hiệu và chương trình có lỗ đều đã có. Nếu lớp giả thuyết chỉ là ngưỡng số, người phản biện có thể nói đúng rằng đây là *ghép kỹ thuật chuẩn vào một bài toán mới*. Phần có thể thành đóng góp thuật toán là **nới lớp giả thuyết sang cấu trúc mà vẫn tính được và vẫn đủ độ phủ**. Phần này chưa có.

## 9. Đề xuất độc lập của Codex và chỗ hai bên khác nhau

Codex 84 không được xem thiết kế của Claude. Hai bên cùng tới một ý: chứng nhận tính bất biến của quyết định trên mọi cơ chế còn khớp lịch sử, chỉ ràng buộc các ghi.

| | Claude (đã cài) | Codex |
|---|---|---|
| Lớp giả thuyết | Cấu trúc của LLM, ngưỡng tự do | Cây quyết định nhỏ, tự chọn biến, nhánh và lá |
| Cách giải | Chạy theo tập, gộp trạng thái | SMT: tìm hai nghiệm bất đồng về quyết định |
| Mạnh | Mili giây, dùng được mã Python thật | Bao được thiếu nhánh, sai phụ thuộc |
| Yếu | Mù với lỗi cấu trúc | Lớp rộng có thể khiến gần như mọi truy vấn không xác định được; chưa cài |

Hai cách bù nhau. Lớp càng rộng thì càng ít nhận nhầm, và cũng càng ít nhận.

## 10. Bước kế tiếp: cấu trúc cũng là ẩn số

Giả định yếu nhất hiện nay là cấu trúc LLM viết đúng. Mẫu bị bỏ sót ở EXEC-10 (hạt 902) cho thấy rõ: chương trình thêm `or qty>=10` để khớp lịch sử, trong khi luật thật chỉ theo tổng tiền.

Đề xuất: coi sự kiện bác cấu trúc là phản ví dụ cục bộ. Chỉ mở lại phần chương trình tạo ra sự kiện đó thành một tập biểu thức nhỏ, rút từ chính các biến mà chương trình đang đọc, rồi chạy theo tập trên cả cấu trúc lẫn ngưỡng.

**Trước khi nới cấu trúc: tách các nguồn mất độ phủ.** Codex 85 đề nghị so với lời giải chính xác trên H0, vì nới ngay sẽ trộn ba nguyên nhân. Tôi đồng ý. Phần tìm nhân chứng đã cho phân rã ban đầu trên 800 ca:

| Kết quả | Số ca |
|---|---|
| Được nhận, đúng | 160 |
| Mơ hồ thật (có hai nghiệm bất đồng) | 82 |
| Mơ hồ, chưa rõ do dữ liệu hay do lấy bao | 19 |
| Cấu trúc bị bác | 539 |

Vậy lấy bao chỉ làm mất nhiều nhất 19 ca; cấu trúc là nguyên nhân lớn nhất.

**Thí nghiệm bác bỏ tối thiểu, không gọi model.** Dùng 800 ca này làm dữ liệu phát triển. Cho phép mỗi điều kiện được thay bằng một so sánh đơn trên biến khác, và mỗi giá trị ghi được chặn bởi một hằng số. Giải chính xác 19 ca trên trước. Sau đó đo (a) số ca bị bác trở nên giải thích được, (b) độ phủ, (c) số nhận nhầm. Đối chứng bắt buộc: cùng lớp rộng hơn, nhưng chạy một nghiệm. Xác nhận trên cơ chế mới.

- **Tiếp tục nếu** số ca nhận đúng tăng, và giữ cả tập vẫn loại được phần lớn ca sai của một nghiệm.
- **Dừng nếu** nới lớp khiến gần như mọi truy vấn thành mơ hồ, hoặc một nghiệm cũng an toàn tương đương.

## 11. Rủi ro và mức sẵn sàng

- **Một môi trường tự dựng**; mục 6 dùng 11 cơ chế cùng một khuôn cửa hàng. Chưa có hệ thống thật.
- **Tất định, đọc được toàn bộ trạng thái, thứ tự sự kiện biết trước, input ngoại sinh không đổi khi bỏ agent.** Mỗi giả định này đều có thể sai ngoài thực tế.
- **Chưa so với** SMT, LLM tự đánh giá, hỏi trực tiếp nhiều can thiệp trong một lượt.
- **Chưa sẵn sàng công bố.** Thiếu lớp giả thuyết có cấu trúc, môi trường thứ hai có thật, và so sánh với cài đặt đầy đủ của công trình gần nhất.

**Đã kiểm độc lập:** Codex 84 giải độc lập, Codex 85 đọc mã và chạy lại số của EXEC-13. Codex chưa kiểm lại `setexec2.py`, đối chứng một nghiệm và phần tìm nhân chứng của 101 ca.

**Lập luận kỹ thuật mạnh nhất hiện có:** phục hồi sau lỗi agent là bài toán nhận dạng, không phải bài toán chụp và trả lại. Khi coi chương trình LLM là khung còn ngưỡng là ẩn số, hệ thống sửa đúng được cả khi chương trình sai, và biết ô nào chưa đủ bằng chứng để sửa.

## 12. Core Methodological Contribution

- **Học được gì:** khớp lịch sử nguồn gần như không nói gì về vết mới khi ngưỡng khó đoán (640/800 sai). Nhật ký thật của vết đang xét là bằng chứng rẻ và mạnh nhất.
- **Hạn chế kiến trúc:** STRATUS coi trạng thái trước hành động là thế giới không có hành động. Mô hình thế giới bằng mã thì coi một chương trình khớp dữ liệu là cơ chế thật.
- **Cơ chế đã phát triển:** chạy phản thực theo tập, học ngưỡng từ ghi quan sát được, chứng nhận từng ô.
- **Khác công trình gần nhất:** so với Khani 2016, giả thuyết là chương trình có trạng thái nhiều bước, dùng chung ràng buộc giữa thế giới thật và phản thực. Mức mới của điểm này chưa được xác nhận.
- **Khoa học hay engineering:** có tiến bộ khoa học vừa phải. Một mệnh đề sai đã được phát hiện và thay bằng cơ chế đúng trong lớp nêu rõ. Đóng góp đủ cho bài method thì chưa có.
