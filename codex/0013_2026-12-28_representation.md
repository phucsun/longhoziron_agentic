# 0013 · Học biểu diễn trước Exact DRD

[Phân tích 10 phần](../research/round_04/METHOD.md#0013--học-biểu-diễn-môi-trường-trước-exact-drd) · [Paper](../research/round_04/PAPER_DRAFT.md) · [Mã và dữ liệu](../research/round_04/codex_recovery/representation13/README.md)

- Đã truy 273 từ chối gồm 222 thiếu G, 25 thiếu F và 26 thiếu cả hai. Đọc hết archive vẫn không giải quyết được trong lớp bảng cũ. Hồi cứu học nhóm ngữ cảnh từ DEV cùng họ giải quyết 190 ca, 83 còn thiếu bằng chứng.
- Giữ Exact DRD, thay biểu diễn bằng đồ thị xung đột và tập phân hoạch dùng chung. Panel 300 seed mới mỗi điều kiện. Trong lớp ổn định có 231 chứng nhận đúng so với 122 nếu chỉ học tập cha. 81/131 episode có thiệt hại được sửa và chứng nhận. Khi che giá trị trước action, còn 147/300.
- Chẩn đoán relevance cho 924 cặp biến–episode. 668 có quan hệ cấu trúc, 162 có khả năng đổi hành động. Có 142 thay đổi thực sự trong phép thử có nhãn, chỉ trên nhóm đã chứng nhận.
- Khi thay ánh xạ writer cuối, 19/164 chứng nhận sai. Giữ hợp giả thuyết một writer bất kỳ có thể đổi, 0/162 sai quan sát được nhưng mất coverage ở trường hợp ổn định. Hidden memory chưa quan sát vẫn phá chứng nhận.
- Đã kiểm tra checksum cho toàn bộ pipeline. Chưa có STRATUS end-to-end do Docker, kind và mạng. Giữ C16, dữ liệu #0012 và EXEC-27.
