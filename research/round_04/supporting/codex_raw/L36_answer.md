**Phán quyết: REVISE.** C1 đã sửa, cả hai bộ test ngoại tuyến đều đạt. Còn các điểm có thể đảo kết luận hoặc làm phép thử không thực hiện được.

### 1. Bảng tài liệu — mục 3

- **Pandora’s Router:** “không có trạng thái bằng chứng tích luỹ” quá mạnh. Bài có cập nhật giá trị tốt nhất sau mỗi lần mở chuyên gia, và biến thể cập nhật phân phối các chuyên gia còn lại theo quan sát (`2608.20316.txt:325,467–473`). Sửa thành “không tích luỹ bằng chứng văn bản phục vụ QA”.
- **Trace Triage:** số liệu đúng, nhưng mục 1 đánh đồng mốc theo miền với hành động cố định. Bảng 6 cho thấy hành động cố định tốt nhất chỉ đạt **32,9%**, thấp hơn 43,6% tới 10,7 điểm. Chỉ hơn **mốc theo miền** 1,8 điểm. Thu hẹp kết luận tổng quát ở mục 1.
- **D2R-RAG:** số đúng, cần ghi cả LinUCB và Thompson Sampling. FEVER đo ACC, HotpotQA đo EM.
- Doctor-RAG nhận vàng khi suy luận (hình 9). Skill-RAG không có đối chứng định lượng luôn dùng một kỹ năng, dù hình 2B có phân tích biểu diễn khi chỉ tra lại. Mã gọi riêng hai lượt sinh chẩn đoán và chọn (`exp_rag.py:512–544,799`). VOI dùng hệ số cố định không học. Các nhận định này đứng vững.

### 2. Lý thuyết và thuật toán — mục 4.3, 5

**Mệnh đề đúng, hệ quả quá mạnh.** Cần X ban đầu cố định, thành công luôn kết thúc, không có quan sát mới khác kể cả chi phí thực, kết quả mở rộng hay bằng chứng một phần. Hụt vẫn cung cấp thông tin và có thể đổi hành động tối ưu, nhưng lịch trên nhánh toàn hụt tính trước được. Mục 5 không mâu thuẫn nếu tách rõ các trường hợp ngoài giả định.

**MAJOR — cập nhật Bayes sai từ lượt tiếp theo.** `p_m` vẫn là phân phối ban đầu, trong khi `w` đã điều kiện hoá theo hụt. Với một vị trí vàng, đặt \(L_j=1-d\,1_{j\in A}\), \(Z_m=\sum_jp_m(j)L_j\). Cập nhật đồng thời:

\[
p'_m(j)=p_m(j)L_j/Z_m,\quad
w'_m\propto w_m Z_m,\quad
\pi'=\sum_m w'_mp'_m.
\]

Bỏ thành phần \(Z_m=0\). Không giảm xác suất lần nữa. Thêm trạng thái “không có bằng chứng” nếu muốn báo xác suất còn tồn tại. Phân phối đều vẫn giả định có bằng chứng. Với nhiều đoạn vàng, công thức lợi hiện tại chưa đúng tổng quát.

### 3. Phép bác bỏ — mục 5

**Chưa công bằng và chưa phát lại được.** `recov.py:77,86` chỉ lưu hạng vàng tốt nhất từng cách, mất thứ tự và giao giữa các danh sách. Phải lưu hoán vị, độ dài token, tập vàng còn thiếu. Khớp đường cong trên fold huấn luyện. So cùng kích thước lô, tính cả lô cuối, truy vấn hụt và phí mở rộng. Gặp vàng tương ứng \(d=1\), nên phép này chỉ bác bỏ lợi ích xếp lịch trong trường hợp reader hoàn hảo.

### 4. Mã và kiểm toán

- **X2 `recov.py:117–137`:** NoLiMa luôn dưới 30 nhóm, Wiki chỉ dư tối đa 3,3 điểm (tái tính 236/244, ba seed). Vì vậy nhánh **ĐẠT** trên mẫu chính bất khả thi. Khóa riêng quyết định sàng lọc NoLiMa trước chạy.
- **X2:130:** tử số dùng baseline CV, mẫu số dùng baseline tốt nhất toàn mẫu. Có thể đạt ⅓ chỉ nhờ CV chọn sai. Dùng cùng baseline cho tỷ lệ.
- **X1 `cfgx.py:108`:** đảo hạng vẫn dùng `phu`, chưa dùng `phuloc`. Báo cả hai, khóa chỉ số quyết định.
- **`queue_x.sh:5–7`:** lỗi test/chạy vẫn có thể dẫn đến phân tích file cũ. Bật `set -eo pipefail`, kiểm đủ mẫu.
- **Audit §9:** rút khẳng định E2 không bị cắt. Manifest chỉ thống kê log toàn cục, chưa ghép từng request E2 với số token thực xử lý.