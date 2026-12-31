# EXEC-27 · Lỗi im lặng: đối thủ có đích và mức chứng thực (NHÁP, chưa khoá)
**Phát triển (đã nhìn):** 12 cơ chế 1300–1311, 1 vết mỗi cơ chế, hai chế độ. **Xác nhận:** 16 cơ chế mới 1500–1515, vết 12000–12015, cùng bộ sinh luật (chỉ xác nhận TRONG họ này). Đơn vị: cơ chế; bootstrap ghép cặp 1.000 lần. Model opus-5-5, effort low.
**Chế độ chính "sau":** chỉ có nhật ký từ lúc agent ghi. Chế độ phụ "ca": cả vết hiện tại.
**Nhánh:** h0 (PROG, 3 vòng); độc lập h0+3; đa dạng h0+3 (không biết chỗ quyết định); có đích h0+3 (được cho lần gọi phản thực của h0 và mức chứng thực, buộc khác trạng thái cuối). Không nhánh nào thấy luật thật.
**Mức chứng thực** của một lần gọi phản thực: số lần gọi thật trong nhật ký đi qua cung nhánh hiếm nhất mà h0 đi ở lần gọi đó.
**Hỏi:** môi trường chạy thử một bên ghi trên trạng thái phản thực đang có, trả về ghi đúng (GIẢ LẬP bằng luật thật). Hỏi 1, 2, 3 lần; hoà thì trung bình 20 cách phá hoà.
- **H1 (chọn câu hỏi):** gỡ hư hại trung bình khi hỏi 1–3 lần, chứng thực − độc lập (3), chế độ "sau": cận dưới > 0.
- **H2 (không chỉ là hỏi sớm):** chứng thực − theo thời gian: cận dưới > 0.
- **H3 (đối thủ có đích xếp hạng rủi ro):** rủi ro tại độ phủ 75% trên các ô h0 sửa, có đích (h0+3) − độc lập (h0+3), "sau": cận trên < 0.
- **H4 (đối thủ thêm gì ngoài tín hiệu miễn phí):** có đích + chứng thực − chứng thực, như H3: cận trên < 0. Không đạt → không nhận đối thủ là đóng góp.
- **H5 (không hại khi đủ bằng chứng hơn):** H1 ở chế độ "ca": cận dưới > −2.
- **H6 (chi phí):** token ra của có đích ≤ độc lập, "sau".
Chưa đủ dữ liệu để kết luận nếu h0 sai dưới 10 ô ở "sau". Báo mọi tiêu chí. Ca lỗi gọi model thử lại 1 lần, rồi loại cả cơ chế ở mọi nhánh và đếm.
**Nếu không đạt:** quy về sinh / biểu diễn / tìm kiếm / ước lượng bất định / quyết định bằng các phép đã có: kho có bản đúng, đối thủ cho đúng giá trị ô sai, thứ hạng ô sai, và thứ tự ORACLE.
