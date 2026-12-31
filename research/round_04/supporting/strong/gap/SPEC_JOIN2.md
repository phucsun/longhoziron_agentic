# Đặc tả phép nối bản 2 (khoá trước khi cài đặt; mỗi bên cài một bản độc lập)
Đầu vào: `plan` = list k phần tử `{"refs":[số chặng], "text":câu con}`; `rows` = list `(chặng, chủ thể, giá trị, chunk)`; `aliases` = list cặp chuỗi được xác nhận là một thực thể (mặc định rỗng).
1. canon(s): Unicode NFKD bỏ dấu, chữ thường, bỏ mọi đoạn trong ngoặc tròn, thay ký tự không phải chữ/số bằng dấu cách, gộp cách, bỏ một mạo từ đầu (the/a/an).
2. Bộ không hợp lệ: chủ thể hoặc giá trị (trước canon, bỏ ký tự đầu không phải chữ) bắt đầu bằng none, unknown, unspecified, "not " (không phân biệt hoa thường), hoặc canon rỗng. Bỏ.
3. Hai tên khớp khi: canon bằng nhau; hoặc phần trước dấu phẩy đầu tiên của một bên (sau khi bỏ ngoặc) có canon bằng canon toàn bộ bên kia; hoặc cùng lớp tương đương (đóng bắc cầu, đối xứng) sinh từ aliases tính trên canon. KHÔNG khớp tập con: "Germany" ≠ "East Germany".
4. Chặng không tham chiếu: chủ thể khớp nếu canon(chủ thể), dài ≥3 ký tự, xuất hiện trọn từ trong canon(text), hoặc một alias của nó xuất hiện như vậy.
5. Chặng một tham chiếu r: chủ thể phải khớp giá trị của bộ được chọn ở chặng r. Nhiều tham chiếu: ném ValueError (bộ hai ngôi không diễn đạt được), không đoán.
6. Kết quả: dict gồm `paths` = tập mọi phép gán đầy đủ (tuple canon giá trị theo chặng), `answers` = tập canon giá trị chặng cuối, `cut` = chặng nhỏ nhất mà không còn phép gán một phần nào (None nếu đủ). Không cắt số đường: nếu vượt 200000 đường thì ném OverflowError. Bộ trùng sau canon chỉ tính một lần. Kết quả bất biến với thứ tự hàng và thứ tự chunk.
7. Nhiều đáp án là "mơ hồ", không tự chọn. Hai giá trị khác nhau cho cùng (chặng, chủ thể) báo ở `conflicts` = tập (chặng, canon chủ thể), kể cả quan hệ vốn nhiều giá trị.
