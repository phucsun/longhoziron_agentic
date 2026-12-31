# CREDIT-SIM · Công tính bằng phép nối có phản ánh đúng đóng góp không? (CPU, hư cấu, khoá trước khi chạy)
Thế giới: 3 quan hệ một-một, mỗi lớp 8 thực thể, 6 worker; mỗi cạnh nằm ở 1 worker, cạnh thuộc đường vàng có xác suất d nằm thêm ở worker thứ hai. Worker sót mỗi cạnh với xác suất p, ghi tên khác (nối cứng hụt) với xác suất a.
Oracle: worker "có ích" nếu đã xuất đúng ≥1 cạnh đường vàng (kể cả tên khác). R = đáp án nối duy nhất và đúng. LOO = R(T)−R(T bỏ worker); Shapley chính xác trên 64 tập con.
Đo: tỷ lệ câu có tín hiệu; độ nhạy (có ích và công>0); độ chính xác (công>0 và có ích); với worker có ích mà LOO=0: do trùng, do cạnh khác thiếu, hay do phép nối.
Dùng được làm tín hiệu chẩn đoán nếu độ nhạy LOO ≥ 0,8 ở mức p, a, d thực tế (UR-1/GAP: p≈0,25, a≈0,27). Dưới đó: không dùng để huấn luyện ở dạng này.
