**Kết luận:** Tái tính khớp cả sáu tiêu chí. Tuy nhiên, bản tích hợp đang diễn giải quá mạnh về khả thi toàn cục, nguyên nhân H6 và giới hạn của suy luận thụ động. Có một lỗi mã có khả năng ảnh hưởng kết quả xác nhận cần kiểm tra trước khi chốt.

## 1. Kiểm toán EXEC-26

Tính độc lập từ `ep26.jsonl`, 240 cặp `(seed,v)` duy nhất, 12 cơ chế, 2.874 ô hư hại. Các chỉ số điểm của cả 20 phương pháp khớp `an26.txt`. Bootstrap ghép cặp 1.000 lần theo cơ chế, seed 0.

| Tiêu chí | Tính lại, điểm % và CI 95% | Kết luận |
|---|---|---|
| H1 | +9,186 [3,773; 14,863] | Đạt |
| H2 | +0,104 [0; 0,258] | Đạt |
| H3 | Phá −0,939 [−1,892; −0,120], gỡ +0,487 [−0,442; 1,639] | Đạt |
| H4 | Gỡ −0,592 [−1,013; −0,196], phá −0,070 [−0,318; 0,097] | Không đạt |
| H5 | +0,104 [0; 0,271] | Đạt |
| H6 | 178/240, 0/240, 6/240 | Không đạt |

SHA-256 khớp cả năm tệp được phép kiểm trong khối khóa EXEC-26 gồm `CRITERIA_EXEC26.md`, `an26.py`, `exec24.py`, `exec25.py`, `f9.py`. Chưa xác minh các hash còn lại và thời điểm khóa thực tế.

### Lỗi và rủi ro

| Mức | Bằng chứng và tái hiện | Sửa tối thiểu |
|---|---|---|
| **Nghiêm trọng** | `an26.py:4,61` dùng `TOP='\\u22a4'` dài 6 ký tự, trong khi `an27.py`, `an28.py` dùng `⊤` dài 1. Đọc AST xác nhận khác nhau. Nếu Y chứa ký tự Unicode thật, cổng từ chối không hoạt động. | Thống nhất hằng TOP, đếm nhóm bị ảnh hưởng, chạy lại và báo cả hai phiên bản. |
| **Cao** | `an26.py:82–85` chỉ xét `shop`, các khóa item trong `cp`, hai phía có nhãn τ khác nhau. `:69` gán τ đầu cho hành động mẫu thay đổi. Không kiểm lịch sử sinh ra hành động đó. | Đổi tên cột thành “xung đột giá trị đọc shop giữa các τ được gán”. Kiểm K riêng trên lịch sử đầy đủ. |
| **Cao** | Tiêu chí khóa ghi tối đa 120 cơ chế. `f9.py:64,129,182` thêm tối đa 400 nhân chứng **mỗi bên** trước 120 thế giới ngẫu nhiên. `an28.txt` thực tế có 135–175 mẫu. | Công bố sai khác giữa văn bản khóa và mã khóa. Tách đối chứng 120 mẫu khỏi bản có nhân chứng. |
| **Vừa** | `an26.py:64,66` chọn mode toàn nhóm và nghiệm đầu tiên. `f9.py:182` đặt nhân chứng trước mẫu ngẫu nhiên. Nghiệm đầu và cách phá hòa có thể thiên lệch. | Gọi đúng là mode, báo độ nhạy khi hoán vị mẫu và chọn nghiệm ngẫu nhiên. |
| **Vừa** | `an26.py:7` đưa khóa của `rt` vào `KS` trước quyết định. Chưa thấy giá trị thật đi vào TRỘI/đa số. Khóa chỉ tồn tại ở `rt` thường là tọa độ hằng, nhưng có thể đổi thứ tự lấy mẫu ngẫu nhiên. | Dựng miền khóa từ quan sát và dự đoán, chỉ đưa `rt` vào lúc chấm. |

Không thấy lỗi trong phép union-find hoặc bất đẳng thức TRỘI trên **mẫu cụ thể**. Gom nhóm `:38–44` bảo thủ, nối mọi trường cùng item khi có repricer/reorder. Chưa xác minh nó bao đủ tập đọc thật. `exec24.py` nạp `f5d.py`, nên cũng chưa xác minh nhãn `f5c` tương ứng chính xác với bộ suy luận đã mô tả.

**Giới hạn kiểm toán:** JSONL chỉ chứa điểm sau chấm. Không thể xác định lỗi TOP có đổi H1–H6 hay tái dựng quyết định từng nhóm từ tệp này. `an27.txt` ghi không có ô **đã đổi** thuộc loại TOP, chưa loại trừ nhóm có TOP tại ô không đổi.

## 2. P1–P5

| Mệnh đề | Đánh giá và sửa |
|---|---|
| **P1 — sai chiều cần** | Các tập lệch lần lượt `{a}`, `{a,b}`, `{a,c}`. Sớm nhất tối ưu với mọi trọng số không âm dù chuỗi không đơn điệu. Điều kiện cần và đủ là tập lệch sớm nhất nằm trong mọi tập còn lại. Đơn điệu toàn chuỗi cần khi yêu cầu tối ưu cho mọi tập con thời điểm khả thi. |
| **P2 — đúng** | Chứng minh bằng trọng số đơn vị đủ. Phân biệt với TRỘI thực nghiệm dùng trọng số đều, vốn cho phép hy sinh ô đang đúng. |
| **P3 — thiếu giả định quan trọng** | K phải khóa theo cùng hàm bên ghi, input ngoài, toàn bộ giá trị đọc, hiệu ứng ghi đầy đủ, cùng trạng thái đầu và lịch can thiệp hợp lệ. Ví dụ hai ghi agent buộc dùng chung τ, hai lần chạy cho `(0,0)` và `(1,1)`. Ghép `(0,1)` có thể thỏa mọi kiểm tra bên ghi nhưng không có τ chung. |
| **P4 — đúng** | Đúng cho nhận dạng chính xác từ quan sát đã cho. Không suy ra mọi thuật toán đều có cùng regret hay độ phủ. |
| **P5 — đúng phần lượng từ, sai hệ quả rộng** | Với x cố định, `∀h∃i R_h(i)=x` là khả thi theo từng cơ chế. `∃i∀h R_h(i)=x` là nhận dạng trạng thái tại i. Hai điều này khác với thực thi an toàn một chính sách. |

**P3 chính xác hơn.** Với lịch can thiệp hợp lệ đã cố định, lớp hàm tất định tự do, đầu ra chưa quan sát có ít nhất hai lựa chọn, K cần và đủ để **chính lịch sử ghép** đúng với mọi cơ chế tương thích. Nếu chỉ cần trạng thái cuối, K không cần. Cho bên ghi tạo giá trị chưa chứng nhận rồi một bên khác ghi đè hằng 0. Trạng thái cuối vẫn xác định với mọi cơ chế.

Tôi chạy lại `phanvidu2.py`, khớp 10.512 bài P2 và 30.425 bản ghép P3. Phần D dùng DAG ghi một lần, hàm riêng từng nút, cho phép chọn đầu vào ghép tự do. Nó chưa kiểm trường hợp dùng chung τ và luật lặp nhiều lần.

**Phản ví dụ hệ quả P5.** Hai cơ chế cho cùng can thiệp hợp lệ lần lượt `(1,1)` và `(2,2)`, cùng giữ bất biến `a=b`. Thực thi can thiệp an toàn dù trạng thái không xác định. Ngay cả bất biến chưa biết cũng được giữ nếu mọi thực thi hợp lệ vốn giữ chúng. Cần phân biệt **ghi đè một trạng thái cố định** với **thực thi một can thiệp có kết quả phụ thuộc cơ chế**. Đây là lỗ hổng kiến trúc đáng nghiên cứu nhất.

## 3. H6 và quy nguyên nhân

- **Cao — mục 12.1.** `an28.txt` xác nhận sáu ca đều có thế giới mẫu vi phạm, ba ca đơn hàng và ba ca tồn kho. `an28.py` chỉ đếm số thế giới vi phạm và in phân phối biên từng ô. Chưa chứng minh thế giới được chọn gây đúng vi phạm quan sát. Ngoài ra mẫu chứa TOP bị loại khỏi tử số nhưng vẫn nằm trong mẫu số. Cần truy ngược nhân chứng chung cho toàn nhóm, kiểm bất biến trên nhân chứng và sau ghép. P5 cho phép hiện tượng này, chưa xác định nguyên nhân.
- **Cao — mục 12.1, 16.** `an29.py` dùng `U[0] if len(U)==1 else f`. Khi bất đồng vẫn dùng bản sớm nhất. Đây là nhất trí trên mẫu kèm phương án dự phòng. Không chứng nhận khả thi với mọi h. Kết quả 0/240 và +0,5 điểm chỉ mô tả chính sách này. Bỏ kết luận rằng mọi phương pháp bảo đảm khả thi đều mất 8,7 điểm.
- **Vừa — mục 13.1–13.2.** Chưa có dữ liệu EXEC-23 được giao để tái tính phân rã. Các khoản làm tròn cộng thành 11,0, hai số đầu mục chênh 11,1. Cần báo số chưa làm tròn, quy tắc gán nguyên nhân chồng lấn và đối chứng thay từng yếu tố. Hai cấu hình chưa đủ suy ra quan hệ đơn điệu “càng chặt càng có ích”.
- **Vừa — mục 13.3.** `an27.txt` khớp 157/267 ô đúng tăng ròng và 27 ô phá giảm ròng. Đây là hiệu hai tổng, chưa phải đếm chuyển đổi ghép cặp. `an29.txt` xác nhận chênh 8,7 điểm. Cần bảng chuyển đổi từng ô và nhóm để phân biệt lợi ích từ quyết định dưới bất định với việc mở khóa các ô đã nhất trí.
- **Cao — mục 5, 12.1.** 178/240 xung đột không chứng minh 178 trạng thái cuối bất khả thi. Một giá trị đọc khác có thể vẫn sinh cùng ghi. Phản ví dụ `a−a` ở mục 10 đã đủ bác diễn giải này.

## 4. Mục 11

Trong giới hạn chỉ đọc tài liệu được giao, tôi chưa đối chiếu độc lập nguyên bản các paper. Các điểm dưới đây là phản biện formulation và đầu mối cần kiểm chứng.

- **Cao — Robust baseline regret.** Tối ưu regret so với nền và lọc hành động không kém nền rồi tối thiểu hóa mất mát trung bình có thể chọn khác nhau. Ví dụ hai hành động cải thiện lần lượt `(1,1)` và `(0,10)` trên hai thế giới. Maximin chọn hành động đầu, TRỘI chọn hành động sau. Sửa “chính là luật trội” thành “chung nguyên lý so sánh cùng mô hình, khác mục tiêu chọn nghiệm”.
- **Cao — đối thủ tự ghép.** Duyệt hữu hạn giải được bài toán tối ưu đã đặc tả khi biết lớp cơ chế, tập can thiệp và hàm mất mát. Không tự giải nhận dạng bất biến ẩn, quyền thực thi hoặc P4. Thu hẹp câu “giải trọn”.
- **Vừa — STRATUS, RETRO, Certain answers.** Bổ sung điều kiện hoàn tác chính xác của STRATUS như mục 2. RETRO cần phân biệt khả năng áp dụng ý tưởng với khả năng chạy lại mã. “Không có thời gian” không phải hạn chế nội tại của certain answers.

Thiếu đối chiếu trực tiếp với **Decision Region Determination (DRD)**, **Equivalence Class Determination / EC²**, và **consistent query answering** dưới các phương án sửa dữ liệu. DRD là đầu mối quan trọng nhất cho hướng B. Chưa xác minh thứ tự gần nhất trong toàn bộ văn liệu.

## 5. Mục 15 và Core Methodological Contribution

**Tôi chưa ưu tiên B vô điều kiện.** Phản đối mạnh nhất là bản sao cho phép gọi đúng bên ghi trên input phản thực có thể đã cung cấp chính năng lực chạy lại mà bài toán ban đầu giả định thiếu. Khi ấy cần so trực tiếp với chạy lại chọn lọc trên cùng ngân sách. P5 cũng mở ra lựa chọn thứ ba là tìm can thiệp an toàn có kết quả phụ thuộc cơ chế.

Cơ chế tôi đề xuất là xây miền `D_a` gồm các cơ chế mà hành động thực thi được `a` vừa hợp lệ vừa không làm tăng mất mát. Chọn phép thử nhằm đưa tập cơ chế còn lại vào một miền `D_a` có ích. Các miền có thể chồng lấn. Đây chính là điểm cần đối chiếu với DRD. Phần có tiềm năng mới là tính các miền đó khi cùng một luật chưa biết xuất hiện nhiều lần trong lịch sử và phải ghép các can thiệp cục bộ.

**Phép bác bỏ mạnh hơn:** trên miền nhỏ hữu hạn, vét cạn cây thử thích nghi sâu 1–3 để tính trần cải thiện. So với DRD, giảm entropy, chạy lại chọn lọc và phương án không thử tốt nhất, cùng quyền truy cập và chi phí. Đo cải thiện ròng trên R(0), vi phạm và độ phủ chứng nhận. Dừng nếu ngay cả cây tối ưu cũng không còn dư địa đáng kể hoặc DRD đạt ngang. Khóa trước ngưỡng, ngân sách và tập mới. 36 cơ chế đã xem chỉ dùng phát triển.

## 17. Independent reviewer assessment

Bài toán phục hồi nhiều bên ghi với cơ chế chưa biết có giá trị và được đặt rõ hơn khi cố định R(0).  
Kết quả xác nhận cho thấy lợi ích của việc mở rộng quyết định, nhưng chưa chứng minh ưu thế của luật trội.  
Chỉ số xung đột hiện tại chưa đo được khả thi toàn cục.  
P3 cần giới hạn phạm vi, còn hệ quả P5 bỏ sót can thiệp an toàn có kết quả chưa xác định.  
Sai khác về TOP và quy mô mẫu cần được kiểm toán trước khi dùng kết quả xác nhận.  
Đóng góp hiện tại chủ yếu là formulation và chẩn đoán thực nghiệm trong một môi trường tự dựng.  
Tôi chưa đề nghị nhận ở main track khi chưa có cơ chế mới vượt đối thủ quyết định dưới bất định và thiết kế thực nghiệm chủ động.