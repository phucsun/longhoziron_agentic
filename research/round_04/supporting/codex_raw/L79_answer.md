**MAJOR — Ý 2 chưa áp dụng đủ luật khóa.** Khi đổi sang strict chỉ dùng thẻ `answer`, RA hơn R5 **15 thắng, 5 thua, p = 0,0414** (kiểm định dấu hai phía, tự tính lại). Tuy nhiên RA so B1 có CI [−5,2; +5,2], vẫn không đạt cận dưới > −5. Vì vậy **vẫn BỎ RA**, không đảo quyết định. Cần ghi rõ p = 1 chỉ thuộc Sub_EM gốc. (`CRITERIA.md:42–45`, `p8_an.txt:16–19,31`).

**MAJOR — Ý 4 đánh đồng khớp chuỗi với có bằng chứng.** Đọc trực tiếp `p8_R5_14k.jsonl`:

| Dòng | Ca | Quan sát |
|---|---|---|
| 3 | hqa-111 | `passage_76` ghi rõ “three centuries”. |
| 10 | 2wiki-6883 | `passage_90` nói về nghĩa trang Anglo-Saxon, khớp `THA` trong “that”. |
| 26 | 2wiki-7814 | `passage_24` khớp tên Samsu-iluna ngay trong câu hỏi. |
| 31 | hqa-128 | `passage_12` ghi rõ địa điểm đúng ngay truy vấn đầu. |
| 44 | 2wiki-12036 | `passage_90` khớp `no` trong “Honorary”. |

Nên viết **21/21 khớp Sub_EM trong ba truy vấn đầu, chưa xác nhận bao nhiêu ca đủ bằng chứng**. Có 19/21 `max_iter`, 2/21 `context_full`, 19/21 có truy vấn rỗng. Giả thuyết thông báo gây hiểu nhầm có cơ sở, đặc biệt hqa-128, nhưng chưa chứng minh nhân quả. (`p8_closed.py:28–30,46–55`, `p8_sau.py:5–15`).

**MINOR — Ý 1 đúng.** R5 chưa kết luận, các CI đã nêu đúng. Bổ sung Sub_EM chỉ thẻ −6,0 [−13,8; +1,7], gold cứu R5 8 câu so B1 1. S1 chỉ chặn tuyên bố reader thừa nếu đạt ngưỡng, không thay đổi phán quyết hiện tại. Chưa xác minh S1 có đạt hay không. (`CRITERIA.md:39–49`, `p8_an.txt:1–5`).

**MINOR — Ý 3 đúng.** Xác nhận 14/20 mỗi nhánh, 71,5 so 737,1 giây trung bình trên 20 câu chung trong 24 câu. Chỉ mô tả vì có cache. Lượt reader RA/B1 thực tế là 4,59/14,54, làm tròn 5/15 đúng.

**Không thấy CRITICAL.** Giữ hai phán quyết, sửa diễn giải ý 2 và 4.