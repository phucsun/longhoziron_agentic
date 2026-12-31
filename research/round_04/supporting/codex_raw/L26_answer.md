# Kiểm toán độc lập PARSER

**Kết luận: chưa nên tin kết quả để quyết định bỏ reader hoặc hướng C/D.** Có một lỗi nghiêm trọng trong P7 bổ sung, cùng một số sai lệch có thể thay đổi kết luận P4 và P8.

Tôi đã chạy Python chỉ đọc trên CPU, chốt 159 câu E2, 602 truy vấn, 2.297 phản hồi reader. Không sửa file, không gọi mạng, Ollama, GPU hay tác nhân khác.

## 1. Đối chiếu PARSER gốc

Đã trích hàm bằng AST và chạy so sánh.

| Phép kiểm | Số khác |
|---|---:|
| Parse tool call trên trace | 0/159 |
| Truy vấn so với log | 0/159 |
| Parse reader trước lọc, dùng stub JSON | 2/2.297 |
| Parse reader sau lọc E2 | 0/2.297 |
| Finding tái dựng so với log | 0/2.297 |
| Trích đáp án A | 1/159 |
| Sub_EM gốc A | 0/159 |
| Sub_EM F/G/GF | 0/477 |
| Chunk với cùng bộ đếm token giả lập nguyên | 0/159 |

- **MAJOR — `e2.py:14,40–55`, `run.py:115`.** Gốc dùng tokenizer thật, giới hạn 120.000 token; E2 dùng ký tự/3,75, cửa sổ 16.384 token, ngắt ở 55.000 ký tự. Chunk đầu còn cộng thừa một token. Có 14/159 câu hết lượt. Có thể làm giảm điểm và thay đổi vị trí bằng chứng. Dùng tokenizer thật, sửa bộ đếm đầu, ghi nhận truncation.
- **MINOR — `run.py:105–106`.** `hqa-30` trích sai do thẻ lồng nhau. Gốc lấy thẻ mở cuối trước thẻ đóng cuối. Chưa đổi Sub_EM. Dùng nguyên hàm gốc.
- **MAJOR — `e2.py:56`.** `gold_chunk` sai 8/334 đoạn do chỉ số Paragraph bắt đầu từ 1. Sửa thành `g+1`. Các phép dùng trực tiếp `gp` không chịu lỗi này.

Prompt hệ thống và reader khớp. Cách nối phản hồi tương ứng template khi đọc mã. Chưa xác minh tương đương từng token, vì thiếu tokenizer đúng model và `json_repair`. Gốc dừng ngay khi gặp chuỗi Unknown, E2 lọc sau sinh.

## 2. B1

| Phân loại | Số |
|---|---:|
| Toàn bộ phản hồi Unknown, bị loại | 1.434 |
| JSON hợp lệ có evidence, giữ | 861 |
| JSON lỗi được regex cứu, giữ | 2 |
| Giữ thêm so với E2 | 185 |
| Có answer là Unknown | 179 |
| Evidence không định vị được bằng `paras()` | 42 |

**MINOR — `e2.py:51`, `p7_long.py:22`, `p8_closed.py:31`.** Regex kiểm tiền tố thay vì toàn chuỗi. Quan sát **0 trường hợp loại nhầm**. Hai JSON lỗi ở `hqa-29`, `2wiki-4499` trái yêu cầu nếu bắt buộc JSON hợp lệ. Sửa bằng `fullmatch` và phân biệt JSON sửa được. Có 241/863 evidence không xuất hiện nguyên văn trong đoạn, nên không thể mặc định mọi finding là trích dẫn chính xác.

## 3. BM25, ánh xạ và lỗi kiến trúc

BM25 tham chiếu độc lập cho sai số vượt \(10^{-8}\) bằng **0** trên 602 truy vấn E2 và 24 câu dài, ở cả ba implementation khi cấp đúng đầu vào. Bộ chấm độc lập khớp 636/636 kết quả.

- **CRITICAL — `p7_supp.py:10,22`, `norag.py:4`, `gain_read.py:3`.** Tách `Document` trên chunk đã đổi thành `Paragraph`. Chạy 24 câu dài chỉ thu **607 thay vì 19.200 đoạn**, chỉ một phần tử trùng nguyên đoạn nguồn. Làm sụp recall BM25 đoạn, phá sổ đã gửi, phóng đại lợi ích reader. Dùng splitter của `p8_closed.py:21`. P7 chính và P8 không mắc lỗi này.
- **MAJOR — `p4_setreader.py:24–32`.** `paras()` dùng tập từ, bỏ thứ tự và số lần xuất hiện. Thử `"alpha"` lặp năm lần vẫn khớp đoạn chỉ có một `alpha`. Có 42 finding không định vị. Có thể tăng recall giả hoặc bỏ sót, ảnh hưởng P4–P8. Ưu tiên khớp chuỗi liên tiếp, kiểm tay ca mơ hồ.
- **MAJOR — `p4_setreader.py:38–47`.** So 512 với 1.024 token, bỏ 32/922 lượt do khử truy vấn lặp, đếm ký tự Unknown bất đối xứng. Có thể ưu ái recall danh sách và phóng đại chi phí. Chạy đối chứng cùng ngân sách, cùng quy tắc đếm.
- **MINOR — `micro.py:12–20,33`.** M1 chỉ hai ca thay vì bốn, có 4 và 2 truy vấn lead. M2 đúng 36 câu nhưng tiền tố trung tính không bảo đảm dài bằng nhau. Ghép theo token, chỉ diễn giải thăm dò.
- **MAJOR — `p8_closed.py:13,52–65`.** Strict lưu sau cứu bằng vàng, khác tiêu chí strict E2, đã đổi 1/159 điểm A. Tính strict trực tiếp từ thẻ. `supp_e2.txt:1` còn cho thấy 144 câu đã được phân tích, vượt mốc khóa 140 bốn câu. Cần xác minh thời điểm trước khi gọi 116 câu là chưa xem.
- **MAJOR — `p7_long.py:29,46–47`, `sa.py:3–4`.** Thiếu chặn mẫu thiếu hoặc rỗng. Ngân sách 25% thực tế 163/607 chunk, tức 26,85%. Chặn kết luận khi thiếu mẫu, báo tỷ lệ thực.

`evidence_idx` phù hợp zero-based. Tiêu đề xuất hiện trong câu hỏi 191 so với 6 khi trừ một trên 296 đoạn ngắn, 35 so với 0 trên 61 đoạn dài.

## 4. Tự tính lại E2

| Chỉ số | Kết quả |
|---|---:|
| Reader theo B1 phát lại | 295/334 (88,3%) |
| Reader thực tới lead E2 | 288/334 (86,2%) |
| BM25 top-5 mỗi truy vấn | 316/334 (94,6%) |
| BM25 bỏ đoạn đã gửi | 317/334 (94,9%) |
| Im lặng B1 | 62,4% |
| Chỉ reader có | 5 đoạn |
| Chỉ BM25 có | 26 đoạn |

Đây là phát lại truy vấn cố định. Chưa chứng minh reader thừa trong vòng khép kín.

**Chỉ đọc** hàng đợi `queue_p4.sh:3–4`, thấy chờ 256 dòng rồi chạy P4, không thấy toàn chuỗi còn lại trong file này. Chưa kiểm được kết quả B1/P4/P7/P8 thực chạy.