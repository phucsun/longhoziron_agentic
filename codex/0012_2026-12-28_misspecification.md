# 0012 · Recovery Action Identifiability under World Model Misspecification
[Phương pháp](../research/round_04/METHOD.md#0012--khi-sai-mô-hình-nhưng-quyết-định-vẫn-đúng) · [Paper](../research/round_04/PAPER_DRAFT.md) · [Mã và dữ liệu](../research/round_04/codex_recovery/ident12/README.md)

- Kubernetes vẫn bị chặn. Kiểm tra offline bộ quan sát theo UID, generation và quan hệ sở hữu đạt 9 fixture. Không có số thực về rollout. Không chạy API trả phí.
- Giữ Exact DRD. DEV 68/176 chứng nhận sai khi G phụ thuộc hai biến trong khi mô hình chỉ chọn một cha. Chuyển sang kiểm đúng hàng bảng phản ứng trên đầy đủ ngữ cảnh. Khóa bài kiểm mới trước khi sinh.
- 480 ca hai đầu vào sau sửa gốc, 207 chứng nhận đúng, 315 đọc, 130 ghi. DRD cùng thông tin trùng kế hoạch. Bỏ bằng chứng đã hoàn thành còn 145 chứng nhận. Không thể coi tăng 62 ca là vượt DRD. Cả hai đều có 207 chứng nhận sai trên cặp bộ nhớ ẩn cố ý không phân biệt được.
- Kết luận khi mọi writer có thể trễ, static patch vẫn cần đích duy nhất. Có thể chỉ nhận dạng các phản ứng cần thiết dọc đường phục hồi. Chưa có chứng minh giả định trên Kubernetes. Không sửa C16 Robust đóng băng, source STRATUS hay EXEC-27.
