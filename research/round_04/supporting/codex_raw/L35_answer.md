**Kết luận phản biện:** Có **1 CRITICAL** khiến X2 không chạy được và nhiều MAJOR có thể đảo phán quyết. Phần đại số của X1 đúng. Rủi ro lớn nhất về khoa học là X2 đang có thể kết luận về giá trị của chẩn đoán trên một mẫu đã được chọn bằng đáp án vàng.

Tôi chỉ đọc file và chạy Python `-B` để kiểm tra dữ liệu ngoại tuyến. Không sửa file, không gọi Ollama, không gọi tác nhân khác. Các đề xuất dưới đây chỉ áp dụng cho hai thí nghiệm mới và manifest.

## CRITICAL

**C1. X2 sai thư mục làm việc, chắc chắn dừng ngay khi chạy.**

- `recov/recov.py:4–5,66`, `p9/p9.py:27–31`.
- Import P9 chuyển thư mục sang `p9`, sau đó X2 chuyển về `recov`. Nhưng `N9.items()` mở `data/b1.txt` bằng đường dẫn tương đối.
- **Đã tái hiện:** `import recov as R; R.N9.items()` trả `FileNotFoundError: data/b1.txt`. `test_recov.py` không gọi nhánh này.
- **Sửa tối thiểu:** Trong X2, tạm chuyển sang `N9.H` khi gọi `items()`, khôi phục bằng `try/finally`. Thêm kiểm thử nạp đủ 58 mẫu.

## MAJOR — X2

### M1. Bộ lọc Wiki dùng vàng để chọn mẫu, làm B bất lợi rất lớn

`recov/recov.py:76–81,110–117`, `recov/CRITERIA.md:4`.

Tiêu chí chỉ yêu cầu còn đoạn vàng chưa tìm được trước truy vấn hiện tại. Mã phân tích thêm điều kiện **chính truy vấn hiện tại phải hụt BM25 top-5**.

Tôi tính lại trực tiếp từ E2 bằng hàm xếp hạng của X2:

| Wiki | Toàn bộ mẫu hợp lệ | Sau lọc |
|---|---:|---:|
| Truy vấn | 244 | 43 |
| B top-5 | 82,4% | 0% |
| B top-20 | 96,7% | 81,4% |

43 truy vấn sau lọc chỉ thuộc **16 câu độc lập**.

Điều này đặc biệt quan trọng vì trên toàn mẫu, ngay cả oracle hoàn hảo cũng chỉ hơn B top-20 **3,3 điểm**. Sau lọc, khoảng cách tối đa tăng lên 18,6 điểm. Hai cách chọn mẫu có thể đưa tới hai nhánh phán quyết đối lập.

**Sửa:** Báo cả hai, chạy lại `policy()` riêng trên từng mẫu. Dùng toàn mẫu hợp lệ làm phân tích chính theo tiêu chí hiện tại. Mẫu hụt là phân tích phục hồi có điều kiện, phải ghi rõ cần biết vàng mới nhận diện được nhóm đó.

### M2. Phán quyết dừng hướng nghiên cứu quá mạnh

`recov/CRITERIA.md:9–14`, `recov/recov.py:113–117`.

- Mã in “không cần chính sách” riêng từng tập, trong khi tiêu chí yêu cầu **cả hai tập**.
- Dùng điểm ước lượng ≤5 để tuyên bố hết dư địa dù cận trên CI có thể vượt 10.
- Ngưỡng 20 kiểm số dòng, nên 43 dòng từ 16 câu vẫn qua. NoLiMa có đúng 5 nhóm nhưng mã vẫn in `ĐẠT`.
- Không khai thác được bằng logistic tuyến tính chưa đủ để loại bỏ chẩn đoán có khả năng biểu diễn quan hệ phi tuyến.

**Tái hiện:** Dư địa 4 điểm, CI [0;15] vẫn được in “không cần chính sách”.

**Sửa:** Tổng hợp phán quyết sau cả hai tập. Chỉ kết luận dư địa nhỏ khi cận trên phù hợp ngưỡng đã khóa. Báo số nhóm độc lập và giới hạn NoLiMa ở mức sàng lọc. Logistic thất bại chỉ cho phép kết luận về chính sách đã thử.

### M3. Oracle đúng về số học nhưng dư địa có thể bị phồng

`recov/recov.py:95–106,115–117`, `recov/CRITERIA.md:9`.

Oracle lấy `any()` trên sáu hành động là đúng. Tuy nhiên, hành động cố định chọn ngoài mẫu có thể kém hơn hành động cố định tốt nhất thực tế do chọn sai giữa các fold.

Ví dụ oracle 95%, hành động tốt nhất toàn mẫu 93%, hành động chọn qua CV 83%. Mã báo dư địa 12 điểm dù phần bổ trợ quan sát được chỉ 2 điểm.

Ngoài ra, bootstrap đang giữ nguyên dự đoán ngoài mẫu, không tính lại quá trình chọn hành động và huấn luyện. CI có thể lạc quan khi chỉ có vài nhóm.

**Sửa:** Báo song song `oracle − max(mean(action))` và `oracle − fixed_CV`. Tách sai số chọn baseline khỏi dư địa bổ trợ. Với phán quyết mạnh, bootstrap theo nhóm có huấn luyện và chọn lại baseline, hoặc giới hạn diễn giải CI hiện tại.

### M4. Hoà điểm và điểm 0 có thể tạo lợi thế giả cho truy hồi lai

`recov/recov.py:32–49`, đối chiếu `p9/p9.py:41–47`.

X2 xếp hoà theo vị trí, rồi RRF cấp điểm cho **mọi đoạn**, kể cả BM25 bằng 0. CAS cũng lấy những đoạn này. P9 xử lý khác.

Tôi đếm trên 244 truy vấn Wiki:

- 71 truy vấn có điểm BM25 tại hạng 20 bằng 0.
- 79 truy vấn hoà điểm giữa hạng 20 và 21.

**Tái hiện:** Cho mọi `sb=0`, B trở thành thứ tự tài liệu, H vẫn nhận đóng góp BM25 dù hoàn toàn không có tín hiệu từ khoá.

**Sửa:** Khóa quy tắc hoà độc lập với vàng, dùng thứ tự giả ngẫu nhiên cố định và kiểm tra độ nhạy qua vài seed. RRF không cấp điểm từ nhánh BM25 bằng 0. Nếu cần trả đủ K đoạn, quy định riêng cách bù. Không so trực tiếp tỷ lệ B/X với P9 mà bỏ qua khác biệt này.

### M5. Cùng số đoạn, chưa cùng chi phí và chưa đo đủ chi phí

`recov/recov.py:15–30,45–49,68–81,109`, `recov/CRITERIA.md:2,7`.

Sáu hành động đều trả đủ K đoạn trên dữ liệu hiện có. Tuy nhiên:

- Chính sách luôn cần B và D để có đặc trưng, kể cả khi cuối cùng chọn B.
- X và CAS cần thêm lượt sinh mở rộng.
- `T` chỉ đo embedding theo số văn bản chưa cache, gộp cả bước kiểm dense. Không đo đầy đủ BM25, fusion, sinh mở rộng, token LLM hay thời gian từng hành động.

**Sửa:** Giữ kết luận ở mức cùng ngân sách số đoạn. Ghi riêng chi phí lập chỉ mục, truy vấn, mở rộng, token và chi phí tính đặc trưng của chính sách. Không gọi phương án thắng là rẻ hơn khi chưa đo.

### M6. Phép thử reader có thể dẫn tới kết luận vượt quá bằng chứng

`recov/CRITERIA.md:13`, `recov/recov.py:73–74,118–120`, `p9/p9.py:10,53–58`.

D/H/CAS đều có một lượt reader. `doc` cũng có reader, được cung cấp chunk chứa kim, thường 30 đoạn thay vì 20. Chọn tốt nhất trong ba hành động trên chính mẫu chấm còn tạo lợi thế chọn sau khi xem kết quả.

**Sửa:** Chọn trước một hành động chính hoặc chọn ngoài nhóm. Kết luận tối đa là **truy hồi rồi đọc một lượt đạt ngưỡng so với reader biết đúng chunk**. Không suy ra reader vô ích hoặc bản thân truy hồi đã đủ để trả lời.

## MAJOR — X1

### M7. Cấu hình PARSER khớp, nhưng hai lần lặp không có cùng chế độ cache

`cfgx/cfgx.py:10–15,35–51,112–121`, `sensitivity/sens.py:15–19,33–63`.

Đối chiếu cho thấy c0/c1 khớp về temperature, penalty, seed 0, prompt, chunk, bộ lọc Unknown, giới hạn vòng, token và nối quan sát. Chấm lại bằng `P8.tag()` cũng nhất quán.

Điểm khác là sensitivity A/B dùng chung cache và các cấu hình có thể dùng lại prompt trùng. X1 phân biệt `rep`, nhưng PA và R5 cùng `rep=2` dùng chung cache khi prompt trùng, đặc biệt lượt lead đầu. R5 lần 1 và PA lần 1 lại đến từ hai đợt khác nhau.

**Sửa:** Ghi rõ thiết kế ghép cache và tỷ lệ trúng cache. Nếu muốn hai lần chạy độc lập thực sự, thêm một cặp PA/R5 mới cùng chế độ cache trong X1. Nếu giữ thiết kế, xem đây là kiểm tra tái lập qua đợt, không coi là hai lần lặp độc lập hoàn toàn.

### M8. Nhiễu nền chưa được áp dụng vào phán quyết

`cfgx/CRITERIA.md:8–12`, `cfgx/cfgx.py:99–108,116–121`.

Mã chỉ in nhiễu c0r/c1r. Chưa xác định lấy nhiễu nào cho từng tương phản, chưa kiểm điều kiện vượt nhiễu, không có lặp T0,7 và không có ngưỡng nhiễu tương ứng cho tương tác khép kín.

**Tái hiện:** Sáu câu tăng 20 điểm, sáu câu giảm 20 điểm cho chênh trung bình bằng 0 dù mỗi câu dao động 20 điểm. Riêng `lap`, nhiễu c0/c1 luôn bằng 0 do chỉ có một seed.

**Sửa:** Khóa rõ dùng trị tuyệt đối của chênh trung bình hay trung bình trị tuyệt đối. Tính nhiễu trên đúng tương phản cần kiểm. Với T0,7 và `lap`, nếu thiếu lặp tương ứng thì chỉ báo mô tả, không tuyên bố đã vượt nhiễu.

### M9. Độ phủ reader và kết luận về cấu hình bài gốc

`cfgx/cfgx.py:60–74,95–108`, `sensitivity/sens.py:65–69`, `cfgx/CRITERIA.md:11`.

A dùng `Z.cov()` mặc định `goc=False`, trong khi PA khép kín loại mọi phản hồi có `[uU]nknown`.

**Tái hiện:** JSON có evidence vàng hợp lệ và `"answer":"Unknown"` được tính phủ ở A nhưng bị loại hoàn toàn trong PA.

Ngoài ra, cP chỉ đổi `top_k/top_p` trên backend hiện tại. Chênh cP−c2 chưa chứng minh cấu hình thực của tác giả.

**Sửa:** Báo thêm phủ sau bộ lọc PA cho mọi ô. Nếu vượt ngưỡng 3 điểm, kết luận nhạy với cắt mẫu trên backend đang dùng. Không khẳng định đã phục dựng cấu hình bài gốc.

### M10. 24 câu không đủ căn cứ cho ngưỡng phát hiện cố định 20 điểm

`cfgx/CRITERIA.md:8–12`, `cfgx/cfgx.py:87–108,117–121`.

Hai lần trên cùng câu vẫn là 24 đơn vị độc lập. Khả năng phát hiện tương tác phụ thuộc phương sai chênh ghép cặp. Với độ lệch chuẩn tương phản bằng 1, riêng nửa độ rộng CI xấp xỉ đã là 40 điểm.

Còn có nhiều chỉ số, tương phản và ô cấu hình cùng kích hoạt quyết định mở rộng.

**Sửa:** Khóa một chỉ số và tương phản chính, các mục còn lại là thăm dò. Bỏ khẳng định độ nhạy cố định 20 điểm nếu chưa có tính công suất. Báo CI và số câu bất đồng.

## MAJOR — Manifest

`runtime_manifests/make_manifest.py:8–18,29–31,33–47`.

| Điều được ghi | Mức kiểm chứng thực tế |
|---|---|
| `num_ctx` bị bỏ qua, giới hạn thật 262144 | `E2.json:8,21,33,47,106–107` cho thấy runner 8192, train context 262144, request 16384. Chưa xác nhận giới hạn suy luận thực. |
| `stop` bị bỏ qua, penalty trên 64 token kể cả prompt, seed vô tác dụng | Suy luận từ mã nguồn phiên bản giả định. `E2.json:290–294` đã có lưu ý nhưng trường `effective` vẫn khẳng định quá chắc. |
| Môi trường thực của E2 và các lần chạy khác | Dòng 33–41 chụp môi trường lúc tạo manifest rồi gán chung cho mọi thí nghiệm. Không chứng minh môi trường lịch sử. |
| `sent.seed="1,2,3"` | `sensitivity.json:194,264` ghi chuỗi tổng hợp. Mã thật gửi từng seed số nguyên. |
| Cấu hình bài gốc, đặc biệt penalty, dtype, context và thinking | `E2.json:267–289` có một số giả định và ngoại lệ, chưa chứng minh cấu hình thực của lần đo công bố. |
| Trạng thái chạy | Dòng 41 chỉ xét tồn tại file. Cache một phần cũng có thể thành “đã có kết quả”. `sensitivity.json:4` hiện vẫn ghi chưa chạy. |

Tôi đã đối chiếu SHA-256 của `sens.py`, `e2.py`, `run.py`, đều khớp manifest. Điều đó xác nhận phiên bản file hiện có.

**Sửa tối thiểu:** Tách `observed_at_snapshot`, `requested_by_code`, `inferred_from_source`, `unverified`. Gắn trạng thái hoàn thành với kiểm đủ mẫu. Không cần thay đổi thí nghiệm đã khóa.

## MINOR và các điểm đạt

- **Đại số X1 đúng.** `cfgx.py:87–89,121` đúng cả hai hiệu ứng chính, tương tác 2×2 và dấu tương tác phương pháp × penalty. `test_cfgx.py:9–11` kiểm được trường hợp có tương tác.
- **R5 khớp thuật toán P8.** `cfgx.py:35–50` dùng trực tiếp `P8.IX/obsR5`, cùng vòng điều khiển. Khác cache, penalty được khai báo tường minh và cách chấm. Cách chấm mới phù hợp nhánh không cứu bằng vàng tại `p8_closed.py:73`.
- **Không thấy vàng đi vào đặc trưng hoặc lựa chọn hành động trực tiếp.** `recov.py:45–49,95–102` chuẩn hóa và huấn luyện bằng fold train. Vấn đề vàng nằm ở chọn mẫu M1.
- **Chia nhóm đúng theo định nghĩa.** NoLiMa có 58 mẫu, 5 cặp khuôn với kích thước 12/8/8/18/12. Khuôn đảo chiều nằm cùng nhóm. Wiki chia theo ID câu. Đã kiểm cả 140 câu Wiki và 24 câu X1 không giao 116 câu xác nhận.
- **Dense:** `recov.py:23–30,67–70` dùng đúng cấu trúc chỉ dẫn phía query, passage không thêm chỉ dẫn, `truncate=False`, chuẩn hóa vector. Nên thêm khoảng trắng sau `Query:` và kiểm vector hữu hạn, khác 0, cùng chiều. Ngưỡng 80% tương ứng 112/140 câu là kiểm tra hợp lý để dừng điều tra, nhưng thấp hơn ngưỡng chưa chứng minh lỗi cài đặt. Chưa kiểm được hành vi backend thực tế.
- **Sub_EM:** `parser_pilot/run.py:102–103` khớp chuỗi hai chiều có thể thưởng đáp án rỗng sau chuẩn hóa hoặc alias quá ngắn. Mẫu X1 thực sự có `2wiki-4050` với alias `W`. Nên báo thêm strict từ thẻ answer như kiểm tra độ nhạy.

**Ưu tiên trước khi chạy:** C1 → M1–M3 → M8–M9 → quy tắc hoà và chi phí. Đặc biệt, chỉ riêng số liệu Wiki ngoại tuyến đã cho thấy việc chọn mẫu có thể đổi nhánh phán quyết về giá trị của chẩn đoán. Không cần mở lại bất kỳ thí nghiệm đã khóa nào.