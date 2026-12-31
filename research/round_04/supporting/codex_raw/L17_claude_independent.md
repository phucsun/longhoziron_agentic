# Lượt 17 · Bản độc lập của Claude (viết TRƯỚC khi đọc L17_answer.md)

**1. Hạn chế gốc, có điều kiện.** Agent đọc phải lọc và chọn khi chỉ có truy vấn q_t và một chunk. Tin nhắn trả về không có chỗ báo "còn đối tượng khác cũng khớp". Lead có thể hỏi lại mọi chunk, nên mất mát chỉ thành vĩnh viễn khi lead KHÔNG THẤY dấu hiệu mất. Vấn đề là *mất mát không quan sát được*, không phải mọi mất mát.
Phản bằng chứng: 90% đoạn vàng (151/168) vẫn được trích ở một lượt nào đó. Hiện tượng giấu đối tượng: 3/49 câu, làm sai 1.

**2. Chốt cục bộ hay hoãn.** Chốt khi thuộc tính phân biệt nằm trong q_t và trong chunk. Hoãn khi nó nằm ở chunk khác, ở mắt xích sau, hoặc bị lead làm rơi khỏi q_t. Ca 10937 thuộc loại cuối: câu hỏi ghi "Wild Geese (Film)", lead hỏi "Wild Geese film director". Vì vậy đối thủ rẻ nhất của APR là GỬI KÈM CÂU HỎI GỐC cho agent đọc.

**3. Độ phổ biến (longlen.py, quy tắc văn bản, không dùng kết quả phương pháp).** Câu 2Wiki có đoạn khác trùng tên với đoạn vàng: 14K 9/128, 112K 14/128. Tính cả lồng tên: 26 và 35. Cùng câu 112K rút ngẫu nhiên còn 100 đoạn: 3 và 6. Vậy độ dài có làm tăng tên cạnh tranh, nhưng trên benchmark này mức trùng tên chỉ 7–11%. Trần lợi ích của APR trên 2Wiki có lẽ chỉ vài điểm.

**4. Hạn chế của APR.** Danh sách phình theo số đối tượng; lead 4B nhiễu; dồn lỗi sang bước chọn; tốn token cả khi không mơ hồ; không cứu được chunk trả Unknown sai; không cứu được truy vấn sai.

**5. Cơ chế đề xuất: tín hiệu trước, chi tiết sau.** Agent đọc luôn trả câu trả lời tốt nhất + SỐ đối tượng khớp khác + tên của chúng (vài token). Danh sách đầy đủ giữ ở phía agent. Lead chỉ mở khi cần phân biệt. Ngân sách truyền chỉ tăng ở câu mơ hồ. Rủi ro: agent không đếm được cái nó không nhận ra; lead 4B không biết khi nào nên mở.

**6. Chọn chunk.** 14K chỉ có 3,6 chunk nên không kiểm được. 112K (25,6 chunk), BM25 theo câu hỏi gốc giữ đoạn vàng: top-3 56%, top-8 72%, top-14 83%; đủ mọi đoạn vàng ở top-14 chỉ 63%. Router từ vựng theo câu hỏi làm mất bằng chứng quá nhiều. Chưa đo với truy vấn từng lượt ở 112K.

**7. Bác bỏ rẻ nhất.** P4 (đã khoá), rồi so danh sách với "gửi kèm câu hỏi gốc" trên cùng câu. Nếu câu hỏi gốc cứu được phần lớn ca trùng tên thì APR không còn lý do.
