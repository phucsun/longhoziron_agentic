# Đánh giá độc lập L99 — EXEC-27

**Kết luận chính:** Tôi đề nghị thay tiêu chí chọn đối thủ đơn giản nhất bằng tìm kiếm phản ví dụ trong một họ cơ chế có ràng buộc cấu trúc. Mục tiêu là xác định quyết định phục hồi nào thực sự được bằng chứng bảo vệ. EXEC-27 chưa nên khoá.

## 1. Current method and remaining limitations

Tôi đã đọc mục 19–20, METHOD.md, các mã chẩn đoán và tái tính trực tiếp từ `it_ct_dev.jsonl`, không gọi model.

`phanra.py` xác nhận ở chế độ `ca`, 7/12 ca có cả ba bản đúng, 5/12 không bản nào đúng. Tuy nhiên, **không có bản đúng toàn trạng thái vẫn có thể có đáp án đúng từng ô**. Hai trong năm ca sai có bất đồng giữa các bản.

Ở `sau`, 1301 chỉ có hai bản khớp. Kết luận “mọi bản đúng” chỉ áp dụng sau lọc. Ngoài ra, `not any(e)` sẽ coi tập rỗng là đúng toàn bộ, dù lỗi này chưa xảy ra ở đây.

## 2. Root-cause analysis

Tôi chạy lại phép liệt kê oracle của `phantach.py`, đối chiếu từng giá trị sai.

| Seed (`ca`) | Lượt ô sai | Oracle loại | Ô sai có đáp án duy nhất trong oracle |
|---|---:|---:|---:|
| 1302 | 17 | 17 | 11 |
| 1306 | 3 | 0 | 0 |
| 1307 | 6 | 6 | 6 |
| 1309 | 13 | 13 | 13 |
| 1310 | 3 | 0 | 0 |
| **Tổng** | **42** | **36** | **30** |

Ba phân biệt quan trọng.

- **36/42** là giá trị sai nằm ngoài tập dự đoán của họ đặc quyền. Chỉ **30/42** có giá trị đúng được xác định duy nhất trong họ ấy.
- 42 là lượt ô theo chương trình, chỉ có **20 cặp (seed, ô)** khác nhau. Không coi chúng là 42 quan sát độc lập.
- `hotro.py` lấy nhánh ít xuất hiện nhất của cả hàm rồi cộng mức giảm Hamming khi thay hàm. Nó chưa xác định nhánh gây ra từng lỗi. Hai can thiệp có thể cùng sửa một ô hoặc che lỗi nhau. Ở `sau`, tổng quy thuộc là 108 trong khi có 111 lượt sai. Ở `ca`, tổng bằng 42 chưa chứng minh phân hoạch đúng.

**Phản ví dụ 1302.** Luật thật tạo `P38-I5`, nhập 22 và cập nhật tồn kho. Các bản sinh nhập 13, đặt ID khác, bỏ cập nhật kho, đôi khi thêm `status`. Một nhánh chưa thấy dẫn đến nhiều sai khác về cả giao thức ghi. Oracle biết trước giao thức nên loại được chúng dù chưa xác định duy nhất lượng nhập.

Do đó, 32/42 là mức hỗ trợ thấp **theo phép quy thuộc hiện tại**. Nó tương thích với 36/42. Kiến thức cấu trúc của oracle bù cho thiếu quan sát. Chưa có bằng chứng rằng thuật toán không biết họ luật có thể tự khôi phục 36 ô ấy.

## 3. Proposed architectural improvement

Tôi đề xuất v5 biểu diễn mỗi bên ghi bằng một **họ chuyển trạng thái có kiểu**, dùng chung qua mọi lần gọi. Chương trình ban đầu cung cấp giả thuyết về cấu trúc. Máy tìm các biến thể cấu trúc và tham số còn tương thích với D, tập trung vào những biến thể thay đổi kết quả phục hồi cuối.

Tiêu chí đối thủ hợp lý gồm:

- Tuân thủ giao diện và bất biến được cung cấp độc lập.
- Dùng cùng luật cho các thực thể cùng kiểu, bất biến khi đổi tên định danh tương ứng, kể cả ánh xạ ID đầu ra.
- Điều kiện chỉ đọc thuộc tính hợp lệ, không tra cứu số thứ tự vết hoặc bảng ngoại lệ theo ID.
- Sinh đồng thời toàn bộ giao dịch ghi và khớp mọi quan sát.

Kiểm bằng ngữ pháp hữu hạn, kiểm kiểu, ràng buộc ký hiệu và replay.

**Phản ví dụ:** `stock == 37` vẫn có thể mã hoá ngoại lệ tình cờ. Ngược lại, hợp đồng riêng cho một khách hàng có thể thực sự phụ thuộc ID. Tiêu chí này là giả định quy nạp có thể bác bỏ. Không có phép kiểm thuần cú pháp nào bảo đảm tính hợp lý phổ quát.

## 4. Why the improvement should work

Ba mẫu cùng sai có thể cùng bỏ sót một thao tác, chẳng hạn cập nhật kho. Lấy mẫu thêm vẫn chịu thiên lệch ấy. Tìm kiếm có đích thay đổi câu hỏi thành liệu có thể giữ nguyên toàn bộ bằng chứng trong khi thay đổi hậu quả cuối.

Ở 1307, cả ba dự đoán nhập 48 thay vì 42. Họ oracle chỉ có một trạng thái cuối. Đây là ca kiểm tra tốt cho khả năng phát hiện giả định sai về cấu trúc.

## 5. Mathematical formulation and algorithm

Đặt \(V=\{h\in H:h\models D\}\), \(A_k=\{R_h(0)_k:h\in V\}\).

| Mức | Điều kiện | Kết luận hợp lệ |
|---|---|---|
| Đồng thuận chứng minh | \(V\ne\varnothing,\ |A_k|=1\), kiểm đầy đủ | Xác định trong \(H\), đúng nếu \(h^*\in H\) |
| Đồng thuận quan sát | Mẫu hợp lệ \(S\ne\varnothing\) cho cùng giá trị | Các mẫu đã xét đồng ý |
| Tìm kiếm thất bại | Hết ngân sách, timeout hoặc chưa có nghiệm | Chưa kết luận được |

Tìm được hai nhân chứng khác nhau chứng minh mơ hồ trong \(H\). Chứng minh \(V=\varnothing\) cho biết họ không giải thích được D.

**Thuật toán v5 đề xuất**

1. Sinh \(h_0\), dùng mâu thuẫn replay để sửa.
2. Sinh các biến thể về điều kiện, phép tính và tập ghi bằng ngữ pháp đã khoá.
3. Với mỗi quyết định, giải
\[
h\models D\ \land\ R_h(0)_k\ne R_{h_0}(0)_k.
\]
4. Replay toàn vết để xác nhận nhân chứng, tận dụng một nhân chứng cho mọi ô nó phân biệt.
5. Chỉ cam kết giao dịch có giá trị xác định, kiểm bất biến và khả năng thực hiện chung. Phần chưa xác định giữ nguyên, ghi rõ trạng thái phục hồi một phần. Nếu cần trạng thái cuối hoàn chỉnh có nhân chứng, từ chối khi chưa xác định đủ.
6. Với bất đồng, xuất quan sát phân biệt hai cơ chế để yêu cầu thêm bằng chứng nếu môi trường cho phép.

## 6. Experimental evidence

**Tách sinh khỏi chọn** bằng thiết kế hai nhân tố, đóng băng kho trước khi chấm.

- **Sinh:** đo tỷ lệ kho chứa \(R^*\), chứa giá trị đúng từng ô, chứa đối thủ hợp lệ khi đồng thuận ban đầu sai.
- **Chọn:** trên cùng kho, đo khoảng cách giữa bộ chọn và nghiệm tốt nhất trong kho theo Hamming, kể cả khi kho không chứa nghiệm hoàn hảo.
- **Can thiệp:** bổ sung chương trình thật vào kho chỉ để chẩn đoán, đo phần lỗi còn lại. Bổ sung cả chương trình sai khớp D vào kho vốn đúng để đo phủ quyết giả.

Tách thêm lỗi biểu diễn bằng kiểm tra \(h^*\) có biểu diễn được trong ngữ pháp hay không.

## 7. Comparison with previous versions

So sánh tìm đối thủ cuối, đối thủ trung gian, mẫu độc lập, tự soát lặp và nhắc đa dạng. Áp dụng đa số, nhất trí và bộ chọn v5 trên các kho tương thích.

Cùng model, thông tin, tổng token vào/ra kể cả sửa lỗi, giới hạn tính toán máy và số lần replay. Báo riêng chi phí thực tế. Không cho riêng v5 biết từ vựng oracle.

Đo rủi ro trên ô cam kết theo độ phủ, hư hại gỡ ròng \(1-H(\hat R,R^*)/H(s_{\rm cur},R^*)\), ô đúng bị phá, vi phạm bất biến và tỷ lệ phục hồi toàn trạng thái. So sánh ghép cặp theo seed, phân tầng hỗ trợ và tính xác định oracle.

## 8. What has been retained, modified and removed

**Sửa đề xuất độ dài L98.** Dùng độ dài để sắp thứ tự tìm kiếm. Bỏ quyền quyết định chân lý.

`phanra.py` cho 15/15 bản sai dài hơn luật thật theo AST nhưng chỉ 2/15 theo số nhánh. So với bản LLM đúng có lịch sử, `ca` thiếu đối chứng cho 12/15 bản sai.

AST không tính đủ giá hằng, nén nhạy văn phong, `L_nhanh` bỏ nhiều dạng điều kiện. Một primitive `clamp` có thể đảo thứ tự độ dài so với viết điều kiện tường minh.

Nếu luật thật có phí hiếm chưa xuất hiện, luật bỏ phí ngắn hơn và khớp D. Chọn ngắn nhất lặp lại thất bại EXEC-17. Kiểm độ nhạy bằng nhiều mã hoá khoá trước và đo tỷ lệ đảo quyết định.

## 9. Remaining scientific challenges

Họ quá hẹp tạo chứng minh sai khi áp dụng ra thế giới thật. Họ quá rộng gây từ chối hàng loạt. Đây là giới hạn khoa học chính, đặc biệt khi giao thức ghi cũng chưa biết.

## 10. Next concrete method-development iteration

Trên dev, can thiệp riêng giao thức ghi và công thức số ở 1302, 1307, 1309. Sau đó khoá thiết kế trước 12 cơ chế mới.

**Bác bỏ lợi ích v5** nếu cùng ngân sách và độ phủ mà lỗi im lặng không giảm trước đối chứng mạnh nhất, phục hồi ròng không cải thiện, hoặc lợi ích biến mất khi bỏ từ vựng đặc quyền. Nếu chỉ giảm lỗi nhờ từ chối thêm, giả thuyết cũng không đạt.

## Core Methodological Contribution

Điều đã học là khả năng loại một dự đoán sai và khả năng xác định đáp án đúng là hai đại lượng khác nhau. Cơ chế đề xuất chuyển từ xếp hạng chương trình sang kiểm tra sự tồn tại của phản ví dụ đối với hậu quả phục hồi cuối, giữ phụ thuộc toàn vết. **Chưa xác nhận đóng góp mới hoặc hiệu quả thực nghiệm.**