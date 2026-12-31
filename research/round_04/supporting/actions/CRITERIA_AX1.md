# AX-1 · can thiệp ghép cặp tại cùng trạng thái (khoá 26/12/2026, trước khi chạy)
Tách biệt với ST-1: mã, cache, đầu ra riêng; không đổi tiêu chí ST-1. **Thăm dò**: 256 câu E2 đều đã dùng để phát triển.

**Trạng thái** (một mỗi câu): vòng hụt đầu tiên → `kẹt` (119 câu); không có → vòng cuối, `xong` (137 câu).
**Nhánh**: A trả lời ngay · O mở đoạn nguồn đã có mảnh · N thêm cùng số đoạn chưa thấy · R suy luận lại, 1024 token · ON mở + 5 đoạn mới · C tiếp tục thật (log).
**Ngân sách khớp**: O và N cùng số đoạn (~456 và ~454 token bằng chứng). R không thêm bằng chứng, tốn thêm đầu ra. ON đắt hơn, báo riêng, không gọi là khớp.

**Hợp lệ**: đủ 256; A trùng nhánh F của E2 ≥95% ở các câu có trạng thái là vòng cuối; mỗi nhánh cắt độ dài ≤5%.
**Phán quyết** (strict, toàn bộ 256, bootstrap theo câu):
1. O, N, R, ON so A: ≥ +3 và cận dưới > 0 → có lợi; cận trên < +3 → không đáng; còn lại chưa kết luận.
2. Chọn hành động theo tầng (kẹt/xong; luật chọn ở nửa kia) so một nhánh cố định tốt nhất (cũng chọn ở nửa kia): ≥ +2 và cận dưới > 0 → phát triển bộ chọn; cận trên < +2 → bỏ bộ chọn, dùng nhánh cố định.
3. O − N phân biệt "đọc lại nguồn cũ" với "thêm ngữ cảnh". Không dùng riêng để phán quyết.
Phụ: sub_em; chấm nghĩa mù trên các cặp lệch (`ax1_blind.md`); số câu sửa đúng / làm hỏng từng nhánh; kết quả riêng ở nhóm kho không chứa dữ kiện, vì đúng ở đó là đoán.
Bốn so sánh ở mục 1 không hiệu chỉnh bội: đây là sàng lọc, không phải xác nhận.

## Sửa theo phản biện Codex 53 (26/12/2026, 20:58; AX-1 chưa có lượt gọi nào). Giả thuyết, nhánh, ngưỡng không đổi
- 39/256 câu có sổ rỗng: O thêm 0 đoạn nhưng N thêm 1, trái điều "cùng số đoạn". Nay N thêm đúng `len(L)`. Với sổ rỗng, A = O = N theo cấu tạo; báo riêng nhóm này.
- Nguồn của mảnh dựng lại bằng `IX.src` đã sửa. Trạng thái: kẹt 115, xong 141 (trước: 119, 137). Token bằng chứng O/N: 467/435.
- Giới hạn còn lại: khoảng tin cậy của bộ chọn không gồm bất định do chọn lại chính sách; kiểm A trùng F chỉ so đúng/sai.
- Đính chính (Codex 55): sau khi dựng lại nguồn, số câu sổ rỗng là **35**, không phải 39.
