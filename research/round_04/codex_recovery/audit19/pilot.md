# Pilot GPT-4o · thiết kế ngoại tuyến, không được phép gửi

[Trang model](https://developers.openai.com/api/docs/models/gpt-4o) và [lịch ngừng](https://developers.openai.com/api/docs/deprecations) được kiểm ngày 29/12/2026 giờ Việt Nam. GPT-4o đã deprecated và có lịch ngừng ngày 14/01/2027. Xác nhận lại giá và quyền truy cập trước khi dùng. Không tự đổi model. Giữ pilot #0014 đóng.

## Điều kiện mở

Cần người dùng cho phép chi tiền, model còn hoạt động, xác minh workload và quyền, cả hai provider agent/tool dùng một gateway duy nhất, kiểm toán không có đường gửi khác và năm cặp local hoàn chỉnh không lỗi tích hợp. Mỗi nhánh tối đa 4 request tính cả tool LLM, sửa định dạng và retry. Không cho retry ngầm. Task local đã dùng 5 request ở lần hoàn tất, nên hiện không đạt. Không tăng trần để cứu kết quả.

Nếu đủ điều kiện, chạy tối đa năm cặp trong namespace mới, cùng snapshot, lịch, model, giới hạn và cấp quyền. So original với direct selective recovery sau khi tích hợp vào cùng rollback tool. Một cặp nguồn đơn, một cặp có B, một cặp latch, một hot và một quiet. Đây là pilot tùy chỉnh. Chỉ dùng input text, một completion, không stream, không công cụ tính phí. Ghi riêng task completion, đúng theo đối chứng, ghi ngoài kế hoạch, cập nhật hợp lệ, downtime, bước và token. Dừng khi chứng nhận sai, mất cập nhật, thiếu usage, vượt quyền, lỗi gateway hoặc thiếu bằng chứng. Giữ điều kiện tiến bộ của pilot cũ. Không kết luận thống kê từ năm cặp.

## Cưỡng chế

[ledger.py](ledger.py) là bộ kiểm tra ngân sách ngoại tuyến. send luôn từ chối. Không cung cấp credential. Sổ SQLite BEGIN IMMEDIATE, synchronous FULL, một yêu cầu đang chờ, id duy nhất và digest nội dung, mỗi lượt ghi vai trò, episode, thời điểm, request/response ID và nguyên bản usage. Hai đơn vị bằng một micro-USD. Giá text chuẩn 2,50 USD vào và 10 USD ra mỗi triệu. Tính cả token cache theo giá thường để bảo thủ. Không cộng token chi tiết lần nữa.

Gateway tương lai phải là tiến trình duy nhất giữ khóa, dùng một DB cố định không thể thay thế bởi agent, giới hạn endpoint, model, mức giá chuẩn, prompt 6.000 theo bộ đếm trước gửi và output 800. Ước tính 0,023 USD/request, 0,92 USD cho 40 request. Để bảo thủ với overhead chat, giữ trước 0,328 USD theo cả cửa sổ 128k và 800 token ra trước từng request. Không gửi nếu tổng đã chốt cộng khoản giữ mới vượt 10 USD. Chốt theo usage từng response, không dùng snapshot tích lũy của CrewAI. Lưu chi tiết cached, reasoning nếu provider trả. Timeout, crash hoặc usage không hợp lệ giữ nguyên khoản dự phòng và chặn mọi yêu cầu mới cho tới khi đối soát với nhà cung cấp. Chỉ giải phóng sau khi xác minh đúng model, request, giá, thời điểm và response. Đối chiếu hóa đơn cuối theo project. Không khấu trừ tín dụng dự kiến.

[Test](ledger.txt) thử khóa sau restart, giao dịch chưa chốt, sai tổng token, ID trùng, giới hạn episode và chặn request tiếp theo sau 9,78 USD giả lập. Không gửi bất kỳ request trả phí nào. Chưa có gateway mạng được triển khai hay kiểm định đầu cuối. Trần thực hiện hiện tại là 0 USD.
