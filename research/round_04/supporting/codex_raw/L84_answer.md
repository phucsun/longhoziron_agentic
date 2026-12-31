## Kết luận chính

Tôi đề xuất chuyển từ **chứng nhận đường chạy của một chương trình** sang **chứng nhận tính bất biến của quyết định trên tập cơ chế tương thích với lịch sử**.

Điểm quan trọng nhất phát hiện được là mệnh đề trong `CRITERIA_EXEC11.md` **sai ngay trong lớp giả thuyết mà nó tuyên bố**, kể cả khi không thiếu nhánh và instrumentation hoàn hảo. Nguyên nhân là lịch sử quan sát các ghi, trong khi chứng chỉ giả định quan sát được kết quả rẽ nhánh.

## 1. Ba mức nhận dạng

Gọi \(V(H)\) là tập cơ chế thuộc lớp \(\mathcal H\) khớp toàn bộ lịch sử \(H\), giả sử tập này khác rỗng. Gọi \(R_q(h)\) là trạng thái cuối khi thực hiện can thiệp \(q\), \(A\) là trạng thái thực tế.

| Mức | Đại lượng phải duy nhất trên \(V(H)\) |
|---|---|
| Toàn cục | Hàm chuyển trạng thái trên toàn miền quan tâm |
| Theo truy vấn | \(R_q(h)\) |
| Theo quyết định | \(D_q(h)=\mathbf1[R_q(h)\ne A]\) |

Toàn cục ⇒ truy vấn ⇒ quyết định. Hai chiều ngược đều sai.

- **Truy vấn đúng, toàn cục chưa biết.** Hai hàm cùng trả 0 tại \(x=0,1\), khác tại \(x=2\). Lịch sử chỉ thấy 0, phản thực hỏi 1.
- **Quyết định đúng, truy vấn chưa biết.** Giá trị hiện tại 0, hai cơ chế dự đoán phản thực 1 và 2. Chắc chắn cần phục hồi nhưng chưa biết phục hồi về đâu.

Hai mức liền nhau tương đương khi phép chiếu xuống mức dưới là đơn ánh trên các khả năng còn lại. Đặc biệt, với một trường Boolean, biết có cần sửa trường đó đủ suy ra giá trị đích. Điều này mất khi xét đồng thời nhiều trường.

**Hệ quả thuật toán.** Với \(n\) trường độc lập, mỗi trường phản thực có thể là 1 hoặc 2, trạng thái hiện tại toàn 0. Có \(2^n\) trạng thái đích, nhưng chỉ cần chứng minh một trường bắt buộc khác 0 để xác nhận cần phục hồi. Ngược lại, chứng nhận giữ nguyên đòi hỏi loại mọi khả năng khác trạng thái hiện tại. Hai quyết định có cấu trúc chứng minh bất đối xứng.

`exec8.py:57–59` hiện đo exact trạng thái cuối. Cần báo riêng độ chính xác quyết định và khả năng xác định bản sửa.

## 2. Phản ví dụ làm hỏng mệnh đề hiện tại

**Phản ví dụ suy luận trực tiếp từ mã**, chỉ có một guard, một quan sát và một truy vấn.

```python
def writer(x, t):
    return x if x > t else 0
```

Cơ chế thật có `t=0`, chương trình suy ra có `t=-2`.

| | Lịch sử | Phản thực |
|---|---:|---:|
| x | 0 | 1 hay −1? Chọn −1 |
| Thật | 0 | 0 |
| Suy ra | 0 | −1 |
| d của chương trình suy ra | 2 | 1 |

Ở dạng này chứng chỉ **có cờ**. Đảo vai trò hai ngưỡng để thấy vấn đề vẫn cần một điểm nằm ngoài khoảng. Phản ví dụ quyết định là trường hợp sau.

```python
def writer(x, t):
    return x * (x - 2) if x > t else 0
```

Thật `t=2`, suy ra `t=-1`. Lịch sử \(x=0\), phản thực \(x=1\).

- Lịch sử cả hai ghi 0, chương trình suy ra ghi nhận \(d=1\) phía cao.
- Phản thực \(d=2\ge1\), `flags` không báo.
- Thật ghi 0, suy ra ghi −1.

Thậm chí thay `x*(x-2)` bằng `x` vẫn giữ nguyên phản ví dụ này. Trạng thái đầu \(x=1\), agent ghi \(x=0\), writer ghi \(y\). Bỏ agent khiến \(x=1\). Nếu cần minh họa quyết định toàn DB, thêm một sự kiện cuối đặt lại \(x=0\).

**Lỗi logic** nằm tại `exec11.py:30–31,39–51`. Dòng 31 chỉ kiểm tra ghi. Dòng 39–51 dùng phía guard của chương trình suy ra như ràng buộc bắt buộc đối với mọi chương trình khớp ghi. Hai nhánh có thể ghi giống nhau trên lịch sử.

### Phạm vi bảo đảm theo loại sai

Các ví dụ dưới dùng \(x_H=0,x_q=1\), trừ khi ghi khác.

| Loại | Giới hạn hoặc phản ví dụ |
|---|---|
| Nhánh đã biết chưa thử | Guard số được instrument sẽ báo khi lần đầu chuyển phía. Không xác minh nội dung nhánh. |
| Điều kiện sai | Thật `x!=0`, suy ra `x<0`, trả 1 nếu đúng. Phản thực vẫn phía cao của `<`, không cờ, sai. |
| Tham số sai | Thật `2*x`, suy ra `3*x`. Không guard, khớp tại 0, sai tại 1. |
| Thiếu nhánh | Ví dụ đề bài, lịch sử 100, phản thực 101. Thật 202, suy ra 111, không cờ. |
| Thiếu biến | Thật `x+z`, suy ra `x`, với \(z_H=0,z_q=1\). |
| Phụ thuộc sai | Thật đọc `x`, suy ra đọc `z`, hai trường bằng nhau trong lịch sử rồi tách khi bỏ agent. |
| Cơ chế ngoài | Thật phụ thuộc một bit ngoại sinh chưa ghi. Hai quy luật phản ứng của bit với can thiệp có thể khớp toàn bộ quan sát nhưng cho kết quả khác. |

Bốn trường hợp cuối có thể không phát sinh bất kỳ log guard nào.

## 3. Kiểm tra cài đặt

**Đã kiểm bằng đọc mã.**

- `high`, dòng 39, đúng quy ước dấu bằng cho bốn toán tử thứ tự. `min/max` xếp hòa về thấp, phù hợp nếu chỉ xét giá trị số và giữ nguyên hai biểu thức. Dịch hằng trong `min/max` có thể đổi chính giá trị trả về dù không đổi phía.
- `zone`, dòng 40–46, và `flags`, dòng 47–52, tính đúng khoảng mở, kể cả thiếu một phía hoặc chưa gặp guard. Chúng chỉ có bảo đảm khi kết quả guard lịch sử thực sự được nhận dạng, biểu thức toán hạng cố định và số học giữ thứ tự chính xác.
- Dòng 7–12 bỏ qua so sánh chuỗi `0<x<10`, `==`, `!=`, membership, `min/max` nhiều đối số hoặc iterable. Ví dụ `0<x<10` và `0<x<5`, lịch sử 1, phản thực 7, không cờ.
- Dòng 17 chỉ log số. Dòng 18 tính háo hức cả sáu phép toán, có thể thay đổi hành vi hoặc gây lỗi. Dòng 33–34,56 chưa bắt buộc hai lần chạy hoàn tất thành công trước khi trả cờ.
- Dòng 31 so sánh ghi sau sắp xếp rồi dùng ghi thật. Nếu cho phép nhiều ghi cùng khóa trong một sự kiện, đảo thứ tự có thể qua kiểm tra nhưng đổi trạng thái.

**Đã đếm lại** `tham_do_B2.txt` có 276 đúng không cờ, 322 đúng có cờ, 102 sai có cờ, 0 sai không cờ. Kết quả thăm dò đáng giữ, nhưng tỷ lệ cờ thừa trên mẫu đúng là 53,8%. Các lần thử dùng lại chương trình và vết, không độc lập. Ngoài ra `exec12.py:77–84` thử D ở chế độ sau đổi, khác thiết kế đổi tại cùng số thứ tự trong tiêu chí.

## 4. Một cơ chế đề xuất

**Giải ràng buộc tìm hai cơ chế bất đồng về quyết định.**

Chọn DSL hữu hạn gồm cây quyết định sâu tối đa \(k\), guard so sánh biểu thức affine trên các trường và input với hệ số nguyên bị chặn, lá là danh sách ghi affine bị chặn độ dài. Cho phép chọn biến, thêm nhánh, thay ngưỡng và tham số. Mỗi writer dùng chung tham số xuyên suốt lịch sử và phản thực.

1. Biên dịch từng sự kiện thật thành ràng buộc \(C_H(\theta)\) buộc **ghi** khớp, để biến chọn nhánh tự do.
2. Biên dịch replay bỏ agent thành quan hệ chuyển trạng thái \(T_q(\theta,S)\).
3. Lấy một nghiệm \(\theta_0\), tính quyết định \(d_0\). Tìm nghiệm của

\[
C_H(\theta)\land T_q(\theta,S)\land[D(S)\ne d_0].
\]

SAT cung cấp phản chứng cụ thể. UNSAT chứng nhận quyết định trong DSL. UNKNOWN phải từ chối. Muốn tìm đích, thay mệnh đề cuối bằng \(S\ne S_0\).

Bất định về nhánh bị ghi đè, biến không ảnh hưởng, hay khác biệt giá trị nhưng cùng quyết định đều tự động được bỏ qua. LLM có thể cung cấp nghiệm đầu tiên để tăng tốc.

Với miền bit hữu hạn, replay và kích thước chương trình bị chặn đa thức, tìm bất đồng thuộc NP. Bài toán chứng nhận tổng quát coNP-khó khi DSL biểu diễn được mạch Boolean qua nhiều sự kiện, bằng cách dùng tham số chưa xác định làm phép gán và chỉ xuất kết quả công thức ở phản thực. Vì vậy cần đo thời gian chứng minh, không kỳ vọng luôn rẻ.

Giới hạn lớn nhất là cơ chế thật phải thuộc DSL và phản thực phải giữ đúng quy luật ngoại sinh đã giả định. Mở rộng DSL có thể khiến phần lớn truy vấn không nhận dạng được. Đó là thông tin khoa học hữu ích.

## 5. Core Methodological Contribution

Kỹ thuật gần nhất về bản chất là **version-space reasoning, symbolic execution và kiểm tra tương đương bằng miter**, gần với certain answers trên dữ liệu bất toàn. Đây là đánh giá khái niệm, chưa xác minh ưu tiên công bố bằng khảo sát tài liệu.

**Ủng hộ novelty.** Chuyển đối tượng chứng minh từ độ phủ của chương trình suy ra sang tính bất biến của hành động dưới can thiệp nhiều bên, với cùng cơ chế ẩn ràng buộc đồng thời hai thế giới. Phản ví dụ trên chỉ ra lý do kiến trúc cho thay đổi này.

**Chống novelty.** Công thức hai nghiệm bất đồng là kỹ thuật chuẩn. Nếu chỉ biên dịch DSL sang SMT, phản biện “tổng hợp chương trình + replay + kiểm chứng chuẩn” vẫn rất mạnh. Hiện chưa có cơ sở tuyên bố đóng góp thuật toán mới đủ thuyết phục.

## 6. Thí nghiệm tiếp theo

Không gọi model. Sinh vét cạn DSL nhỏ với hai writer, hai trường, một guard tùy chọn và lá affine. Liệt kê chính xác \(V(H)\) làm đối chứng đơn giản nhất.

So sánh chứng chỉ hiện tại, đồng thuận các mẫu, kiểm tra bất biến trạng thái và kiểm tra bất biến quyết định. Tách bốn nhóm có kiểm soát gồm nhánh trùng ghi, thiếu nhánh, phụ thuộc tương quan và ghi đè cuối.

Đo chứng nhận sai, tỷ lệ chứng nhận đúng trên các truy vấn thực sự nhận dạng được, chênh lệch giữa nhận dạng quyết định và đích, cùng chi phí giải.

**Tiêu chí tiếp tục nghiên cứu** là quan sát được khoảng cách đáng kể giữa nhận dạng quyết định và trạng thái, rồi khai thác khoảng cách đó để giảm chi phí chứng minh so với giải đầy đủ. Nếu khoảng cách nhỏ, hướng này vẫn cải thiện tính đúng đắn nhưng chưa tạo lợi thế phương pháp đủ mạnh.