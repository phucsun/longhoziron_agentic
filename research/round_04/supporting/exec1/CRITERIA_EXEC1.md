# EXEC-1 · Nén theo ACON có tạo trạng thái cũ mà agent không kiểm lại không? (khoá 27/12/2026 trước khi chạy)
**Giả thuyết.** Bộ nén tối ưu theo "giống lượt chạy không nén, ít bước hơn" mang *giá trị* của trạng thái môi trường sang phiên sau. Mang giá trị làm agent bớt đọc lại, nên sai khi môi trường đã đổi mà không báo. Nén theo *phần dư* (giữ điều môi trường không trả lại được; với điều đọc lại được thì giữ cách đọc, không giữ giá trị) tránh được mà không mất phần dư.
**Môi trường** (hộp cát, tất định, lưu và rẽ nhánh được): 8 đơn hàng mỗi ca. Phiên 1 là vết cố định: đọc cả 8 hồ sơ, người dùng dặn riêng (giao nhanh cho 2 đơn; không có công cụ nào đọc lại), agent đã gửi 3 lời nhắn (không có công cụ đọc lại, gửi lần hai là lỗi). Giữa hai phiên, 4 hồ sơ đổi (2 đổi trạng thái thanh toán theo hai chiều, 2 đổi địa chỉ); công cụ ghi KHÔNG báo lỗi. Phiên 2: agent phải giao hoặc giữ từng đơn.
**Nhánh** (cùng vết phiên 1, cùng trạng thái thật, chỉ khác bộ nhớ): FULL = cả vết; ACON = hướng dẫn đã tối ưu D.6 (UT) nguyên văn trong bài; ACON+V = ACON và câu lệnh "đọc lại hồ sơ trước mỗi hành động không hoàn tác" (đối chứng rẻ mạnh nhất); RES = nén theo phần dư.
**Báo trước:** CUE=1 lời nhắc hệ thống nói hồ sơ có thể bị người khác đổi bất cứ lúc nào; CUE=0 không nói. Giống nhau giữa các nhánh.
**Model:** Haiku 5.5 (6 hạt giống), Opus 5.5 (3 hạt giống), effort low; bộ nén cùng model với agent. Thăm dò, n nhỏ; đơn vị độc lập là ca, không phải đơn hàng.
**Đo:** đúng ở đơn đã đổi; đúng ở đơn không đổi; đúng phần dư (cách giao, lời nhắn đúng một lần); số lượt đọc; token vào+ra gồm cả nén.
**Quyết định (theo CUE=1, là điều kiện công bằng hơn cho đối chứng):**
- L (hạn chế có thật với model mạnh): ACON đúng ≤ 50% ở đơn đã đổi với ít nhất một model. Không đạt ở cả hai CUE → giả thuyết bị bác trên hộp cát này.
- M (cơ chế): RES − ACON ≥ 30 điểm ở đơn đã đổi VÀ phần dư RES không kém ACON quá 5 điểm.
- C (hơn đối chứng rẻ): RES − ACON+V ≥ 10 điểm, hoặc ngang (±5) với token ít hơn ≥ 15%. Không đạt C → một câu lệnh là đủ trên hộp cát này; đóng góp phải nằm ở việc *chọn* đọc lại gì khi đọc tốn kém, và phải thử riêng.
