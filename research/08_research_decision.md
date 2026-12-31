# 08 · Quyết định nghiên cứu

## Quyết định
**Không hướng nào đạt INVESTIGATE. Không nên bắt đầu viết paper hay xây kiến trúc từ các hướng hiện có.**

| Hướng | Phân loại | Lý do chính |
|---|---|---|
| RQ1 | REJECT | Phản ví dụ và cách đo đã công bố; PAWL và COBRA xử lý phần exposure |
| RQ2, D3 | REJECT | Hệ quả toán học trực tiếp; mô phỏng bất lợi 6/6 |
| D1 | REJECT | Toán có từ 2021; phân tích lại SkillsBench có từ 11/2026 |
| D2 thu hẹp | **REVISE** | Còn một khe hẹp, chưa đủ làm paper; được chạy một phép thử loại sớm |

## Vì sao D2 không được INVESTIGATE
1. Ba phần của ý tưởng (đo tác động của bước, rút bài học từ đó, kiểm trên task mới) đều đã có bài làm. Phần còn lại là một đối chứng chặt hơn.
2. Phản chứng gần nhất đi ngược giả thuyết: SkillSandbox §5.1 trên ALFWorld, 2610.22984 ở 4/5 cấu hình, 2612.10564 trên 12 task.
3. Replay tốn và nhiễu. Theo mô phỏng, 8 lượt mỗi nhánh cho tương quan khoảng 0,55 giữa δ đo được và δ thật.
4. Nguy cơ bị làm trước rất cao.

## Vì sao không loại hẳn D2
Các phản chứng trên đo tác động của *cả skill*, độ đúng của *nội dung*, hoặc môi trường tất định nhỏ. Chưa bài nào đo quan hệ giữa δ của *từng quyết định* và transfer. Có phép thử 576 episode, không cần replay, đủ để dừng sớm nếu hướng này không có tín hiệu.

## Điều kiện để đổi quyết định
| Sự kiện | Chuyển thành |
|---|---|
| Gate 0 trong 09 không đạt | REJECT D2 với ngân sách hiện có |
| Tìm thấy bài đã so δ cao với điểm ngẫu nhiên ghép cặp trên held-out | REJECT D2 ngay |
| Gate 0 và Gate 1 đều đạt, tìm kiếm lại vẫn chưa thấy trùng | INVESTIGATE D2, chạy Gate 2 |
| Gate 2 đạt trên một môi trường | Chỉ khi đó mới bàn về môi trường và model thứ hai |

## Khuyến nghị của Claude
Chạy Gate −1 và Gate 0, rồi dừng để quyết định. Nếu mục tiêu là một paper main track chứ không phải trả lời đúng câu hỏi này, nên dành thời gian tìm vấn đề khác: ngay cả khi H1 đúng, D2 vẫn là một nghiên cứu đo lường có tiền lệ sát.

## Phần có thể dùng lại dù không có hướng nào sống sót
- Danh sách lỗi báo cáo của SkillForge ở 01, dùng để hỏi tác giả.
- Kiểm tra bằng skill rỗng cho mọi cổng duyệt dựa trên lượt agent tự mở.
- Script mốc A/A và lặp lại trên lượt giữ riêng (`supporting/`).

## Câu hỏi để thảo luận
1. Mục tiêu là paper main track, workshop, hay hiểu đúng hiện tượng?
2. Có chấp nhận một paper đo lường, kể cả kết quả âm, không?
3. Có nên liên hệ tác giả SkillForge xin raw log không? Log đó cho phép đo trực tiếp RQ1.
