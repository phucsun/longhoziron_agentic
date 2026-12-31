Có **hai chỗ cần thu hẹp kết luận**.

- **CLM (dòng 13).** “Xoá nhầm vẫn mất” bỏ qua cơ chế lưu ngoài và truy xuất lại. CLM, 2609.37725, Hình 2 và thí nghiệm *KV Store*, *Log Triage* mô tả rõ “offloading & retrieval”. **Sửa:** “Xoá mà chưa lưu ngoài thì mất; lưu ngoài cần thêm bộ nhớ.”
- **LCLM (dòng 14).** “Cần pre-train gần 400B token” biến chi phí thực nghiệm thành điều kiện bắt buộc. 2606.09659, phần Introduction, viết “continually pre-train […] on nearly 400B tokens each”. **Sửa:** “Mỗi mô hình trong bài được huấn luyện tiếp trên gần 400B token.”

**Khoảng trống:** Chưa thấy paper trực tiếp phản bác khi giữ đủ ba điều kiện một lượt, bộ nhớ nhỏ cố định và không lưu nguồn. Tuy nhiên, PGM (2611.39321, phần chứng minh với \(Y=X_Z\)) đã chỉ ra giới hạn thông tin của bài toán này. Nên sửa thành “giảm xác suất bỏ sót bằng chứng chưa rõ liên quan”, tránh hàm ý có thể bảo đảm cứu mọi bằng chứng.

**Chưa xác minh:** Novelty, chi tiết ngoài abstract của GRU-Mem và MemAgent, cùng các số recall@3 và +0,575 trong bản nháp.