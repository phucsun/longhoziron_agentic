# Phản biện D1 — REJECT (ở dạng hiện tại)

**Vấn đề khoa học đáng nghiên cứu, nhưng novelty phương pháp thấp hơn đáng kể so với bản đề xuất.** Tôi tìm thấy một tiền lệ ngoài lĩnh vực LLM gần như trùng cấu trúc toán học của D1. Ngoài ra, các con số thăm dò tái lập được, nhưng chưa đủ để trả lời câu hỏi trung tâm về tỷ lệ task thực sự bị hại.

## 1. Công trình gần nhất và nguy cơ trùng

| Công trình | Đã giải quyết | Phần D1 còn có thể đóng góp |
|---|---|---|
| **Kline & Walters (2021), [*Reasonable Doubt: Experimental Detection of Job-Level Employment Discrimination*](https://eml.berkeley.edu/~pkline/papers/Kline%20Walters%20RD%20EMA21%20plus%20supp.pdf), Econometrica, Eq. (5), Table III** | Hai xác suất Bernoulli tiềm ẩn trên mỗi đơn vị, số lần thử hữu hạn, nhận dạng moment chung, chặn tỷ lệ phân biệt đối xử theo hướng bằng LP, suy luận thống kê và kiểm tra độ nhạy lưới. | Hàm tổn thất \(H_k\), ứng dụng skill, thiết kế chạy lại và hậu quả quyết định lọc. |
| **Zhang, [2609.33153](https://arxiv.org/abs/2609.33153), §3.7** | Phân biệt discordance với degradation, định nghĩa chính xác \(\delta_\epsilon\), phản ví dụ 3 lượt cho tỷ lệ suy giảm giả 34%, đề xuất khoảng đồng thời và mô hình phân cấp. | Kiểm toán thực nghiệm và chặn tận dụng cấu trúc phân phối chung. |
| [Beyond the Mean, 2604.27405](https://arxiv.org/abs/2604.27405), abstract | Đo suy giảm đáng tin cậy ở cấp item với 10 mẫu trên 2.000 câu MMLU-Pro. | Nhận dạng từng phần khi rất ít lượt, can thiệp skill. |
| Regression Tax, §5, `regtax.raw.txt:308–310,740–751,1261–1276` | Đếm flip, xem xét nhiễu và bằng chứng trajectory, đối chiếu nhiều thư viện. | Định lượng xác suất suy giảm qua repeated runs. |
| ASSAY, `notallhelp.raw.txt:167–182,362,1522–1569` | Ước lượng ảnh hưởng skill, giảm nhiễu bằng pooling và đánh giá masking. | Kiểm tra tổn thất do quyết định dưới bất định thống kê. |

**Tiền lệ nguy hiểm nhất là Kline & Walters.** Ánh xạ job → task, callback → pass, hai nhóm ứng viên → hai điều kiện skill cho cùng mô hình quan sát. Ngay cả ý tưởng chặn tỷ lệ tác động âm bằng LP cũng đã có tiền lệ trực tiếp.

Zhang còn nêu đúng bài toán D1 trong `estimands.raw.txt:793–832`. Vì vậy, ghép hai công trình trên đã tạo ra phần lớn đóng góp (i).

## 2. Kiểm tra công thức

### Đúng, nhưng cần thu hẹp diễn giải

Với các lượt độc lập có điều kiện theo task,

\[
R-A
=\mathbb E[p_0(1-p_1)]-\mathbb E[p_0(1-p_0)]
=\mathbb E[p_0(p_0-p_1)].
\]

- \(R>A\) ở mức tổng thể đủ suy ra có task bị hại.
- \(R\le A\) không cung cấp bảo đảm an toàn.
- \(A\) là **mốc đối chứng A/A**, gọi là “sàn” dễ gây hiểu lầm vì \(R\) hoàn toàn có thể thấp hơn \(A\).
- Khi \(p_1=p_0\), \(R>0\) chỉ khi có khối lượng dương các task với \(0<p_0<1\).

**Phản ví dụ quan trọng:** 80% task có \((p_0,p_1)=(0.2,0.1)\), 20% có \((0.8,1)\). Khi đó

\[
\delta_0=80\%,\qquad R-A=-0.016.
\]

D1 có thể xác nhận giả thuyết về A/A ngay cả khi đại đa số task thực sự bị hại.

### Hai lỗi cần sửa

1. `dirs.md:5` định nghĩa \(H_k\) trên mọi task suy giảm, trong khi mô tả bằng lời gắn với ngưỡng \(\epsilon\). Nếu muốn nhất quán, dùng
   \[
   H_{k,\epsilon}=\mathbb E[(p_0^k-p_1^k)\mathbf1\{p_0-p_1>\epsilon\}].
   \]

2. `dirs.md:7` cần nói rõ nhận dạng các moment hỗn hợp \(\mathbb E[p_0^a p_1^b]\), \(0\le a,b\le n\), trong mô hình hỗn hợp nhị thức. Chặn sắc cho phân phối liên tục chưa được chứng minh bằng LP trên lưới hữu hạn.

Với \(k\le n\), hiệu Pass^k trung bình nhận dạng được. Phần dương \(H_k\) nhìn chung vẫn chưa được nhận dạng điểm.

## 3. Kiểm tra số liệu độc lập

Tôi chạy lại `flips.py` nguyên bản bằng môi trường có sẵn, không sửa file. Các số trong `dirs.md:9` đều khớp sau làm tròn.

| Đại lượng | Gemini 3.5 Flash | MiniMax M3 |
|---|---:|---:|
| Task đủ 3+3 lượt | 86 | 74 |
| Regression | 0,093 | 0,059 |
| A/A | 0,085 | 0,099 |
| Hiệu và KTC 95% | +0,008 [−0,025; 0,041] | −0,041 [−0,074; −0,005] |
| ΔPass@1 | +0,089 | +0,248 |
| ΔPass^3 | +0,023 | +0,189 |
| Bootstrap LR p | 0,440 | 0,455 |
| Tỷ lệ thô \(c_1<c_0\) | 16,3% | 9,5% |

Nguồn: `flips.py:19–37`, `sbdata/cov.csv`.

### Kết quả bổ sung tôi tính trực tiếp

Chọn ngẫu nhiên một lượt mỗi nhánh để phát hiện regression, sau đó dùng hai lượt còn lại mỗi nhánh để đánh giá. Lấy trung bình trên mọi cách chia hợp lệ.

| Sau khi phát hiện regression | Gemini | MiniMax |
|---|---:|---:|
| Xác suất regression lặp lại trên một cặp mới | 16,7% | 15,4% |
| Lợi ích Pass@1 khi che skill trên lượt giữ riêng | −1,39 điểm % | −10,26 điểm % |

Với \(a=c_0,b=3-c_1\), hai ước lượng lần lượt là

\[
\frac{\sum ab(a-1)(b-1)}{4\sum ab},\qquad
\frac{\sum ab(a+b-4)}{2\sum ab}.
\]

**Đây là tín hiệu thú vị nhất của D1.** Quy tắc che skill theo một flip có thể làm giảm hiệu năng ngoài mẫu trên cùng task. Tuy nhiên, chưa có KTC cho hai ước lượng này và chưa chứng minh hiệu ứng trên task mới hoặc chính sách masking thực tế.

`sim.py` không kiểm nghiệm giả thuyết D1, nên không dùng làm bằng chứng.

## 4. Lỗi và confounder có thể đảo kết luận

**Nghiêm trọng nhất — chặn LP tạo cảm giác chính xác giả.** `flips.py:6–18,32–37` dùng lưới \(21\times21\), ép xác suất ô bằng đúng phân phối fitted từ EM. Kết quả:

| Chặn fitted | Gemini | MiniMax |
|---|---:|---:|
| \(\delta_0\) | [22,9%; 29,1%] | [7,2%; 9,7%] |
| \(\delta_{0.1}\) | [7,9%; 13,2%] | [2,4%; 3,3%] |

Các khoảng này loại 0, trong khi LR chưa bác bỏ giả thuyết không task nào bị hại. Hai kết quả không mâu thuẫn toán học vì LP bỏ qua bất định lấy mẫu. Diễn giải chúng thành bằng chứng có tác hại sẽ sai.

Các vấn đề khác:

- **LR chưa được hiệu chuẩn.** Chỉ 200 bootstrap, EM dữ liệu thật chạy 1.500 bước nhưng bootstrap chạy 300 bước. Sai số Monte Carlo của p khoảng 0,035. Chưa kiểm tra coverage dưới null hỗn hợp nằm trên biên (`flips.py:32–36`).
- **Selection bias.** Dữ liệu loại 12 timeout, còn 36 lượt lỗi hạ tầng và 8 lượt cần review (`sbdata/summary.md:9–11,39–43`). Loại toàn bộ task có cờ lỗi/review, tôi thu được hiệu A/A lần lượt +0,0128 trên 78 task và −0,0481 trên 60 task. Dấu ổn định trong kiểm tra này, cơ chế thiếu dữ liệu vẫn chưa rõ.
- **Sai quần thể suy luận.** Bootstrap theo task giả định khả năng lấy mẫu task phù hợp. Hai model trên một benchmark chưa đủ cho phát biểu “phần lớn cấu hình đã công bố”.
- **Không tái lập flip chưa chứng minh không có hại.** Ngay cả task thực sự giảm từ 0,5 xuống 0,4 cũng chỉ lặp regression với xác suất 0,3.
- **Đối chứng yếu.** ASSAY dùng pooling trên tám task lân cận. Regression Tax có kiểm tra trajectory. Chưa xác minh được công trình nào thực sự triển khai quy tắc che skill chỉ bằng một flip như D1 giả định.

## 5. Chấm điểm

Thang 5 là tốt nhất cho sáu tiêu chí đầu và reproducibility. Với cost và hai risk, 5 nghĩa là tốn kém hoặc rủi ro cao.

| Tiêu chí | /5 | Bằng chứng |
|---|---:|---|
| Originality | 2 | Zhang đã định nghĩa estimand, Kline & Walters đã có phương pháp LP tương ứng. |
| Scientific significance | 4 | Phân biệt suy giảm thật với nhiễu có thể thay đổi quyết định triển khai skill. |
| Technical depth | 3 | Suy luận moment hữu hạn có chiều sâu, nhưng thuật toán hiện tại chủ yếu áp dụng phương pháp cũ. |
| Soundness | 2 | Chưa có chặn với coverage hợp lệ và giả thuyết A/A không trả lời trực tiếp tỷ lệ bị hại. |
| Generalizability | 2 | Chỉ hai cấu hình đủ dữ liệu trên cùng SkillsBench. |
| Experimental feasibility | 4 | Có thể kiểm toán và mô phỏng bằng CPU, trở ngại là tìm dữ liệu nhiều lượt. |
| Reproducibility | 4 | Tái lập được toàn bộ số thăm dò từ CSV và script hiện có. |
| Computational cost | 2 | Phân tích hiện tại rất nhẹ, chi phí tăng nếu phải tự chạy lại agent. |
| Risk of incremental contribution | 5 | Phần lý thuyết cốt lõi đã có tiền lệ ngoài lĩnh vực. |
| Risk of concurrent work | 4 | Zhang đã công khai xác định khoảng trống này và các nghiên cứu reliable change đang bám sát. |

## 6. Phản biện mạnh nhất

> Bài báo lấy một estimand đã được định nghĩa cho chính LLM skill, áp dụng phương pháp nhận dạng từng phần đã biết trong kinh tế lượng, rồi xác nhận hiện tượng nhiễu Bernoulli có thể dự đoán trước. Bài chưa chứng minh rằng các quyết định thực tế trong những nghiên cứu bị kiểm toán sẽ thay đổi.

Đây là phản biện đủ để reject ở NeurIPS/ICLR nếu đóng góp dừng tại `dirs.md:3–10`.

## 7. Sửa tối thiểu và phép thử bác bỏ rẻ nhất

**Sửa tối thiểu**

1. Công nhận Kline & Walters làm baseline chính. Chuyển trọng tâm novelty sang chặn tổn thất \(H_k\) có bảo đảm thống kê và giá trị quyết định ngoài mẫu.
2. Tối ưu trên miền tin cậy của xác suất các ô, kiểm tra độ nhạy lưới và coverage bằng mô phỏng. Báo cáo cả trường hợp chặn vô dụng.
3. Đăng ký trước ngưỡng \(\epsilon\), danh sách cấu hình, cách xử lý timeout và quy tắc masking lấy từ nghiên cứu thực.
4. Kiểm tra hiệu năng trên lượt giữ riêng và ít nhất một benchmark độc lập.

**Phép thử rẻ nhất:** tạo dữ liệu giả với \(n=3,T=74,86\), dưới ba trường hợp không tác hại, tác hại nhỏ phổ biến và tác hại lớn hiếm gặp. So sánh coverage, độ rộng chặn và khả năng phân biệt \(\delta_{0.1}=0\) với \(\delta_{0.1}\ge20\%\). Chạy hoàn toàn trên CPU.

Nếu sau khi hiệu chỉnh coverage, khoảng thường xuyên chứa cả hai trường hợp và không cải thiện quyết định masking, nên dừng hướng chặn tỷ lệ với dữ liệu ba lượt.

## Phán quyết

**REJECT hiện tại → INVESTIGATE nếu** chứng minh được ít nhất một trong hai kết quả sau:

- Chặn có coverage đúng, đủ hẹp để thay đổi kết luận thực nghiệm và vượt baseline kinh tế lượng hiện hữu.
- Quy tắc lọc skill thực tế gây tổn thất ngoài mẫu có ý nghĩa, tái lập trên nhiều benchmark, và phương pháp sửa khắc phục được tổn thất đó.

Tôi ưu tiên khả năng thứ hai.

*Phạm vi xác minh:* Đã đọc các đoạn liên quan trong tài liệu local, chạy lại script và tính bổ sung từ CSV, tra cứu web tiền lệ kinh tế lượng và reliable change. Chưa xác minh độc lập tính IID của các lượt, tính đầy đủ của dữ liệu gốc, hay sự vắng mặt tuyệt đối của công trình trùng \(H_k\). Các điểm novelty và nguy cơ concurrent là nhận định reviewer.