**Các điểm số đều đúng, nhưng có ba chỗ diễn giải quá mức.**

- **COA:** m=40, Qwen 0/6–0/6, Claude 6/6–6/6. Đạt tiêu chí bác bỏ thứ nhất về hình thức, nhưng cả hai đều chạm biên. (`CRITERIA_ORD1.md:7`, hai TXT dòng 6.)
- **REL:** 0/24 đúng. Chỉ **5/12 bộ** có đủ dữ kiện đúng để khôi phục chuỗi nếu diễn giải lại định dạng và chiều quan hệ (m=4, s=0–4). Bộ s=5 thiếu sông đúng. Cả sáu bộ m=40 trả `NONE` ở bước nơi sinh. Đảo chiều quan hệ 1 cũng không phổ biến ở mọi bộ. Không thể quy toàn bộ thất bại cho giao thức. (JSONL dòng 12–14, 37–39, 62–64, 87–89, 112–114, 137–139, 163/188/213/238/263/288; `joinlib.py:7–13`.)
- **FULL:** 3/24 đúng. Chỉ **12/24** trả chính xác tên nơi sinh, tức 12/21 câu sai. Nên viết “đa số câu sai trả đúng nơi sinh”, tránh khẳng định cơ chế dừng sớm. (JSONL dòng 306–444, cách 6 dòng.)
- **KEEPX:** 12/12–6/12, Claude 12/12–12/12 đúng. Nhưng 24/24 chỉ xác nhận **tên sông đúng xuất hiện** trong tóm tắt, chưa xác nhận liên kết đúng. Dòng 200 và 300 thậm chí kết luận sai ngay trong tóm tắt. (`ord1.py:46`, hai TXT dòng 3 và 8.)

Giữ nguyên quyết định, chỉ chỉnh cách ghi nhật ký. Không sửa file, không chạy lại thí nghiệm.