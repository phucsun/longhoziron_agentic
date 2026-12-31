**Kết luận:** Ba lỗi L89 đã được sửa trong phạm vi thí nghiệm. Vét cạn độc lập xác nhận 1.314/1.314. Số liệu mục 6.5 khớp JSONL. Còn một giới hạn biểu diễn và một số tuyên bố quá mạnh.

### 1. F5c — đã chạy

- **M1:** BFS tìm đủ `d` trong phản ví dụ L89. `sk` lấy cả khóa và input chuỗi.
- **M2:** `PB` cố định ở học và truy vấn, cho đúng `int(x>=2)` trên miền 0–6. Không thấy lỗi mới ở `NO[k]` với cách `units` hiện chia đơn vị.
- **Giới hạn:** Đã thử `tab=['item']` với input khác rỗng. `units` trả một đơn vị `k=None`, kể cả khi ghi vào khóa `a`. Vì vậy sửa `sk` đúng nhưng chưa chứng minh hỗ trợ đơn vị đồng thời có khóa riêng và input. Nếu cần trường hợp ấy, phải sửa biểu diễn đơn vị.

Tôi viết oracle độc lập trong bộ nhớ, tự dựng đặc trưng, mặt nạ ngoại lệ, biểu thức đầu ra và liệt kê ngưỡng, không gọi `feats/forms/options` để tính đáp án chuẩn.

| Seed | Bài | Oracle chứng nhận | Bất đồng F5c |
|---|---:|---:|---:|
| 1 | 1.312 | 422 | 0 |
| 2 | 1.312 | 449 | 0 |
| 3 | 1.312 | 443 | 0 |

### 2. Chấm chặt — kiểm mã

`ct` giữ thời điểm từng ô, chấm cả ô giữ nguyên và kiểm thay đổi ngoài `ct`. Đúng với lịch hiện tại. Hằng `30` vẫn còn, nhưng đã kiểm cả 240 ca đều có vị trí agent `(30,31,32)`. JSONL thiếu `ct` và trạng thái nên chưa thể tái chấm độc lập.

### 3. Mục 6.5 — đã tính lại

Khớp toàn bộ bảng và khoảng bootstrap. Chênh lệch **+8,96 [7,26;10,83]** và **+3,14 [0,63;5,79]** điểm. `f5c-c` sai bốn ô trong hai ca `(1301,15)`, `(1310,2)`. Kém `mien-c` 11,00 điểm.

### 4. Câu còn quá mức — suy luận

- **§3–4:** M2 cần thêm điều kiện `fit` bao ngoài nghiệm thật, nội dung ngoại lệ độc lập ngưỡng, M1 đúng. “Luôn có lời giải” cần phân biệt tồn tại với tìm được trong ngân sách.
- **§6.5:** “Chính là bản hai thời điểm” cần chứng minh tương đương khi thành phần chưa chốt chứa ô agent cần bù.
- **§8–9:** M4 không bảo đảm trạng thái ghép đạt tới toàn cục. Độ phức tạp tuyến tính bỏ qua duyệt mức và gọi lại `fit`.
- **§10:** 39% dùng `-t` với τ riêng từng hành động, chưa phải đối chứng một τ chung. Không đóng dưới min chưa tự chứng minh nhiều nghiệm cực đại.

### Core Methodological Contribution

Bằng chứng củng cố suy luận hậu tố cố định và lựa chọn thời điểm theo thành phần. Chưa có bảo đảm ghép qua phụ thuộc đọc.