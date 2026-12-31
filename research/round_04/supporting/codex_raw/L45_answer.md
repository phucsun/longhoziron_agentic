## 1. Oracle thực sự đo gì?

Gọi \(G\) là tập đoạn vàng, \(R_{<t}\) là tập đoạn khớp với trích dẫn thô của reader trước vòng \(t\). Oracle biết chính xác biến

\[
S_t=\mathbf1[G\subseteq R_{<t}]=1-\mathrm{miss}_t.
\]

`gstop.py` hạ điểm mọi chunk xuống \(10^{-6}\) lần M0 khi \(S_t=1\). Chi phí được so ở cùng mức giữ vòng có ít nhất một `det`, trung bình trên các mức 90–99%.

**Đây là giá trị của thông tin hoàn hảo về độ phủ đoạn vàng trên quỹ đạo cố định.** Có dùng nhãn vàng, không nhìn phản hồi tương lai để xác định \(S_t\). Tuy nhiên, đường đánh giá dùng kết cục tập đo để chọn ngưỡng. Sổ oracle tích lũy cả những chunk mà chính sách mô phỏng có thể đã bỏ.

Nó không đo dừng cục bộ trong vòng, hiệu quả dừng toàn cục khi chạy lại, tính nhất quán, đủ dữ kiện ngữ nghĩa, giá trị suy luận thêm hay độ đúng cuối. Trích đúng đoạn vẫn có thể sai dữ kiện cần tìm hoặc bị parser đánh rơi.

### Tính lại trên 256 câu, 998 vòng

| Đại lượng | 0–140 | 140–256 |
|---|---:|---:|
| Vòng đã đủ | 218/551 | 187/447 |
| Tiết kiệm trên đường M0 | 20,1% | 22,7% |
| Câu có vòng đã đủ | 43 | 40 |

- 2Wiki compositional chiếm **44,5%** tiết kiệm, HQA bridge 34,3%.
- Chỉ **10/256 câu** tạo hơn nửa tiết kiệm. 20 câu đã đủ nhưng chạy đến `max_iter` tạo 62,2%.
- 50/83 câu bước vào trạng thái đủ ở vòng 2–3. Có 206/405 vòng đủ từ vòng 7 trở đi.
- Lead tiếp tục đổi cách hỏi, truy tên, kiểm tra quan hệ hoặc thuộc tính. Chỉ 118/405 vòng có Jaccard ≥0,8 với truy vấn cũ. Ví dụ `hqa-15` liên tục hỏi dân số Mỹ, `2wiki-4681` truy nơi sinh Alexander Lieven đến vòng 16.

## 2. Chẩn đoán phân biệt

Tôi khớp thêm logit dự đoán trực tiếp \(S_t\), bỏ vòng đầu, đo chéo hai nửa.

| H | Phép thử rẻ và kết quả |
|---|---|
| H1 mẫu nhỏ | Bootstrap theo câu, bỏ nhóm ảnh hưởng lớn. Bỏ 5 câu lớn nhất mất 33,6% lợi ích oracle. |
| H2 thiếu quan sát | Chỉ số vòng đã đạt AUC 0,868/0,860. Có thông tin đáng kể. Thử thêm nội dung sổ để đo phần còn thiếu. |
| H3 biểu diễn | Thêm độ giống, max loc, số phản hồi trước đạt 0,881/0,875. Thêm tỷ lệ chunk từng trả tin đạt 0,872/0,880. |
| H4 mô hình | So logit với bảng tần suất phân ô hoặc cây nông cùng đặc trưng, chia theo câu. |
| H5 sai đích | So dự đoán \(S_t\) với `det`. Có 177 vòng còn thiếu nhưng không trúng, hai đích khác rõ. |
| H6 hiệu chuẩn | Logit bốn biến lệch xác suất trung bình −5,0/+6,4 điểm %. Thử chỉnh intercept riêng. |
| H7 ngưỡng | Ngưỡng M0 học để giữ 97% chuyển sang nửa kia chỉ giữ 93,8%/99,1%. |
| H8 lệch phân phối | Ngưỡng loc tương ứng 0,724 và 0,518. Hoán vị chia câu phân tầng theo loại để phân biệt với H1. |
| H9 suy luận | Phân tầng theo số đoạn vàng và loại câu. Có vòng đủ ở 78/236 câu hai đoạn, 5/20 câu bốn đoạn. |
| H10 đủ/đúng | Chỉ 46/83 câu từng có vòng đủ đạt `strict`, so với 137/173 câu khác. Có thiên lệch chọn do câu trả lời sớm không sinh vòng tiếp. |

H4 và các phép thử bổ sung chưa chạy. AUC cao cũng chưa chứng minh hiệu quả ở miền giữ 97%.

## 3. Hai đại lượng

\[
p_t=P(G\subseteq R_{<t}\mid H_t)
\]

\[
V_t(a)=E[U_{\text{sau đọc }a}-U_{\text{dừng}}\mid H_t]-c_a.
\]

Nếu đọc khi đủ không có ích, khi thiếu luôn tăng kỳ vọng đúng một lượng cố định \(b>0\), chi phí cố định, thì \(V=b(1-p)-c\). Hai quy tắc quyết định tương đương tại ngưỡng \(1-c/b\).

- \(p=1\), đọc giúp giải mâu thuẫn tăng xác suất đúng 0,20, chi phí 0,05. \(V=+0,15\).
- \(p=0\), khả năng tìm được dữ kiện hữu ích 0,01, lợi ích khi tìm được 1, chi phí 0,05. \(V=-0,04\).

## 4. Cải tiến nhỏ nhất

**Tách cổng cấp vòng khỏi xếp hạng chunk M0.** Dự đoán trực tiếp độ phủ bằng bốn biến trên. Khi xác suất cao, yêu cầu lead tổng hợp từ sổ và chỉ đọc tiếp nếu chỉ ra được dữ kiện cụ thể còn thiếu.

Mốc đối chứng cực rẻ là bỏ từ vòng 6, tiết kiệm 16,5%/16,9% chi phí đường M0 nhưng mất 7/224 và 2/192 vòng trúng.

Tôi sẽ bỏ cổng học nếu không thắng mốc số vòng ở cùng recall trên cả hai chiều, hoặc lợi ích biến mất khi bỏ 10 câu ảnh hưởng lớn nhất. Trước triển khai cần chạy kín vòng để kiểm tra `strict`.