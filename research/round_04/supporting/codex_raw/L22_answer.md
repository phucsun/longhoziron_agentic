## A. Gán nhãn độc lập

Quy ước `q3/c1` là truy vấn thứ 3, chunk 1. Sớm nhất tính theo diễn biến quan sát được, không khẳng định nguyên nhân gốc. U có thể đi cùng lỗi đã thấy khi bằng chứng vàng chưa đủ.

- **hqa-19** — q1/c0 đúng người. q2/c0 bị lọc, q3/c0 nhầm Barton. Đáp án cuối đúng người nhưng thiếu DSC.
- **hqa-25** — q1/c0–1 nhầm vai trò, c2 đúng tác giả. q2/c0 xác nhận năm mất. Chấm trượt tên rút gọn.
- **2184** — q1/c1 đảo quan hệ họ hàng. Lead gọi Mary là cháu trai. q3/c2 im dù có Henriette, c1 bị lọc. Hết vòng.
- **7612** — q1/c0 dẫn nhầm phim, c2 sửa được. q2/c1 bị lọc. q3 đã đủ hai năm sinh, vẫn lặp tới q15.
- **10937** — q1/c1 chọn *Code Name: Wild Geese* thay phim 1927. Lead đồng nhất hai phim, q2–16 đuổi theo Margheriti.
- **8702** — Vàng coi chương trình truyền hình là bài hát. q2/c3 trả năm phát sóng, q7/c3 nói rõ khác loại. Lặp tới q16.
- **12374** — q1 lặp sai tên Farman. q2/c2 mất cầu nối cha, q3/c2 mất chủ thể “He”. q7/c2 lấy Tehran nơi sinh làm nơi mất. Vàng không xác nhận nơi mất.
- **hqa-54** — q1/c0 trộn nhiều bài, “The song” thiếu tên. Lead gộp cả cộng tác viên khác dù c3 xác định *On My Mind*. Vàng hẹp hơn câu hỏi album.
- **hqa-62** — q1/c3 mất trích dẫn 1882, q2 phục hồi. So sánh đúng, chấm trượt vì thiếu Adeline.
- **hqa-63** — q1/c0 bị xoá cầu nối *Little Boys*, c1 trả *Billy Boy*, c3 im. Lead nhận 326 không kiểm tra liên kết.
- **4543** — q1/c0 bị lọc. q3/c0 suy nơi sinh từ quốc tịch. Santiago trong vàng là nơi bị ám sát.
- **hqa-70** — Lead định tìm nhân vật ngay trước q1. c1 im, c3–4 có *Go!* nhưng trả *Teen Titans*. Lead chọn Raven.
- **7206** — q1/c1 bị lọc. q3/c1 lấy nhà thờ tang lễ làm nơi mất, q6–16 tiếp tục tìm nhà thờ. Vàng không xác nhận nơi mất.
- **hqa-75** — q1/c3 đủ tên đầy đủ, q2/c0 xác nhận vô địch. Chấm trượt biến thể có Alexander.
- **1269** — q1/c0,2 cùng dùng “She” cho hai người. c2 trả Jacob. q2/c0 bị lọc. q3 làm rõ Jacob là chồng nhưng lead vẫn chọn cha sai.

```text
hqa-19|T,L,S|T
hqa-25|T,S|T
2wiki-2184|T,H,Q,L,D|T
2wiki-7612|T,L,D|T
2wiki-10937|T,H,Q,L,D|T
2wiki-8702|S,T,L,D|S
2wiki-12374|Q,L,C,T,D,U|Q
hqa-54|T,C,G,U|T
hqa-62|L,S|L
hqa-63|T,L,H|T
2wiki-4543|L,T,D,U|L
hqa-70|H,Q,T|H
2wiki-7206|L,T,Q,D,U|L
hqa-75|L,S|L
2wiki-1269|T,C,Q,L,H,G|T
```

## B. Can thiệp tối thiểu

Giữ nguyên mọi thành phần khác, phát lại từ điểm can thiệp.

| Ca | Chỉ thay một thành phần |
|---|---|
|2184|Đổi q3 thành câu hỏi riêng về mẹ Alexander.|
|7612|Ép chốt ngay sau q3, kiểm tra khả năng so sánh.|
|10937|Thêm điều kiện khớp chính xác tiêu đề vào q1.|
|12374|Sửa riêng tên sai q1, đo tìm đúng cha.|
|54|Gắn tiêu đề nguồn cho từng trích dẫn c0.|
|63|Cho riêng JSON q1/c0 qua lọc, đo truy vấn tiếp.|
|4543|Thêm một câu xác nhận nơi sinh vào c0, đo trích đúng quan hệ.|
|70|Chỉ định kiểu đáp án là tên series trong prompt lead.|
|7206|Thêm một câu xác nhận nơi mất vào c1, giữ q3.|
|1269|Gắn tiêu đề nguồn cho hai “She” ở q1.|

## C. Im lặng

`Unknown` thuần có thể là thiếu tài liệu, có chủ thể nhưng thiếu quan hệ, có cầu nối chưa đủ trả lời, truy vấn mơ hồ, bỏ sót, nhầm thực thể hoặc quá dè dặt. Trace không phân biệt được các trạng thái nội tại này. Lead còn mất phân biệt với lỗi parse và 131 phản hồi có trích dẫn bị lọc.

Chưa biết 4B tự nhận diện được đến đâu. Gán nhãn độc lập từng cặp truy vấn–chunk, yêu cầu 4B phân loại và chỉ câu chứng minh. Đo macro-F1, ma trận nhầm lẫn, recall bằng chứng từng phần và tỷ lệ báo thiếu giả trên tập giữ riêng. Thử cặp chunk thêm/bớt đúng câu chứng minh.

## D. Lỗi phương pháp `micro.py`

- M1 chấm chuỗi con toàn phản hồi. Santiago và Baltimore xuất hiện sai quan hệ, thậm chí truy vấn có sẵn đáp án. Ba nhánh thất bại không chứng minh giới hạn năng lực.
- M1 đổi đồng thời prompt và ngân sách 512→1024. Thiếu ô truy vấn đơn × liệt kê. `core` khớp một từ không đảm bảo đúng chủ thể.
- M2 dùng giao từ tiêu đề để phát hiện mất chủ thể, dễ sai với đại từ và tên chung. Đối chứng cân số từ chưa cân token. Khử trùng riêng từng nhánh có thể đổi số dòng.
- M2 bỏ ID agent, dùng lead một lượt và `sub_em` hai chiều. Kết quả chỉ đo giao thức này, dễ thưởng đáp án ngắn hoặc khớp tình cờ.