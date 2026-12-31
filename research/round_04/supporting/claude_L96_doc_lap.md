# Thiết kế độc lập của Claude (viết trước khi đọc Codex 96), 27/12/2026
Dữ kiện: stratus/arch/khacbiet.txt, dabo2.txt, chinhxac.txt.
## Nguyên nhân gốc
EXEC-26 biểu diễn bất định bằng MỘT chương trình + khoảng ngưỡng + một ngoại lệ có đầu ra tuỳ ý. Hai hệ quả: (a) nơi chưa quan sát, ngoại lệ tuỳ ý cho ⊤, và ⊤ của một mẫu phủ quyết cả nhóm: 1.531/1.561 ô còn lại; (b) ngoại lệ gán từng trường riêng nên sinh cơ chế không mạch lạc (mọi nhân chứng gây 6 ca vi phạm tự vi phạm bất biến). Đa số thắng trội vì dùng khối lượng phiếu; trội chỉ dùng giá đỡ nên một cơ chế hiếm phủ quyết đáp án (9/10 nhóm).
## Cơ chế thay
Thay "một chương trình + ngoại lệ tuỳ ý" bằng không gian GHÉP: LLM chỉ đề xuất thư viện thành phần Λ (điều kiện, biến đổi, miền tham số); thuật toán liệt kê mọi tổ hợp/thứ tự/tham số khớp nhật ký.
V(Λ,D)={h∈H(Λ): h(x)=y ∀(x,y)∈D}, tính riêng từng bên ghi, gộp tham số tương đương trên quan sát.
Chạy lại R(0) theo tập: mỗi lần gọi bên ghi, nếu mọi h∈V cho cùng ghi thì nhận, không thì ⊤ cục bộ.
V=∅ → tập xung đột tối thiểu của quan sát → yêu cầu LLM bổ sung đúng thành phần giải thích xung đột → lặp. Vẫn ∅ → chỉ bên ghi đó về tra bảng.
"Không biết" tách thành hai loại: thiếu quan sát (V bất đồng) và thiếu từ vựng (V rỗng). EXEC-26 gộp hai loại này vào ⊤.
## Cơ sở
Truth∈H(Λ) ⇒ quyết định nhất trí không sai (hiển nhiên, không nhận là đóng góp). Truth∉H(Λ): cận Occam: với đầu vào iid, mọi h∈H khớp m quan sát có lỗi ≤ (ln|H|+ln 1/δ)/m, không cần truth∈H. Hở: Λ chọn sau khi xem D (phải tách phần đề xuất/phần kiểm), và đầu vào phản thực lệch phân phối.
## Đối thủ mạnh nhất
K chương trình LLM trọn vẹn, cùng token, lọc theo nhật ký, bỏ phiếu đa số. Nếu ghép thành phần không hơn nó, cơ chế ghép không có giá trị.
## Dự đoán bác bỏ
(1) thư viện LLM không chứa dạng luật thật dù có phản hồi xung đột; (2) K chương trình + đa số ngang ngay; (3) V không rỗng mà nhất trí sai > 1% ô sửa; (4) thay thư viện LLM bằng thư viện chung cố định cho kết quả bằng nhau thì LLM thừa.
## Khi nào thất bại
Luật có trạng thái ẩn, đổi theo thời gian, ngẫu nhiên; thành phần thật chưa từng bắn trong nhật ký; miền tham số quá lớn.
