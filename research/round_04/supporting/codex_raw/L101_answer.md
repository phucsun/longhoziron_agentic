**Chưa nên khoá EXEC-27.** Có hai lỗi có thể làm hỏng lượt xác nhận, một sai lệch giữa cơ chế mô tả và cơ chế thực thi, cùng một đối chứng quan trọng còn thiếu.

### 1. Lỗi mã, theo mức ảnh hưởng

| Mức | Phát hiện | Sửa tối thiểu |
|---|---|---|
| P0 | `doi.py:111` tính `sai` cho toàn bộ cơ chế bằng `Z0[s,cd,k]`. Chỉ cần thiếu một mẫu PROG là có thể `KeyError` trước khi cơ chế được loại tại `chamdoi.py:10`. Phép tính này còn đọc `rt` dù xác nhận không cần oracle. | Khi `XN`, bỏ hẳn phép tính `sai`, chỉ sinh cho cơ chế đủ ba khoá Z0. |
| P0 | `chamdoi.py:12–15` loại h0 không khớp khỏi IND nhưng vẫn giữ trong DIV/TGT0. Khi ấy `:40–42` còn lấy nhầm đối thủ làm h0 của IND, hoặc kho rỗng. `doi.py:59` cũng tuyên bố h0 luôn khớp. | Khoá trước cách xử lý h0 không khớp. Tôi đề nghị loại đồng bộ và báo số lượng riêng vì tiền đề khoa học yêu cầu h0 khớp. |
| P1 | `doi.py:53,78–79` TGT0 vẫn lọc theo **ghi hoặc cung dòng thay đổi**, chỉ lấy 14 lần gọi và 9 ghi đầu. Trong khi `hoi.py:37–38` dùng mọi đầu vào đổi theo `quyetdinh.py:47–48`. TGT0 vẫn phụ thuộc văn phong h0 và bỏ sót nhánh im lặng. | Dùng cùng tập ứng viên theo đầu vào đổi, hoặc khoá rõ phiên bản giới hạn hiện tại. Nếu sửa, phải coi đây là biến thể mới so với số phát triển 5,4. |
| P1 | `hoi.py:34` lấy khối Python cuối của lượt cuối cho IND3, khác đường lấy mã của k=1,2. Có nguy cơ lấy sai mã hoặc lỗi chỉ mục. `doi.py:89–97` cũng chấp nhận thiếu khối, kể cả 0 chương trình. | Lưu mã thực sự được kiểm tra của IND3, xác nhận replay trùng `r`. Phân biệt thiếu phản hồi với chương trình sinh ra nhưng không hợp lệ. |
| P1 | `chamdoi.py:5,8–10`, `doi.py:112` cho phép `TG`, `CD` ghi đè khi xác nhận. `IND` được sinh nhưng chấm yêu cầu `IND3`. Mặc định xác nhận còn in TGT0 dưới hai tên. | Cố định `sau`, `IND3,DIV,TGT0` khi `XN`, kiểm tra tên đầu vào, bỏ dòng trùng. |

Khoá Z0 `(seed,cd,k)` tại `doi.py:15` và thứ tự truy cập ở `chamdoi.py:10–12` là đúng. Cách tính kỳ vọng khi hoà ở `hoi.py:60–68` và dùng chung hoán vị ở `:40–42` cũng đúng.

### 2. Tiêu chí cần khoá rõ

- **H1 và điều kiện đủ dữ liệu** (`CRITERIA_EXEC27.md:13,27`). Đếm 20 ô sai và 8 cơ chế **trên tập ô h0 thực sự sửa**. Phát triển có 37 ô sai toàn trạng thái nhưng chỉ 25 ô sai thuộc tập H1 (`chamdoi_q.txt:14–18`).
- **H2** (`hoi.py:16–25,42,52`). Đây là chọn trước tập sự kiện rồi thay bằng luật thật khi replay theo thời gian. Không phải hỏi tuần tự thích nghi. Khoá công thức gỡ bằng tổng hư hại toàn tập, trung bình đều ba ngân sách, bootstrap theo cơ chế. Quy định trường hợp mẫu bootstrap có mẫu số bằng 0.
- **H3** (`CRITERIA_EXEC27.md:21`). Hiện chỉ kiểm phát hiện. Muốn quy lợi ích sửa cho cơ chế có đích, cần thêm H2 đối với DIV. Mã đã có cặp này ở `hoi.py:46`.
- **H4–H6**. Khoá chiều hiệu và điều kiện đạt cho từng đối thủ, dùng cận chưa làm tròn. H5 hiện phá hoà ưu tiên h0 (`chamdoi.py:32`), cần ghi rõ. H6 hiện chỉ in token ra (`:26–35`). Hai cách tính AURC khác nhau (`chamdoi.py:58–66`, `hoi.py:69`), nên dùng bản đầy đủ theo từng ô.
- Không nên khẳng định dao động 4,4/5,4/9,2 là nhiễu lấy mẫu (`CRITERIA_EXEC27.md:6`). Ba biến thể khác cơ chế cung cấp thông tin, chưa có lặp độc lập để tách phương sai.

### 3. H1/H2 có thể đạt vì lý do tầm thường

**Nguy cơ lớn nhất là TGT0 tạo nhiều bất đồng hơn, chưa chắc định vị tốt hơn.**

Ở tập phát triển, nhóm nhất trí đầu tiên chiếm 95% với IND, 89% với DIV, 76% với TGT0 (`chamdoi_q.txt:19–21`). Vì cả ba đều vượt 75%, H1 thực chất chỉ đo tỷ lệ sai trong nhóm nhất trí. Đó cũng là lý do kết quả 50% và 75% giống nhau (`hoi_q.txt:27,35`).

TGT0 báo oan cả 4/4 cơ chế đúng, nghi oan 31 ô, chỉ cung cấp giá trị đúng cho 4/37 ô sai (`chamdoi_q.txt:16`).

**Ba đối chứng rẻ, không cần gọi model:**

1. Hoán vị điểm bất đồng trong từng cơ chế, phân tầng theo bên ghi và loại trường nếu đủ mẫu. Giữ nguyên số báo động và phân bố điểm. Tính lại H1/H2 để kiểm giá trị định vị.
2. Dùng tín hiệu trực tiếp từ danh sách TGT0 đã thấy, ưu tiên lần gọi có ghi thay đổi, rồi số ô ghi thay đổi. Chiếu xuống ô để chấm H1. Kiểm tra liệu chính danh sách đầu vào đã giải thích lợi ích.
3. Chấm riêng bất đồng nhị phân và tỷ lệ phiếu, đồng thời báo H1 tại cùng số ô bị loại trong từng cơ chế. Tách khả năng tìm vùng nghi vấn khỏi khả năng xếp hạng bên trong vùng đó.

H2 cũng có dấu hiệu cần thận trọng. TGT0 đạt 87,1%, DIV 87,0%, chứng thực 88,6% (`hoi_q.txt:16–24`). Kết quả có ý nghĩa của bản cũ `hoi.txt:61` thuộc **TGT**, không chuyển được sang TGT0.

### Core Methodological Contribution

**Nếu trượt, tôi đề nghị giữ sinh đối thủ và thay cơ chế chọn câu hỏi bằng giá trị giảm tổn thất phản thực toàn cục.**

Hiện `hoi.py:35–39` ưu tiên bất đồng ghi cục bộ. Một bất đồng có thể bị ghi đè ngay sau đó, trong khi bất đồng nhỏ khác lan truyền qua nhiều sự kiện.

Với mỗi giả thuyết \(h\), gọi \(R_h\) là trạng thái cuối của nó, \(R_{0\leftarrow h,i}\) là kết quả replay h0 khi thay lần gọi \(i\) bằng ghi của \(h\) trên cùng đầu vào. Xếp hạng theo

\[
V(i)=\mathbb E_h\left[
d(R_0,R_h)-d(R_{0\leftarrow h,i},R_h)
\right].
\]

Sau mỗi câu trả lời, cập nhật tập giả thuyết và tính lại giá trị trên trạng thái mới.

Dự đoán có thể bác bỏ là với **cùng kho đối thủ và ngân sách**, cơ chế này phải vượt bất đồng cục bộ, đặc biệt ở ca có ghi đè hoặc lan truyền dài. Nếu kho giả thuyết cùng bỏ sót cơ chế thật, nó vẫn có thể thất bại. Khi đó cần sửa khâu sinh.

Đây là đề xuất kiến trúc chưa kiểm chứng. Tôi chỉ đọc các tệp được giao, không sửa file, chạy xác nhận hay gọi model.