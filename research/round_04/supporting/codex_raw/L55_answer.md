**Phán quyết: HOÃN kết luận DEV-2.** Các lỗi chính của L53 đã được sửa, nhưng phép đo độ phủ còn sai và bằng chứng cho T5-ent yếu hơn bản tích hợp trình bày. Chưa thấy rò nhãn vàng trong quyết định của các nhánh thực, ngoài oracle đã khai báo.

Tôi đã chạy kiểm thử bằng model giả và tính lại từ dữ liệu phát triển. Không sửa file, gọi model, GPU, tác nhân khác hay mở hai tập bị cấm.

## CRITICAL

**1. `verify/an_dev2.py` dùng thông tin tương lai để tính độ phủ.**

`mi = gold − ledger` sử dụng sổ **cuối quỹ đạo**, dù cần đo ngay trước lượt xem lại.

Tôi tái hiện bằng model giả trả lời ngay, xem năm đoạn, rồi hỏi tiếp và nhận mảnh từ đoạn vàng vừa xem. Đoạn này biến mất khỏi mẫu số. Trường hợp lẽ ra đạt 1/1 trở thành 0/0.

Sửa tối thiểu bằng cách dựng sổ từ `rounds[:looked['at']]`, lấy giao với `looked['shown']`. Báo cả tử số và mẫu số. Lỗi này ảnh hưởng trực tiếp quy tắc giữ/loại ent.

**2. `an_dev2.py` có thể tuyên bố hợp lệ sai và đưa ra hai quyết định trái nhau.**

- Chỉ so truy vấn, bỏ qua `found`, ghi đè ID trùng. Đây chính là lỗi L53 đã sửa ở DEV-1.
- `queue_dev2.sh` chỉ kiểm file phân tích DEV-1 có nội dung và hết lock. File báo lỗi cũng qua.
- Tôi gọi `route()` với orac−check = 0, ent−ans = +4, ent−check = +4, độ phủ ent thấp hơn ans. Kết quả đồng thời yêu cầu **dừng cải tiến truy hồi** và **đưa ent vào ST-2**.

Sửa bằng kiểm tra tiền tố như DEV-1, bắt ID trùng, xác nhận DEV-1 hợp lệ. Khi các quy tắc khoá xung đột, báo xung đột và không tự chọn kết luận.

## MAJOR

### 3. Phản chứng cho mức phủ 95%

Tôi tính lại độc lập, cùng 222 bước, loại đúng các đoạn trước, dùng `links.entity()` thật.

| Phép thử | Phủ |
|---|---:|
| Câu hỏi + mọi đáp án con vàng | 173/222 |
| T5-ent | 211/222 |
| **Chỉ đáp án vàng gần nhất** | **210/222** |
| Gộp đáp án con, bỏ câu hỏi | 208/222 |
| T5-ent, bỏ tiêu đề toàn bộ kho | 203/222 |
| Chỉ đáp án gần nhất, bỏ tiêu đề | 200/222 |
| T5-ent, thay đáp án gần nhất bằng tiêu đề đoạn trước | 86/222 |
| Truy vấn chung, thay tương tự | 79/222 |

Phép thay cuối là phản chứng có chủ đích, chưa phải phân phối lỗi reader thực.

**Điểm quyết định:** 78 câu `3hop1`, 22 câu `4hop1`. Cả **222/222** câu hỏi con đều tham chiếu đáp án chặng ngay trước. 193/222 đoạn đích chứa nguyên chuỗi đáp án trước trong thân bài sau chuẩn hoá. 103/222 chứa trong tiêu đề.

Vì thế, lợi ích chủ yếu có thể đến từ cấu tạo chuỗi MuSiQue và việc đã biết chính xác thực thể cầu nối. Bỏ tiêu đề vẫn đạt 91,4%, nên không thể quy toàn bộ cho tiêu đề.

Thử nghiệm nhiễu 91% vẫn giữ đáp án đúng trong danh sách, chỉ thêm nhiễu. Khoảng +8,3 đến +18,3 là bootstrap trên chính mẫu chọn phương pháp. Không chứng minh khả năng chịu lỗi thay thế.

Trên E2/B1 thật tôi xác nhận ent **54/61 và 44/50**, chung **55/61 và 45/50**.

**Sửa nhỏ nhất đáng thử:** một BM25 theo đáp án dự kiến ngắn hoặc đáp án reader gần nhất, bù bằng truy vấn chung khi không có tín hiệu. Chưa có bằng chứng cần xoay vòng.

### 4. Mục 2 chưa xác định được nguyên nhân kiến trúc

Các số 5/16, 8–9, giao 6–5, lệch 5, 12/16 và 9/24 khớp dữ liệu. Nhưng:

- Codex có ba nhãn nguyên nhân `-` và một nhãn `d` được tính vào nhóm đủ mảnh. Đây là quy ước gộp cần công khai.
- 16 ca đã qua tuyển chọn từ 50 câu sai được nhận. Không suy rộng thành cơ cấu nguyên nhân chung.
- Ở `hqa-125`, lead thực sự hỏi `Mummulgum Tenterfield Casino Bruxner Highway location`. Mô tả “không tra thị trấn kế tiếp” quá mạnh. Lỗi quan sát được là chấp nhận quan hệ của Mummulgum thay cho quan hệ của thị trấn kế tiếp.
- 200/779 và 331/777 là phép đối chiếu từ vựng. FIELD sai 6/15 và 3/12 khớp, nhưng nền 25% là nhóm QUOTE. Nền toàn bộ lượt nhận E2 là 50/232 = 21,6%.
- Các tỷ lệ 2/232, 16%/13%, 36%/18%, 65% khớp `cues.txt`. Regex không đo được nhận thức nội tại.

Bỏ câu “thêm truy hồi không giúp nhóm này” và “đã tìm ra nguyên nhân”. Hiện chỉ xác định được các cơ chế lỗi khả dĩ.

### 5. Mục 3 đánh đồng báo yếu với tìm đúng mắt xích

JSON khớp các cặp báo yếu/phủ **9/77, 35/77, 51/75, 99/85**. Có đúng 48 kế hoạch rỗng do định dạng cặp không được parser nhận.

Nhưng 48/100 trạng thái còn thiếu nhiều hơn một chặng. `weak` chỉ cần bất kỳ mục nào chưa VERIFIED. Không kiểm mục ấy có đúng chặng k. J và Q còn đổi cả prompt. Ví dụ Billy Boy xuất hiện ở cả hai bản.

`links.states()` có thể xác nhận giá trị xuất hiện ở chỗ khác trong đoạn. CONTRADICTED dựa vào chỉ số `against` do model cung cấp. `plan_gap.resolve()` vẫn có thể xác nhận bước còn tham chiếu chưa giải. `plan2.py` tính kế hoạch rỗng là báo thiếu, trái cách đếm bản 3.

Sửa tối thiểu bằng tách lỗi parser, báo yếu bất kỳ, tìm đúng chặng và báo nhầm khi đủ. Chưa đủ căn cứ REJECT cả hướng 4B.

### 6. `src()` đã cải thiện nhưng phụ lục báo nhầm phiên bản

99/724 và 41/68 → 62/68 khớp log lịch sử. Tuy nhiên `src()` hiện tại có nhánh dự phòng lấy mọi đoạn đồng hạng tốt nhất khi không đạt ngưỡng chặt.

Tính lại E2:

- Bản hiện tại giữ 641 đoạn, gồm 16 đoạn ngoài quy tắc chặt.
- Trên cùng 68 câu theo định nghĩa chặt, mã hiện tại đạt **51/68**, không phải 62/68.
- Theo định nghĩa hiện tại, kết quả là 55/61.

14% là mức bất đồng giữa hai heuristic, chưa phải tỷ lệ gán sai đã xác minh. Sửa chú thích và phụ lục, tách rõ ba phiên bản.

### 7. R1 và ngân sách chưa tách sạch

Model giả trả `evidence` không chứa `Madeup`, trường `answer` là `Madeup`. R1 vẫn cho đổi sang `Madeup`. `policy()` còn nối các đoạn và mảnh thành một chuỗi, cho phép khớp xuyên ranh giới.

R1 hiện có thể đúng theo nghĩa rộng của “mảnh” trong tiêu chí, nhưng sai với tuyên bố “nguyên văn trong nguồn” ở mục 6. Giữ nguyên chính sách khoá, báo thêm đối chứng chỉ khớp từng câu trích hoặc đoạn nguồn riêng.

`check`, `ans`, `ent` có cùng trần danh nghĩa. Sau khi xem, lead có thể hỏi tiếp với số lượt reader khác nhau. Tại trần, ca giả còn phát sinh lượt `fin` sau lượt kiểm. Khi chưa từng có đáp án, check giống T5. Vì vậy check−T5 chưa cô lập suy luận thêm, ans−check chưa cô lập riêng bằng chứng.

Oracle cũng chỉ ưu tiên đoạn vàng **chưa ghi sổ**, có thể bỏ đoạn đã trích thiếu nội dung. Orac−check <4 không chứng minh nút thắt duy nhất là sửa đáp án.

## Kiểm lại L53

| Hạng mục | Kết quả |
|---|---|
| Trả lời lần đầu lượt 5 | Đã sửa, prompt nhận đủ 5 đoạn |
| Xem rồi hỏi tiếp, hết trần | Đã sửa, `fin` giữ đoạn |
| Hết lượt chưa trả lời | Đã ghi `first=null` đúng |
| `an_dev1.py` | Import được, kiểm cả findings và ID trùng |
| AX-1 O/N | Đúng số đoạn cả 256 câu |
| AX-1 tầng, token ước lượng | Khớp 115/141 và 467/435 |

**MINOR:** AX-1 hiện có **35** sổ rỗng, 39 là bản cũ. `an_ax.py` chưa báo riêng nhóm này. `an_dev1.py` vẫn thiếu độ phủ đã hứa. `conclude()` giữ đoạn nhưng không giữ đáp án nháp và lời nhắc kiểm. Các phụ lục nhìn chung trung thực về sửa lỗi, cần đính chính các điểm trên.

## DEV-2 trả lời được gì?

DEV-2 có thể so hai **chính sách truy hồi hoàn chỉnh** trên diag. Chưa tách được giá trị riêng của nhắm đích vì ent đồng thời thêm đáp án dự kiến, bỏ câu hỏi khỏi một phần truy vấn, đổi thứ tự và chia ngân sách 3+2.

Đối chứng bổ sung tối thiểu, chạy riêng ngoài protocol khoá:

1. Chung + đáp án dự kiến.
2. Chỉ đáp án gần nhất.
3. Ent bỏ đáp án dự kiến.

Báo trực tiếp Wrong→Correct và Correct→Wrong của **ent so với ans**, ngoài bảng so T5. Chưa có kết quả vòng kín để điền các số này.

## Mục 5 và giới hạn xác minh

- **CoVe:** mô tả ý tưởng cơ bản phù hợp. Nên phân biệt các biến thể joint, two-step và factored.
- **S2G-RAG, HALT:** phù hợp ở mức khái quát với ghi chép nội bộ vòng 04. Chưa xác minh độc lập các số 4,1 EM, F1 0,455, trạng thái bình duyệt và chi tiết prompt.
- **ACE:** chưa xác minh được mã ghi đè lựa chọn bằng embedding hay quy tắc ghép mọi truy vấn con. Không nên khẳng định chỉ cần sửa một dòng.

Tôi không tra cứu bên ngoài theo giới hạn chỉ đọc vòng 04. `dense.txt` và `plan2*.txt` còn đang tăng khi đọc, chưa có tổng kết đầy đủ. `PLAN2`, `DENSE`, `DECPLAN` vẫn là chỗ trống trong bản tích hợp.

**Kết luận:** Giữ DEV-2 ở mức thăm dò sau khi sửa bộ phân tích. Kết quả mạnh nhất hiện nay là đáp án cầu nối vàng gần nhất đạt 210/222. Chưa chứng minh xoay vòng, kiểm trước khi nhận hay truy hồi nhắm đích cải thiện độ chính xác trên quỹ đạo thật.