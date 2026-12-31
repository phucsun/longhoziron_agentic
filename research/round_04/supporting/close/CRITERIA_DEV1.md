# DEV-1 · xem nguồn trước khi nhận đáp án (khoá 26/12/2026, trước khi chạy)
**Dữ liệu:** MuSiQue 16K `diag`, 100 câu, tập **phát triển**. Tập xác nhận 397 câu không được mở.
**Nhánh** (`actions/loop.py`, chung model, prompt, cache; phần đầu quỹ đạo trùng hệt nhau):
B1F (16 vòng) · T5 (trần 5 + ép trả lời) · T5-check (chỉ nhắc kiểm lại, không đưa đoạn) · T5-ans (đưa 5 đoạn BM25 theo câu hỏi + đáp án con) · T5-link (đưa 5 đoạn theo liên kết thực thể).
Mỗi nhánh xem lại đúng một lần. ans và link cùng đúng 5 đoạn. Không dùng cổng đọc, để không trộn hai thay đổi.

**Giả thuyết phân biệt**
- H-a (dừng sớm vì chưa xem nguồn): ans > check và ans > T5.
- H-b (chỉ cần nhắc suy nghĩ lại): check ≈ ans > T5.
- H-c (liên kết thực thể có giá trị riêng): link > ans.
- H-d (đọc dài có ích): B1F > T5.

**Quy tắc chọn đường đi** (đây là sàng lọc: 100 câu chỉ phát hiện được chênh cỡ 9–13 điểm)
1. ans − T5 ≥ +4 và ans − check ≥ +2 → đưa T5-ans vào ST-2.
2. ans − T5 ≤ 0 → dừng hướng "xem trước khi nhận".
3. Giữa hai mức trên → không đưa vào ST-2 với tên cải tiến; chỉ mổ lỗi.
4. link − ans ≥ +4 → giữ link; ngược lại bỏ link, dùng BM25.
5. B1F − T5 ≥ +4 → trần 5 quá chặt cho 3–4 chặng; đặt lại trần **trên diag**, trước khi khoá ST-2.
Hợp lệ: đủ 100 câu mỗi nhánh; phần đầu quỹ đạo T5 trùng B1F ≥95%; mỗi nhánh có ≤5% câu lỗi ngữ cảnh.
Báo: strict, F1 theo từ, token vào/ra, lượt đọc, sửa đúng/làm hỏng, tỉ lệ đoạn vàng chặng thiếu có trong 5 đoạn, đổi đáp án sau khi xem.

## Sửa lỗi mã trước khi chạy (26/12/2026, 20:47; DEV-1 chưa có lượt gọi nào)
Giả thuyết, nhánh và ngưỡng **không đổi**. `IX.src()` trong `actions/loop.py` coi một đoạn là "đã trích" khi trùng chỉ một chuỗi 5 từ, nên gán nhầm 14% số đoạn (E2: 99/724).
Đoạn bị gán nhầm sẽ bị loại khỏi 5 đoạn đưa ra xem, trái với định nghĩa "đoạn chưa xem" ở trên. Trên log E2, 5 đoạn bù đủ nguồn cho 41/68 câu với mã cũ và 62/68 với mã sửa.
Bản cũ: `close/loop_v3_truoc_sua_nguon.py`. Test: `test_loop.py`, `test_ax.py`, `parity.py` (PARSER 255/256, B1 256/256 như trước).

## Sửa theo phản biện Codex 53 (20:58; vẫn chưa có lượt gọi nào). Giả thuyết, nhánh, ngưỡng không đổi
- Trả lời lần đầu đúng ở lượt trần: mã cũ ghi là "đã xem 5 đoạn" nhưng không đưa đoạn nào cho model. Nay lượt xem lại không tính vào trần; nếu sau khi xem model còn muốn tra mà đã hết trần thì kết luận từ sổ **kèm** các đoạn đã xem.
- Xem rồi hỏi tiếp tới hết lượt: nay lời gọi kết luận vẫn có các đoạn đã xem. Hết lượt mà chưa trả lời: ghi log `looked.first=null`. T5-check ở trường hợp này không có đáp án để kiểm nên giống T5.
- `an_dev1.py` từng không chạy được vì thiếu đường dẫn. Nay so cả truy vấn lẫn mảnh ở phần đầu quỹ đạo, bắt ID trùng.
- Thứ tự áp quy tắc nếu nhiều quy tắc cùng đúng: 5 (trần) → 1–3 (ans) → 4 (link). Quy tắc 2 dừng ans thì link chỉ được báo, không tự đưa vào ST-2.
- Đính chính (Codex 55): 41/68 → 62/68 là của bản gán nguồn chặt. Bản đang chạy có thêm bước dự phòng "đoạn khớp nhất"; theo định nghĩa của chính nó là 55/61, theo định nghĩa chặt là 51/68. 14% là mức lệch giữa hai quy tắc, chưa phải tỉ lệ sai đã kiểm bằng tay.
- `conclude()` giữ các đoạn đã xem nhưng không kèm đáp án nháp hay lời nhắc kiểm. Vì vậy check − T5 không cô lập hoàn toàn "suy luận thêm".
