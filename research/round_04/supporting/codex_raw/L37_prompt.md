Bạn là cộng tác viên độc lập, giỏi xác suất và lý thuyết tìm kiếm. Không sửa file, không gọi tác nhân khác. Trả lời tiếng Việt, súc tích, tối đa khoảng 1.300 từ cộng một khối mã.
Bối cảnh: agent QA nhiều bước trên ngữ cảnh dài. Kho chia n đoạn. Mỗi lượt đọc LLM (reader) nhận một câu truy vấn con và một tập đoạn, trả về mảnh trích hoặc "Unknown". Reader ở temperature 0 nên gọi lại y hệt thường cho cùng kết quả. Sau mỗi bước, truy vấn con có thể đổi (tìm xong mắt xích 1 mới biết mắt xích 2).
Bản nháp thuật toán: mục 4 và 5 của research/round_04/37_failure_aware_recovery.md (đọc phần đó). Hãy coi nó là một thuật toán ra quyết định tuần tự và đánh giá độc lập.
Việc cần làm:
A. Nêu: trạng thái, biến ẩn, biến quan sát, belief, prior, mô hình quan sát, chuyển trạng thái, cập nhật, hành động, hàm chọn, mục tiêu, dừng, độ phức tạp. Đánh dấu mỗi thứ là giả định / hệ quả toán / heuristic / học từ dữ liệu.
B. Biến ẩn "cách xếp hạng m đúng" (trọng số w_m) có làm đổi quyết định nào so với chỉ giữ phân phối biên trên vị trí không? Chứng minh hoặc cho phản ví dụ. Bản nháp tương đương thuật toán cổ điển nào, ở điều kiện nào?
C. Suy ra cập nhật đúng khi: (1) reader bỏ sót với xác suất phụ thuộc truy vấn; (2) có báo dương giả; (3) đọc lại cùng đoạn với kết quả tương quan (gồm cực đoan tất định); (4) nhu cầu thông tin đổi: quan sát âm dưới truy vấn cũ nói gì về mắt xích mới; (5) hai mắt xích, vị trí và nhu cầu phụ thuộc nhau; (6) quan sát xác suất 0; (7) quan sát mâu thuẫn. Nói rõ khi nào exact, khi nào xấp xỉ.
D. Điều kiện để greedy theo lợi ích/chi phí tối ưu; phản ví dụ NHỎ NHẤT có số khi nó sai: (i) hai đoạn chỉ có ích cùng nhau, (ii) đoạn cầu nối bị bỏ qua, (iii) quy tắc dừng cận thị sai.
E. Viết bản tham chiếu Python thuần (chỉ thư viện chuẩn, dùng fractions), liệt kê toàn bộ thế giới ẩn, đúng giao diện sau để tôi so với bản tối ưu của tôi:
 def ref(prior, reads): 
   prior: danh sách n+1 Fraction, phần tử cuối là ∅ (bằng chứng không có trong kho), tổng 1.
   Biến ẩn: vị trí L ∈ {0..n-1, ∅} và một bit "đọc được" G ~ Bernoulli(g), độc lập với L, dùng chung cho mọi lượt đọc của mắt xích này.
   reads: danh sách (A, a, f, Y): A tập đoạn đọc; a = P(báo dương đoạn j | L=j, G=1); f = P(báo dương đoạn j | không phải (L=j và G=1)); Y = tập đoạn trong A được báo dương. Có điều kiện theo (L,G), các báo cáo độc lập giữa các đoạn và các lượt.
   g truyền thêm làm tham số thứ ba.
   trả về (posterior dài n+1, P(G=1 | quan sát), evidence) hoặc None nếu evidence = 0.
 In mã trong đúng một khối ```python.
F. Phản chứng mạnh nhất với việc phát triển hướng này; phép thử rẻ nhất trên log đã có (log có, ở mỗi vòng, đầu ra reader cho MỌI chunk và vị trí đoạn vàng) để bác bỏ nó.
Đánh dấu điều nào bạn viết theo trí nhớ mà chưa kiểm nguồn.
