# PREM-1 · Phần việc phải làm lại do tiền đề sai (NHÁP, chưa khoá, chưa tải mẫu)
**Câu hỏi.** Trong vết chạy agent thật, bao nhiêu chi phí nằm sau một tiền đề sai mà agent có thể kiểm rẻ trước khi hành động? Đây là trần của mọi phương pháp "kiểm ngay hay trì hoãn", chưa phải hiệu quả của phương pháp nào.
**Dữ liệu.** nebius/SWE-agent-trajectories (80.036 vết). Bốc chỉ số ngẫu nhiên seed 47, mỗi instance_id một vết, nhận tuần tự tới đủ 12 vết giải được (target true) và 12 không giải được. Ghi mọi vết đã bốc để ước tỉ lệ tự nhiên. Kết quả gộp có trọng số theo tỉ lệ đó. Bỏ vết dưới 3 bước.
**Hiển thị.** Đánh số bước; mỗi quan sát cắt giữa còn 800 ký tự; người gán KHÔNG thấy target, exit_status, eval_logs.
**Người gán.** Claude CLI và Codex CLI, cô lập, cùng lời nhắc, không thấy nhãn của nhau. Hai nhãn là phán đoán, không phải sự thật; báo cả hai và mức đồng thuận.
**Nhãn mỗi vết.** Danh sách tiền đề sai mà agent đã hành động dựa vào. Mỗi mục: câu tiền đề; bước đầu tiên dựa vào nó (a); loại; lệnh kiểm rẻ nhất (≤2 lệnh đã có trong môi trường) và bước sớm nhất chạy được (c ≤ a); bước lộ ra là sai (d, hoặc "không"); các bước thừa (tập W: bước sẽ không cần nếu biết sự thật từ c).
 - Loại S: trạng thái môi trường (tệp, nội dung, API, đường dẫn, phiên bản). Loại R: hiểu sai kết quả lệnh hoặc kết quả sửa của chính mình. Loại D: chọn sai cách sửa/ngữ nghĩa, cần suy luận chứ không kiểm được bằng ≤2 lệnh (KHÔNG tính vào phần kiểm được).
**Đo.** f = tổng bước trong W của loại S,R / tổng bước. Đo phụ: theo ký tự sinh ra + quan sát (chưa cắt). Trần rộng: mọi bước từ a tới d (hoặc hết vết).
**Quyết định (theo từng người gán, gộp có trọng số).**
 - f < 10% ở CẢ HAI người gán → bỏ hướng.
 - f ≥ 10% ở cả hai → sang bước 2.
 - Lệch nhau → đọc tay các mục lệch, không kết luận tự động; không tăng mẫu trước khi nói rõ.
 - Thêm: nếu ≥2/3 phần f nằm ở độ trễ d−a ≤ 1 bước, lỗi tự lộ ngay → bỏ, vì trì hoãn gần như miễn phí.
**Giới hạn biết trước.** Agent trong bộ này dùng model Llama tinh chỉnh, yếu hơn model hiện nay, nên f có thể cao hơn thực tế ở model mạnh. n = 24, thăm dò.
