## 1. Nghiêm trọng nhất — Bốn loại lỗi không xác định được nguyên nhân

`e2_an.py:5–9` phân loại đúng theo CRITERIA, nhưng các nhãn nhân quả vượt quá sức chứng minh của phép đo. F/G/GF đồng thời đổi prompt, lịch sử suy luận, cách trình bày và ngân sách sinh (`e2.py:56–65`).

| Loại | Phản ví dụ | Sửa hậu nghiệm tối thiểu |
|---|---|---|
| 1. Trần model/nhãn | G sai vì đoạn vàng dài chứa nhiều thực thể, nhưng F đúng. | Tách G sai/F đúng. Kiểm tra `gp`, nhãn và lỗi trích đáp án trước khi loại khỏi phân tích kiến trúc. |
| 2. Điều khiển | F đoán đúng bằng kiến thức tham số dù finding thiếu mắt xích. | Đối chiếu từng mắt xích trong `found` với `gp`, đọc `trace` để xác nhận A đã nhận đủ trước khi kết luận. |
| 3. Thiếu bằng chứng | F đã đủ dữ kiện nhưng GF giúp nhờ lặp lại hoặc bổ sung tiêu đề. | Kiểm tra tuần tự truy vấn → `raw` → `found` → `trace`, phân biệt hỏi sai, đọc sót, lọc mất và suy luận sai. |
| 4. Nhiễu lấn át | GF sai vì tăng độ dài hoặc vị trí thông tin, dù mọi finding đều đúng. | Đánh dấu finding mâu thuẫn, sai thực thể, trùng lặp. Kiểm tra `out` bị cắt. Giữ nhãn “GF suy giảm” nếu chưa có đối chứng. |

**Khuyến nghị:** giữ bảng A/F/G/GF như mô tả hành vi, bổ sung kiểm toán thủ công đa nhãn cho toàn bộ câu A sai. Cho phép “chưa xác định”.

## 2. Cao — E2 chưa tái hiện chính xác PARSER

- **Vòng lặp:** `e2.py:14,39–54` dùng 16 vòng, context 16K, ngắt ở 55.000 ký tự. `eval.py:433,456–460,617` mặc định CLI 128 vòng, ngắt ở 120K token. Cần xác minh cấu hình thực nghiệm T7.
- **Chia đoạn và sampling:** `e2.py:14,39` ước lượng token bằng ký tự, temperature đọc bằng 0. Gốc dùng chunk tiền xử lý và mặc định 0,7 (`eval.py:59–67,620,673`).
- **Parse:** `run.py:83–100` thiếu `json_repair`, hỗ trợ tool call hẹp hơn và xử lý sai tên/thiếu tham số khác gốc (`subagent_sp.py:90–115`, `eval.py:147–191,507–533`).
- **Chấm:** Sub_EM và fallback `**` cơ bản khớp. Thẻ `<answer>` lồng hoặc hỏng có thể cho kết quả khác (`run.py:105–106`, `eval.py:300–311`). Chỉ số strict vẫn hưởng fallback chọn bằng nhãn vàng (`e2.py:35–37,66`), nên chấm thêm trực tiếp từ đáp án chưa chọn.

## 3. Cao — Chuỗi dừng là điểm yếu thật, nhưng phát hiện đang bị đếm quá

`subagent_sp.py:49–55,72–74` thực sự bỏ toàn bộ khi server báo `matched_stop`. Nếu server chỉ trả tiền tố bị cắt, `json_repair` có thể cứu được. E2 luôn loại (`e2.py:50`).

Kiểm tra 7 câu đầu thấy **5 JSON, 4 trích dẫn khớp nguyên văn `gp`, 3 trích dẫn vàng phân biệt**. `hqa-1` ghép đoạn bằng `...`, `2wiki-10748` lặp hai lần. `e2_an.py:15` còn chấp nhận `raw_response`.

Q4/temperature có thể ảnh hưởng tần suất phát sinh. Phép thử rẻ nhất là khôi phục finding bị loại, chạy lại riêng F trên câu bị ảnh hưởng. Muốn đo điểm A thực, phát lại từ lượt phân kỳ đầu tiên, tận dụng cache, tính cả thắng và thua.

Giá trị khoa học là đo mất bằng chứng từng phần do giao thức truyền tin trong QA nhiều bước.

## 4. Trung bình — Ngưỡng 5%

13/256 cho khoảng Wilson 95% khoảng **3,0–8,5%**. Hợp lý để sàng lọc, yếu để kết luận hết dư địa. Báo khoảng tin cậy, tách hai tập, và đo mức tăng điểm thực bằng can thiệp ghép cặp trước khi quyết định bỏ hướng.