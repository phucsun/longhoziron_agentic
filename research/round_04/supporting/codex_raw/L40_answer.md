**REVISE — còn lỗi cần sửa trước xác nhận.**

1. **MAJOR — Sai số vòng, sai mô tả kho.** `carry2.py` in `len(A)//4 = 525`, thực tế **551 vòng** gồm 153 vòng 3 chunk, 346 vòng 4 chunk, 52 vòng 5 chunk. Sửa bằng `len(V)` và sửa tài liệu 38, CRITERIA. Các phép tính AUC và C4 vẫn dùng đủ vòng.

2. **MAJOR — LR chưa phải Bayes cho mục tiêu hiện tại.** `fit` học \(P(non_s\mid y_s,bm_s)\), `bay` dùng để cập nhật \(y_t\), dù \(y_s\ne y_t\) sau khi trích được. Công thức LR và \(P(y)d\) đúng về đại số, nhưng giả định chuyển lịch sử chưa được kiểm. Gọi đây là heuristic LR, hoặc khớp LR theo \(y_t\). Có thể đổi C1a.

3. **MAJOR — `confirm2.sh` chưa kiểm đủ mẫu.** 256 ID duy nhất vẫn qua nếu sai tập ID hoặc đổi thứ tự chia tập. `obs_e2.py` còn âm thầm `continue` khi thiếu vàng. Kiểm đúng danh sách ID, tách biệt train/test và đủ 116 câu sau xử lý trước phán quyết.

4. **MAJOR — Mục 5 quy kết sai tác dụng của quên.** `fixre` còn ép ưu tiên đoạn ít đọc và bỏ thông tin L2 phát hiện trước. Không thể quy toàn bộ 33,2 điểm cho bỏ bằng chứng âm. Với `dx=0`, `quen` bằng greedy từng dòng, nên chi phí riêng của quên là **0**, không phải 0,4 điểm. So trực tiếp `quen − greedy`.

5. **MINOR — `recov.lien` đúng với `run` khi Q không rỗng.** Nếu Q rỗng, `run` không sinh dòng nhưng `du` đòi ID. Loại Q rỗng khỏi tập kỳ vọng. `du` còn bỏ lọt `nhom` Wiki sai. Thêm kiểm và test. `wiki()` vẫn giải mã toàn log trước khi cắt, cần `islice`.

**Các phần đạt:** Không thấy lỗi chọn κ, AUC xử lý hòa, bootstrap ghép theo câu, `lab` hay điều kiện giữ của `phan`. C4 có thêm nhánh “không giữ” chưa ghi trong phụ lục. Các bảng carry, prior và khoảng greedy khớp kết quả trong sai số làm tròn, ngoại trừ số vòng nêu trên.

**Còn nói quá:** “κ dao động quanh 0” thực tế là −0,5 ở 3/5 fold, 0 ở hai fold còn lại. “Chưa có lý do làm nhìn trước” và “mọi chính sách đọc chunk đều thừa” chưa được chứng minh.

Chỉ đọc và kiểm dữ liệu thăm dò. Không mở tập xác nhận, không sửa file, không gọi tác nhân khác hay Ollama/GPU.