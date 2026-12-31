Tôi thấy các điểm cần sửa sau khi đối chiếu [báo cáo #0056](</home/tasdus_117/projects/longhoziron_agentic/codex/0056_2026-12-31_asynchronous_recovery.md>) với các log và [THEORY.md](</home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/THEORY.md>):

1. **Lệch số ở T13c — báo cáo dòng 65.** Báo cáo ghi 174.374 ca dạng rừng; cộng `theory.0–3` được **174.388**. Tổng 191.391 ca và “prop unsound = 0” khớp. Sửa số rừng thành 174.388 và nêu thêm **29 ca ngoài rừng không chính xác** (7+7+7+8): đây là chỗ lan truyền có thể dư giá trị, nên có thể từ chối thừa.

2. **Tóm tắt T13c thiếu điều kiện — dòng 61.** Bảng chưa nói rõ ngoại sinh phải có đủ trong log; THEORY.md cũng yêu cầu θ đã biết và các tập tổ tiên latch của đối số rời nhau. Bổ sung đủ điều kiện để câu tóm tắt không bị hiểu là đúng rộng hơn định lý.

3. **T11 cần chốt lượng từ — THEORY.md dòng 58–59.** Điều kiện “hằng trên cửa sổ (= c)” cần khẳng định **cùng một c qua mọi thế giới tương thích**. Nếu chỉ hằng riêng trong từng thế giới, nguồn phản thực có thể là 0 ở thế giới này và 1 ở thế giới khác; với hàm đồng nhất thì đầu ra vẫn không xác định. Chỉnh phát biểu và chứng minh cho rõ.

4. **T12 thiếu tiền đề nhất quán — THEORY.md dòng 62–64.** Chứng minh coNP chỉ cần hai thế giới tương thích làm chứng cho hai đầu ra, nên đang chứng minh “nhiều nhất một đầu ra”. Nếu log không có thế giới tương thích, mệnh đề “đúng một đầu ra” không được bao phủ. Ghi rõ đây là bài toán trên log hợp lệ, có ít nhất một thế giới tương thích; nếu không, cần xử lý trường hợp rỗng riêng.

5. **T15 chưa drain toàn bộ chuỗi nhân quả — THEORY.md dòng 71–72.** Điều kiện chỉ drain các write có cửa sổ chạm trực tiếp nguồn sai `x`. Một write còn bay có thể đọc giá trị nhiễm ở `y` (được tính từ `x`) rồi ghi đè latch `z` sau khi recovery đã sửa `y`. Mở rộng drain/fence tới **toàn bộ write còn bay trong causal cone bị nhiễm**, hoặc nêu giả định loại trừ truyền stale qua trung gian.

6. **Gộp nhóm live làm mờ điều kiện thử — báo cáo dòng 69–87.** Bảng 180 trial gộp ba nhóm trong [live.txt](</home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/live.txt>): agent 61 pod sai, external 70, cold 0. Dòng 70 mô tả cả bảng như cùng một ca agent ghi ConfigMap sai. Tách ba nhóm hoặc ghi rõ bảng là kết quả gộp. Cũng nên nêu kết quả hậu nghiệm ở live.txt: delay cố định tốt nhất là **1,0 s, 58 lỗi**; bảng hiện chỉ nêu baseline khóa trước 0,8 s.

7. **Hai câu vượt quá bằng chứng trong tập tệp được yêu cầu.** Dòng 15 nói sáu dự đoán khóa trước đều đạt, nhưng các tệp được đối chiếu không có danh sách dự đoán/protocol để kiểm từng mục; dẫn tài liệu đó hoặc ghi “chưa xác minh được từ artifacts này”. Dòng 137 nên đổi “đã qua phản biện” thành **“đã qua phản biện nội bộ”**: các log kiểm toán hỗ trợ kiểm thử, không chứng minh định lý hay thay thế phản biện ngoài.

Tôi đã kiểm các số live, bảng tổng và quyết định mô phỏng, các scale, oracle/reduce, theory và posthoc delay; không sửa tệp.
