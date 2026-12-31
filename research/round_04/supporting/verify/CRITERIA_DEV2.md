# DEV-2 · đưa đúng nguồn trước khi nhận đáp án (bản 3, khoá 26/12/2026 trước khi chạy; sửa theo Codex 55, bản 2 ở `v2/`)
Bản 1 (`v1/CRITERIA_DEV2_v1.md`) chưa từng chạy. Thay vì các phép thử thành phần cho thấy model 4B không nêu được mắt xích thiếu (35/100), nên nhánh nhắm đích bằng LLM chắc chắn giống truy vấn chung.

**Dữ liệu:** MuSiQue 16K `diag`, 100 câu, tập **phát triển**, cùng câu với DEV-1. Tập xác nhận 397 câu không mở. Cách nhắm đích `ent` được chọn trên chính 100 câu này (đo tĩnh), nên điểm ở đây lạc quan.
**Nhánh thêm** (đối chứng T5, T5-check, T5-ans lấy từ DEV-1; cùng một lượt gọi thêm, ≤5 đoạn):

| Nhánh | Đoạn đưa ra |
|---|---|
| T5-src | nguyên văn tối đa 5 đoạn **đã trích** |
| **T5-ent** | 3 đoạn theo từng đáp án con riêng lẻ, không ghép câu hỏi + 2 đoạn truy vấn chung. Không gọi LLM |
| **T5-last** | như ent nhưng một truy vấn: chỉ đáp án dự kiến, không thì đáp án con mới nhất. Bản đơn giản nhất |
| T5-orac | đoạn vàng còn thiếu, bù bằng truy vấn chung. **Chẩn đoán**, dùng nhãn vàng |

**Hiệu số:** suy luận = check − T5 · nguyên văn nguồn đã có = src − check · truy hồi = ans − check · **nhắm đích = ent − ans** · giá trị của xoay vòng = ent − last · trần khi đúng nguồn = orac − check · thêm vòng = B1F − T5.

**Dự đoán:** check ≤ T5 (SAFE đo tự kiểm làm Qwen3-4B giảm 67,3 → 64,6). Độ phủ đoạn vàng thiếu: ent > ans (đo tĩnh 95% so 78%; với đáp án con thật sẽ thấp hơn). orac ≥ ent.

**Quy tắc**
1. ent − ans ≥ +4 **và** ent − check ≥ +4 → đưa nhắm đích vào ST-2. Nếu ent − last < +2 thì dùng bản đơn giản T5-last.
2. orac − check < +4 → đưa đúng nguồn còn thiếu vẫn chưa đủ; ưu tiên bước sửa đáp án. Không chứng minh đó là nút thắt duy nhất, vì oracle không đưa lại đoạn đã trích thiếu.
   Mục 1 đúng mà mục 2 cũng đúng, hoặc độ phủ ent không hơn ans → báo xung đột, không kết luận.
3. ent phủ hơn ans nhưng không đạt mục 1 → chưa loại; mổ các câu có nguồn mà đáp án không đổi.
4. ent không phủ hơn ans trên quỹ đạo thật → loại cách nhắm đích này.
**Chính sách sửa** (tính lại từ log, thăm dò): R0 nhận đáp án mới · R1 chỉ đổi khi đáp án mới có nguyên văn trong đoạn vừa xem, câu trích hoặc trường answer của mảnh · R1s chặt hơn, chỉ tính một đoạn hoặc một câu trích. Hơn R0 ≥ +2 thì đưa vào ST-2.
**Hợp lệ:** đủ 100 câu mỗi nhánh; phần đầu trùng T5 ≥95% (cả truy vấn và mảnh); không trùng ID; DEV-1 hợp lệ. Độ phủ tính theo sổ **ngay trước** lượt xem lại.
**Giới hạn:** đây là so các chính sách hoàn chỉnh. Sau khi xem, lead có thể hỏi tiếp nên số lượt không bằng nhau tuyệt đối. ent còn khác ans ở việc dùng đáp án dự kiến và chia 3+2; ba đối chứng Codex đề nghị được đo độ phủ trên quỹ đạo T5 thật của DEV-1, không chạy thêm vòng kín.
**Báo:** strict, F1, token, đúng→đúng, đúng→sai, sai→đúng, sai→sai so với T5, độ phủ.
**Công suất:** chỉ thấy được chênh cỡ 9–13 điểm. Đây là sàng lọc.
