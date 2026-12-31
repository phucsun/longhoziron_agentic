# Phản biện bản tích hợp EXEC-13

**Kết luận: giữ REFINE.** K1–K3 đạt theo tiêu chí đã khóa. Tuy nhiên, mệnh đề đúng đắn ở mục 5 hiện **sai trong H0 như được phát biểu**, và thí nghiệm chưa tách được lợi ích của chạy theo tập khỏi lợi ích của việc ước lượng lại ngưỡng.

## 1. Nghiêm trọng nhất — Ba phản ví dụ phá mệnh đề đúng đắn

**Đã chạy tái hiện cả ba trên `setexec.py`.**

**1.1. Mất thứ tự ghi — `outs`, `query`, nhóm `D`.**

Một nhánh ghi cùng ô lần lượt `[0,1]`, nhánh kia `[1,0]`. Hai danh sách có cùng khóa sau `sorted(map(json.dumps,W))`. Thuật toán giữ danh sách đầu tiên, gộp hai hộp, trả duy nhất 0 dù cơ chế thật trả 1.

Sửa tối thiểu bằng cách giữ thứ tự ghi, hoặc gộp theo trạng thái sau `put`. Nếu môi trường cấm ghi trùng ô trong một sự kiện, phải thêm giả định đó vào H0.

**1.2. Trạng thái bằng nhau nhưng hành vi tương lai khác — `query`, khóa `kk`.**

Hai nhánh tạo hai trường khác nhau theo thứ tự đảo ngược. Sự kiện tiếp theo đọc `next(iter(row))`. Python phân biệt thứ tự chèn, còn `sort_keys=True` xóa thông tin này. Tôi tái hiện kết quả duy nhất 4 dù nhánh thật trả 3.

Sửa bằng cách bảo toàn thứ tự hoặc giới hạn chương trình vào các phép đọc bất biến theo thứ tự. Điều kiện toán học cần thiết là quan hệ tương đương dùng để gộp phải được bảo toàn qua mọi chuyển trạng thái tiếp theo.

**1.3. Phép trừ làm mất thông tin — `build.g`.**

So sánh `x > float(2**53)`. Lịch sử `x=2**53` cho False. Truy vấn `x=2**53+1` cho True theo Python, nhưng cả hai hiệu đều là `0.0`. Thuật toán chứng nhận False.

Sửa bằng miền số nguyên chính xác hoặc số hữu tỉ biểu diễn chính xác toán hạng và hiệu.

**Các phần còn lại qua kiểm tra bằng lập luận:**

- DFS `c,pos` duyệt đúng cây lựa chọn hữu hạn nếu hàm thuần, tất định, không sửa đầu vào.
- Biên bằng nhau đúng với quy ước phía cao `d≥θ`. Với `>` và `≤`, cần mô tả ngưỡng dưới dạng lát cắt có biên mở/đóng hoặc giới hạn miền nguyên.
- `hull` bỏ khóa thiếu là bảo thủ. Tách hằng số dùng chung thành các ngưỡng độc lập cũng bảo thủ, miễn từng vị trí giữ cùng ngưỡng qua mọi lần chạy.
- `min/max` chỉ đúng nếu độ dịch thay đổi **quyết định chọn toán hạng**, giữ nguyên giá trị toán hạng. `min(x,60)` thành `min(x,70)` nằm ngoài khả năng này.
- Nhánh lỗi trong truy vấn dẫn tới từ chối, an toàn. `main` ghi đè `bad` qua nhiều lịch sử, cần cộng dồn và chặn chứng nhận khi có vi phạm.

Chưa có bằng chứng ba phản ví dụ trên xuất hiện trong 800 ca.

## 2. Nghiêm trọng — Chưa xác định nguồn lợi ích thuật toán

**Mục 8, `exec13.py:one`.** Tôi tính lại 122 ca `own_replay` từ chối nhưng `set_own` nhận đúng. **115 ca thực sự sửa đáp án sai, 7 ca chương trình ban đầu đã đúng phản thực.** K3 vẫn đạt. Cần sửa diễn giải.

Phản biện mạnh nhất là một thuật toán đơn giản hơn cũng có thể đạt kết quả tương tự. Học ngưỡng từ ghi thật trên cả hai lịch sử, chọn **một nghiệm khả thi**, rồi chạy phản thực thông thường. Đối chứng này tách lợi ích hiệu chỉnh tham số khỏi lợi ích giữ nhiều giả thuyết. Hiện chưa có.

Dùng ghi thật của vết mới hợp lệ theo mục 1. Tuy nhiên `ranges(...,P,sk)` dùng luật thật để dựng trạng thái phản thực cho đối chứng miền giá trị. Đây là rò rỉ oracle riêng ở đối chứng, chiều ảnh hưởng chưa xác định. Thay bằng chương trình suy ra. `cov` và `glob` chỉ học từ nguồn, nên bổ sung phiên bản dùng cùng bằng chứng vết mới. `glob` còn kiểm độ rộng khoảng trên các vị trí đã gặp, chưa chứng minh nhận dạng toàn cục.

## 3. Quan trọng — Thống kê và diễn giải bằng chứng

**Đã chạy lại** `an13.py`, `an13b.py` và tổng hợp trực tiếp hai JSONL. Bảng nhận/sai, khoảng bootstrap hai chiều [−1,0; +23,6], 101 ca, 18.062/18.601 ô và 121/539 đều khớp. Có vài điểm cần sửa:

- Mục 6.3, cận một phía `1−0,05^(1/8)=31,23%` đúng có điều kiện trên cơ chế có nhận, giả định độc lập và cùng phân phối. Bốn lỗi `own_replay` đều là **cùng truy vấn (908,16)**. Không suy rộng thành bốn thất bại độc lập.
- Thiếu K4 đã khóa. `union_own` nhận 43/200, sai 0. `agree_own` nhận 29/200, sai 1.
- `exec13.py:chua` kiểm từng ô riêng và tự trả đúng khi có ≥40 trạng thái. Không chứng minh tập chứa trạng thái thật. So trực tiếp toàn trạng thái trước khi cắt.
- `an13.py` trên dev lỗi `KeyError: h` sau khi in bảng vì cả 700 bản ghi thiếu khóa này.
- `cautruc13.py` xác nhận 305 sai khác `qty,stock`, chưa xác nhận nguyên nhân thiếu trần. `loi102.py` phân loại bằng seed. Chưa đủ căn cứ nhân quả. Chưa kiểm độc lập 322 nhân chứng vì thiếu đầu ra tương ứng trong danh sách được phép đọc.

## 4. Chi phí — Mục 6.4–6.5

Số USD khớp `chiphi.txt`. Token 240 của `PROG_H` là 5.806 thay vì 5.805. So sánh hợp lệ như ngoại suy chi phí model. Chưa chứng minh chi phí trên mỗi phục hồi đúng được chứng nhận vì thiếu tỷ lệ từ chối theo K, chi phí thực thi và đối chứng hỏi gộp. Thời gian 5/19/57 ms lấy từ một chương trình mỗi N.

## Core Methodological Contribution — Một bước kế tiếp

**Thay mục 10 bằng thí nghiệm đối chiếu version space chính xác trên H0**, sử dụng SMT tìm hai nghiệm cùng khớp nhật ký nhưng bất đồng ở ô đích. So với chọn một nghiệm và thuật toán lấy bao hiện tại trên cùng dữ liệu.

Thí nghiệm này phân biệt ba nguyên nhân mất độ phủ: cấu trúc bất khả thi, bất định thực sự và mất tương quan do lấy bao. Mở cấu trúc ngay sẽ trộn cả ba.

Đóng góp hiện có là chứng nhận phản thực nhiều bước từ ghi quan sát được. Tính mới thuật toán so với nguyên lý nhất trí kết hợp thực thi ký hiệu vẫn chưa được xác lập.