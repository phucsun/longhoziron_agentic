**Kết luận: chưa nên khoá PREM-1.** Có hai lỗi có thể khiến loại nhầm hướng nghiên cứu. SIM-R đã sửa đúng phép lấy trung bình nhưng chưa đủ để áp toàn bộ tiêu chí khoá. Câu dự định của Claude về JR-1 cần sửa.

## A. PREM-1

Định vị theo dòng `CRITERIA_PREM1_nhap.md`.

| Mức | Bằng chứng và cách kiểm | Sửa tối thiểu trước khi khoá | Chưa xác minh |
|---|---|---|---|
| **CRITICAL** | D2,6,8. W là phản thực không quan sát được. Một bước tìm kiếm dựa trên tiền đề sai vẫn có thể cung cấp thông tin cần thiết về sau. Kiểm bằng cách dựng hai diễn tiến hợp lý từ cùng tiền tố nhưng có W khác nhau. | Tách W chắc chắn có bằng chứng làm lại và W khả dĩ. Tính hợp tập bước, tránh đếm trùng. Chỉ bỏ khi cả hai người gán đều có ước lượng rộng dưới 10%. Không gọi f là trần nhân quả. | W thật cần chạy nhánh đối chứng. |
| **CRITICAL** | D13. Lộ lỗi sớm không suy ra chi phí thấp. Ví dụ f=36%, trong đó 2/3 lộ ngay, vẫn còn 12% ở lỗi muộn. Quy tắc hiện tại bắt bỏ dù riêng phần muộn đã vượt ngưỡng. | Bỏ quyền phủ quyết của điều kiện độ trễ. Báo riêng chi phí lỗi sớm, muộn và chưa lộ. | Chi phí kiểm và phục hồi thực tế. |
| **MAJOR** | D6–7. Hai lệnh có thể rất đắt. Người gán biết tương lai có thể nghĩ ra phép kiểm mà agent tại c chưa đủ thông tin để chọn. | Yêu cầu dẫn chứng từ tiền tố trước a, lệnh cụ thể, kết quả phân biệt đúng/sai, không thay đổi trạng thái. Ghi riêng trường hợp không xác minh được. | Khả năng thực thi và giá thực của lệnh. |
| **MAJOR** | D3,8. Bốc theo vết rồi khử trùng instance ưu tiên instance nhiều vết. Ước tỉ lệ tự nhiên từ mẫu dừng theo quota cũng có thể lệch. | Khoá quần thể đích, lọc trước, chọn đều instance rồi chọn đều một vết. Lấy trọng số từ khung mẫu hoặc mẫu độc lập cố định. Tính tỉ số hai tổng có trọng số. | Phân bố instance, target và độ dài thực. |
| **MAJOR** | D4–5. Nội dung cuối vết có thể tiết lộ kết quả. Cắt 800 ký tự có thể xoá bằng chứng bác bỏ tiền đề. Hai model cùng lời nhắc dễ cùng sai. Kiểm bằng việc cho đoán target và đối chiếu nhãn với quan sát đầy đủ. | Gán khả năng kiểm từ tiền tố trước, sau đó mới xem hậu tố. Đọc tay mẫu ngẫu nhiên cả những ca đồng thuận âm và dương. | Mức rò rỉ và sai lệch chung. |
| **MAJOR** | D8–14 và mục 8 bước 1. Ngưỡng 10% tính trên bước, trong khi mục tiêu là chi phí. Với 24 vết, một vết dài có thể đảo quyết định. | Khoá đơn vị chính và báo độ nhạy khi bỏ từng instance. Nếu kết luận đảo hoặc khoảng bất định cắt 10%, ghi chưa phân định. Báo thêm tỉ lệ vết có lỗi. | Độ ổn định và quan hệ giữa số bước với chi phí. |

**Điểm quan trọng nhất:** PREM-1 nên là phép sàng lọc dư địa có bằng chứng quan sát được. Chưa thể dùng nó để bác bỏ toàn bộ giá trị của chính sách kiểm sớm, đặc biệt trên vết thất bại mà kiểm sớm có thể đổi kết quả giải.

## B. SIM-R

- **MINOR — Chưa thấy lỗi ở phép tính đại lượng.** `simr2.py:7–8,21–24` tính chi phí kỳ vọng từng đồ thị, vét cạn OPT, rồi lấy trung bình `100*(C(T)/best-1)`. Đúng thứ tự phép toán đã khoá. `simr2.txt` báo không loại đồ thị nào do OPT bằng 0. Chưa xác minh `inst`, `need` vì nằm ngoài tài liệu được giao.
- **MAJOR — Thiếu TOP2.** `CRITERIA_SIMR.md:5–7` xét tốt nhất trong `{TOP2,COST}`, nhưng `simr2.py:5,22` không có TOP2. COST+ là hậu nghiệm. Kiểm bằng cách đối chiếu danh sách chính sách. Cần tính lại TOP2 cùng đại lượng trước khi tuyên bố đạt nhánh quyết định thứ hai. Hiện chỉ xác nhận GREEDY đạt 2,4% và 0,2% ở hai ngân sách có chia sẻ và chi phí lệch. Chưa biết TOP2 có làm đảo kết luận không.

## C. JR-1 Qwen

**MAJOR — Câu Claude dự định viết bỏ sót một tiêu chí bác bỏ và gán nguyên nhân quá sớm.**

Đối chiếu `CRITERIA_JR1.md:11–13` với `jr1b_qwen.txt:18–24`.

- **Bác bỏ tín hiệu hai phía** theo cả hai điều kiện. TWO = FWD và tập phải chứa vàng 4/31 < 1/3.
- **Bác bỏ ưu thế độ đúng của trích để ngỏ trên mẫu Qwen**, vì FWD = TWO = SEQ = 4/16.
- TWO đạt lợi ích độ sâu 2,94 so với 3,25, đổi bằng 17.694 so với 2.295 token vào.
- FULL không chạy, phải ghi N/A. Không suy ra các phương pháp tương đương, nguyên nhân chắc chắn là đọc yếu, hay kiến trúc vô dụng nói chung.

`jr1b_claude.txt:18–24` cho FWD 12, TWO 11, SEQ 8 theo cột khoá. Vì vậy chỉ kết quả bác bỏ tín hiệu hai phía lặp lại giữa hai model. Tiêu chí gốc khoá cho Claude, Qwen là kiểm tra mở rộng.

**Câu thay thế đề nghị:**

> Trên Qwen 4B, cả hai tiêu chí bác bỏ đều đạt. Kết quả bất lợi cho tín hiệu hai phía lặp lại từ Claude. Ưu thế độ đúng của trích để ngỏ không lặp lại. Độ đúng thấp và khả năng đọc lại hạn chế khiến nguyên nhân chưa phân định được.

Chưa xác minh bộ chấm và cache gốc ngoài phạm vi giao.

## D. Mục 8

- **MAJOR — RippleCP.** Đoạn “Bài gần nhất” khẳng định chi tiết phụ lục C–F và bộ hồi quy chưa chạy, trong khi mục 9 chỉ ghi đã đọc thân bài. AgentRx cũng dẫn số cụ thể từ Bảng 1 dù mục 9 chỉ ghi đọc tóm tắt hoặc mở đầu. Kiểm lại đúng phụ lục và bảng trước khi giữ các khẳng định. Chưa xác minh nguồn ngoài.
- **MAJOR — Độ mới.** Bước 0 viết “Chưa bài nào học Δ ...” vượt phạm vi rà soát được kê ở mục 9. Sửa thành “Trong các phần đã đọc, chưa tìm thấy ...”. Chưa xác minh toàn bộ tài liệu liên quan.
- **MAJOR — Nhân quả.** Đoạn sau công thức Δ nói hai nhánh “tự tính” nhiều tiền đề cùng hậu quả. Hai nhánh có thể đo hiệu ứng biên của một phép kiểm dưới chính sách tiếp diễn cố định. Cộng các hiệu ứng riêng vẫn có thể đếm trùng. Khoá chính sách tiếp diễn, cách xử lý thất bại và tiêu chuẩn cùng chất lượng. Chưa có thực nghiệm xác minh.

**Ưu tiên trước khi khoá:** sửa W, bỏ điều kiện phủ quyết theo độ trễ, rồi khoá cách lấy mẫu và vùng chưa phân định. Đây là những sửa đổi trực tiếp bảo vệ quyết định khoa học.