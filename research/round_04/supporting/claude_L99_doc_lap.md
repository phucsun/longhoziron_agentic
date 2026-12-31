# Thiết kế độc lập của Claude cho EXEC-27 (viết trước khi đọc Codex 99), 27/12/2026
Dữ kiện: ghep/phanra.txt, hotro.txt, phantach.txt.
## 1. Ba mức đồng thuận
- Đã chứng minh: toàn bộ lớp H khai trước đã duyệt hết (vô nghiệm cho đáp án khác). Chỉ đúng tương đối với H.
- Quan sát thấy: mọi giả thuyết tìm được đồng ý; kèm số lần thử hợp lệ. Không suy ra duy nhất.
- Tìm kiếm thất bại: đối thủ được đề xuất nhưng không khớp D, hết ngân sách, hoặc trùng h0. Tách riêng, không tính là bằng chứng cho h0.
Chỉ mức 1 được gọi là "xác định". Mức 2, 3 là đầu vào cho xếp hạng rủi ro.
## 2. Đối thủ hợp lý về cơ chế
Khác kết quả là chưa đủ. Đề xuất ba điều kiện không cần độ dài mã: (a) bất biến với đổi tên thực thể, mã đơn, số thứ tự sự kiện; (b) chỗ khác h0 là một vùng đầu vào, không phải một điểm: phải giữ khác biệt khi nhiễu nhẹ đầu vào phản thực; (c) đối xứng chứng thực: phần khác của h' không được ít chứng thực hơn phần tương ứng của h0. Nếu nhánh h0 dùng ở phản thực cũng chưa từng chạy trên D thì h0 không có đặc quyền.
## 3. Độ dài mô tả
Không dùng để loại. EXEC-17 mất luật thật vì dừng ở lời giải thích đơn giản nhất. Dữ kiện mới: 5/12 bản sai ngắn hơn bản đúng. Thay bằng MỨC CHỨNG THỰC: với mỗi lần gọi phản thực của h0, đếm số quan sát trong D đi cùng đường nhánh của h0. 0 lần nghĩa là ngoại suy thuần.
## 4. Cơ chế: tìm đối thủ có dẫn hướng bằng chứng thực
h0 khớp D → chạy R_h0(0) → liệt kê lần gọi phản thực và mức chứng thực → yêu cầu đối thủ khớp D, khác trạng thái cuối, thoả mục 2 → chỉ sửa ô mọi bản hợp lệ đồng ý; ô chưa chứng thực mà không tìm được đối thủ vẫn xếp rủi ro cao.
## 5. Dự đoán bác bỏ
Mức chứng thực không xếp hạng lỗi tốt hơn tỉ lệ đồng thuận; hoặc đối thủ có đích không bắt thêm lỗi so với mẫu độc lập cùng token.
Lỗi không cách nào bắt được: luật chưa lộ và h0 đi nhánh quen (1310: phí với đơn nhỏ, chưa từng thấy). Chỉ quan sát thêm mới giải được.
