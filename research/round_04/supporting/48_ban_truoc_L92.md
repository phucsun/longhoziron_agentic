# Architecture Research Proposal · Phục hồi từng phần khi không biết hết cơ chế của hệ thống

Ngày 27/12/2026. Kiến trúc gốc: STRATUS (NeurIPS 2025). Bản trước: `supporting/48_ban_truoc_L89.md`.

**Quyết định: tiếp tục, đổi lõi.** Lõi cũ (chứng nhận từng ô bằng tập chương trình) không đứng được một mình. Lõi mới là **chọn thời điểm bù cho từng thành phần, sao cho trạng thái sau phục hồi xác định được trọn vẹn và mỗi thành phần khớp với một thế giới hệ thống có thể thật sự đạt tới**. Nó đạt cả năm tiêu chí đã khoá trên 12 cơ chế mới. Chưa sẵn sàng công bố: một môi trường tự dựng, chưa có vòng kín với agent.

## 1. Bài toán

Agent ghi sai vào một hệ thống có nhiều bên cùng ghi. Các bên khác phản ứng theo. Ta chỉ có trạng thái đầu, thứ tự sự kiện, input và các ghi; không có mã của các bên. Có ba việc khác nhau:

| Việc | Câu hỏi |
|---|---|
| Nhận dạng | Ô nào biết được giá trị phản thực? |
| Cho phép | Ghi tập ô đó xong, hệ thống có còn nhất quán không? |
| Thực thi | Áp dụng thế nào mà không mất cập nhật hợp lệ? |

EXEC-17 mới làm việc thứ nhất. EXEC-23 cho thấy làm tốt việc thứ nhất **không kéo theo** việc thứ hai.

## 2. Hình thức hoá

- **Thực thi thật.** `s_{n+1} = put(s_n, W_n)`, với `W_n = M_w(s_n, input_n)`. `M_w` tất định và chưa biết.
- **Đơn vị.** Một lần bên ghi xử lý một khoá (một đơn hàng, một mặt hàng). Tập đọc là các dòng với tới được từ khoá và input. Dấu chân ghi là các mẫu ô bên đó từng ghi.
- **Can thiệp.** Với mỗi ghi sai `a`, chọn thời điểm bù `τ_a ∈ [t_a, bây giờ]`. `τ_a = t_a`: như chưa từng ghi. `τ_a = bây giờ`: chỉ trả lại đúng ô agent đã ghi. `R(τ)` là trạng thái cuối khi input của mọi bên khác giữ nguyên.
- **Quan sát.** Nhật ký chỉ ràng buộc `M_w` tại các đơn vị đã chạy: `M_w(đầu vào thật) = ghi thật`.
- **Phân kỳ.** Đơn vị phân kỳ khi tập đọc của nó trong `R(τ)` khác tập đọc trong lịch sử thật.
- **Lớp cơ chế H.** Chương trình do LLM viết với mọi ngưỡng tự do, cộng tối đa một ngoại lệ mỗi bên: "nếu `φ ≥ c` (hoặc `≤`) thì ghi theo mẫu A".

## 3. Thuật toán hiện tại

```
VỚI mỗi thời điểm bù t, từ sớm đến muộn:
  chạy lại R(t):
    đơn vị không phân kỳ   → chép ghi thật
    đơn vị phân kỳ         → gom mọi kết quả mà các cơ chế trong H còn khớp nhật ký có thể cho
    ô không duy nhất       → ⊤ (chưa biết), lan tiếp
  VỚI mỗi thành phần C chưa chốt (các ô nối nhau qua dấu chân ghi chung):
    nếu mọi ô của C đã rõ trong R(t) → chốt τ_C = t, sẽ ghi C theo R(t)
ghi mọi thành phần đã chốt trong một giao dịch
```

Luôn tồn tại một lời giải (tìm được nó hay không còn tuỳ ngân sách): tại `t = bây giờ` không còn đơn vị nào phân kỳ. Điều này cần giá trị hợp lệ của ô agent ghi là giá trị do bên khác ghi gần nhất, đúng khi ô đó là ô cấu hình như trong thí nghiệm. Nếu suy luận vượt trần ngân sách thì thành phần giữ nguyên như hiện tại.

Giới hạn cài đặt: ba hành động của agent trong thí nghiệm đứng liền nhau và dùng chung một t; lịch sử tổng quát chưa thử.

**Suy luận trên H không cần liệt kê cơ chế.** Với đặc trưng φ cố định, ngoại lệ phủ một hậu tố của các đơn vị xếp theo φ. Hậu tố dài hơn thì nội dung ngoại lệ bị ràng buộc chặt hơn, còn ngưỡng của chương trình được nới ra. Hai chiều đều đơn điệu, nên với mỗi φ chỉ cần hai hậu tố: hậu tố ngắn nhất làm phần còn lại khớp được, và hậu tố dài nhất còn nội dung khả thi. Hai biên này phụ thuộc điểm truy vấn. Đặc trưng lấy từ đầu ra chương trình luôn tính theo chương trình LLM gốc; nếu cho nó đổi theo ngưỡng thì thứ tự hậu tố đổi và bổ đề hỏng (Codex 89). Hiện có ba bản suy luận:

| Bản | Tính chất |
|---|---|
| **`f5c`** (hiện tại) | Giữ đồng thời ngưỡng và ngoại lệ, đặc trưng định nghĩa cố định. So với vét cạn trên 3.936 bài nhỏ (một bên ghi, một ô, một bước): 0 bất đồng và chứng nhận **đúng bằng** vét cạn, 1.314/1.314 |
| `f5b` (bản dùng khi khoá EXEC-23) | Như trên nhưng đặc trưng mơ hồ, nên phủ thấp hơn; tập đọc có thể sót dòng |
| `mien` (EXEC-17) | Chỉ thêm ngoại lệ khi bị buộc phải thêm, rồi chỉ nhận trong khoảng giá trị đã thấy. **Không có bảo đảm hình thức** |

## 4. Điều kiện đúng, và khi nào mất

**M1. Chép quan sát** đúng nếu bên ghi tất định, tập đọc thật nằm trong tập đọc ta so sánh, và mọi trường được so. Bản EXEC-17 bỏ qua trường chuỗi. Codex 87 dựng phản ví dụ chạy được. Bản `f5b` sửa lỗi đó nhưng duyệt tập đọc theo chiều sâu nên có thể sót dòng (Codex 89); `f5c` duyệt theo chiều rộng.

**M2. Suy luận theo tập** đúng tương đối với H: nếu cơ chế thật thuộc H, thứ tự đặc trưng và nội dung ngoại lệ không phụ thuộc ngưỡng, hộp ngưỡng luôn bao nghiệm thật, M1 đúng, và dấu chân ghi đầy đủ thì ô được chứng nhận là đúng. Không nói gì khi cơ chế nằm ngoài H. Phép đối chiếu vét cạn chưa phủ nhiều ô, nhiều bước.

**M3. Trạng thái đạt tới được.** Nếu trạng thái sau phục hồi bằng `R(τ)` thật và bản thân phép bù là một ghi hợp lệ, nó thoả mọi bất biến mà mọi lần chạy của hệ thống đều giữ. Không cần biết bất biến đó.

**M4. Theo thành phần.** Nếu mỗi thành phần C bằng `R(τ_C)` thật thu về C, trạng thái ghép thoả mọi bất biến là hội của các điều kiện nằm gọn trong từng thành phần. Trạng thái ghép **không chắc là trạng thái đạt tới được** của cả hệ. Mệnh đề cũng **không đúng** cho bất biến nối hai thành phần chỉ qua phép đọc. Phản ví dụ chạy được: `b` chép từ `a`, bất biến `b ≤ a`; lấy `a` ở t = 0 và `b` ở t = 3 cho `a = 50, b = 90`. Khi có bất biến như vậy phải dùng chung một τ.

**M5. Giới hạn không vượt được.** Một đại lượng xác định được từ nhật ký khi và chỉ khi nó bằng nhau ở mọi môi trường sinh ra cùng nhật ký. Thêm suy luận hay prompt không đổi được điều này.

M3 và M4 chứng minh ngắn và không sâu. Giá trị của chúng là biến "an toàn mà không biết bất biến" thành một điều kiện kiểm được.

| Trường hợp | Hệ quả |
|---|---|
| Biến ẩn | Chép vẫn đúng nếu biến ẩn không đổi theo can thiệp. Đơn vị phân kỳ có thể sai mà không biết |
| Bên ghi ngẫu nhiên | M1 hỏng. Phải ghi lại hạt ngẫu nhiên hoặc coi là ⊤ |
| Tham số tương quan, cơ chế dùng lại nhiều bước | `f5b` xét từng đơn vị riêng: vẫn đúng, chỉ rộng hơn cần thiết |
| Tập giả thuyết rỗng | Mọi đơn vị phân kỳ của bên đó thành ⊤, không phải "chứng nhận rỗng" |
| ⊤ rồi bị ghi đè bằng giá trị đã rõ | Trở lại xác định |
| Ô đang đúng bị chứng nhận sai | Chỉ xảy ra khi cơ chế thật ngoài H hoặc bị loại khi học |

## 5. Khi nào cần gì?

| Tình huống | Đủ hoặc cần |
|---|---|
| Ô không cùng bất biến với ô nào khác | Chứng nhận từng ô là đủ |
| Nhiều ô cùng dấu chân ghi | Chứng nhận chung và ghi nguyên tử. Bù muộn hơn cũng được |
| Bất biến nối thành phần qua phép đọc | Một τ chung |
| Không thành phần nào rõ ở t sớm | Lùi t về phía hiện tại; cuối cùng chỉ trả lại ô agent ghi |
| Cập nhật hợp lệ chỉ tồn tại nhờ lỗi agent (đơn hàng được nhận vì agent tăng kho) | Dữ liệu không quyết được. Cần chính sách |
| Hiệu ứng đã ra ngoài (tiền đã chuyển, thư đã gửi) | Hành động bù thật; phương pháp này không xử lý |

Đồng ghi **không đủ cũng không cần** để suy ra phụ thuộc (Codex 88): một giao dịch có thể ghi hai bộ đếm độc lập, và hai giao dịch riêng có thể cùng giữ `a ≤ b`. Chỉ từ các trạng thái hợp lệ đã thấy thì không thể biết bất biến. Vì vậy ta chọn trạng thái *đạt tới được* thay vì đoán bất biến.

## 6. Bằng chứng

Đơn vị thống kê là **cơ chế môi trường**. Mọi khoảng tin cậy lấy mẫu lại theo cơ chế.

### 6.1 Xác nhận EXEC-23 (khoá trước; 12 cơ chế mới, 240 ca)

"Hư hại gỡ được" = phần giảm số ô lệch so với thế giới agent chưa từng ghi.

| Suy luận | Cách ghi | Hư hại gỡ được | Ca vi phạm bất biến | Ca có ô sai đích |
|---|---|---|---|---|
| Không cần | Chỉ trả lại ô agent ghi | 15,9% | 0 | 0 |
| `mien` | Từng ô | 51,4% | **44/240** | 1 |
| `mien` | Nhóm đồng ghi bắc cầu | 45,4% | 0 | 1 |
| `mien` | Một τ mỗi hành động | 39,4% | 0 | 1 |
| `mien` | **τ theo thành phần** | **51,9%** | **0** | 1 |
| `f5b` | Từng ô | 22,7% | 16/240 | 0 |
| `f5b` | Nhóm đồng ghi bắc cầu | 20,7% | 0 | 0 |
| `f5b` | **τ theo thành phần** | **28,8%** | **0** | 2 |
| Một nghiệm | τ theo thành phần | 74,9% | 4/240 | 25 |

| Tiêu chí khoá | Kết quả |
|---|---|
| C1. Đề xuất vi phạm ≤ 1%; từng ô vi phạm ≥ 5% | Đạt: 0/240; từng ô 18,3% [14,2; 22,5], thấy ở cả 12 cơ chế |
| C2. Hơn nhóm đồng ghi | Đạt: +6,4 [5,1; 7,8] và +8,1 [5,6; 10,6] điểm; không cơ chế nào kém hơn |
| C3. Không mất độ phủ so với từng ô | Đạt **sát ngưỡng** với `mien`: +0,5 [−1,98; +2,98], ngưỡng −2. Đạt rõ với `f5b`: +6,1 [3,7; 8,6] |
| C4. Đúng thế giới đã chọn | Đạt: 0,4% và 0,8% số ca có ô sai |
| C5. Giữ tập sai ít hơn một nghiệm ở cùng cổng | Đạt: −0,29 [−0,54; −0,06] và −0,32 [−0,54; −0,06] điểm |

Khi chạy C5, bảng nạp dữ liệu thiếu tên bộ mới. Tôi sửa đúng dòng đó sau khi khoá; cơ chế và tiêu chí không đổi.

### 6.2 "Chỉ là từ chối nhiều hơn?" Đúng một phần

Ngưỡng từ chối chọn trên dữ liệu phát triển, áp nguyên lên EXEC-23:

| Cách | Độ phủ ô | Sửa sai |
|---|---|---|
| Giữ tập, trong miền | 51,4% | 0,13% |
| Giữ tập, nhánh có ≥ 20 lần thấy | 55,9% | 0,24% |
| Một nghiệm, trong miền | 54,5% | 0,42% |
| Một nghiệm, nhánh có ≥ 20 lần thấy | 59,1% | 0,56% |
| Một nghiệm, láng giềng gần | 63,6% | 0,93% |
| Một nghiệm, từ chối ngẫu nhiên | 56,6% | 2,11% |

- Phần lớn mức giảm rủi ro đến từ **cổng từ chối**. Đếm số lần thấy nhánh, một luật rất rẻ, đã hạ sai từ 2,1% xuống 0,56%.
- Giữ tập còn giảm thêm khoảng 0,3 điểm ở cùng cổng, và mất khoảng 3 điểm độ phủ. Hiệu ứng có thật nhưng nhỏ. **Không nên đặt nó làm đóng góp chính.**
- Độ phủ chưa khớp tuyệt đối. Mức rủi ro chọn trên dữ liệu phát triển không chuyển sang cơ chế mới: giữ tập không cổng sai 0,02% khi phát triển, 1,1% trên EXEC-15 và 17.
- Chi phí mỗi truy vấn: một nghiệm khoảng 9 ms, giữ tập khoảng 20 ms, thêm kiểm miền 100–160 ms. Không cách nào gọi thêm model.

### 6.3 Vì sao sai? (EXEC-15 và 17)

| Nhóm | Nguyên nhân |
|---|---|
| 29 ô sai, giữ tập không cổng (EXEC-17) | Biến mất hết khi kiểm miền: phản thực đi vào vùng chưa từng thấy |
| 13 ô sai, một nghiệm trong miền (EXEC-17) | Biến mất hết khi giữ tập: còn nhiều ngưỡng khớp nhật ký |
| 1 ô đang đúng bị chứng nhận sai (giá, hạt 1207) | Biến mất với `f5b`: luật thật bị loại khi học, khớp với lỗi Codex 87 tìm ra |
| 5 ô sai trong miền (EXEC-15) | Cùng một cơ chế (1100), 2 ca. LLM viết bên nhập hàng là "không làm gì" vì vết nguồn không có lần nhập nào; luật thật cần ba điều kiện, ngoài H |
| 3 ô sai của `f5b` theo thành phần (EXEC-23) | Hai cơ chế có nhiều luật chồng nhau trong một bên ghi. Khả dĩ là ngoài H, chưa chứng minh |

### 6.4 Kết quả âm phải giữ

- **EXEC-15:** chứng nhận cả trạng thái bằng F2 không đạt (nhận 40, sai 3).
- **EXEC-12:** chứng chỉ cũ không đạt; 30/108 ca không cờ là sai. Lợi thế token của chương trình co lại còn khoảng 13% khi cơ chế phức tạp hơn. Dự đoán "token của chương trình tăng theo độ phức tạp cơ chế hơn là theo độ dài" được ủng hộ.
- **Tập giả thuyết của EXEC-17 sai:** F2 dừng ở nghiệm không ngoại lệ nếu nó khớp, nên có thể loại luật thật. Số đo EXEC-17 vẫn đúng như đã đo, nhưng không được gọi là chứng nhận.
- **Giữ tập đúng nghĩa thì phủ ít hơn:** xem 6.5. Khoảng chênh với `mien` là phần `mien` nhận nhờ ưu tiên giải thích đơn giản, không nhờ bằng chứng.

### 6.5 Sau khi khoá: bản suy luận sửa theo Codex 89 (thăm dò, cùng 240 ca)

| Cách ghi, suy luận `f5c` | Hư hại gỡ được | Ca vi phạm bất biến | Ca có ô sai đích |
|---|---|---|---|
| Từng ô | 37,7% | 47/240 | 1 |
| Nhóm đồng ghi bắc cầu | 31,9% | 0 | 1 |
| **τ theo thành phần** | **40,8%** | **0** | 2 |

Hơn nhóm đồng ghi 9,0 [7,3; 10,8] điểm, hơn từng ô 3,1 [0,6; 5,8] điểm. Bản có bảo đảm trong H giờ còn kém bản `mien` 11 điểm, thay vì 23. Cần xác nhận lại trên cơ chế mới.

C4 lúc khoá chấm lỏng: ô được coi là đúng nếu khớp bất kỳ thời điểm đã chọn nào. Chấm lại chặt, mỗi ô phải khớp đúng thời điểm của thành phần chứa nó và ô ngoài các thành phần phải giữ nguyên: kết quả không đổi (0,4% và 0,8%).

Nhóm đồng ghi bắc cầu gần như là bản hai thời điểm của đề xuất (chỉ t đầu hoặc bây giờ), nên phần hơn 6–9 điểm chủ yếu là giá trị của các thời điểm ở giữa. Chưa chứng minh hai cách tương đương.

## 7. Cơ chế bị che khuất

Hành động sai của agent quyết định luật nào được chạy, nên bằng chứng thường thiếu đúng ở chỗ cần. Ví dụ chạy được: luật `p = c + m` và luật "`p = c + m` nếu `m ≥ 5`, ngược lại 99". Agent đặt `m = 9` nên hai nhật ký trùng nhau; bỏ hẳn lỗi thì `p` là 6 hay 99. **Nhưng bù ở cuối thì cả hai cho `p = 13`.**

Vì vậy lùi thời điểm bù là cách đổi một câu hỏi không trả lời được thành một câu trả lời được, thay vì đoán.

| Loại không biết | Phát hiện được? |
|---|---|
| Ngưỡng, điều kiện, phụ thuộc trong H | Có: hai cơ chế khớp nhật ký cho kết quả khác nhau |
| Nhánh chưa từng chạy, ngoài H | Không chắc. Chỉ biết là đơn vị đi ra ngoài miền đã thấy |
| Sự kiện chỉ có trong phản thực | Không |
| Bên ngoài không ghi nhật ký, biến ẩn | Không, trừ khi chúng gây mâu thuẫn trong nhật ký thật |

Giả định đủ đơn giản nhất: biết tập đọc đầy đủ, luật ổn định, và mọi đầu vào mà phản thực cần đã từng xuất hiện.

## 8. Thành phần nào mới?

| Thành phần | Nguồn gốc | Có cần không? |
|---|---|---|
| Chép phần không đổi | RETRO, Ultraverse, Mahif | Cần. Một mình nó gỡ được 16% |
| Phát hiện phân kỳ | RETRO | Cần |
| Giữ tập cơ chế | Khani 2016, CPR; bổ đề hậu tố là phần thêm | Có ích ít (0,3 điểm sai) |
| Chỉ nhận trong miền | Kỹ thuật chuẩn | Đóng góp lớn cho độ an toàn |
| ⊤ lan truyền | Diễn giải trừu tượng, cơ sở dữ liệu thiếu thông tin | Cần |
| Chứng nhận từng ô | Certain answers | **Không đủ:** 18% ca hỏng bất biến |
| **Thời điểm bù theo thành phần, chọn theo khả năng xác định** | Chưa tìm thấy bài tương đương | Bỏ đi thì mất 6–8 điểm hoặc hỏng bất biến |

### So sánh cơ chế

| Công trình | Cần quan sát, công cụ | Cơ chế chuyển trạng thái | Bất định cấu trúc | Đơn vị phục hồi | Nhất quán |
|---|---|---|---|---|---|
| STRATUS | Bản chụp, lệnh hoàn tác | Chỉ agent ghi | Không | Cả giao dịch của agent | Về trạng thái trước |
| RETRO | Đồ thị hành động, máy chạy lại | Có chương trình thật | Không | Hành động, chạy lại chọn lọc | Theo chương trình thật |
| Ultraverse | Mã ứng dụng, nhật ký truy vấn | Dịch mã sang SQL | Không | Truy vấn | Theo mã thật |
| [Mahif](https://arxiv.org/abs/2203.12860) | Lịch sử câu lệnh SQL | Câu lệnh đã biết | Không | Trả lời what-if, dùng thực thi ký hiệu để bỏ phần không ảnh hưởng | Không phục hồi |
| CPR | Mã, đặc tả, sinh input | Chương trình có lỗ | Có: mẫu bản vá và tham số | Bản vá mã | Theo đặc tả |
| VarFix | Mã, bộ test | Chạy chung nhiều biến thể | Có: tập bản vá | Bản vá mã | Theo test |
| Certain answers, database repair | Dữ liệu và ràng buộc **đã biết** | Không có thời gian | Có: mọi thế giới khả dĩ | Ô hoặc bộ | Theo ràng buộc cho trước |
| [DART](https://arxiv.org/abs/2605.23311) | Checkpoint, phụ thuộc và chính sách hiệu ứng khai báo | Chạy lại được agent | Không | Checkpoint muộn nhất còn hợp lệ của một việc con | Không phá việc đã cam kết phía sau |
| [Recovery line](https://www.cs.rice.edu/~dbj/pubs/csur-rollback.pdf) trong hệ phân tán | Checkpoint và thông điệp của từng tiến trình | Chạy lại được | Không | Tiến trình × checkpoint | Lát cắt nhất quán theo thông điệp |
| [Oracle Flashback Transaction Backout](https://www.oracle.com/ocom/groups/public/%40otn/documents/webcontent/241007.htm) | Nhật ký hoàn tác, phụ thuộc giao dịch | Không mô hình | Không | Giao dịch và các giao dịch phụ thuộc | Theo phụ thuộc trong nhật ký |
| [EvoUndo](https://arxiv.org/abs/2608.28363) | Biểu diễn phục hồi của thay đổi | Agent tự sửa bộ khung | Kiểm trên trạng thái khác | Thay đổi của agent | Kiểm độc lập |
| [Sửa bộ nhớ theo phụ thuộc](https://arxiv.org/abs/2608.10502) | Vết phụ thuộc của agent | Chạy lại được | Không | Phần bị nhiễm | Trong agent |
| [Lally và cộng sự](https://arxiv.org/abs/2610.20210) | Quỹ đạo, cấu trúc chuyển biết trước | MDP rời rạc | Khoảng xác suất | Không phục hồi | Không |
| **Ở đây** | Nhật ký ghi, input; khoá và dấu chân | Chưa biết, LLM viết khung | Tập H | **Thành phần × thời điểm bù** | Trạng thái đạt tới được, trong phạm vi M4 |

Độ phức tạp. RETRO và Ultraverse chạy lại phần bị ảnh hưởng. Certain answers và database repair khó tính trong trường hợp tổng quát. Ở đây là tối đa N lần chạy lại. Mỗi đơn vị phân kỳ xét số ngoại lệ tuyến tính theo số đặc trưng, nhưng mỗi ngoại lệ còn phải khớp lại hộp ngưỡng trên nhật ký, và số nhánh ngưỡng có trần.

Mức đọc: STRATUS đọc kỹ. RETRO, Ultraverse, CPR, VarFix, Lally và DART: đọc các đoạn phương pháp. Recovery line và Flashback Backout do Codex 89 chỉ ra, Claude chưa đọc bản gốc. Mahif, EvoUndo, 2608.10502, certain answers và database repair: abstract hoặc trích đoạn. **Chưa được nói "chưa ai làm".**

## 9. Trả lời phản biện

> "Đây chỉ là chạy lại có chọn lọc cộng thực thi ký hiệu với tham số chưa chắc."

**Đúng với EXEC-17.** Phần đó gồm các thành phần đã có, và lợi ích riêng của giữ tập chỉ khoảng 0,3 điểm.

**Phần bảo vệ được là câu hỏi được trả lời.** Chạy lại chọn lọc nhận *một* phản thực cho trước rồi tính nó. Thực thi ký hiệu cho biết phần nào của phản thực đó chưa chắc. Cả hai đều không nói phải làm gì khi nó chỉ biết một nửa, và ghi phần biết được thì hỏng hệ thống ở 18% số ca. Cơ chế ở đây **chọn phản thực nào để phục hồi về**, sao cho từng thành phần được xác định trọn vẹn và bằng đúng phần của nó trong một thế giới đạt tới được.

**Chỗ còn yếu.** Các chứng minh ngắn. DART và recovery line cũng chọn điểm khôi phục theo tính hợp lệ hay nhất quán, dù cả hai giả định chạy lại được. Bảo đảm không phủ bất biến nối qua phép đọc. Nhóm đồng ghi cũng đạt 0 vi phạm, nên lợi thế so với nó chỉ là 6–9 điểm hư hại.

## 10. Năng lực còn thiếu và bước tiếp theo

**Còn thiếu:** thành phần hiện nối qua dấu chân ghi. Muốn an toàn với bất biến nối qua phép đọc phải gộp thành phần, nhưng gộp thì mất độ phủ. Ước lượng gần nhất hiện có: mỗi hành động một τ và đòi cả trạng thái rõ thì còn 39% thay vì 52%. Chưa đo một τ chung cho tất cả.

**Đề xuất:** giữ τ khác nhau giữa các thành phần nhưng ràng buộc thứ tự. Nếu B đọc A thì `(τ_A, τ_B)` phải là một *lát cắt nhất quán*: B không được dùng giá trị của A mà không thế giới nào tạo ra. Khi đó bài toán thành tìm lát cắt sớm nhất trên đồ thị đọc–ghi.

Họ lát cắt này **không** luôn đóng dưới phép lấy sớm nhất. Phản ví dụ của Codex 89: `(A, B)` lần lượt là (0,0), (1,1), (0,0) với B chép A. Chọn (t₀, t₂) và (t₁, t₁) đều nhất quán, nhưng lấy sớm nhất từng phần cho (t₀, t₁), tức trạng thái (0, 1) không hợp lệ. Vì vậy không được giả định lời giải sớm nhất là duy nhất. Câu hỏi khoa học còn lại: lớp cơ chế nào làm họ này đóng, và khi không đóng thì tìm lời giải tốt khó đến đâu.

**Đề xuất khác, của Codex 88:** chỉ cho phép trạng thái ghép khi mọi bộ k ô của nó đã từng xuất hiện cùng nhau. Mạnh hơn khi bất biến có bậc nhỏ, nhưng phải biết k; chọn sai k là mất bảo đảm. Nên dùng làm đối chứng.

**Phép bác bỏ rẻ nhất:** thêm vào bộ sinh một bất biến nối qua phép đọc, đo tỉ lệ vi phạm của τ theo thành phần, một τ chung và lát cắt nhất quán. Nếu lát cắt không gỡ nhiều hơn một τ chung thì bỏ.

## 11. Kế hoạch vòng kín tối thiểu (chưa chạy)

Thay bước `hoàn tác về s_trước` của STRATUS bằng phục hồi theo thành phần, rồi để agent **làm tiếp nhiệm vụ**.

- **Nhánh:** bản chụp như STRATUS; chỉ trả lại ô agent ghi; nhóm đồng ghi; τ theo thành phần; phản thực thật (chỉ để chẩn đoán).
- **Đo:** hoàn thành nhiệm vụ, cập nhật hợp lệ còn giữ, vi phạm bất biến, việc phải làm lại, tổng token.
- **Dừng nếu:** τ theo thành phần không giúp agent hoàn thành nhiệm vụ hơn cách "chỉ trả lại ô agent ghi".
- **Môi trường thứ hai** phải có thật, không do ta viết luật.

## 12. Core Methodological Contribution

- **Học được gì:** biết đúng từng ô không đủ để phục hồi. Ở cả 12 cơ chế mới, ghi các ô đúng vẫn có lúc phá bất biến của hệ thống.
- **Hạn chế kiến trúc:** STRATUS chỉ có một đích là trạng thái trước hành động. Chứng nhận từng ô có thể ghép ra một đích phá bất biến. Chạy lại chọn lọc có đích đúng nhưng đòi biết trọn.
- **Cơ chế đã phát triển:** chọn thời điểm bù theo thành phần, dựa trên khả năng xác định; và suy luận đồng thời ngưỡng–ngoại lệ bằng hai hậu tố.
- **Khác công trình gần nhất:** DART chọn checkpoint để agent chạy lại khi phụ thuộc đã khai báo. Ở đây chọn phản thực của cả hệ thống khi luật của các bên khác chưa biết.
- **Khoa học hay engineering:** có tiến bộ khoa học ở phần chọn can thiệp. Phần giữ tập giờ chủ yếu là hạ tầng.
