# PREM-1 · Phần việc phải làm lại do tiền đề sai (KHOÁ 27/12/2026, trước khi bốc mẫu; sửa bản nháp theo Codex 75)
**Vai trò.** Phép sàng lọc dư địa bằng bằng chứng quan sát được. KHÔNG phải trần nhân quả và không bác bỏ được mọi giá trị của kiểm sớm (nhất là khi kiểm sớm đổi kết quả giải).
**Quần thể đích:** vết trong nebius/SWE-agent-trajectories có ≥3 bước agent. Mẫu theo vết, không theo instance.
**Mẫu:** chỉ số ngẫu nhiên đều, seed 47; 12 vết đầu tiên target=true, 12 vết đầu tiên target=false; không khử trùng instance (báo nếu trùng). Trọng số tầng lấy từ thống kê toàn bộ khung: 13.389 true / 66.647 false (16,7%), không ước từ mẫu.
**Hiển thị:** đánh số bước; quan sát dài hơn 2.000 ký tự giữ 1.200 đầu và 800 cuối, có dấu cắt. Người gán không thấy target, exit_status, eval_logs, patch. Vết vẫn có thể lộ kết quả qua nội dung: hỏi người gán đoán target và báo độ đúng.
**Người gán:** Claude CLI (opus-5-5, effort medium) và Codex CLI (mặc định, medium), cô lập, cùng lời nhắc. Nhãn là phán đoán của model, không phải sự thật.
**Mỗi tiền đề sai (loại S môi trường, R hiểu sai kết quả; loại D cần suy luận thì ghi nhưng không tính):** a = bước đầu dựa vào; c ≤ a = bước sớm nhất kiểm được; câu trích nguyên văn trước hoặc tại c cho thấy agent có lý do để kiểm; MỘT lệnh chỉ đọc hoặc một test ngắn phân biệt đúng/sai; d = bước lộ (null nếu không); bằng chứng nguyên văn chứng minh tiền đề sai; W_chac = bước bị huỷ, làm lại, hoặc lỗi trực tiếp do tiền đề; W_rong = W_chac + bước có lẽ không cần nếu biết sự thật từ c.
**Kiểm máy:** trích chứng minh sai phải có trong vết (chuẩn hoá khoảng trắng, chữ thường), nếu không thì mục bị loại và đếm riêng. Trích lý do không khớp thì ghi "không xác minh được", chỉ tính vào W_rong. Tính hợp tập bước.
**Đo.** f = tổng bước trong hợp W / tổng bước, tỉ số hai tổng có trọng số tầng. Đơn vị chính: bước (≈ lượt gọi model). Phụ: ngữ cảnh tích luỹ (ký tự đầu vào của mỗi lượt). Báo tỉ lệ vết có lỗi, chi phí tách theo lộ ngay (d−a ≤1), muộn, chưa lộ; khoảng bootstrap theo vết trong tầng; bỏ từng vết.
**Quyết định.**
- f_rong < 10% ở CẢ HAI người gán → bỏ hướng.
- f_chac ≥ 10% ở cả hai, không đảo khi bỏ bất kỳ vết nào → sang bước 2.
- Còn lại, hoặc hai đơn vị đo cho kết luận khác nhau → CHƯA PHÂN ĐỊNH; đọc tay, không tự nâng thành đạt.
- Phần lỗi lộ ngay chỉ báo cáo, không có quyền phủ quyết.
**Đọc tay sau khi có số:** 3 vết hai bên đều ghi không có lỗi và 3 vết đều có lỗi, chọn bằng seed 47, đối chiếu quan sát đầy đủ.
**Giới hạn:** agent là Llama 8B/70B/405B tinh chỉnh; nhìn lại quá khứ dễ thổi phồng khả năng kiểm; n = 24.

## Phụ lục 1 (27/12/2026, sau khi xem MỘT vết thử ngoài mẫu, trước khi gán nhãn 24 vết)
Vết thử (chỉ số 3101) cho thấy phần thừa có thể do lặp lệnh vô tận, hoặc do lệnh lỗi mà chi phí bằng chính phép kiểm. Kiểm sớm không tiết kiệm ở hai trường hợp này. Thêm, chỉ làm CHẶT điều kiện đạt:
- **f_rong** (dùng để bỏ hướng) và quy tắc bỏ hướng: không đổi.
- **f_rong_rong, f_chac_rong ("ròng"):** từ W bỏ các bước lặp (khối lệnh trùng nguyên văn với ≥2 bước trước đó trong cùng vết), rồi trừ 1 bước kiểm cho mỗi tiền đề S/R còn bước thừa, không âm theo vết.
- Sang bước 2 cần thêm: f_chac ròng ≥ 10% ở cả hai người gán. f_rong ròng < 10% ở cả hai → bỏ hướng.
- Báo thêm (mô tả): phần W nằm sau một tiền đề mà agent dùng để SỬA tệp, so với tiền đề chỉ dùng để đọc hoặc chạy.
