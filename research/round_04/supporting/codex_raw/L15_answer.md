# Phản biện kiến trúc vòng 4

**Phán quyết: đầu tư B ở mức thí nghiệm, chưa đầu tư xây CLB.** Tôi đồng ý với thứ tự ưu tiên của L14, nhưng P1 hiện tại chưa đủ sức quyết định hướng B.

## 1. Nghiêm trọng nhất — CLB đang bác một phiên bản PARSER yếu hơn thực tế

Mục 5 mô tả PARSER là “1 truy vấn, 1 thực thể”, rồi “agent chính chọn 1”. **Hình 9 trực tiếp bác mô tả này.** PARSER giữ Nungesser và Coli, phát hai truy vấn song song trong cùng lượt, dùng thuộc tính phân biệt để chọn. Đây gần như toàn bộ chiến lược CLB, ngoại trừ biểu diễn trạng thái tường minh và gộp ứng viên vào một prompt.

Các tiền lệ đáng ngại:

| Công trình | Cơ chế đã có và khác biệt |
|---|---|
| [DrKIT](https://users.cs.duke.edu/~bd149/papers/drkit.pdf) | Gần nhất về thuật toán. Ánh xạ **cả tập thực thể có trọng số** qua một quan hệ thành tập tiếp theo, lặp trên văn bản đã lập chỉ mục mention. |
| [SPARQL VALUES](https://www.w3.org/TR/sparql12-query/#inline-data) | Truyền cả tập giá trị trong một truy vấn, join với kết quả quan hệ, kể cả truy vấn liên máy chủ. Dữ liệu có cấu trúc. |
| [QAMPARI](https://aclanthology.org/2023.gem-1.9/) | Nhiều đáp án cùng đúng, cần tổng hợp nhiều đoạn. Khác bài toán phân giải ứng viên cạnh tranh. |
| [Beam Retrieval](https://aclanthology.org/2024.naacl-long.96/) | Giữ nhiều chuỗi passage qua các hop, chấm và cắt beam. Đơn vị là passage. |
| [Yih et al. 2015](https://aclanthology.org/P15-1128/) | Xây query graph với biến trung gian và ràng buộc trên KB. |
| [WebSwarm](https://academ.us/article/2607.08662/) | Nhiều searcher khám phá song song, verifier kiểm ứng viên theo toàn bộ ràng buộc, có vòng tinh chỉnh. |
| [BatchPrompting](https://www.chandlerai.com/research/BatchPrompting/) | Gộp nhiều câu hỏi vào một lần sinh, đã nghiên cứu suy giảm theo kích thước batch. |

Chưa xác minh được công trình trùng **đồng thời** tập ứng viên trung gian, broadcast một prompt tới mọi chunk văn bản thô, trả binding kèm nguồn và trì hoãn quyết định. Khoảng mới này hẹp. Reviewer hoàn toàn có thể gọi CLB là DrKIT kết hợp batch prompting trên PARSER.

## 2. Nghiêm trọng — giả thuyết chi phí chưa đứng vững

Phụ lục A, phương trình (5)–(8), đặt \(u=r'_S\), cho chi phí decode reader:

\[
O(Knu+KTu^2).
\]

Song song lý tưởng chia phần reader cho \(T\). **Không chia cho số ứng viên \(b\)**. Một reader sinh b dòng tuần tự. Nếu \(u\propto b\), hai thành phần tăng tuyến tính và bậc hai theo b. Lead còn phải đọc kết quả.

- E.4 dùng Radix Cache, định tuyến cache-aware và 10 H100 riêng cho reader. Cache tiết kiệm prefill tiền tố, vẫn phải xử lý hậu tố và decode.
- E.5 cho thấy 9B tự tăng từ 1,06 lên 1,62 truy vấn/lượt. Lợi thế song song đã được baseline khai thác.
- E.6 giới hạn reader 512 token. Bốn quote dài có thể bị cắt.
- Khi KV bị đẩy ra, prefill có thể tăng K lần. Khi ấy tiết kiệm lượt càng đáng giá, nhưng mở rộng cũng có thể gây eviction.

Đặc biệt, P2 bắt mọi reader ghi cả dòng NONE, phá tính thưa tạo nên lợi thế Bảng 6. Cần đo thời gian, token, cache hit và bộ nhớ trên máy đích, so cả **b truy vấn riêng cùng lượt**.

## 3. Nghiêm trọng — giả mã CLB chưa bảo toàn tính đúng

- **Mất liên kết.** Có `(An,Hà Nội)` và `(Bình,Huế)`. Chỉ lưu hai miền giá trị cho phép ghép nhầm `(An,Huế)`. Cần bảng cạnh có khóa thực thể, quan hệ và nguồn. Trường hợp dày cần \(O(b^2)\) cạnh mỗi quan hệ, chưa tính nguồn.
- **Chốt sai dù chỉ còn một chuỗi.** Hỏi chồng của công chúa Elene, con Heraclius II. Nicholas có cạnh chồng, Archil bị bỏ sót. Nếu chưa kiểm điều kiện cha, `|P|=1` trả sai.
- **Cắt sớm trá hình.** Với b=2, ba đoạn sao chép ủng hộ A, hai đoạn ủng hộ B, một đoạn đúng C. C bị loại trước khi quan hệ sau chứng minh C.
- `r*` có thể không tồn tại, cập nhật hạng không loại chuỗi, scatter thứ hai vượt ngân sách lượt, hết K với P rỗng không có giá trị trả về.

## 4. Cao — cả ba pilot có thể đổi kết luận

**P1.** O bỏ trường answer còn B1 giữ, nên O−B1 trộn hai can thiệp. Đo O−Q và W−Q. `locate` dò toàn tài liệu bằng giao từ, có thể mở nhầm nguồn. `strict` thực chất kiểm chứa theo biên từ. O cũng có thể thêm nhiễu, không phải cận trên. Giữ ngưỡng +3 điểm và CI95 dưới >0 cho tín hiệu dương. Muốn kết luận W tương đương O trong ±1 điểm phải kiểm khoảng tương đương. E2 lúc đọc mới có 35/256 dòng.

**P2.** Tiêu đề giả có thể có đáp án hợp lệ. Dòng mất được tính NONE, làm đẹp FP. So khớp chuỗi con nhận `York` cho `New York`. Mẫu thứ 11 còn nối Columbia County ở Pennsylvania sang Oregon. Cần kiểm tay nhãn, quote, tỷ lệ đủ dòng, chunk âm và ứng viên đồng loại. Với n=40, 10 điểm chỉ là bốn câu. Yêu cầu cận dưới chênh lệch ≥−10 và cận trên FP ≤15%, bootstrap theo câu.

**P3.** Chấm lại B1, phân biệt ứng viên đúng có trong tài liệu, đã được reader gửi, và thực sự bị lead loại. Với 128 câu/tập, bốn ca đã vượt 3%. Báo CI và tỷ lệ cứu được bằng can thiệp.

## 5. Quyết định

Chọn **B**, bắt đầu bằng Q và W có nguồn chính xác. Chỉ xây mở thích nghi nếu thắng W cùng ngân sách. Tôi chuyển sang A khi P3 xác nhận đủ lỗi có thể cứu, P2 đạt ngưỡng và A thắng cả prompt giữ hai ứng viên lẫn truy vấn riêng song song ở cùng chi phí.

Đã rà soát chỉ đọc, không sửa file, gọi Ollama hay tác nhân khác.