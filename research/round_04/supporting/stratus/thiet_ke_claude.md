# Thiết kế độc lập của Claude (27/12/2026, ghi TRƯỚC khi đọc Codex 83)
**Giả định bỏ:** mốc tham chiếu đóng băng. TNR dùng s_pre cho cả hai phép: giữ (μ(s_post) ≤ μ(s_pre)) và hoàn tác (U(s_post) = s_pre).
**Thay bằng:** mốc phản thực sống r_t = trạng thái lúc t nếu giao dịch của agent không xảy ra. r_0 = s_pre; r_{t+1} = F(r_t, w_t), w_t là sự kiện ngoài.
- Giữ: μ_k(s_t) ≤ μ_k(r_t). Hoàn tác: đưa s về r_t, không về s_pre. Không có sự kiện ngoài thì r_t ≡ s_pre và ta thu lại đúng TNR.
- Bảo đảm mới (không kém hơn không-làm-gì): ở mọi trạng thái nhìn thấy, μ(s_t) ≤ μ(r_t). Yếu hơn về mức tuyệt đối, nhưng đúng khi môi trường tự đổi.
**Cách tính r_t khi không biết tác dụng công cụ và bộ điều khiển nền:** LLM viết giả thuyết dạng CHƯƠNG TRÌNH cho từng bên ghi; chỉ giữ chương trình tái tạo ĐÚNG lịch sử thật khi chạy lại; rồi chạy lại lịch sử đó bỏ các lệnh của agent. Lịch sử thật là bộ kiểm, không cần nhãn. Các chương trình cùng khớp lịch sử nhưng cho r_t khác nhau = phần chưa nhận dạng được.
**Không thuộc gốc chung:** severity vô hướng (lệch mục tiêu, cần thứ tự từng phần, độc lập với mốc).
**Tác dụng trễ:** thuộc một phần: mốc sống cho phép so ở mọi t, nhưng khi nào ngừng theo dõi vẫn là câu hỏi riêng.
**Kế thừa, không nhận là mới:** Retro (OSDI 2010) gỡ hành động và chạy lại phần bị ảnh hưởng, cần ghi đủ phụ thuộc đọc và chương trình chạy lại được; mốc "không làm gì" (Krakovna 2018); mô hình thế giới dạng chương trình.
**Chỗ có thể mới:** r_t dùng chung cho giữ và hoàn tác; dựng từ nhật ký ghi KHÔNG có phụ thuộc đọc, bằng chương trình tự kiểm qua chạy lại lịch sử.
**Bác bỏ khi:** Opus tự suy ra trạng thái cần khôi phục từ cùng nhật ký tốt ngang; hoặc khớp lịch sử không kéo theo đúng phản thực.
