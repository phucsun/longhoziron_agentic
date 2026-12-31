# 11 · Tổng quan tài liệu mở rộng, vòng 2

Bổ sung cho [02](../02_literature_review.md) và [03](../03_related_work_matrix.csv), không lặp lại các bài ở đó.

**Mức đọc.** `C` = Claude chính mở PDF và đối chiếu đoạn được dẫn. `S` = subagent đọc phần phương pháp, Claude chưa đối chiếu độc lập. `A` = chỉ abstract hoặc trích đoạn tìm kiếm. Không bài nào trong bảng được đọc toàn văn kèm phụ lục.
**Venue.** Chỉ ghi khi thấy trên PDF hoặc trang chính thức. Các bài còn lại xem là preprint; chưa kiểm OpenReview từng bài.

## 1. Lịch sử lỗi trong ngữ cảnh (Discovery 1)

| Bài | Nội dung phủ định | Mức |
|---|---|---|
| 2611.35727 | Chèn/xoá lượt lỗi khi giữ nguyên trạng thái; có đối chứng cùng số token | C |
| 2611.14654 | Tách "bản ghi" và "thế giới"; dấu của hiệu ứng đảo chiều theo điều kiện | C |
| 2602.03664 (ICML 2026) | Học preference từ cặp ngữ cảnh dài/ngắn để giảm quán tính lịch sử | C |

## 2. Phạm vi áp dụng của skill (Discovery 2)

| Bài | Nội dung phủ định | Mức |
|---|---|---|
| FGSE 2611.14326 | Lesson có precondition, probe ở biên, thu hẹp precondition | C |
| 2612.10564 | Mệnh đề về tính không xác định của phạm vi | S |
| ASSAY 2606.15390, HBT 2611.36142 | Kiểm tra skill bằng can thiệp hoặc điều kiện biên | S |
| EXPO (Gil, 1994) | Học precondition bằng thí nghiệm trong planning | S |
| 2608.11888 | Bằng chứng ngược: 2/125 lỗi (1,6%) là Applicability Mismatch | S |

## 3. Phân rã độ không ổn định (Discovery 3)

| Bài | Nội dung phủ định | Mức |
|---|---|---|
| Skill or Luck? 2402.12874 (ICLR 2024) | Return tách thành advantage của policy và của môi trường (Eq. 6–7) | C, theo từ khoá |
| 2610.24048 | Law of total variance và phần đã quyết định sau tỷ lệ f, bằng nested resampling | C, theo từ khoá |
| 2610.17633 | V theo prefix; các mức sụt cộng dồn | C, theo từ khoá |
| CreditBench 2612.35807 | Rẽ nhánh trước và sau từng bước | S |
| CARL 2512.04949 | Bước critical theo độ lệch chuẩn của outcome; phân bổ cập nhật RL | S |
| EPIG-Tree 2609.20004 | Phân bổ nhánh kiểu Neyman | S |
| 1811.06289 | Splitting không chệch; score tối ưu là committor | S |

## 4. Nén ngữ cảnh (Discovery 4)

| Bài | Đã làm | Còn thiếu so với ý tưởng đang xét | Mức |
|---|---|---|---|
| RECAP 2611.31258 | Reward là KL hành vi trên đoạn tới lần nén kế tiếp (Eq. 8) | Một đoạn mỗi summary; biến dạng ở lần nén sau không truyền về lần nén trước (App. B.2) | C |
| SuffiCE 2611.41420 | KL trên cửa sổ L=3; Theorem 2 giả định policy bằng nhau sau cửa sổ | Eq. 27 đã viết phần đuôi nhưng không đo | C |
| Slipstream 2605.08580 | **Phản chứng:** lệch hành vi đầu tiên ở BrowseComp 97% tại k=1 và 100% tại k≤2; SWE-bench Verified 88% tại k≤3, 96% tại k≤6 | Chỉ đo lệch *đầu tiên*, không đo lỗi quyết định outcome | C |
| CompAct-Bench 2611.25673 | 200 task qua 3/3 trước nén, còn trung bình 56,7% sau nén | Liên hệ với premature commitment là tương quan | C |
| SJC 2610.20927 | 83% lượt hỏng truy về một mục trong summary | Không đề xuất tiêu chí phản ứng với quan sát tương lai | C |
| SCH 2611.24357 | Giữ bằng chứng truy cập được, 80,0→86,9% | Baseline mạnh; có thể xoá nhu cầu của ý tưởng | C |
| KEEPER 2610.41482 | Đưa approximate information state vào bộ nhớ văn bản; "Predictive Preservation" | Không có quan sát phản thực tế. Reward prediction tốt hơn predictive preservation | C (mở đầu), S |
| 2611.31800 | Dẫn PSR và AIS; cho rằng khớp hành vi là quá chặt | Tối ưu theo success | C (mở đầu), S |
| ConMem 2610.33432 | Sinh tình huống tương lai phản thực tế để kiểm từng memory | Dùng LLM judge, cho quyết định lưu trữ | C, theo từ khoá |
| FOCUS 2609.37590 | Counterfactual future utility khi *xoá* span | Không chèn quan sát mới | C, theo từ khoá |
| PAIR 2609.36526 | Cặp tiếp diễn có nén/không nén | Cần rollout thật | C, theo từ khoá |
| Cartridges 2506.06266 | KL tới teacher đủ ngữ cảnh trên hội thoại tổng hợp | Cho KV cache | S |
| AIS, JMLR 23 (2022) | Cận value-loss cho information state xấp xỉ | Lý thuyết tổng quát đã có | S |

## 5. Trạng thái bàn giao và lỗi kế thừa (Discovery 5)

| Bài | Nội dung | Mức |
|---|---|---|
| SWE-Maintain 2610.14768 | 1.996 cặp; bất lợi biến mất khi test cũ vẫn qua | C (abstract và đoạn thiết kế) |
| 2605.20049 | 660 lượt; code sạch không đổi pass rate, giảm 7–8% token | C (abstract, mở đầu) |
| SlopCodeBench 2603.24755 | Erosion gần như không tương quan với pass rate kế tiếp (App. B.3). Có trang poster NeurIPS 2026 | C |
| FeatureArc 2610.37434 | 94,9% không nhận ra lỗi trước | C |
| T-STAR 2111.07999; ViSkill 2307.16503 | Tối ưu trạng thái cuối cho skill sau | C / A |
| 2607.06256 | Semantic handoff failure cho skill VLA | C (abstract, mở đầu) |
| SkillHorizon 2610.14966 | Local-goal completion 90,4%→46,8% khi workload tăng | C (abstract) |
| 2611.13254 | Phần lớn lượt hỏng đã có bằng chứng về lỗi nhưng không được dùng | A |

## 6. Ba nhận định rút ra

1. **Khoảng trống dễ thấy thường đã bị lấp trong 2–4 tháng gần nhất.** Phần lớn bài phủ định ra từ 08 đến 12/2026.
2. **Preprint tạo ra phản chứng tốt hơn trích dẫn hỗ trợ.** Hai trong năm hướng bị yếu đi vì số liệu trái chiều (2608.11888, 2610.14768), không chỉ vì trùng.
3. **"Không tìm thấy" vẫn chỉ là không tìm thấy.** Các truy vấn không phủ bài đang under review hay bài dùng thuật ngữ khác.
