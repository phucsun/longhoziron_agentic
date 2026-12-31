**Kết luận: REVISE.** Lỗi quan trọng nhất là đối chứng Bayes chưa công bằng. Dữ liệu hiện tại ủng hộ BM25 kèm sổ nguồn trong một phép xếp hạng cụ thể, chưa đủ để kết luận bằng chứng âm hết hạn khi nhu cầu đổi.

## 1. CRITICAL — Đối chứng Bayes và phép đo

- **`carry.py:lui` dùng sai độ nhạy.** `pr0` ước lượng \(P(det\mid bm)\), trong khi cập nhật cần \(P(det\mid y=1,bm)\). Hơn nữa, vòng lặp nhân phạt mọi lượt trước, kể cả khi chunk đã trả thông tin. Không hề kiểm `sil` hay `hist`. Hai bản mang nhãn Bayes thực chất là heuristic.
- **Sổ nguồn có thông tin mà lead không nhận được.** Tôi phát lại 140 câu, tái tạo chính xác `obs_0_140.json`. Trong 745 phản hồi khớp ít nhất một đoạn, **163 phản hồi bị bộ lọc Unknown gốc loại**, 32 phản hồi khớp nhiều đoạn. `cov` còn phụ thuộc `parse_sub`, nên mô tả “thô” chưa chính xác.
- **Không thấy rò trực tiếp nhãn vàng vào điểm BM25 hoặc sổ.** Tuy nhiên, `miss` dùng vàng để chọn vòng đánh giá. Có 551 vòng thực tế, chỉ 333 vòng được đưa vào `CH`.
- **Chọn vòng có thể trúng** không tự động thiên vị một thứ tự đọc nếu tất cả chính sách đều đọc hết khi hụt. Nhưng 98/193 vòng sau bị loại, đúng nơi lịch sử có thể giúp quyết định dừng. Không thể dùng kết quả này để bác bỏ giá trị quyết định của lịch sử.

**Kiểm độc lập:** Tôi cài trong bộ nhớ một bản cập nhật odds bằng tỷ số likelihood của im lặng ở vòng trước, điều kiện theo BM25 cũ và mới, làm trơn Laplace, chia 5 fold theo câu như mã gốc.

| Chính sách | Chunk tới khi trúng |
|---|---:|
| Khởi tạo lại | 105/95 = 1,105 |
| Bản kiểm độc lập | 111/95 = 1,168 |

Bản thử này cũng thua. Đây là Bayes thực nghiệm trên sự kiện trích được, chưa phải mô hình vị trí đầy đủ.

**Sửa tối thiểu:** Khớp riêng prior bằng `y`, độ nhạy bằng `det` trên `y=1`, cập nhật theo quan sát thực sự nhận được. Thêm đối chứng học hệ số chuyển lịch sử ngoài mẫu, cho phép hệ số bằng 0. Báo riêng sổ trước và sau bộ lọc.

## 2. MAJOR — Mục 4 suy diễn nhân quả quá mức

`obs_0_140.txt` cho thấy hạng 1 đạt 87,6% ở vòng đầu và 84,1% ở vòng sau. Hai nhóm khác nhau, truy vấn sau do kết quả trước sinh ra. Có thể do chọn lọc câu khó, phát hiện tên thực thể trung gian, thay đổi độ đặc hiệu truy vấn hoặc nhiễu reader. Nhóm truy vấn gần như cũ chỉ có 19 lượt.

Ngoài ra, 11,6% đo **phản hồi khác Unknown** trong khi độ nhạy đo **trích khớp đoạn vàng**. Hai biến quan sát khác nhau, không dùng trực tiếp làm \(a,f\) của cùng likelihood.

**Sửa:** Đổi “do truy vấn khác đi” thành “có liên hệ với thay đổi truy vấn”. Đổi “hết hạn” thành “chưa thấy lợi ích xếp hạng từ các cách chuyển lịch sử đã thử”. Muốn kết luận nhân quả cần so ghép cùng đoạn, cùng trạng thái, truy vấn cũ và mới, có lượt lặp.

## 3. MAJOR — Greedy đúng số, diễn giải thiếu đối chứng

**Không thấy lỗi trong DP** với mô hình hai vị trí cố định, phát hiện độc lập có điều kiện, không dương giả. Cả năm khoảng số ở mục 5 đều khớp 18 dòng `g0/g3/g8.txt`, kể cả cực trị 15,9. `test_small.py` đạt.

Nhưng bảng bỏ mất `fixre`, chính sách gần đề xuất nhất, thua **0,4–33,2 điểm**.

- Tái hiện tại `g0.txt`, prior nhọn, \(d=0,5,dx=0\): `fixre` thua 16,2 điểm dù hụt trước khi có L1 hoàn toàn không cung cấp thông tin về L2.
- Nguyên nhân là `fixre` còn ép đọc đoạn chưa đọc trước khi đọc lại đoạn xác suất cao, bỏ qua cập nhật âm **ngay trong cùng nhu cầu**. Nó cũng bỏ qua thông tin L2 nếu phát hiện L2 trước.
- `myop` khi `dx=0` hòa mọi hành động trước L1 và luôn chọn chỉ số 0. Mức thua 75,3 phụ thuộc cách phá hòa.

**Sửa:** Thêm vào bảng `fixre` và một bản chỉ xóa likelihood âm trước thời điểm đổi nhu cầu, giữ cập nhật trong nhu cầu mới. Báo thêm phá hòa theo độ phủ. Không có mâu thuẫn logic với mục 4, nhưng kết luận tổng quát ở mục 1 bị suy yếu rõ rệt.

## 4. MAJOR — `prior.py` so sánh chưa đồng nhất

- Hạng 1 dùng trung bình theo câu của `y[0]/len(g)`. Hợp lệ nếu mục tiêu là một đoạn vàng chọn đều trong từng câu.
- Ngoài top-20 dùng `100-hit(20)`, tức trung bình có trọng số theo số đoạn vàng, trong khi softmax lấy trung bình đều theo câu.
- `I=sorted(g)+rest[...]` đưa vàng lên trước. `sorted` ổn định khiến mọi hòa điểm ưu tiên vàng.

**Sửa:** Xáo trộn ứng viên trước khi xếp, dùng cùng đơn vị trung bình cho cả hai cột, ghi rõ mục tiêu xác suất. Kết luận chỉ nên giới hạn ở softmax BM25 nhiệt độ 1 chưa hiệu chuẩn. Chưa đo được hệ quả “sẽ dừng quá sớm”.

## 5. CRITICAL — Tiêu chí xác nhận có thể phán quyết sai

| Tiêu chí | Lỗi và sửa tối thiểu |
|---|---|
| C1 | CI `[-0,04; -0,01]` đồng thời thỏa giữ và đảo. Dùng cùng biên −0,05 cho hai hướng, khóa thứ tự quyết định và xử lý nhiều đối chứng. |
| C2 | Chỉ kiểm luật phạt cực đoan. Đạt cũng không chứng minh mọi mô hình reader hoàn hảo đều có hại. Thu hẹp phát biểu. |
| C3 | Sổ được hưởng phản hồi bị parser loại. Đo thêm sổ đúng theo thông tin lead nhận. |
| C4 | Chỉ dùng điểm ước lượng, không CI, loại vòng đã đủ vàng. Dùng bootstrap ghép theo câu cho cả tỷ lệ chi phí và chênh lệch giữ trúng. |

`confirm.sh` còn thiếu `pipefail`, nên lỗi Python có thể bị `tee` che. `obs_e2.py` giải mã toàn log trước khi cắt. Sửa bằng `islice` ngay trên luồng đọc và kiểm ID, số mẫu, tính đầy đủ trước phán quyết.

**Nên ghi phụ lục sửa tiêu chí trước khi mở tập xác nhận**, giữ nguyên bản khóa cũ để truy vết.

## 6. MAJOR — Đối thủ và đóng góp

Đối chiếu tóm tắt [Gold Panning](https://arxiv.org/abs/2510.09770), [CGDP](https://arxiv.org/abs/2605.07042), [BeliefRAG](https://arxiv.org/abs/2609.39139), [MemReread](https://arxiv.org/abs/2605.10268) cho thấy hướng phân loại nhìn chung hợp lý. Tôi chưa xác minh toàn văn từng mệnh đề phủ định và số liệu đối thủ.

- Quy tắc \(ap/c\) cần nói rõ phạm vi giả định cổ điển. Không suy rộng trực tiếp sang nhiều mắt xích, dương giả và quyền đổi truy vấn.
- **“Phát hiện có đối chứng” đang nói quá.** Chưa có đối chứng tách riêng tác dụng của quên bằng chứng âm.
- Mục 6 ghi \(O(n)\) nhưng xếp hạng đầy đủ thông thường cần \(O(n\log n)\).

**Sửa:** Giữ nhận định chưa đủ mới. Gọi kết quả hiện tại là quan sát thăm dò trên log cố định.

## 7. MAJOR — Kiểm sửa `recov` và `cfgx`

| Hàm | Kết quả |
|---|---|
| `recov.du` | **Còn lỗi.** Xóa một truy vấn Wiki của ID có nhiều truy vấn, giữ lại một truy vấn khác, vẫn qua kiểm. So tập `(id,q,nhom)` kỳ vọng thay vì chỉ tập ID. |
| `recov.xet` | Không thấy lỗi với tiêu chí sửa lượt 38, kể cả cận trên cho nhóm ít và mẫu số ngoài mẫu. |
| `recov.rrf` | Không thấy lỗi. Phá hòa bằng khóa xác định, danh sách rỗng xử lý đúng. |
| `cfgx.kc`, `dao`, `phan` | Đúng quy tắc sửa lượt 38. **MINOR:** `kc` đọc CI đã làm tròn một chữ số, có thể biến cận dương nhỏ thành 0. Dùng số gốc để phán quyết. |

**Test CPU đã chạy:** `test_recov.py`, `test_cfgx.py`, `test_small.py`, `test_bel.py` seed 0 và 1 đều đạt. Hai seed Bayes có sai số lớn nhất lần lượt \(3,1\times10^{-15}\) và \(2,6\times10^{-15}\). Không thấy lỗi công thức posterior một mục tiêu hay phép lấy biên trọng số.

Tôi dùng `FAKE=1`, `python3 -B` và giới hạn luồng E2 ngay ở 140 dòng đầu trong bộ nhớ. Không sửa file, không gọi tác nhân khác, Ollama hay GPU, không tính trên tập xác nhận. Tôi đối chiếu bảng greedy từ file kết quả, chưa chạy lại toàn bộ 450 bài mô phỏng.

**Ưu tiên sửa trước xác nhận:** đối chứng Bayes, định nghĩa sổ nguồn, rồi C1 và C4. Chưa nên quyết định bỏ belief xuyên truy vấn dựa trên tiêu chí hiện tại.