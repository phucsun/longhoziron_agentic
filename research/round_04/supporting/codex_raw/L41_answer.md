## Kết luận

**Tôi nghiêng về H6 + H4 + H5.** BM25 đã gần chạm trần trên những vòng reader có thể thành công. Trong khi đó, lịch sử dự đoán khá tốt việc chunk sẽ trả lời, nhưng khả năng trả lời và khả năng cung cấp bằng chứng mới là hai đại lượng khác nhau. Dư địa lớn nhất nằm ở quyết định dừng.

Tôi đã chạy Python CPU trong bộ nhớ, chỉ đọc `obs_0_140.json`, đúng 140 câu. Không sửa file, không dùng tác nhân khác, Ollama hay GPU.

## 1. Dữ kiện và trần oracle

Có 411 vòng từ vòng thứ hai, thuộc 102 câu. Trong đó 193 vòng còn thiếu vàng, thuộc 93 câu. Tôi xếp giảm dần theo `bm`, phá hòa bằng `c`, tính chi phí đến `det` đầu tiên hoặc đọc hết nếu không có.

| Đại lượng trên 193 vòng | BM25 | Oracle |
|---|---:|---:|
| Top-1 chứa vàng còn thiếu (`y`) | 145 | 193 |
| Top-1 trích được vàng (`det`) | 86 | 95 |
| Tổng số chunk đọc | 453 | 443 |

**Oracle thứ tự chỉ tiết kiệm 10 lượt đọc (2,2%)**, hoặc tăng top-1 thêm 9/193 = 4,7 điểm %. Trên 95 vòng có thể thành công, BM25 đã đạt 90,5%. Dùng `loc` cũng tương tự, 85/95 và 454 lượt đọc.

**Oracle dừng có dư địa lớn hơn nhiều**, tùy định nghĩa.

- Bỏ qua 98 vòng còn thiếu vàng nhưng không có `det` tiết kiệm 348/453 lượt đọc. Kết hợp oracle thứ tự chỉ cần 95 lượt.
- Trên toàn bộ 411 vòng, BM25 cần 1.298 lượt. Oracle biết vòng nào không có `det` tiết kiệm 1.193 lượt.
- Nếu chỉ được kết thúc hẳn câu khi không còn bất kỳ `det` tương lai nào, oracle bỏ được 255 vòng cuối, tương ứng 964 lượt đọc, tức 74,3%.

Các trần này giữ nguyên quỹ đạo truy vấn đã ghi. Chưa thể suy ra mức tiết kiệm QA thực tế vì bỏ đọc có thể thay đổi truy vấn sau.

## 2. Bằng chứng ủng hộ một phần

Tôi dùng Jaccard giữa hai tập từ truy vấn liên tiếp, chuyển chữ thường, ngưỡng 0,5. Dấu hiệu này tính được lúc chạy.

| Chuyển truy vấn | P(non hiện tại \| trước có tin) | P(non hiện tại \| trước im lặng) |
|---|---:|---:|
| Gần nhau, 52 vòng còn thiếu | 44/50 = 88% | 17/138 = 12% |
| Khác nhiều, 141 vòng | 106/181 = 59% | 70/344 = 20% |

Đây là bằng chứng khá mạnh chống H1 theo nghĩa rộng, ủng hộ H7 và cảnh báo H10. Quan sát liên tiếp phụ thuộc nhau rất mạnh khi truy vấn tương tự.

Ngay trong nhóm gần nhau, giới hạn ở chunk đứng đầu có `bm=1`, lịch sử có tin dự báo `non` 8/8 so với 4/10 khi trước im lặng. Mẫu nhỏ nhưng cho thấy tín hiệu có thể còn sau khi kiểm soát sơ bộ BM25.

## 3. Phản biện mạnh nhất

**Tín hiệu trên suy giảm mạnh khi đổi biến đích sang bằng chứng mới.**

- Trong 220 chunk-vòng chứa vàng còn thiếu, chỉ 96 trích được vàng. Có 84 im lặng và 40 trả lời mà vẫn bỏ sót vàng.
- 53/96 lần trích thành công đến từ chunk vừa im lặng ở vòng trước. Phạt im lặng có thể loại chính bằng chứng cần tìm.
- Khi truy vấn đổi nhiều, trên chunk chứa vàng, xác suất trích được sau có tin là 37/69, sau im lặng là 43/96. Chênh lệch chỉ khoảng 9 điểm %.
- Cộng đồng loạt `0,2 × non_trước` vào BM25 làm top-1 giảm từ 86 xuống 85. Trừ đồng loạt giảm xuống 84.

H3 cũng cần diễn đạt chính xác. Cả 220 chunk-vòng có `y=1` đều đã có `y=1` vòng trước. Vị trí vàng còn thiếu không tự dịch chuyển. Tập mục tiêu co lại và khả năng reader khai thác từng vị trí thay đổi. Tôi ưu tiên H5 hơn phiên bản mạnh của H3.

## 4. Sửa nhỏ nhất đáng thử

**Ưu tiên cổng bỏ qua truy vấn có `max(bm)<0,3`.** Trong log, 58 vòng thuộc 16 câu thỏa điều kiện, không vòng nào có `det`, tiết kiệm 225/1.298 lượt đọc (17,3%). Có một vòng như vậy vẫn dẫn tới thành công về sau, nên ưu tiên chuyển truy vấn thay vì kết thúc câu.

Nếu vẫn muốn thử belief, cộng 0,2 lần `non_trước` khi Jaccard dưới 0,5 và trừ 0,2 khi gần nhau. Replay đạt 88/95, tiết kiệm thêm hai lượt. Đây là kết quả thăm dò sau chọn ngưỡng, rất dễ quá khớp.

**Phỏng đoán** trên dữ liệu mới, cổng tiết kiệm 10–15%, còn sửa thứ tự tăng 0–2 điểm % top-1. Rủi ro là bỏ truy vấn diễn đạt lại bằng từ đồng nghĩa hoặc lặp vô hạn khi thiếu phản hồi.

## 5. Phép thử phân biệt rẻ nhất

Khóa trước hai quy tắc trên. Replay ghép cặp theo câu, so với BM25 và lịch sử hoán vị giữa các chunk trong cùng vòng. Đo riêng `non`, `y`, `det`, số lượt đọc và số câu mất cơ hội thành công. Bootstrap theo câu vì các vòng tương quan.

Với kho **28 chunk (112K)**, tôi dự đoán BM25 top-1 có điều kiện thành công giảm xuống 70–85%, belief tăng 0–4 điểm %, còn cổng 0,3 giảm hiệu quả vì cực đại điểm nhiễu có thể tăng. Đây là ngoại suy chưa đo. Thử rẻ nhất là thêm chunk nhiễu từ câu khác và tính lại BM25 khi có văn bản gốc. JSON hiện tại không đủ để mô phỏng trung thực bước này. Nếu dư địa oracle tăng mạnh mà belief vẫn ngang lịch sử hoán vị, tôi sẽ bác bỏ giả thuyết rằng thiếu dư địa là nguyên nhân duy nhất.