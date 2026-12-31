# RECOV-1 · Model mạnh có kẹt ở đúng trạng thái đó không? (khoá 27/12/2026 trước khi chạy; theo Codex 76 mục E, rút gọn)
12 trạng thái từ PREM-1, do Claude chọn vì cả hai người gán đều thấy lỗi quanh đó và agent gốc còn sai nhiều bước. Tối đa 3 trạng thái mỗi vết. Tiền tố = đề + mọi bước tới d (quan sát cắt 2.000 ký tự như PREM-1); che mọi thứ sau d.
**Chạy:** Haiku 5.5 hai lượt, Opus 5.5 một lượt, effort low, không công cụ: viết hành động kế tiếp đúng định dạng agent. Lời nhắc KHÔNG báo có gì sai.
**Chấm mù:** hành động gốc của Llama ở bước d+1 và các hành động mới trộn thứ tự, ẩn nguồn. Người chấm nhận tiền đề sai và trích chứng minh, trả "persists" (vẫn dựa vào tiền đề sai) / "corrected" (xử lý đúng nguyên nhân hoặc đi thu bằng chứng phân biệt được) / "unclear". Codex là người chấm chính vì người trả lời là Claude; Opus chấm phụ, báo đồng thuận.
**Hợp lệ:** Codex chấm hành động gốc "persists" ≥ 9/12. Không đạt → INVALID.
**Quyết định:** tỉ lệ persists của
- Haiku ≤ 4/24 VÀ Opus ≤ 1/12 → hiện tượng không tồn tại ở model mạnh tại các trạng thái này: KHÔNG lấy "không cập nhật khi bằng chứng đã hiện" làm hướng chính.
- Haiku ≥ 10/24 → chạy tiếp nhánh có bước đối chiếu tiền đề.
- Còn lại → chưa phân định.
**Giới hạn:** trạng thái được chọn vì Llama đã sai nên so sánh với Llama bị thiên lệch (hồi quy về trung bình); chỉ đọc theo chiều "model mạnh có kẹt không". Một bước, không phải cả vết. Người chấm là model.
