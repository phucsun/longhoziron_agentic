## 1. Nghiêm trọng nhất — Bảng §2 sai cả số lượng lẫn quy nguyên nhân

Trong 45 dòng đầu, tôi đếm được **12 câu trượt Sub_EM, 15 câu trượt strict**. Bảng cộng lại cũng chỉ có 12. Không có cơ sở cho con số 13.

| Câu | Phân loại lại |
|---|---|
| 2wiki-8702 | **Thiếu bằng chứng đúng loại.** Đoạn vàng mô tả chương trình truyền hình phát năm 2005, không cho ngày phát hành bài hát. Agent nhận ra mâu thuẫn. Không thể kết luận đủ bằng chứng rồi lặp. |
| 2wiki-8486 | Palmilla được gọi là *home town*, không xác nhận nơi sinh. Agent suy diễn Chile từ quốc tịch. |
| 2wiki-6965 | Szprotawa chỉ xuất hiện trong danh sách lãnh địa cai trị. Đoạn vàng thiếu dữ kiện nơi chết. |
| 2wiki-2184 | Agent báo được chồng, nhưng truy vấn tiếp theo trộn nhiều quan hệ, agent khác im lặng. Chưa thấy hai ứng viên cạnh tranh. Không tính làm bằng chứng APR. |
| hqa-31 | Đáp án Japan hợp lý theo cách hỏi, nhưng agent đã nhận nguyên văn Fujioka, Gunma. Có lỗi chọn độ chi tiết. |
| hqa-32 | Nhãn bị cắt, nhưng câu trả lời cũng thêm François Coli ngoài đối tượng được mô tả. |

Các ca 18, 19, 25, 15 và 7612 cơ bản hợp lý. **Rút kết luận 5/45 và HotpotQA gần cạn dư địa.**

## 2. Nghiêm trọng — APR có hiện tượng thật, chưa chứng minh nguyên nhân

Kiểm 49 dòng hoàn chỉnh, dựng lại chunk theo `run.py`.

- **10937 xác nhận.** Document 54 và 60 cùng chunk 1, Goldstone ở document 23 chunk 0. Cả 16 lượt không chuyển phim 1927 hoặc Goldstone lên. Lượt đầu không dính `unknown`. Tuy nhiên, không phải cả 16 truy vấn đều hỏi Margheriti.
- **2881, chấm đúng.** Chunk 0 chứa document 5 và 13. Agent chọn *We're Here Because We're Here* (2010), bỏ *We're Here with You* (2012). Kết luận đúng thứ tự nhưng giải thích thành 2005.
- **5198, dòng 48, chấm đúng.** Chunk 2 chứa hai *Lost Kisses*, document 87 và 91. Agent chỉ báo bản 1945, vàng là 2010. Cả hai đều trước 2017.
- **11401** bỏ Babilonia lúc đầu rồi tự phục hồi. Đây là thiếu một vế so sánh.

Phản chứng mạnh nhất cho “kênh dung lượng 1” là 90, 1746, 7478, 7612 và 9755 đã truyền nhiều thực thể trong một JSON.

## 3. Nghiêm trọng — P4 có thể tạo thắng lợi giả

- `ov()` đo túi từ một chiều. Quote ngắn có thể ăn nhiều đoạn vàng, quote ghép đúng nhiều đoạn lại trượt. `bad` chỉ đếm, vẫn cộng recall.
- B1 bỏ `raw_response`, APR dùng parser khác. JSON bị cắt thiếu `]` mất toàn bộ danh sách. Giới hạn 512 token bất lợi cho năm mục.
- Recall không kiểm tên–quan hệ–giá trị. Nhiễu đếm theo JSON nên hai nhánh khác đơn vị.
- Thiếu phân tầng có/không cạnh tranh, đối chứng cùng ngân sách và báo riêng 45–60. Dòng 48 nay cũng đã được khám phá.

## 4. Ưu tiên nghiên cứu

Tiền lệ gần là [Evidence Aggregation, ICLR 2018](https://arxiv.org/abs/1711.05116) và [Cross-Passage Answer Verification, ACL 2018](https://aclanthology.org/P18-1178/), cùng cơ chế sinh ứng viên cục bộ rồi phân xử toàn cục.

**Ưu tiên thăm dò APR hơn B, chưa ưu tiên phát triển.** Chạy thiết kế 2×2 danh sách × mở nguồn, đo đúng thực thể và điểm cuối so B1f trên mẫu mới. Nếu chỉ thêm tiêu đề đã cứu được tương đương, chọn B.