# THEORY62 — Ghi log trong lúc thực thi để giữ recoverability và tính khả giải (#0062, strategic review)

Mô hình CC của THEORY58/59. O là tập quan sát giá trị factual. Ghi **provenance** của nút h nghĩa là ghi lại chính lựa chọn đọc c_h (phiên bản đã đọc); lựa chọn này dùng chung cho cả hai lần chạy factual và phản thực. θ đã biết.

## P1. k_c không đơn điệu theo tập quan sát giá trị

- O = ∅: Hc = ∅, nên k_c = 0.
- O = mọi nút: Z = ∅, nên k_c = 0.
- Gadget H có O = tập các clause, và VERIFY là coNP-đầy đủ.

Phản ví dụ nhỏ (Codex #0062 lượt 1): x, u là hai bit ẩn tự do; z có phương án {copy(x), 0}, r có phương án {copy(u), 0}.
- Quan sát z = 0: k_c = 1.
- Thêm quan sát r = 0: u đi vào Hc, nên k_c = 2.

**Kiểm máy** (`mono62.py`, thăm dò, 29.890 phép thử, mỗi phép thêm một mục log cho một nút ẩn ngẫu nhiên):
- Ghi giá trị làm k_c tăng ở 2.334 phép thử (7,8%) và giảm ở 4.754.
- Ở 819 phép thử, ghi giá trị làm tăng *cả* số latch phản thực nhận dạng được *lẫn* k_c.

## P2. Ghi provenance không bao giờ làm tăng k_c và không làm giảm thông tin

**Chứng minh.**
- Cố định c_h thay A_h bằng một phương án duy nhất. Tập O không đổi, nên Hc không đổi.
- Lan truyền tiến và AC trên tập phương án nhỏ hơn cho miền F con.
- Tính "có lựa chọn" đơn điệu theo phương án và theo F, và h không còn lựa chọn. Vậy Z mới ⊆ Z cũ.
- Thông tin: tập thế giới mới là tập con của tập cũ, nên mọi latch đã nhận dạng được vẫn nhận dạng được. ∎

**Kiểm máy:** 29.890 phép thử, k_c tăng 0 lần, nhận dạng giảm 0 lần.

**Giới hạn ngoài mô hình (Codex):** provenance chỉ khôi phục được giá trị khi nội dung của phiên bản đã đọc còn truy cập được, hoặc tính lại được từ cha khi θ đã biết.

## P3. Bất biến recovery không phụ thuộc truy vấn

**Bất biến I.** Mọi lần đọc mơ hồ (latch có lựa chọn tĩnh) đều có provenance hoặc giá trị factual của latch đọc được ghi trước khi thông tin hết hạn: provenance hết hạn ngay khi đọc xong, giá trị hết hạn khi bị ghi đè.

**Hệ quả (phát biểu hẹp, chỉ về k_c; Codex lượt 2).**
- Với mọi tập quan sát O′ ⊇ O và mọi truy vấn trong tương lai: k_c(O′) = 0. Theo S′, chứng nhận là một bài toán CC duy nhất: đa thức nếu F ⊆ M hoặc F ⊆ L, và coNP-đầy đủ với F khác theo D.
- Nếu I ghi provenance cho *mọi* nút có nhiều phương án (kể cả nút chỉ khác nhau ở chạy phản thực), thì thế giới là duy nhất. Chứng nhận khi đó chỉ là phát lại O(n), và mọi latch phản thực đều nhận dạng được. Đây chính là nguyên lý record/replay: ghi lại các nguồn bất định.

**Kiểm máy** (`regimes62.py`, thăm dò, 12.000 instance):

| Chế độ | Instance có k_c > 0 | Latch nhận dạng được | Mục log |
|---|---|---|---|
| R0: không ghi | 0% | 41,5% | 0 |
| Rc: ghi giá trị ngẫu nhiên 40% | 31,8% | 62,4% | 30.970 |
| Rb: Rc + giá trị mọi latch có lựa chọn tĩnh | 0% | 77,7% | 57.236 |
| Ra: Rc + provenance mọi latch có lựa chọn tĩnh | 0% | 94,6% | 74.447 |

Ra chưa đạt 100% vì có lựa chọn chỉ khác nhau ở chạy phản thực; bộ kiểm tĩnh chỉ xét factual nên bỏ sót chúng. Muốn đủ thông tin, bất biến phải được định nghĩa trên cả C lẫn C′; điều này chưa kiểm bằng máy. Bộ kiểm trên miền {0,1} là xấp xỉ trên của miền ∏F, nên có thể ghi thừa, nhưng vẫn an toàn.

**Chi phí của I** bằng số lần đọc mơ hồ. Trên trace DeathStarBench (TRACKC61): bằng 0 khi δ ≤ 1 s.

## P4. Cận dưới online (đã sửa sau Codex #0062 lượt 2)

**Dạng tổng quát đã bị bác.** Bản trước khẳng định mọi thuật toán online phải ghi tất cả trừ K lần đọc mơ hồ. Phản ví dụ (Codex): h có hai phương án hằng 0 và 1, hậu duệ duy nhất là d = copy(h). Quan sát d làm AC buộc luôn giá trị của h, nên không cần ghi h. Cận |U| − K vì vậy **không** đúng nói chung.

**Phát biểu còn giữ.** Tồn tại họ instance mà không thuật toán online tất định nào có tỷ số cạnh tranh hữu hạn. Ví dụ:
- mỗi lần đọc mơ hồ h_i có một hậu duệ tương lai tiềm năng d_i = OR(h_i, g_i), với g_i là bit ẩn tự do;
- nếu thuật toán không ghi h_i, kẻ đối kháng quan sát d_i = 1 (luôn khả dĩ nhờ g_i). Khi đó h_i ∈ Hc, F(h_i) = {0, 1}, và h_i có lựa chọn, nên h_i ∈ Z;
- lời giải offline không có quan sát nào thì cần 0 mục log.

Lập luận này chuẩn và cùng loại với #0039. Bảo đảm phi tầm thường cần mô hình xác suất hoặc một hợp đồng truy vấn Q_t.

## P5. Offline với O biết trước

- Số mục provenance tối thiểu để có k_c ≤ K bằng max(0, |Z(O)| − K), và ghi bất kỳ |Z| − K phần tử nào của Z cũng đạt. Bài toán tầm thường.
- Với ghi giá trị, bài toán không đơn điệu (P1), nên không phải set cover chuẩn. Độ phức tạp: chưa phân loại.
- Mục tiêu đủ thông tin (MINLOG, THEORY60) là phần không tầm thường: Σ₂P, giải bằng IHS. Độ khó còn mở.

## P6. Tách hai mục tiêu

- **Đủ thông tin:** lớp tương đương thế giới đồng nhất trên mọi truy vấn trong hợp đồng (#0038; Codex câu 3).
- **Khả giải:** k_c, cộng clone của F.

Bốn kiểu quan hệ:
- R0 khả giải nhưng thiếu thông tin.
- Rc nhiều thông tin hơn nhưng có thể khó.
- Ghi đủ log với F ⊄ M, F ⊄ L thì đủ thông tin mà vẫn coNP-đầy đủ (D).
- Ghi provenance (Ra) cải thiện cả hai.

Không mục tiêu nào kéo theo mục tiêu kia.
