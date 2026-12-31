**Phán quyết: còn 5 điểm có thể đổi kết luận.** Chưa cần dừng DEV-2, nhưng cần sửa hai điểm đầu trước khi diễn giải kết quả.

1. **T5-last chưa nhất quán với phép đo tĩnh.** Trong `loop.py:72`, tạo một vòng có hai mảnh theo thứ tự `one`, `two`, cho `cand=''` hoặc dài 13 từ. Nhánh thật chọn `one`, còn `simple.py` chọn `two` vì đảo toàn bộ danh sách. Sửa bằng đảo cả thứ tự mảnh trong vòng, hoặc thống nhất quy ước rồi tính lại bảng.

2. **Tiêu chí hợp lệ DEV-1 chưa được kiểm độc lập.** `an_dev2.py` chạy trực tiếp vẫn báo hợp lệ nếu 100 ID và tiền tố khớp nhưng DEV-1 có 6 ca `context_full`, hoặc T5-link không hợp lệ. `queue_dev2.sh` đã chặn trường hợp chạy tuần tự thông thường. Sửa bằng dùng chung hàm kiểm DEV-1 với bộ phân tích DEV-2.

3. **Mục 1 và 4 đánh đồng đáp án vàng với đáp án sắp nhận.** `simple.py` đặt `cand=Z[-1]` trên MuSiQue. Mức 211/222 chỉ chứng minh hiệu quả khi biết cầu nối vàng. Thay cầu nối bằng tiêu đề thì last bằng chung, 79/222. Hạ câu “nhận sớm nghĩa là…” thành giả thuyết.

4. **Mục 3 kết luận sai mức về nút thắt.** Ghép `plan_gapP/G.json` theo ID và k, trên 52 kế hoạch đọc được, P báo yếu 51/52, G đạt 52/52, nhưng phủ tương ứng 37/52 và 44/52. Chênh lệch báo yếu chủ yếu do parser. Chưa chứng minh bước điền làm được hay bước tách là nút thắt. Billy Boy cũng xuất hiện ở cả hai bản `smoke40`, không chứng minh tác động của việc thấy đáp án.

5. **Mục 6 trái quy tắc xung đột.** Orac−check <4 hoặc phủ không hơn chưa đủ để loại khi ent đạt cả hai ngưỡng điểm. Ghi đúng nhánh không kết luận của `route()`.

**Đã kiểm đạt:** `cover(at=0)` trả 1/1 dù vòng sau ghi nguồn, `first=null` giữ dự đoán, AX-1 báo sổ rỗng. Số dense, cues, prov và P4 khớp, kể cả P4 gán chặt.