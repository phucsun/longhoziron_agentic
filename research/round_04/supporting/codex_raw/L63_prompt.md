Bạn là nhà nghiên cứu thiết kế phương pháp, làm ĐỘC LẬP; người điều phối cũng đang tự thiết kế và không cho bạn biết ý mình. Chỉ đọc, không sửa file, không gọi tác nhân khác. Hãy phát triển, không chỉ bác bỏ.
Hướng đã chốt: đọc văn bản dài bằng nhiều worker, worker gửi quan hệ còn để ngỏ biến (chủ thể, giá trị, nguồn) thay vì đáp án, rồi nối. Gốc: Chain-of-Agents (NeurIPS 2024), LLM×MapReduce (ACL 2025).
Sự thật đã kiểm:
- Bản ngây thơ KHÔNG mới: SLIDERS (arXiv 2604.22294) và DocSage (arXiv 2603.11798) trích song song theo lược đồ của câu hỏi rồi truy vấn SQL; HOLMES, SR-RAG (Findings ACL 2026), ORACLE dùng biểu diễn quan hệ hoặc logic; SpecHop (NeurIPS 2026) giảm độ sâu bằng suy đoán; semantic operators (LOTUS, PVLDB 2025), QUEST tối ưu chi phí trích.
- Thí nghiệm hư cấu, model mạnh, 3 chặng, 40 dữ kiện cạnh tranh mỗi chặng, 6 câu mỗi ô: Chain-of-Agents đúng 6/6 ở cả thứ tự xuôi và ngược; LLM×MapReduce nguyên bản 0/6; bỏ luật vứt mảnh "[NO INFORMATION]" thì 6/6 khi 4 cạnh tranh, 0/6 khi 40; quan hệ để ngỏ rồi nối bằng mã 6/6, ít hơn CoA khoảng 1/3 token.
- MuSiQue 16K: dữ kiện cạnh tranh ít; biết chủ thể thì BM25 đưa đoạn cần vào top 5 ở 207/219 chặng.
Có thể đọc: research/round_04/44_architecture_proposal.md (bản nháp cũ của người điều phối, mục 4 còn sơ sài), research/round_04/supporting/strong/.
Nhiệm vụ:
1 Suy luận nhiều chặng có buộc thực thi tuần tự không? Tách bốn loại phụ thuộc: logic, thông tin, thực thi, truyền thông. Nêu định lý hoặc phản ví dụ, trích đúng kết quả đã có (ví dụ Beame, Koutris, Suciu PODS 2013) thay vì tự nhận.
2 Điểm yếu cấu trúc nặng nhất của "trích để ngỏ rồi nối", kể cả với model mạnh.
3 MỘT cơ chế thuật toán cốt lõi vượt qua điểm yếu đó, có công thức, giả mã, phân tích chi phí (đọc, token truyền, độ sâu, bộ nhớ) và xác suất đúng khi trích sót hoặc sai.
4 So từng bước với SLIDERS, DocSage, QUEST và nửa nối (semi-join), magic sets, adaptive query processing: phần nào đã có, phần nào còn lại.
5 Trả lời phản biện "đây chỉ là trích thông tin song song rồi nối cơ sở dữ liệu" trong tối đa 5 câu có thể bảo vệ bằng thí nghiệm.
6 Thí nghiệm tự nhiên nhỏ nhất đủ bác bỏ, trên MacBook với model 4B. Đối chứng mạnh nhất phải thắng.
7 Khi nào nên bỏ hướng này.
Tối đa 1.500 từ, tiếng Việt. Không bịa bài; chưa kiểm thì ghi chưa xác minh.
