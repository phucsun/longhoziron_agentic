## A. Đọc tay 50 câu

Tôi đọc trực tiếp `parser_pilot/e2s.jsonl`, đối chiếu `q`, `gold`, `A.pred` và các đoạn nguồn `gp`. Đánh giá theo nội dung câu trả lời chính. Địa danh chỉ đúng cấp quốc gia trong khi nguồn có thành phố cụ thể được tính S.

| Nhóm | Số câu | Tỷ lệ |
|---|---:|---:|
| C — Đúng nội dung | 25 | 50% |
| S — Sai thật | 12 | 24% |
| M — Mơ hồ hoặc nhãn có vấn đề | 13 | 26% |
| **Tổng** | **50** | **100%** |

**C (25)**

- `hqa-` 4, 7, 18, 19, 25, 47, 62, 64, 74, 82, 83, 97, 109, 123, 137, 153, 168, 173, 183, 185, 190.
- `2wiki-` 10748, 1269, 11395, 6455.

**S (12)**

- `hqa-` 125, 134, 160, 192.
- `2wiki-` 8486, 7305, 4050, 4543, 4681, 320, 7999, 823.

**M (13)**

- `hqa-` 32, 54, 70, 77, 92, 103, 129, 143, 164, 178, 181.
- `2wiki-` 9157, 10195.

Một số quyết định đáng kiểm tra lại:

- `hqa-77` — Nguồn mô tả quan hệ với Ais, đúng như B1. Nhãn Apalachees đáng ngờ.
- `hqa-164` — Sean Yseult là người chơi bass, Chris Lee là chồng. Nhãn đảo vai.
- `hqa-129` — Câu hỏi ghi 2012, đoạn vàng ghi 2013.
- `hqa-54` — Hỏi cả album nhưng nhãn lấy danh sách tác giả một bài.
- `2wiki-10195` — Nguồn gọi người cha là Welsh, nhãn England.
- `hqa-103` — Atlanta và địa chỉ đường phố khác độ chi tiết, câu hỏi không quy định cấp địa lý.

**Hệ quả:** chỉ 12/50 là lỗi nội dung rõ ràng theo cách đọc này. Không nên dùng cả 50 làm quỹ lỗi có thể cứu bằng truy hồi.

## B. Kiểm quy tắc phân lỗi

**`strong/premise.py`, dòng 12–20**

- `hit` chỉ cần trùng tối đa hai token, không kiểm tra danh tính. `2wiki-823` có cầu vàng Anthony Brabazon, 8th Earl of Meath nhưng truy vấn sau dùng Edward Brabazon, 7th Earl of Meath. Các token chung đủ khiến luật nhận nhầm cầu đúng.
- `saw` xét mọi đáp án con, kể cả câu dài chứa nhiều thực thể. `used` xét mọi truy vấn sau. Cả hai đều thiếu kiểm tra quan hệ nhân quả.
- Nhãn “KHÔNG BAO GIỜ thấy” quá mạnh vì bỏ qua `evidence`, bí danh và tên rút gọn.

**Sửa tối thiểu:** khớp thực thể có phân biệt tên riêng, số thứ tự và bí danh. Tách ba biến thấy trong bằng chứng, trích thành đáp án, dùng trong truy vấn phụ thuộc.

**`strong/hopmap.py`, dòng 11–20**

| Nhãn | Vấn đề | Phản ví dụ |
|---|---|---|
| Chốt sai | `wr` lấy mọi đáp án từ mọi vòng, không ràng buộc chặng hoặc thời gian | A→B→C, tìm đúng A rồi dùng A hỏi B nhưng hụt B. Luật có thể gán chốt sai tại B vì thấy A trong truy vấn. |
| Reader bỏ sót | BM25 top 5 không chứng minh reader đã đọc đoạn | Đoạn đứng thứ ba nhưng chunk bị gate loại. |
| Ghép sai | Chuỗi vàng xuất hiện trong evidence đã được coi là giải đúng chặng | Evidence chứa cả hai ứng viên nhưng reader chọn nhầm. |

`actions/loop.py:96–101` có trường `read=I` ghi chunk thực sự được đọc, nên có thể sửa trực tiếp.

**Sửa tối thiểu:** chỉ gán chốt sai khi có ứng viên sai thuộc đúng chặng, được nhận trước và dùng trong truy vấn phụ thuộc sau đó. Chỉ gán reader bỏ sót khi chunk vàng thuộc `read` và chứa thông tin đủ trả lời. Các trường hợp còn lại để chưa xác định.

Tôi chưa tìm thấy nhật ký MuSiQue diag tương ứng để đo số nhãn bị đảo. Phản ví dụ `hopmap` ở trên là kiểm thử logic, chưa phải thống kê thực nghiệm.

## C. Phản biện ý tưởng giữ khối lượng thiếu bằng chứng

**1. Có thể tương đương hoàn toàn với BeamAggR.**

Gọi \(u_i\) là tỷ lệ phiếu Unknown và \(p_i(y)\) là phân phối trên các phiếu có đáp án. Khi đó

\[
P(y)=\sum_i P(q_i)(1-u_i)p_i(y).
\]

Nếu BeamAggR đã tính Unknown trong mẫu số và không chuẩn hoá lại sau khi loại Unknown, công thức này chính là phép tính gốc.

[BeamAggR, §3, Eq. 2 và phụ lục prompt](https://aclanthology.org/2024.acl-long.67.pdf) có chuẩn hoá tần suất và hướng dẫn trả Unknown. **Tôi chưa xác minh được mã thực thi có giữ Unknown trong mẫu số hay không.** Đây là điều cần kiểm đầu tiên.

**2. Phần mới có khả năng còn lại**

Dùng thiếu bằng chứng ở chặng sau để cập nhật độ tin cậy của cầu trước, rồi quyết định quay lui có chọn lọc dưới ngân sách cố định.

[ReAgent, EMNLP 2025, phần Local/Global Backtracking](https://aclanthology.org/2025.emnlp-main.202.pdf) đã có quay lui khi phát hiện mâu thuẫn. Vì vậy, riêng thao tác quay lui khó đủ mới. Điểm phân biệt tiềm năng là cách phân bổ khối lượng và xác định chặng chịu trách nhiệm khi thiếu bằng chứng.

Điểm yếu lớn nhất là \(P(\text{thiếu bằng chứng}\mid\text{cầu đúng})\) có thể rất cao. Cầu đúng nhưng nguồn khó tìm cũng bị phạt.

**3. A/B ủng hộ tiền đề đến đâu?**

- Có ví dụ rõ về lan lỗi ở `2wiki-823`, từ Anthony sang Edward rồi lấy ngày mất của Edward.
- Có ít nhất năm phản ví dụ trong 12 câu S là `2wiki-8486`, `4050`, `4543`, `4681`, `7999`. B1 đã truy vấn đúng người trung gian nhưng vẫn hụt nơi sinh.
- `2wiki-7305` trả lời về người con ngay vòng đầu, chưa có truy vấn sau để chứng minh lan lỗi.

**Kết luận:** hiện tượng có tồn tại, nhưng chưa có bằng chứng cho thấy nó chiếm ưu thế. Quy tắc ở B còn làm sai lệch phép đo tần suất.

## D. Phản biện học giá trị phản thực

**Rủi ro mạnh nhất là trùng công trình đã có.**

[DynaKRAG, arXiv:2607.06507, §3, trang 3–4](https://arxiv.org/pdf/2607.06507) đã học chính sách theo trạng thái, xếp hạng hành động bằng lợi ích so với dừng, dùng thay đổi phản thực của recall bằng chứng vàng và so sánh trực tiếp với [S2G-RAG](https://aclanthology.org/2026.acl-long.1185.pdf).

D vẫn có thể khác nếu học **giá trị đáp án cuối sau khi chạy tiếp từng hành động trên cùng trạng thái**, thay vì dùng recall nguồn làm đại diện. Tuy nhiên, nhãn strict nhiễu như A sẽ trực tiếp làm hỏng tín hiệu học. Tôi chưa xác minh liệu đã có công trình khác bao phủ chính xác biến thể này.

### Phép thử rẻ nhất phân xử C và D

Lấy khoảng 30–50 trạng thái đã lưu có dấu hiệu hụt bằng chứng, đóng băng reader và ngân sách. Chạy ghép cặp ba hành động:

1. Dừng và trả lời.
2. Giữ cầu, tra lại chặng hiện tại.
3. Quay lui, tra lại cầu trước.

Chấm tay đúng nội dung, ghi chi phí và xác nhận cầu trước đúng hay sai. Chưa cần huấn luyện.

- **Chọn C** nếu thiếu bằng chứng dự đoán tốt cầu sai và quay lui thắng rõ trên nhóm đó.
- **Chọn D** nếu hành động tối ưu thay đổi nhiều theo trạng thái, và chọn tốt nhất từng trạng thái vượt đáng kể quy tắc C.
- **Dừng cả hai** nếu ngay cả chọn hành động tốt nhất sau khi biết kết quả cũng cứu được rất ít câu.

**Khuyến nghị:** làm phép thử này trước. Hiện C thiếu bằng chứng về tiền đề, còn D có rủi ro trùng DynaKRAG rất đáng kể.