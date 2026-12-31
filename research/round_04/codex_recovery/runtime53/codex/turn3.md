1. **ĐẠT.** Tính lại từ 80 input: `owner` **66 thành công, harm 0**; `owner_dependency` **52 thành công, harm 25**; `checked` **0 thành công, 80 abstain**. Tính trạng thái đúng kể cả abstain sẽ cho checked 20, nhưng đó không phải success. Khóa #0052 tại `unified52_final/lock.sha256`: **7/7 mục OK**. Công thức kiểm ở `runtime53/rescore52.py:10-26`.

2. **ĐẠT.** Thứ tự cột là **success, harm, wrong commit, abstain, reads** (`ablate.py:23`); success đòi đã thực thi (`env53.py:94`). Cả **19 arm** đều có `success + wrong + abstain = 8.000`. Harm khác wrong commit: chẳng hạn `owner` có **harm 0, wrong 598**; harm chỉ đếm trường đúng trước recovery rồi bị làm sai (`env53.py:95`).

3. **ĐẠT về phép đối chiếu.** Chênh **783** giữa Unified (7.709) và `direct24_owner` (6.926) nằm trọn ở `missing_provenance`: **783–0**; bảy nhóm khóa còn lại hòa. `post_test_reading` khớp Unified trên cả tám nhóm khóa về success, wrong, abstain, harm và reads; nhưng khác ở nhóm phụ `predicate` (1.000 ca). **Quy tắc không chỉ dùng thông tin công khai ban đầu:** nó có thể gọi sensor lấy `u` (`posthoc.py:38`), simulator trả về hidden `truth["u"]` (`env53.py:71-73`). Đây là truy vấn trong ngân sách giao thức, không phải thông tin công khai tĩnh.

   Câu đúng nhất: Unified hơn phép ghép đơn giản **783 ca trong panel tổng hợp này, toàn bộ nhờ xử lý provenance thiếu**; một quy tắc hậu nghiệm đơn giản hơn tái tạo kết quả trên tám nhóm khóa. Chưa có bằng chứng xác nhận rằng Unified hơn về phương pháp.

4. **KHÔNG ĐẠT nếu diễn giải thành suy luận về 8.000 workload độc lập.** Đây là 1.000 ca mỗi nhóm từ một generator/seed tổng hợp, có phân tầng cố định; các arm còn được so trên cùng ca. Giao thức ghi rõ ablation chỉ mô tả, không kiểm định (`PROTOCOL.md:51-55`), còn `posthoc.py:1-3` xác nhận phân tích hậu nghiệm. Không có p-value/CI hợp lệ ở đây để suy rộng ra workload thực.

Không sửa file trong repo.
