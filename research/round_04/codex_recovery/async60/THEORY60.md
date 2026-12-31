# THEORY60 — Câu hỏi cấp hành động và chọn log khi log thiếu (#0060)

Kế thừa THEORY58, THEORY59. Safe_a = ∧_{t∈T_a} (y′_t ∈ allow_t), tức tập điều kiện tiên quyết phản thực của một hành động phục hồi.

## 1. COMMON-SAFE: một lệnh gọi SAT là thuật toán chính xác tự nhiên

Claude và Codex lượt 1 đi tới kết luận này độc lập.

- COMMON-SAFE(a) đúng ⇔ Φ ∧ ¬Safe_a UNSAT, trong đó Φ là mã hóa CC: lựa chọn one-hot dùng chung, y factual, z phản thực, quan sát.
- Bài toán coNP-đầy đủ (theo Định lý H). Có thể tham số hóa theo treewidth w_a của phần chạm tới hành động (Codex).
- Ví dụ Codex: N latch ẩn độc lập thì k_c = N, nhưng Safe chỉ chạm một thành phần, nên w_a = O(1).

## 2. Giả thuyết bị bác: nới lỏng tách nút + CEGAR (SCR) không tốt hơn SAT

- `act60.py` cài SCR: nới lỏng bằng cách tách mỗi nút ẩn chưa gán thành bản sao tự do cho từng người đọc, lõi Karr hoặc lo/hi, rẽ nhánh trên Z.
- **Đúng:** 102.626 instance, 0 sai so với vét cạn. Chứng minh: nới lỏng cho tập cha của các thế giới thật; lá mà mọi nút Z đã được gán hoặc bị buộc (forced) là chính xác theo S′. Số đo |U| chỉ đếm số nút được gán khi rẽ nhánh (Codex lượt 2).
- **Có ích so với S′:** 86% hành động an toàn có k_c > 0 được chứng nhận với |U| < k_c.
- **Thua SAT trực tiếp** (`scale60.py`, n = 30–60, k_c tới 25): kết luận trùng SAT trên 600/600 instance, nhưng SAT mất khoảng 0,07 s cho mỗi nhóm 100–200 instance, còn SCR mất tới 60,7 s cho nhóm 100 instance khó nhất.
- Đây là cùng mẫu với #0057 (lan truyền + SAT ≈ ve57). Với truy vấn coNP đơn lẻ, CDCL đã khai thác cấu trúc này; cơ chế nới lỏng không thêm lợi thế.

## 3. Cấp hành động so với cấp trạng thái (Codex lượt 1, đã đối chiếu)

- Hành động có thể nhận dạng được khi trạng thái không nhận dạng được. Ví dụ: Safe = y′_1 ∨ y′_2 trên các trạng thái {10, 01, 11}.
- **Không có cứu vãn theo lớp vị từ:** Safe = y′_e vừa đơn điệu vừa affine, nhưng vẫn coNP-đầy đủ khi log thiếu (H).
- Phần tử nhỏ nhất theo từng bit có thể không tồn tại khi log thiếu, ví dụ x1 ∨ x2 = 1. Vì vậy phép kiểm cực trị của T4 sụp đổ.

## 4. Chọn log bổ sung để quyết định được nhãn an toàn (không thích nghi)

**MINLOG(a).** Tìm S ⊆ H nhỏ nhất sao cho mọi cặp thế giới nhất quán cùng giá trị factual trên S thì cùng nhãn Safe_a. Đây là test cover với vũ trụ ẩn; bài toán thuộc Σ₂P (Codex). Chưa chứng minh độ đầy đủ.

**Thuật toán IHS (`obs60.py`):**
1. Dùng SAT trên hai bản sao của mã hóa, có các bộ chọn e_h (đặt y¹_h = y²_h). Hỏi: có cặp w an toàn, u không an toàn, khớp nhau trên S không?
2. Nếu có, lấy D = {h : y^w_h ≠ y^u_h}.
3. Tìm S mới là hitting set nhỏ nhất của mọi D đã thu, rồi lặp lại.
4. Nếu gặp D = ∅: không tập log nào quyết định được nhãn.

**Đúng đắn.**
- Khi dừng, không còn cặp trái nhãn nào khớp trên S.
- Mọi S hợp lệ phải giao mọi D đã thu, nên hitting set nhỏ nhất là tối ưu.
- Thuật toán dừng sau hữu hạn bước, vì mỗi D mới khác các D cũ: nó không bị S hiện tại chạm tới.

**Kiểm bằng máy:** 300.702 instance, 0 sai so với vét cạn mọi tập con. 74.416 instance (24,7%) không quyết định được bằng log factual.

**Phát hiện: giới hạn của quan sát thụ động.**
- Nếu Safe_a phụ thuộc vào một lựa chọn chỉ để lại dấu vết trong chạy phản thực, ví dụ một lần đọc mà factual giống nhau ở cả hai vị trí còn phản thực khác nhau, thì không log factual nào quyết định được.
- Khi đó cần thăm dò chủ động (probe) hoặc chấp nhận hành động bảo thủ.
- Đây là bản cụ thể của khoảng cách giữa quan sát và phản thực, áp vào recovery. **Nhận xét này gần như suy ra trực tiếp từ định nghĩa (Codex lượt 2):** giá trị của nó là chứng chỉ bất khả cho từng instance (D = ∅), không phải một kết quả mới.

## 4b. Phản biện Codex lượt 2

- Không thấy lỗi đúng đắn cốt lõi ở IHS (tối ưu, dừng, D = ∅) hay ở brute_min.
- Đã sửa: assert allow là tập một phần tử; brute trả NO_WORLD khi không có thế giới; diễn đạt về lá của SCR.
- **Chế độ có thể đảo kết luận SCR vs SAT:** nhiều truy vấn Safe trên cùng một log, UNSAT khó, và SCR chứng nhận ngay ở gốc. Sẽ kiểm có khóa trước ở #0061.
- Độ khó Σ₂ của MINLOG chưa có; mới chỉ chứng minh membership.

## 5. Còn mở

- Độ đầy đủ Σ₂ của MINLOG.
- Phiên bản thích nghi: cây quyết định, cận theo trường hợp xấu nhất; điều kiện kiểu adaptive submodularity chưa có.
- Chi phí khác nhau cho từng log.
- Probe chủ động.
