# Hướng dẫn gán nhãn (khoá trước khi gán)
Đọc nghĩa, không khớp chuỗi. Mỗi ca ba nhãn:
- **S** (đủ về nghĩa): chỉ từ các *mảnh lead đã nhận* + câu hỏi, người đọc cẩn thận có suy ra được đáp án đúng không? `1` có; `0` không; `?` nhập nhằng thật. Cho phép suy luận thông thường (American-born film director → Mỹ); không cho kiến thức chuyên biệt ngoài văn bản.
- **L** (nút thắt đầu tiên quyết định): `ACQ` chưa bao giờ có mảnh từ đoạn cần; `EXT` đã có mảnh từ đoạn đó nhưng thiếu dữ kiện mà đoạn có; `INT` dữ kiện đủ nhưng không nối hoặc nối sai thực thể; `REA` dữ kiện đủ, nối đúng, suy luận hoặc so sánh sai; `TER` đã đủ và đáp án đúng đã hiện ra (trong mảnh, answer của reader) mà lead không kết thúc; `COR` kho không chứa dữ kiện; `EVA` đáp án thực chất đúng, hoặc nhãn/câu hỏi sai.
- **V**: vòng đầu tiên tập mảnh đủ về nghĩa (số), hoặc `-`.
Một dòng mỗi ca: `số|id|S|L|V|lý do ≤12 từ`
