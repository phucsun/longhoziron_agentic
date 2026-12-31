## 1. Tái lập độc lập

Viết lại phần tính chi phí và bootstrap, dùng seed 73, 2.000 mẫu, giữ đủ bốn mức phủ 95–98%.

| So với | Ước lượng | Khoảng 95% | Mẫu hợp lệ |
|---|---:|---:|---:|
| M0 | −17,81% | [−27,56; −0,88] | 1997 |
| M0 + cắt vòng 6 | −14,33% | [−19,76; −0,38] | 1434 |

**Khớp kết quả.** Cận trên vẫn nhạy với seed.

## 2. Điểm cần sửa

- Mục 5, 7 và `research_log.md` thiếu giới hạn quan trọng. `mech.py` chỉ xét **sáu vòng đầu**, dựng lại sổ. Mức mất 9% không hoàn toàn cùng điều kiện với 95,9% của thước cũ. Đọc vét trong `mech.py` cũng khác RA thực tế.
- Mục 7 suy ra R5 không kém thì “reader và cổng đọc đều thừa” là quá mạnh. P8 so R5 với RA, chưa tách riêng hai thành phần.
- H2–H3 vẫn nên dùng “chưa thấy là nút thắt”.
- Hàng audit `cover.py` nên phân biệt lượt 49 kiểm bản cũ với lần tái lập bản mới.

## 3. Trùng câu theo từng cặp

Gộp các tập đồng nhất cả ID và nội dung.

| Nhóm | Tập |
|---|---|
| A | E2 = ST-1 |
| B | P8 14K 0–140 = recov Wiki |
| C | P8 14K 140–256 |
| D | P8 112K = P7 |
| E | sensitivity = cfgx |
| F | P9 = recov NoLiMa |

Ma trận **ID/nội dung duy nhất**, số đơn nghĩa là hai cách đếm bằng nhau.

| | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| A |256|140|116|0|24|0|
| B ||140|0|0|24|0|
| C |||116|0|0|0|
| D ||||24|0|0|
| E |||||24|0|
| F ||||||58/24|

**116 câu xác nhận P8 đã được dùng trong phân tích E2 và ST-1 dự kiến.** Không thể coi là tập hoàn toàn chưa từng xem cho ST-2.

Không sửa file, không gọi model/GPU hay tác nhân khác.