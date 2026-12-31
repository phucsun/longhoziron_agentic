# L97 — Kiểm chứng GHÉP và phát triển cơ chế phục hồi

**Kết luận:** Lõi suy luận ký hiệu có cơ sở tốt. Tôi tìm thấy lỗi ở phép phân rã quan sát, giới hạn duyệt nhánh và giao thức nối tiếp. Hướng phát triển quan trọng nhất là giữ được suy luận phản thực khi thư viện sai cục bộ, đồng thời kiểm tra sự nhất trí ngoài phạm vi dữ liệu đã quan sát.

## 1. Phương pháp hiện tại và giới hạn

GHÉP thay tập chương trình lấy mẫu bằng không gian chương trình hữu hạn, điều kiện hóa theo nhật ký rồi truyền toàn bộ tập nghiệm qua replay phản thực.

Tôi kiểm lại `kq_dev.jsonl` bằng Python:

| Đại lượng | Kết quả |
|---|---:|
| Tổng số vết | 240 |
| Có nghiệm và replay | 106 |
| Chứa trạng thái thật | 105 |
| Chỉ một trạng thái | 86 |
| Một trạng thái nhưng sai | 1 |
| Rỗng đúng một bên ghi | 91 |
| Rỗng hai bên | 37 |
| Rỗng cả ba | 6 |

Ca nhất trí sai là `(1305,14)`, còn sai 3 ô sau 25 chỉnh sửa. Không thấy `tran`, `loi`, `thua` trong 240 bản ghi. Chưa thể quy toàn bộ 134 ca rỗng cho thiếu dạng luật chỉ từ các trường này.

## 2. Phân tích nguyên nhân gốc và kiểm mã

### A. Lỗi đã tái hiện

**① Phân rã theo đơn vị không bảo toàn tập nghiệm — `may.py:99–103`.**

Cho hai đơn vị `x=0,1`, miền `h.a={0,1}`. Luật ghi cùng ô `c=1` khi `x==h.a`. Nhật ký ghi `c=1` đúng một lần.

Cả hai tham số đều đúng ở cấp sự kiện. `quan_sat` lại yêu cầu từng đơn vị ghi ô đó, khiến `khop` trả `[]`.

Đảo lại, hai đơn vị `[0,0]` ghi trùng, nhật ký ghi một lần, máy vẫn nhận `a=0`.

**Sửa:** chỉ tách khi footprint rời nhau. Với các đơn vị giao nhau, nối đầu ra dưới cùng hộp tham số rồi so đa tập ghi cấp sự kiện.

**② `foot` cắt mất nghiệm — `may.py:85–92`.**

Dùng `a=range(603)`, luật trả `[['t',str(h.a),'f',1]]`. Tôi thu được 602 ô, thiếu ID `'1'`. Nhật ký chứa ô này sẽ bị kết luận không có luật ghi được.

Sửa bằng cách trả trạng thái chưa duyệt hết và chuyển sang kiểm cấp sự kiện. Không dùng footprint thiếu làm chứng cứ bất khả thi.

**③ So khớp ghi yếu hơn đối thủ — `may.py:81,99,112–115`; `exec8.py:108`.**

Tôi thử hai ghi cùng ô với giá trị `0,True`, ID số `1`, trong khi nhật ký yêu cầu một ghi giá trị `1`, ID chuỗi `'1'`. GHÉP chấp nhận. Nguyên nhân gồm ghi đè trong dict, ép ID thành chuỗi và `True==1`.

Sửa bằng chuẩn hóa kiểu thống nhất hai phía và so đa tập bảo toàn số lần ghi.

**④ Nhiễm giữa nhánh — `may.py:59`.**

`n<0` luôn sai. Luật tăng `x['a']` rồi đọc `int(h.a)` cho hai nhánh kết quả lần lượt `1,2`, dù cùng đầu vào ban đầu bằng 0. Sao chép `x` mỗi lần chạy hoặc cưỡng chế hàm thuần.

### Lỗi xác định bằng đọc mã

- `noi.py:38–44`: khi ứng viên bị bác, `cu` vẫn là mã mới nhưng phản hồi vòng sau thuộc mã tốt nhất cũ. Đồng bộ mã với phản hồi.
- `noi.py:43`: đối thủ lỗi `(-1,-1)` không thể được thay bằng `(0,0)` vì `0<-2` sai. Xếp lỗi thực thi sau mọi kết quả hợp lệ.
- `noi.py:32–44`: có ba tập nghiệm vẫn báo hoàn tất dù replay tràn hoặc lỗi. Kiểm thêm sự tồn tại của `R`.
- `noi.py:55–59`: chỉ một dòng đã ghi khiến cả seed bị bỏ qua khi chạy lại. Khôi phục theo `(seed,v)` và mã được giữ gần nhất.
- `goi.py:33`, `cham.py:25`, `exec11.py:53`: GHÉP giữ mã tốt nhất, đối thủ lấy vòng cuối. Cần lưu mã tốt nhất đối xứng. Cả 36 chương trình dev đều có `bad` cuối bằng 0, chưa thấy tác hại này trên dev.

### Phần kiểm thấy đúng

Chạy `python3 -B vetcan.py` cho **180 phép thử, 144 có nghiệm, 0 lệch**. Bao gồm `max/min`, nhiều lỗ, phép toán, so sánh và phân hoạch đầu ra trong `after`.

- `merge:64–80` bảo toàn hợp hộp vì chỉ hợp nhất một tọa độ khi mọi tọa độ khác giống nhau.
- `memo:165–170` giữ tham chiếu mạnh tới `B`, tránh tái sử dụng `id`. Thử ba sự kiện cùng tham số cho đúng hai thế giới, mỗi thế giới 0,5.
- `nhieu` dùng lại giao lịch sử đúng với luật thuần và cùng miền, khi không chạm giới hạn.
- `cham.py:14–18` tính đúng MBR Hamming trên tập trạng thái khả thi.

## 3. Prompt và tính công bằng

**B.** Không thấy truyền `rt` hay mã luật thật vào prompt hoặc replay. `exec8.py:75–79` cung cấp chung trạng thái đầu, nhật ký và trạng thái hiện tại.

Tuy nhiên, `goi.py:11–14` gợi ý phân rã theo hàng, công tắc, thứ tự phép tính, khoảng hằng số và `max/min`. Những gợi ý này phù hợp đáng kể với `exec15.py:6–24`. Chưa có bằng chứng sao chép luật cụ thể.

Nên thêm đối thủ chương trình hoàn chỉnh nhận cùng gợi ý cấu trúc, cùng ngân sách token. Đồng thời báo riêng bỏ phiếu trạng thái và bỏ phiếu biên. `cham.py:43` hiện chọn chương trình đầu khi mọi trạng thái khác nhau.

## 4. Cải tiến kiến trúc thứ nhất — phục hồi khi tập rỗng

**Đề xuất chưa kiểm chứng:** suy luận trên các tập sửa lỗi tối thiểu của ràng buộc quan sát.

## 5. Cơ sở toán học và thuật toán

Với mỗi quyết định quan sát \(i\), đặt \(C_i(h)\) là điều kiện khớp. Tìm

\[
\mathcal D^*=\arg\min_D |D|
\quad\text{s.t.}\quad
\exists h:\bigwedge_{i\notin D}C_i(h).
\]

Dùng lõi xung đột để sinh các tập đánh trúng tối thiểu. Với mỗi \(D\), giữ toàn bộ nghiệm tương ứng. Biểu diễn quyết định bị loại bằng một hàm chưa biết dùng chung, thỏa các cặp đầu vào–đầu ra quan sát được. Replay ký hiệu, chỉ sửa ô có cùng giá trị qua mọi hoàn tất hợp lệ.

## 6. Vì sao có thể hiệu quả

Bất định được truyền theo phụ thuộc thực tế. Cùng đầu vào phải cho cùng đầu ra, phép ghi đè có thể xóa bất định, các ô độc lập vẫn phục hồi được.

**Phản ví dụ:** luật thiếu là điều kiện áp dụng toàn cục nhưng chỉ lộ một lần. Chẩn đoán tối thiểu có thể cô lập nhầm lần đó. Chứng nhận chỉ đúng dưới giả định lỗi cục bộ và phạm vi ghi đầy đủ.

## 7. Cải tiến thứ hai — phát hiện nhất trí sai

**Đề xuất chưa kiểm chứng:** tìm chương trình phản chứng có độ phức tạp bổ sung nhỏ nhất.

Với kết quả nhất trí \(y_c\), mở rộng sketch bằng một ngữ pháp cố định trước thực nghiệm:

\[
d_c=\min_{h'\models L,\ R_{h'}(0)_c\ne y_c}
\Delta_{\mathrm{AST}}(h',\mathcal H).
\]

Nếu tồn tại phản chứng đơn giản, đánh dấu ô phụ thuộc vào giả định cấu trúc chưa được dữ liệu xác nhận. Dùng cùng tham số suốt replay.

**Phản ví dụ:** hai luật khớp mọi quan sát nhưng khác trên đầu vào phản thực. Không thể xác định luật thật từ nhật ký. Cơ chế chỉ phát hiện tính không định danh tương đối với ngữ pháp mở rộng.

## 8. So sánh và phần giữ lại

Giữ sketch, giao hộp, replay nhất quán và MBR. Thay điều kiện `all(V.values())` bằng suy luận có chẩn đoán. Thay nhất trí nội bộ bằng kiểm tra phản chứng cấu trúc. Không khôi phục ngoại lệ tùy ý từng trường của EXEC-26.

## 9. Core Methodological Contribution

Công trình gần theo từng trục:

- [Combinatorial Sketching for Finite Programs](https://people.csail.mit.edu/asolar/papers/asplos06-final.pdf) đã có sketch và CEGIS.
- [Programming by Demonstration Using Version Space Algebra](https://research.ibm.com/publications/programming-by-demonstration-using-version-space-algebra) đã có biểu diễn tập chương trình nhất quán.
- [Hypothesis Search](https://arxiv.org/abs/2309.05660) đã có LLM đề xuất giả thuyết và hiện thực hóa bằng Python.
- [Lake et al.](https://pubmed.ncbi.nlm.nih.gov/26659050/) đã có suy luận xác suất trên chương trình.
- [Oberst & Sontag](https://proceedings.mlr.press/v97/oberst19a.html) đã có mô phỏng phản thực dưới bất định nhân quả.

Ứng viên đóng góp là **truyền tập cơ chế nhất quán qua quỹ đạo phục hồi dài, kể cả khi lớp mô hình sai cục bộ, rồi kiểm tra khả năng định danh của quyết định sửa**. Chưa xác lập tính mới toàn cơ chế. Khối lượng hộp hiện tại tương ứng prior đều trên tham số, chưa chứng minh hiệu chuẩn Bayesian.

## 10. Vòng thực nghiệm tiếp theo

Khóa trước hai phép thử không gọi LLM:

1. Trên 91 ca rỗng một bên, so chẩn đoán tối thiểu với giữ nguyên và loại toàn bên ghi. Bác bỏ lợi ích nếu không tăng phục hồi hoặc tăng số ô phá so với đối chứng an toàn.
2. Trên 86 ca nhất trí, kiểm tra phản chứng có phát hiện `(1305,14)` hay không, đồng thời đo số ca đúng bị cảnh báo. Sau đó chủ động xóa một dạng luật khỏi thư viện để tạo thêm ca nhất trí sai có kiểm soát.

Dev chỉ dùng phát triển. Cần seed mới để xác nhận. Tôi chưa sửa file, gọi model hay chạy lại thí nghiệm LLM.