Bạn là nhà nghiên cứu thiết kế phương pháp. Chỉ đọc. Không sửa file, không gọi tác nhân khác. Đây là lượt thiết kế ĐỘC LẬP: người điều phối cũng đang tự thiết kế và sẽ không nói cho bạn biết ý mình. Đừng đóng vai người bác bỏ; hãy chủ động phát triển phương pháp.

Mục tiêu: một method paper có đóng góp cấp thuật toán, kiến trúc hoặc cách đặt bài toán cho tác tử LLM truy hồi và suy luận nhiều bước, đủ sức vào main track NeurIPS, ICML, ICLR, AAAI, IJCAI, ACL, EMNLP. Prompt mới, ngưỡng, top-k, if-else, retry, thêm bước kiểm KHÔNG phải đóng góp. Được phép train nhẹ: LoRA, mạng nhỏ, bộ ước lượng học được. Phần cứng: Mac M4 Pro 24GB và một RTX 5060 Ti 16GB. Không API trả phí. Không bó buộc vào PARSER.
Câu hỏi dẫn đường: nếu cài hoàn hảo và chỉnh tốt phương pháp gốc, với model mạnh, thì hạn chế nào VẪN còn vì chính kiến trúc hay cách đặt bài toán?

Quan sát đã đo (chi tiết ở research/round_04/42_*.md, 43_*.md, IMPLEMENTATION_AUDIT.md, research_log.md):
- Hệ lead + reader: lead chỉ nhận mảnh JSON do reader trích. Trên câu hỏi 2 chặng, chốt sai thực thể trung gian hiếm; nhiều lỗi còn lại là đã đưa đúng đoạn nhưng reader nói không có, hoặc lead không trả lời được.
- Model 4B kém ở việc phát hiện thiếu bằng chứng trên dữ liệu thật; hai model lớn làm đúng gần như tất cả trên 20 cặp mẫu nhân tạo.
- Tra lại theo đáp án dự kiến làm tăng đoạn chỉ chứa đáp án sai khi đáp án đó sai (10%→19%).
- Trên 100 câu MuSiQue 3–4 chặng, ngữ cảnh 16K token, mô phỏng truy hồi top-6: 56 câu có đoạn cần thiết được lấy về trước khi biết thực thể nối tới nó.
Tập xác nhận 397 câu MuSiQue: không được mở.

Đề xuất 2–3 hướng. Mỗi hướng, ngắn gọn:
1 phương pháp gốc và nơi đăng (nói rõ mức chắc chắn) 2 kiến trúc gốc, sơ đồ chữ 3 hạn chế cấu trúc còn lại dù cài hoàn hảo 4 bằng chứng 5 insight 6 cơ chế tính toán mới, sơ đồ chữ 7 công thức và giả mã, độ phức tạp 8 khác gì về thuật toán so với gốc 9 vì sao hơn 10 bài gần nhất và nguy cơ mất tính mới 11 thử nghiệm nhỏ nhất, kèm kết quả bác bỏ 12 chi phí trên phần cứng này 13 lập luận mạnh nhất chống lại chính nó 14 bỏ hết heuristic thì còn lại đóng góp gì; bản đơn giản hơn có đạt tương đương không; model mạnh hơn thì hạn chế còn không.
Cuối cùng xếp hạng và nói bạn sẽ đặt cược vào hướng nào. Nếu có quyền tra web thì kiểm bài gần nhất; nếu không, ghi "chưa xác minh". Không bịa bài. Tối đa 1.800 từ, tiếng Việt.
