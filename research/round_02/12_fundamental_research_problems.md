# 12 · Các vấn đề nền tảng đã xét

Mỗi mục tách **điều đã đo**, **nguyên nhân gốc** và **điều chưa biết**.

## P1 · Agent giữ lỗi của chính mình
- **Đã đo:** FeatureArc: 94,9% stage sau một stage hỏng, agent không nhận ra lỗi. SWE-Maintain: hai phần ba repo agent tự để lại đã hỏng test cũ; chỉ 1,9% event xây trên đó kết thúc với mọi test tích luỹ đều qua.
- **Nguyên nhân gốc:** trạng thái kế thừa được coi là đúng. Hiệu ứng này nhân quả ở mức repo (thiết kế ghép cặp), còn tỷ lệ "không nhận ra" chỉ là quan sát.
- **Chưa biết:** agent thiếu tín hiệu, hay có tín hiệu mà không dùng.
- **Tình trạng:** quan trọng nhất trong năm vấn đề, nhưng cũng đông công trình nhất. Chưa có insight mới.

## P2 · Nén ngữ cảnh làm mất khả năng sửa niềm tin
- **Đã đo:** success còn 56,7% sau nén trên các task vốn qua 3/3 (CompAct-Bench).
- **Phản chứng:** phần lớn lệch hành vi hiện ra trong 1–3 bước (Slipstream).
- **Đo thêm trong vòng này:** probe bác bỏ không chọn được summary tốt hơn ([16](16_main_track_readiness_assessment.md)).
- **Chưa biết:** tỷ lệ thất bại *quyết định outcome* chỉ lộ sau cửa sổ đánh giá.

## P3 · Skill được áp dụng ngoài phạm vi
- **Đã đo:** probe tổng hợp của chúng tôi cho thấy qwen3.5:4b suy rộng sai từ tương phản cùng task (19 kịch bản, một model).
- **Phản chứng:** trong lỗi thật chỉ 1,6% là Applicability Mismatch.
- **Kết luận:** có thể dựng được trong lab, chưa thấy là nút thắt thực tế.

## P4 · Cùng agent, cùng task, kết quả khác nhau
- **Đã có:** công cụ phân rã theo bước và theo nguồn ngẫu nhiên.
- **Chưa có:** can thiệp làm tăng Pass^k mà không chỉ là tăng Pass@1. Đây là khoảng trống về *phương pháp*, chưa phải insight.

## P5 · Thành công cục bộ không cộng thành thành công cuối
- **Đã đo:** SkillHorizon và FeatureArc cho thấy khoảng cách lớn.
- **Nguyên nhân gốc trong coding:** lỗi cũ còn sót, không phải code khó mở rộng.
- **Chưa biết:** kết luận có giữ ngoài coding không, nơi không có bộ test tích luỹ.
