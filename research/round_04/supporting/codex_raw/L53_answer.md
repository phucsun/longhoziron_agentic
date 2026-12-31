**Phán quyết: HOÃN DEV-1 và AX-1 để sửa mã trước khi chạy.** Hướng nghiên cứu vẫn đáng thử. Chưa đủ căn cứ bác bỏ luật dừng thích nghi.

Tôi đã chạy `test_loop.py`, tự viết thêm 9 ca bằng model giả, tính lại từ JSONL và chạy P5a/P6. Không sửa file, không gọi model, GPU hay tác nhân khác. Sandbox chặn heredoc nên tôi chạy test tương đương trong bộ nhớ bằng `python3 -c`.

## CRITICAL — ảnh hưởng trực tiếp kết quả

**1. `loop.py`: xem lại giả ở lượt cuối.** Khi lead trả lời lần đầu tại lượt T, `view()` ghi năm đoạn vào `looked`, rồi `continue` thoát vòng. `conclude()` thấy `looked != None` nên không đưa năm đoạn vào prompt. Đáp án ban đầu còn bị thay bằng đáp án từ sổ.

| Test mới | Kết quả thực |
|---|---|
| Hai truy vấn hụt cùng lượt | Đóng đúng |
| Hai hụt rồi truy vấn có nguồn cùng lượt | Không đóng |
| Hỏi lặp một đoạn | Mở một lần, rồi đóng |
| Thẻ đáp án rỗng | Tiếp tục đúng |
| Trả lời lần đầu ở lượt 5 | Ghi xem 5, thực nhận 0 |
| Xem ở lượt 4, hỏi tiếp lượt 5 | Kết luận mất đoạn đã xem |
| Hết 5 lượt chưa trả lời, ans | Nhận 5 đoạn, `looked=None` |
| Hết 5 lượt, check | Không có lời nhắc kiểm |
| T5 trả lời ngay | Đúng |

Sửa bằng cách lưu riêng bằng chứng xem lại, đưa vào lời gọi kết luận cùng đáp án nháp và chỉ dẫn kiểm. Ghi log cả đường hết lượt. Hiện H-a/H-b bị trộn với thay đổi prompt và ngân sách.

**2. `an_dev1.py` không chạy được.** Tôi tái hiện `ModuleNotFoundError: run` ngay tại thư mục `close`, đúng cách `queue_dev1.sh` gọi. Thêm đường dẫn `parser_pilot` hoặc import qua `loop`.

**3. AX-1 không khớp ngân sách như khoá.** 39/256 trạng thái có `L` rỗng. O thêm 0 đoạn, N thêm 1 vì `max(1,len(L))`. `test_ax.py` xác nhận chính hành vi sai này. Trung bình 456/454 token che mất bất cân bằng. Ngoài ra `ax1.load()` dùng `rounds.json` cũ. Dựng lại bằng `IX.src` mới làm thay đổi 32 trạng thái, trong đó 9 đổi thời điểm hoặc tầng, thành **115/141**. Sửa nguồn, dùng `k=len(L)`, báo riêng sổ rỗng và khoá lại tiêu chí.

## MAJOR — kết luận 41/42

- `trigger`, `dissect`, `guard_log` không nhập đoạn mở vào tập dùng tính `new` như `loop.py`. Tôi tính lại với nguồn mới và `new=led−(S∪M)` được **18→12→6**, thay vì 17→6→2. Bảng 22/10/5/18/2 khớp `trigger.txt` lịch sử. Mục 41 đã công khai việc chọn V2 sau khi nhìn dữ liệu đủ rõ.
- `fair_cap` chỉ mở khi biết quỹ đạo gốc còn truy vấn. Đây là thông tin tương lai. Trần đếm truy vấn, T5 đếm lượt lead. Chưa khớp token, số đoạn hay tác động mở lên truy vấn tiếp. Theo file mới, T4+5 mất **0/0** E2/B1. Hạ REJECT thành **không ưu tiên theo mô phỏng**, kiểm vòng kín trước khi bác bỏ.
- Chặn \(2(2N+1)\) đúng nếu kiểm sau từng truy vấn. Mã kiểm cuối lô nên phản ví dụ ba truy vấn ở trên phá lập luận. Thêm kiểm ngay trong `for q`.
- `an_ax` chọn chéo hai nửa hợp lý, nhưng bootstrap không chọn lại chính sách, CI thiếu bất định. Kiểm A/F chỉ so đúng–sai, hai đáp án sai khác nhau vẫn tính trùng. O/N còn khác nhãn prompt và cách xếp đoạn.
- DEV-1 chỉ kiểm tiền tố truy vấn, bỏ qua findings, ghi đè ID trùng, thiếu báo phủ vàng. H-c trộn liên kết với cách viết truy vấn. H-d đo lợi ích tăng trần chung. Khoá cách xử lý khi đồng thời dừng ans, giữ link và đổi trần.

## MINOR — số liệu và diễn giải

- PARSER/B1 khớp thứ tự, lọc unknown và 55.000 ký tự. E2 dùng toàn trace và chọn chữ đậm theo **nhãn vàng**. `loop` bỏ quy tắc này, lệch hqa-29, parity 255/256 và 256/256. Không thấy rò vàng trong quyết định CLOSE. Dùng cùng bộ chấm độc lập cho mọi nhánh.
- 7 câu lấy lại dữ kiện chỉ **5/7 strict đúng**. 26 là phần dư sau loại 36+11, không phải trần khả năng sửa. B1F sửa đúng 7 trong 26. Bảng tiết kiệm và 363/257 khớp.
- 42 mới có 68/55 thiếu vàng, nhưng chỉ **61/50 đã trả lời**. Tiến triển là 422/465 vòng, 61 vòng thêm trích, 460/498 hụt lặp. Không suy ra độc lập hay nhận thức của lead từ độ giao đoạn.
- B1 tính lại đúng nhật ký, không đạt S. P5a strict 3/256, 0/165. P6 4/256 và 21,5% là **sub_em**. Strict 3/256 và 23%. P6 xét thêm `answer` trái định nghĩa khoá, bỏ nó thì báo nhầm strict tăng lên 29,1%.
- Mô tả CGDP, ACE, A-RAG cơ bản phù hợp bản text. Chưa đủ chứng cứ tuyên bố khác biệt mới hoặc vượt các phương pháp gốc.