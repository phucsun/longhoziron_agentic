```jsonl
{"n":1,"edges":["S","I","S"],"table_sufficient":false,"open_fail":["missing_relation","unsupported_inference"],"first_break":2,"openl_source":"parametric","note":"Nguồn chỉ đặt tranh của Titian tại Venice, không nói nơi ông mất. Bảng có nhiều địa điểm dịch bệnh."}
{"n":2,"edges":["S","I","S","S"],"table_sufficient":false,"open_fail":["missing_relation","unsupported_inference"],"first_break":2,"openl_source":"shortcut","note":"Rapson thiết kế công trình ở Minneapolis, không có thông tin ông mất tại đó. Bảng chỉ có một hiệp ước."}
{"n":3,"edges":["S","A","A"],"table_sufficient":true,"open_fail":["alias","relation_normalization"],"first_break":2,"openl_source":"derivable","note":"Saint Peter phải ghép với St. Peter's Basilica, rồi Vatican City phải ghép với Governor of Vatican City."}
{"n":4,"edges":["S","I","I"],"table_sufficient":false,"open_fail":["missing_relation","unsupported_inference"],"first_break":2,"openl_source":"parametric","note":"Toronto là nơi hoạt động của tay trống. Nguồn gọi Casa Loma là mansion. Cả Toronto và Casa Loma đều vắng bảng."}
{"n":5,"edges":["A","I","I","I"],"table_sufficient":false,"open_fail":["wrong_decomposition","relation_normalization","missing_relation","unsupported_inference"],"first_break":2,"openl_source":"parametric","note":"Chặng hai cần tìm quận chứa Appleton. Các đoạn nguồn không xác nhận trực tiếp quan hệ hành chính, giáp ranh hay quận lỵ."}
{"n":6,"edges":["S","A","S"],"table_sufficient":true,"open_fail":["alias","relation_normalization"],"first_break":2,"openl_source":"derivable","note":"Chuẩn hóa Saint Peter thành St. Peter và dựng tên basilica là đủ để nối đến Vatican City."}
{"n":7,"edges":["S","A","S","A"],"table_sufficient":true,"open_fail":[],"first_break":null,"openl_source":"derivable","note":"Câu gốc cho phép chuyển từ giải NFL sang trò chơi cùng tên. OPEN nối thành công dù có chú thích thực thể."}
{"n":8,"edges":["S","S","S"],"table_sufficient":false,"open_fail":["incomplete_formulation","ambiguous_binding","unsupported_inference"],"first_break":1,"openl_source":"parametric","note":"Bảng ghi Islam được thảo luận tại mục Jordan, không xác nhận phổ biến nhất. Ali có nhiều người vợ, Fatimah được chấp nhận."}
{"n":9,"edges":["S","A","A"],"table_sufficient":false,"open_fail":["entity_mismatch","alias","relation_normalization"],"first_break":2,"openl_source":"shortcut","note":"Pakistan không hiện trong khóa chặng hai. Hindu và Hind thiếu liên kết từ nguyên rõ ràng. India là ứng viên cuối duy nhất."}
{"n":10,"edges":["S","S","A"],"table_sufficient":true,"open_fail":["incomplete_formulation","evaluation_artifact"],"first_break":3,"openl_source":"wrong","note":"Bảng có April 2012 nhưng cả hai chỉ trả năm. Câu hỏi không phân biệt thời điểm giới thiệu và mở bán."}
{"n":11,"edges":["A","I","A"],"table_sufficient":false,"open_fail":["entity_mismatch","missing_relation","unsupported_inference"],"first_break":1,"openl_source":"shortcut","note":"Bảng trả Zaragoza thay vì Aragon. Tước Count of Barcelona không xác nhận nơi mất. Chỉ có một niên đại xây dựng."}
{"n":12,"edges":["S","I","A"],"table_sufficient":false,"open_fail":["missing_relation","relation_normalization","unsupported_inference"],"first_break":2,"openl_source":"shortcut","note":"Nguồn chỉ nói Gabrieli dạy học tại Venice. Dòng duy nhất về cây cầu đã chứa Rio di Palazzo."}
{"n":13,"edges":["S","A","I","I"],"table_sufficient":false,"open_fail":["entity_mismatch","missing_relation","unsupported_inference","ambiguous_binding"],"first_break":2,"openl_source":"wrong","note":"American River thay California. Thành lập Sacramento không xác nhận nơi làm việc. Địa chỉ trường không chứng minh giáp ranh. OPENL đoán Kentucky."}
{"n":14,"edges":["S","S","S"],"table_sufficient":true,"open_fail":[],"first_break":null,"openl_source":"derivable","note":"Ba khóa nối trực tiếp. Worker đã diễn giải quê quán ban nhạc và việc thuê bến thành quan hệ cần hỏi."}
{"n":15,"edges":["A","S","S"],"table_sufficient":true,"open_fail":["alias","evaluation_artifact"],"first_break":1,"openl_source":"derivable","note":"Jucy Lucy khác Juicy Lucy một ký tự. Southwards trả lời đúng hướng chảy dù đáp án vàng dài hơn."}
{"n":16,"edges":["S","I","A"],"table_sufficient":false,"open_fail":["missing_relation","unsupported_inference","relation_normalization"],"first_break":2,"openl_source":"wrong","note":"Không có bộ quốc tịch Merkel. OPENL dùng thông tin ngoài bảng về tuổi thơ tại Đông Đức nhưng kết thúc dang dở."}
```

### Tổng hợp

| Chỉ số | Số lượng |
|---|---:|
| Tổng câu | 16 |
| Tổng chặng | 52 |
| S — Khớp | 25 |
| A — Khác biểu diễn | 15 |
| I — Nguồn chỉ ngụ ý hoặc không xác nhận | 12 |
| M — Worker bỏ sót | 0 |
| W — Giá trị sai | 0 |
| Bảng đủ suy luận | 6/16 |
| Bảng không đủ | 10/16 |
| OPEN đúng | 2/16 |
| OPENL derivable | 5/16 |
| OPENL shortcut | 4/16 |
| OPENL parametric | 4/16 |
| OPENL wrong | 3/16 |
| OPENL đúng theo cách chấm trên | 13/16 |

### Nhận định

Khoảng cách 11 câu gồm **3 câu phục hồi bằng hiểu ngôn ngữ và phép ghép, 4 câu đi tắt, 4 câu cần kiến thức ngoài bảng**.

- **Trích xuất** — Không thấy trường hợp chắc chắn worker bỏ sót quan hệ được phát biểu trực tiếp. Nhiều đoạn vàng chỉ đồng hiện thực thể, đặc biệt quan hệ nơi mất.
- **Biểu diễn** — 15 chặng A cho thấy khóa thực thể không đồng nhất, tham số nằm trong tên quan hệ và khác mức địa lý.
- **Phép ghép** — Các câu 3, 6, 15 có thể phục hồi bằng chuẩn hóa tên và dựng khóa theo mẫu.
- **LLM** — Thành công trên bảng thiếu không chứng minh khả năng nối đa chặng đầy đủ.

**Ca chưa chắc** gồm 8 và 9 (mức suy luận ngôn ngữ được phép), 10 (độ chính xác thời gian), 16 (đầu ra bị cắt). Phân loại shortcut/parametric là suy đoán từ bằng chứng khả dụng, không xác nhận cơ chế nội tại của LLM. `first_break` là chặng đứt suy luận đầu tiên ước tính, do file không chứa nhật ký thực thi OPEN.