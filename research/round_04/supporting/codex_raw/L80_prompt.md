Bạn là cộng tác viên nghiên cứu độc lập, đồng thiết kế phương pháp. Chỉ đọc, không sửa file, không gọi tác nhân khác.

MỤC TIÊU. Một đóng góp phương pháp cấp kiến trúc cho LLM agent THỰC THI dài hạn: agent sửa đổi môi trường bên ngoài, cập nhật trạng thái, xử lý hậu quả hành động trước. Hỏi đáp trên dữ liệu tĩnh chỉ là phụ. Đi từ một method paper ĐÃ CÔNG BỐ (NeurIPS, ICML, ICLR, AAAI, IJCAI, ACL, EMNLP): dựng lại kiến trúc, tìm giả định cốt lõi, hạn chế cấu trúc, thay cơ chế tính toán.

DỮ KIỆN ĐÃ CÓ (kết quả của dự án):
- Khi phản chứng còn trong ngữ cảnh, ở bước kế tiếp model mạnh thường xử lý được (Haiku còn sai 2/24, Opus 0/12, ở trạng thái mà agent Llama kẹt).
- Đối chứng rất mạnh ở dữ liệu tĩnh: giữ nhật ký thô rồi tra lại.
- Mô phỏng: khi đã biết đồ thị phụ thuộc và xác suất sai, thuật toán có sẵn gần tối ưu; khó ở ước lượng và biểu diễn trạng thái.
Vì vậy cần hạn chế mà năng lực suy luận mạnh cộng nhật ký thô KHÔNG tự giải quyết. Gợi ý xuất phát, không bắt buộc: thay đổi trạng thái không quan sát được, bằng chứng đã rời ngữ cảnh, trạng thái cũ, phụ thuộc giữa các hành động đã làm, tác dụng phụ không hoàn tác, giả định sai rằng việc con đã xong.

NHIỆM VỤ. Tự đưa ra ĐÚNG MỘT đề xuất sâu nhất của bạn (nêu thêm tối đa một phương án dự phòng trong 3 dòng):
1. Phương pháp gốc, trạng thái công bố (ghi rõ nếu chưa xác minh), sơ đồ kiến trúc.
2. Giả định cốt lõi và một chứng minh ngắn: hai trạng thái môi trường khác nhau, cùng biểu diễn nội bộ, cần hai quyết định khác nhau.
3. Cơ chế tính toán bị thay, công thức, mã giả, độ phức tạp.
4. Vì sao phương pháp gốc sai kể cả khi cài đúng và dùng model mạnh. Bỏ hết lời nhắc, luật dự phòng thì còn lại đóng góp gì.
5. Đối chứng rẻ mạnh nhất (gồm: đọc lại mọi thứ trước khi hành động; kiểm tra lạc quan kiểu cơ sở dữ liệu; lời nhắc "kiểm lại trước khi làm") và vì sao đề xuất có thể thắng.
6. Công trình gần nhất trong LLM agent, cơ sở dữ liệu, lập kế hoạch cổ điển; rủi ro trùng.
7. Thí nghiệm nhân quả nhỏ nhất chạy được trên một máy Mac với model mạnh qua CLI, trong sandbox lưu và rẽ nhánh được; điều kiện thất bại cụ thể.
Không đưa xác suất được nhận. Nói thẳng chỗ yếu nhất. Trả lời bằng tiếng Việt, tối đa khoảng 1.500 từ.
