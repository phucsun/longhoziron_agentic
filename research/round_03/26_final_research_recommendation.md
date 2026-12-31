# 26 · Khuyến nghị cuối, vòng 3

## Kết luận
Sau năm vòng phát triển và phản biện, **chưa có phương pháp nào đạt chuẩn main track đã đặt ra.** Không nên triển khai phương pháp nào ở file 23.

| Vòng | Phương pháp | Lý do loại |
|---|---|---|
| 1 | Bật/tắt ngẫu nhiên từng chỉnh sửa skill | RBC 2610.18427 đã làm |
| 2 | Chấm skill mới trên log cũ | Skill-Pro và 2611.10809 đã có thành phần chính |
| 3 | Phân xử từng bước có và không có skill | TAG, SelSkill phủ phần lớn; headroom 0,0036 < 0,03 |
| 4 | Chia sẻ kết quả giữa rollout qua likelihood của memory | Chưa thấy prior, nhưng ESS 1,15 ≤ 1,2 |
| 5 | Chấm memory cùng phần tài liệu còn lại | Lõi trùng PAIR; pilot không hơn MGPO (+0,02 [−0,28; +0,34]) |

## Điều học được
1. **Lỗi khi ghi, đo trên pilot.** Ở 3-hop, 31/50 lần trả lời sai có ít nhất một bằng chứng đã được ghi rồi bị ghi đè; 19/50 còn lại là do bằng chứng chưa từng được ghi. Ở 2-hop, 35/46 lần sai là do bằng chứng chưa từng được ghi. Số này từ dữ liệu tổng hợp và cách khớp chuỗi đơn giản.
2. **"Còn đủ thông tin" khác "sẽ dùng được".** Trong pilot, điểm Φ (đọc phần còn lại ở dạng gốc) thường bỏ sót lỗi do chính policy gây ra ở các bước sau.
3. **Tìm prior theo đại lượng được tính, không theo ứng dụng.** PAIR bị bỏ sót ở hai truy vấn đầu vì lý do này.

## Bước kế tiếp
Người dùng đã nới tiêu chí: chấp nhận thay vài bước logic quan trọng của phương pháp có sẵn, nếu cải tiến đo được. Việc này tiếp tục ở `round_04/`, có Codex phản biện.

## Giới hạn
- Vòng 3 không có Codex; subagent Claude không phải external review.
- Không đọc được reviewer comments trên OpenReview.
- Nhiều bài chỉ đọc phần phương pháp hoặc abstract; mức đọc ghi ở file 19 và 24.
