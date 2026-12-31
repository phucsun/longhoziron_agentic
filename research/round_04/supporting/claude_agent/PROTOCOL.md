# Claude đóng vai agent · khoá trước khi xem dữ liệu (26/12/2026)
- 8 câu rest.json[40:48], chưa dùng ở đâu. Không in đáp án vàng hay vị trí đoạn hỗ trợ trước khi ghi xong cả 4 lượt.
- Đọc cuốn chiếu 4 lượt x 5 đoạn. Sau mỗi lượt ghi memory (<= 400 ký tự/câu) ra file mới; không sửa file lượt trước.
- Chỉ ghi điều có trong đoạn. Câu trả lời cuối do gemma3:4b đọc memory cuối; báo thêm câu trả lời của Claude (kém tin cậy hơn vì Claude vẫn thấy các lượt trước trong ngữ cảnh).
- So với gemma3:4b tự ghi memory, cùng câu, cùng chunk, cùng giới hạn 400 ký tự.
- Đọc kết quả: Claude giữ đủ chuỗi >= 7/8 -> với model mạnh, nút thắt trích và nén phần lớn biến mất ở quy mô này.
- Giới hạn: n = 8; Claude có thể đã nhớ MuSiQue/Wikipedia từ huấn luyện.
