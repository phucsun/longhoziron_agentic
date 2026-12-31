# 27 · Quyết định về v2 (26/12/2026)

**THU HẸP.** Giữ: ghép fact trước khi xoá, trong trường hợp bằng chứng đến ngược chiều câu hỏi và memory chật. Bỏ: tuyên bố rằng luật "chỉ ghép quan hệ kề nhau trong kế hoạch" là đóng góp, và tuyên bố có ích cho mọi memory bị chật. Chưa đủ để viết paper.

## Phương pháp còn lại
1. Lọc fact theo các quan hệ câu hỏi cần.
2. Khi tràn, xoá trước ứng viên đã nối tới thực thể đầu khác với câu hỏi.
3. Vẫn tràn thì ghép hai fact qua nút trung gian và bỏ nút đó.
4. Vẫn tràn mới xoá ứng viên còn khả thi.

## Bằng chứng
**LLM thật** (gemma3:4b, 40 câu tổng hợp 3 bước, ngân sách 45%, tiêu chí khoá trước): đạt cả bốn điều kiện. Codex tính lại từ dữ liệu gốc, số khớp.

| So sánh | Chênh lệch accuracy, CI95 |
|---|---:|
| Đọc ngược, ghép − không ghép | +0,575 [+0,425; +0,725] |
| Ngẫu nhiên, ghép − không ghép | +0,100 [+0,025; +0,200] |
| Nút dùng lại, ghép − không ghép | 0,000 |

**Mô phỏng trước baseline mạnh nhất** (trích hoàn hảo, seed mới 50000+; baseline ghi chuỗi `x|r|y|s|z` không mất thông tin, có luật xoá ứng viên chết; tỉ lệ còn suy ra được đáp án, ghép / không ghép):

| Tình huống | Ngân sách 45% | Ngân sách 60% |
|---|---:|---:|
| 3 bước, đọc ngược | 0,67 / 0,29 | 0,99 / 0,81 |
| 5 bước, đọc ngược | 0,71 / 0,19 | 1,00 / 0,51 |
| 3 bước, ngẫu nhiên | 0,98 / 0,95 | 1,00 / 0,99 |
| 5 bước, ngẫu nhiên | 0,74 / 0,55 | 0,95 / 0,86 |

Baseline mạnh này **chưa** được chạy với LLM thật.

## Phản biện Codex lượt 3
| Phản biện | Claude kiểm | Hệ quả |
|---|---|---|
| Ghép mù + lọc theo kế hoạch cho memory giống hệt v2 ở ca "nút dùng lại" | Đúng, 40/40 | Bỏ tuyên bố về luật kề nhau. Mức +0,825 so với ghép mù đến từ bộ lọc |
| Ghi chuỗi không mất thông tin hơn hoặc ngang ghép ở thứ tự ngẫu nhiên | Đúng một phần: khi cả hai cùng dùng cách ghi này, ghép vẫn hơn rõ ở đọc ngược và ở 5 bước ngẫu nhiên | Đổi baseline chính |
| (b) mong manh: 4 thắng, 0 thua, McNemar p = 0,125 | Đồng ý | Không dựa vào (b) |
| Nhánh LLM bị cắt cứng và khác định dạng | Đồng ý | Không dùng mức +0,80 làm tuyên bố |

## Novelty
- Phép ghép là JOIN / variable elimination, không mới.
- Sau chín truy vấn chưa thấy memory agent nào dùng quy tắc ghép-trước-khi-xoá. Chưa đủ để nói là chưa ai làm.
- Phải so với: Context Language Models 2609.37725, LCLM 2606.09659, MHM-LRU 2607.01523, ReMemR1 2509.23040, và 2607.17545.

## Phép thử quyết định
MuSiQue validation có 814 câu chuỗi thẳng 3–4 bước. Trong 273 câu (34%), hai bằng chứng nối được với nhau xuất hiện trước bằng chứng đầu chuỗi. Thứ tự đoạn trong MuSiQue có thể đã bị xáo, nên con số này không nói gì về tài liệu tự nhiên.
- 100 câu lấy từ 273 câu này, giữ thứ tự gốc, có đoạn nhiễu.
- Đối thủ: ghi chuỗi không mất thông tin + luật xoá ứng viên chết; ghép mù + lọc; LLM tự viết lại, cùng định dạng.
- **Tiếp tục** khi exact match tăng ≥ 10 điểm so với đối thủ mạnh nhất không ghép, CI95 loại 0. **Bỏ** nếu không đạt.
- Rủi ro lớn nhất: đoạn nhiễu có thể không tạo ra ứng viên cạnh tranh, khi đó memory không chật và ghép vô dụng.

## Giới hạn
Dữ liệu tổng hợp, một model 4B, kế hoạch câu hỏi cho sẵn (gemma3:4b tự rút sai), 3 quan hệ cố định.
