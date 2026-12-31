### Mục 2–3

- **Trộn hai thước đo.** MemAgent 4B/9B đạt 19,79/26,30% Sub_EM, còn 120B đạt 35,71% MRR, tức tỷ lệ giữ được thông tin trong những câu từng ghi nhận thông tin. Không thể xếp thành một đường tăng theo kích thước model. Cùng bảng, Qwen2.5-32B đạt MRR 78,02%. (PARSER B.1, T7a; MHM Định nghĩa 2, T4.)
- **Thí nghiệm nội bộ chưa cô lập ảnh hưởng model.** Claude không quên ngữ cảnh, nghi rò rỉ câu 3, đủ chuỗi chỉ 5/8. Không thấy nguồn cho Opus 5.5 đạt 5/5. (`28_claude_as_agent.md`, dòng 3–30.)
- **MemDuet đúng số nhưng suy luận quá mức.** Bản API dùng Luna/Sol, bỏ huấn luyện và đổi cơ chế duyệt. Chưa thể quy việc mất lợi thế độ chính xác cho model mạnh. (MemDuet T6, B.5.)

### Mục 4

- Khác biệt đáng kiểm chứng là **phát đồng thời trạng thái biến có ràng buộc danh tính, rồi hợp nhất các quan hệ liên bước bằng code**. XpandA đã có trạng thái câu hỏi và replay, PARSER đã trả cả trích dẫn, LongAgent đã xử lý xung đột. (XpandA Hình 2; PARSER prompt subagent; LongAgent mục CONFLICT.)
- **Lỗi mạnh nhất là vòng luẩn quẩn về tính liên quan.** Khi chưa biết X trong A→X→Y, agent chứa X→Y không biết X nào cần trả. Trả hết thì có thể bùng nổ ứng viên. Mỗi biến có bằng chứng vẫn có thể ghép nhầm hai danh tính. Chỉ dừng khi có chuỗi nhất quán. (`28`, câu 6–7; `30`, phần rủi ro.)

### Mục 5

- **Không nhận diện được nguyên nhân.** 9B có thể bù lỗi kiến trúc, cả hai cỡ có thể cùng yếu. PARSER còn giữ reader 4B (§3.1). Sửa tối thiểu bằng thiết kế 2×2, hai cỡ × gốc/sửa, cùng câu, ngân sách và RL, đo chênh lệch ghép cặp cùng tương tác. Ngưỡng 10% chỉ dành cho mục tiêu tăng độ đúng, không dùng để loại cải tiến chi phí (`30`, Bước 0–1).