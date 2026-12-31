# PROTOCOL61 — xác nhận có kiểm soát #0061 (khóa trước khi chạy)

Mã: `exp61.py`, phụ thuộc `async58/{dich58,hid58}.py`, `async59/hid59.py`, `async60/{obs60,act60}.py`. Khóa sha256 ở `lock61.sha256`.
Seed mới: chuỗi `E1-61-<seed>-<n>` và `E2-61-<seed>-<n>`, seed ∈ {a, b, c, d}. Không dùng seed nào của #0058–#0060.
Giới hạn thời gian: CAP = 20 s cho mỗi phương pháp trên mỗi instance. Chạy 4 tiến trình song song, `OMP_NUM_THREADS=1`.

## E1 · MINLOG
- **Bộ sinh:** n ∈ {20, 40}, quan sát 40%; họ hàm affine, monotone hoặc andor_xor; 1–3 phương án mỗi nút, đọc trùng 0,3. Hai latch phản thực bắt buộc, giá trị lấy từ một thế giới phản thực ngẫu nhiên. Bỏ instance không có thế giới.
- **Cỡ mẫu:** N = 40 cho mỗi (seed, n), tổng 320 instance.
- **Phương pháp:**
  - IHS (obs60);
  - ENUM: liệt kê tập con theo kích thước, kèm SAT gia tăng; chính xác;
  - GREEDY: chọn ứng viên xuất hiện nhiều nhất trong các D đã thu; không bảo đảm tối ưu.
- **Tiêu chí khóa:**
  - P1 (bác bỏ nếu sai): trên mọi instance cả IHS và ENUM xong trong CAP, |S_IHS| = |S_ENUM|, kể cả trường hợp "không quyết định được" (−1).
  - P2: tỷ lệ IHS xong trong CAP ≥ tỷ lệ ENUM xong, ở mỗi n.
  - P3: ở n = 40, trên các instance có |S*| ≥ 2 mà cả hai xong, trung vị thời gian IHS < trung vị ENUM.
  - Báo cáo, không có ngưỡng: tỷ lệ GREEDY dư so với tối ưu; tỷ lệ không quyết định được; phân phối |S*|.

## E2 · Nhiều truy vấn (chế độ Codex đề xuất)
- **Bộ sinh:** n ∈ {30, 60}, quan sát ∈ {0,3; 0,5}, họ affine hoặc monotone. N = 25 cho mỗi (seed, n), tổng 200 instance.
- **Phương pháp:**
  - IDENTIFY cho mọi latch bằng SAT gia tăng: 2n lệnh gọi có assumption trên một solver;
  - SCR dùng chung nới lỏng gốc, chỉ tinh chỉnh các latch chưa giải quyết.
- **Tiêu chí khóa:**
  - Q1 (bác bỏ nếu sai): kết quả trùng 100% trên các instance cả hai xong.
  - Q2, giả thuyết Codex: ở n = 60, trung vị thời gian SCR < trung vị SAT. Nếu sai thì ghi "giả thuyết bị bác", không đổi tiêu chí.
  - Báo cáo thêm: tỷ lệ timeout; số latch được nhận dạng.

## Thống kê
Trung vị và khoảng tứ phân vị. Kiểm dấu (sign test) theo cặp cho P3 và Q2, báo p-value hai phía; không dùng p-value làm tiêu chí. Không loại instance sau khi đã chạy.

## Điều kiện bác bỏ chung
Bất kỳ sai lệch nào ở P1 hoặc Q1 nghĩa là phải tìm lỗi trước mọi kết luận khác.

## Sửa đổi 0 (trước mọi lần chạy chính thức)
- Bỏ `cbrute` khỏi dòng import (ImportError), không đổi logic.
- Chạy khói với seed `smoke` (không thuộc protocol), 2 instance mỗi thực nghiệm.
- Khóa lại `lock61.sha256`.
