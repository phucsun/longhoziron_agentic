# 00 · Nhật ký nghiên cứu

Ngày lập: 25/12/2026. Nhật ký được tổng hợp lại từ ghi chép làm việc sau khi các phase đã chạy, không phải ghi trực tiếp từng bước.

## Trạng thái
Đủ 6 phase. Còn thiếu lượt Codex rà soát bản tích hợp cuối. Không hướng nào đạt INVESTIGATE. D2 thu hẹp ở mức REVISE và có pilot. Dừng để thảo luận.

`RESEARCH_TASK.md` được nhắc trong yêu cầu nhưng không có trong thư mục, nên dùng bản đặc tả đã dán. Các file gốc của dự án không bị sửa.

## Phase 1 · Đọc SkillForge
- **Đã làm:** đọc toàn văn, đối chiếu research note, tính lại Table 1, kiểm tính khả dĩ của tỷ lệ báo cáo, tìm repo.
- **Phát hiện:** cổng Stage 3 rất nhiễu; vài số liệu không khớp nhau; không tìm thấy code công khai.
- **Chưa xác minh:** nguồn của Table 2, số lượt thật đứng sau Table 1 và Table 4.

## Phase 2 · Tài liệu
- **Đã làm:** 73 bài trong ma trận, ghi mức đọc từng bài.
- **Phát hiện:** RQ1 và phần toán của RQ2 đã có tiền lệ trực tiếp.
- **Chưa xác minh:** 43 bài chỉ đọc abstract và mở đầu; nhiều venue chỉ theo comment của tác giả.

## Phase 3 · Codex độc lập (A, B, C)
- **Bất đồng chính:** conditioning có đổi dấu không. Phân xử bằng phản ví dụ, mô phỏng và 2609.33153: Codex B đúng.
- **Lỗi quy trình đã sửa:** Claude từng báo ba output đã có khi file còn rỗng. Đã đính chính và chờ kết quả thật.

## Phase 4 · Gap
- **Loại RQ1:** đã công bố.
- **Loại RQ2:** hệ quả toán học, mô phỏng bất lợi 6/6.
- **Gap mới:** regression thật hay nhiễu; điểm phân kỳ có phải nguyên nhân; tổn thất do cổng duyệt.

## Phase 5 · Ba hướng
- D1, D2, D3 được viết và gửi ba phiên Codex riêng.
- Phân tích thăm dò trên dữ liệu SkillsBench công khai, Codex tái lập khớp.

## Phase 6 · Phản biện
- **D1 REJECT:** Kline & Walters 2021 (Codex tìm), 2611.33943 (Claude tìm).
- **D3 REJECT:** đóng góp nhỏ, mô phỏng ngược giả thuyết. Rút số 0,65 so với 0,38.
- **D2 REVISE:** đổi từ câu hỏi về nhãn sang quan hệ giữa δ và transfer.
- **D2 thu hẹp REVISE:** Codex tìm ra CoEvolve; Claude tìm ra DCB, 2612.10564, CreditBench. Bỏ tuyên bố "lần đầu".

## Rà soát cuối
- Lượt Codex kiểm bản tích hợp **chưa hoàn tất** do hết hạn mức tài khoản. Chưa thay bằng nhận xét nào khác.
- Claude tự kiểm: sửa số tác giả WebXSkill, tổng số lượt chạy của pilot, và bổ sung miền giá trị của Eq. 3.

## Giả thuyết bị loại
| Giả thuyết | Lý do |
|---|---|
| Conditioning theo lượt mở là phát hiện mới | 2609.33153 §3.5, Skill Following |
| Nhắm thẳng Pass^5 chọn skill tốt hơn | Thua 6/6 cấu hình mô phỏng |
| Phần lớn regression là nhiễu, và đó là đóng góp mới | 2611.33943 |
| Contrastive learning không cần nhãn kết quả | Demystifying §5.4 cho kết quả trái chiều |

## Điều chưa xác minh
- Quan hệ giữa δ của quyết định và transfer: chưa có dữ liệu.
- Tốc độ chạy trên RTX 5060 Ti: chưa đo.
- Khả năng dùng lại nhãn CreditBench: chưa kiểm.

## Quyết định tiếp theo
Chờ người dùng chọn: chạy Gate −1 và Gate 0 của D2, hoặc bỏ D2 và tìm vấn đề khác.
