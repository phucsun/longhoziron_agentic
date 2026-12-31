## 1. Chấm 16 bằng chứng

Đối chiếu memory thực lưu trong `calls.jsonl` với quan hệ vàng trong `grade_input.md`. S = đến sớm.

| Câu.bước | Lượt | S | Quan hệ cần ghi | Chấm |
|---|---:|:---:|---|---|
| 48.1 | 3 | | Arie sinh tại Indonesia | Nguồn thiếu¹ |
| 48.2 | 1 | ✓ | Indonesia và East Timor lập Commission | CÒN |
| 48.3 | 1 | ✓ | Tổng thống East Timor là Guterres | CÒN² |
| 49.1 | 4 | | Castiliscar thuộc Aragon | CÒN |
| 49.2 | 3 | ✓ | Martin chết tại Barcelona | Nguồn thiếu³ |
| 49.3 | 1 | ✓ | Palau ở Barcelona xây thế kỷ XV | CÒN |
| 50.1 | 3 | | Chiếu chỉ gửi Karmapa | CÒN |
| 50.2 | 1 | ✓ | Yongle đón Karmapa tại Nanjing | CÒN |
| 50.3 | 2 | ✓ | Nanjing có pingtan, kịch nói, múa rối | CÒN |
| 52.1 | 4 | | East Coasting của Charles Mingus | CÒN |
| 52.2 | 3 | ✓ | Mingus sinh tại Nogales, Arizona | CÒN |
| 52.3 | 4 | | Phoenix đông dân nhất Arizona | CÒN |
| 52.4 | 3 | ✓ | Andretti thắng tại Phoenix năm 1993 | CÒN |
| 53.1 | 3 | | Trojans của Atlas Genius | CÒN |
| 53.2 | 2 | ✓ | Atlas Genius phát hành qua Warner Bros. Records | CÒN |
| 53.3 | 1 | ✓ | Warner Music Group là công ty mẹ Warner Bros. Records | CÒN |

¹ Đoạn 48.1 chỉ nói “Indonesian footballer”, không xác nhận nơi sinh.  
² Đoạn 48.3 trong bản chấm bị ngắt tại “President Francisco Gute”. Quan hệ có xuất hiện, m1 và m4 ghi đủ tên vàng.  
³ Đoạn 49.2 chỉ nói “Count of Barcelona”. m3 và m4 đều nhận diện đúng việc thiếu nơi mất.

## 2. Tổng và chỉ số chính

| Chỉ tiêu | Kết quả |
|---|---:|
| CHƯA GHI | 0 |
| MẤT | 0 |
| CÒN | 14 |
| Nguồn thiếu quan hệ | 2 |
| CHƯA GHI trong nhóm đến sớm | 0/9 chấm được, 1 thiếu nguồn |
| Memory thực lưu | TB 363,05 ký tự, 279–400 |
| Memory vượt hạn và bị cắt | 6/20 |

**Câu trả lời đúng 5/5** theo nội dung đáp án vàng.

| Câu | Chấm | Ghi chú |
|---|---|---|
| 48 | Đúng | Francisco Guterres |
| 49 | Đúng | Thế kỷ XV, có cảnh báo giả định |
| 50 | Đúng | Đủ ba loại vàng, thêm các loại opera có trong nguồn |
| 52 | Đúng | Mario Andretti |
| 53 | Đúng | Warner Music Group |

**Áp CRITERIA.md → bỏ hướng C theo ngưỡng đã khóa.** Ngay cả khi quy trường hợp 49.2 thành CHƯA GHI theo kịch bản bất lợi nhất, kết quả vẫn chỉ là 1/10. Tuy nhiên, kết luận này giới hạn trong thiết kế hiện tại.

## 3. Phản biện thiết kế

| Điểm yếu | Bằng chứng định vị | Phép thử nhỏ nhất |
|---|---|---|
| **Mạnh nhất — đến sớm chưa chắc chưa biết quan trọng** | `agent.py` đưa toàn bộ câu hỏi ở mỗi lượt. 49.m1 đã nhận ra Palau và năm xây dựng. 48.m1 đã lập hai nhánh đáp án. 50.m1 đã xác định Nanjing. | Chạy lại cùng đoạn và thứ tự, che phần câu hỏi tiết lộ quan hệ đích đến khi bước trước xuất hiện. So sánh CHƯA GHI. |
| Kiến thức sẵn giúp chọn bằng chứng | 52.m3 đoán Mingus trước khi album xuất hiện ở lượt 4. 53.m2 đoán Atlas Genius trước lượt 3. | Thay nhất quán tên riêng bằng bí danh trong hai câu này rồi chạy lại. |
| Nhiễu có thể quá dễ, ngân sách đủ rộng | 49.m2 ghi “nothing relevant”. 53.m2 còn chứa nhiều hãng đĩa phụ. 52.m1 giữ được nhiều thành phố ứng viên. Bốn tệp không chứa đầy đủ đoạn nhiễu để kiểm chứng trực tiếp. | Giữ 400 ký tự, thay vài đoạn nhiễu bằng ứng viên cùng loại quan hệ với bằng chứng vàng. Sau đó thử riêng mức 200 ký tự. |
| Đáp án đúng vẫn có thể thiếu chuỗi chứng minh | 49.m1 đã có đáp án cuối, 49.m4 thừa nhận thiếu nơi mất. 48.1 thiếu nơi sinh. | Bổ sung đúng hai quan hệ thiếu và chấm riêng độ đầy đủ của chuỗi suy luận. |

**Kết luận độc lập:** Không quan sát thấy lỗi CHƯA GHI trên các bằng chứng hợp lệ. Điểm chưa được kiểm nghiệm thuyết phục là khả năng giữ bằng chứng khi agent thực sự chưa thể nhận ra giá trị của nó. Tôi ưu tiên phép thử che gợi ý trong câu hỏi trước khi loại bỏ giả thuyết rộng hơn.