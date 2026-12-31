# 20 · Pattern đóng góp rút ra từ 27 paper

Đây là quy nạp từ các bài đã được nhận, không có nhóm đối chứng bị từ chối. Dùng làm chuẩn tham chiếu, không phải công thức để được nhận.

## Năm pattern

| Pattern | Ví dụ | Điều khiến nó là đóng góp thật |
|---|---|---|
| 1. Thay đại lượng được đo | SkillGen (repair và regression thay cho pass rate), JitRL (logit thay cho prompt), HPO (W1 thay cho so từng điểm) | Đại lượng mới đổi quyết định, và có so sánh giữ nguyên mọi thứ khác |
| 2. Khai thác cấu trúc có sẵn mà trước đó bị bỏ | GiGPO (state lặp lại giữa rollout), Memory-R2 (reroll từ cùng memory) | Không cần thêm giám sát; chỉ đúng khi cấu trúc tồn tại, và bài nói rõ khi nào |
| 3. Chỉ ra cơ chế gây hỏng rồi sửa đúng cơ chế | TACA (lệch dấu credit), ACE (context collapse) | Có mệnh đề hoặc phép đo cho cơ chế, không chỉ có kết quả cuối |
| 4. Đóng khung lại để dùng được công cụ cũ | SkillOpt (optimizer), FGSE (bác bỏ giả thuyết), HSL (hindsight relabeling) | Khung cho ra ít nhất một thành phần mà cách cũ không có |
| 5. Can thiệp để kiểm giả định phổ biến | Unfaithful self-evolvers | Kết quả âm có hệ thống trên nhiều framework và backbone |

## Chuẩn tham chiếu dùng để chấm ứng viên ở file 22–24
1. Một câu nêu được core insight, và insight đó **có thể sai**.
2. Có đối chứng chỉ khác đúng phần lõi, cùng ngân sách rollout và token.
3. Dự đoán được **khi nào không giúp**, và kiểm luôn trường hợp đó.
4. Quy mô thường gặp: từ 2 backbone, từ 2–3 benchmark, có nhiều seed. Nhiều bài thiếu seed; đó là điểm yếu, không phải tiền lệ nên theo.
5. Khác biệt với closest prior nằm ở cơ chế, viết được bằng công thức.

## Kẽ hở lặp lại trong nhóm bài này
- **Dữ liệu cặp bị nén thành trung bình** (SkillOpt, SkillGen, FGSE, GEPA). Không gate nào dùng độ bất định khi chạy thật.
- **Credit hiếm khi được kiểm bằng can thiệp.** Trong nhóm B chỉ Memory-R2 reroll từ cùng state; không bài nào báo cáo độ khớp giữa credit và lợi ích thật của từng bước.
- **Mất mát do nén không được đo trực tiếp**: MEM1 xoá quan sát nhưng trainer vẫn giữ; Memory-R2 có đủ dữ liệu để tính retention gap mà không tính.
- **Value model bị đóng băng** khi policy đổi (PiCA, CITA).

Kẽ hở thứ hai và thứ ba dẫn tới base paper ở file 21. Kẽ hở thứ nhất đã bị các preprint gần đây lấp phần lớn (RBC 2610.18427, RACE 2612.03366, MemTrial 2610.11732).
