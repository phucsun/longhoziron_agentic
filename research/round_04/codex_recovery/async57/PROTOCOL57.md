# Protocol #0057 (khóa trước khi chạy seed xác nhận)
Mã: ve57.py, gen57.py, exp57.py, check57.py, theory57.py, theory57x.py, cùng các tệp #0056 đã khóa (asim.py, solve56.py, oracle_codex.py, exp56.py).
Seed phát triển đã dùng: v*, w*, x*, dev*. Seed xác nhận: c57-0 … c57-7 (decide, 40 ca mỗi điều kiện); c57-a, c57-b (scale, 3 ca mỗi cỡ; hard 3 ca mỗi cỡ); k57-0..3 (check57, 50 s); y57-0,1 (theory57 mỗi chế độ, 50 s).
BUDGET = 2·10^5 (chọn ở dev). Mỗi lời gọi solver bị chặn ở 20 s; lời gọi bị chặn ghi là None, không bỏ ca.

Dự đoán có thể bác bỏ
- P1. ve57 trùng solve56 (lớp lịch robust; chế độ trig ở `triggered`) trên mọi latch của mọi điều kiện decide; ve57.sets trùng oracle_codex trên mọi ca check57 oracle tính được.
- P2. T2: gadget δ=1 cho đúng ⇔ UNSAT ở mọi ca (theory57 hard).
- P3. T4: với hàm đơn điệu, hai lượt min/max quyết định đúng tính duy nhất ở mọi latch; với bảng không đơn điệu có ít nhất một sai.
- P4. T6: θ đã biết và không latch nào đọc latch: lan truyền tập chính xác ở mọi latch; θ chưa biết, cùng độ sâu: có ít nhất một latch lan truyền không chính xác.
- P5. Trung vị thời gian của ve57 nhỏ hơn sat56_merged ở mọi điều kiện của các lưới horizon, delay, mechs, overlap, levels, monotone.
- P6 (bất lợi, dự đoán trước). Ở lưới hard, ve57 chậm hơn sat56_merged ở mọi cỡ; ve_only (không có SAT dự phòng) bị chặn ở cỡ 10 và 12.
Không tuyên bố: tốc độ của mã Python là đặc trưng của thuật toán; P5 là so hai bản Python cùng mức tối ưu thấp.

**Sửa đổi 1 (sau khi khóa, trước khi có kết quả decide).** `exp57.py decide` lỗi KeyError ở ca không có thế giới nào khớp log (ve57 trả về sớm, không ghi thống kê). Chỉ sửa cách đọc thống kê trong exp57.py (`.get`, thêm đếm `no_world`); không đổi solver. Chạy lại toàn bộ tám seed decide. Các kết quả check57, theory57 và scale lấy từ cùng mã solver nên giữ nguyên. Khóa lại: `lock57b.sha256`.
