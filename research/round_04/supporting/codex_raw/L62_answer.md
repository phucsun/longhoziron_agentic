**Kết luận:** Không thấy CRITICAL. Trong 8 lỗi MAJOR của L58, có **2 đã sửa đúng, 3 sửa chưa đủ, 3 chưa sửa**. ORD-1 có lỗi phép nối, chấm điểm và kiểm soát thí nghiệm cần xử lý trước khi kết luận.

## A. Kiểm lại L58

Tất cả các dòng dưới đây đều ở mức **MAJOR**.

| Lỗi | Kết luận | Bằng chứng, sửa tối thiểu |
|---|---|---|
| Gate ghép sai quỹ đạo | **SỬA CHƯA ĐỦ** | `verify/gate_real.py:24–26` đã thêm thống kê trên `w`, nhưng điểm tổng và S→Đ/Đ→S vẫn dùng `o`, gồm `same=False`. Dùng `w` cho toàn bộ phép so sánh ghép. |
| Trích dẫn bịa vẫn VERIFIED | **ĐÃ SỬA ĐÚNG** | `verify/links.py:36–37` đã bỏ điều kiện khớp với `e`, bắt buộc giá trị có trong nguồn truy được. |
| Qwen thinking | **SỬA CHƯA ĐỦ** | `verify/size_test.py:8–10` đã đặt `think=False`, nhưng chỉ lưu `done_reason`, chưa kiểm hoặc báo lượt bị cắt. Thống kê `length`, tách lượt bị cắt. |
| Củng cố đáp án dài luôn bằng 0 | **ĐÃ SỬA ĐÚNG** | `verify/ansq.py:16–19` dùng `pw=norm(c[0])`. Chạy lại khớp nguyên văn `ansq.txt`. Nhóm dài E2 đạt 4/12/16%, B1 đạt 2/4/4%. |
| Truy vấn khác T5-last | **SỬA CHƯA ĐỦ** | `verify/ansq.py:15–16` đã bỏ `Unknown` khi lấy mảnh cuối, nhưng truy vấn chung vẫn cắt 120 ký tự. `p='Unknown'` ngắn vẫn được chọn trước mảnh hợp lệ, khác `actions/loop.py:69–72`. Dùng chung hàm tạo truy vấn. |
| SUP-1 chấm lượt thiếu hoặc gọi công cụ thành sai | **CHƯA SỬA** | `strong/an_sup1.py:29–33,39` vẫn gán `1-y`. `bad` chỉ sửa số báo cáo. Loại lượt chưa chạy và lượt nhiễm công cụ khỏi mẫu chung, giữ phạt đầu ra hỏng theo tiêu chí. |
| Plan nhiễm công cụ | **CHƯA SỬA** | `strong/run_strong.py:60–63`, `an_sup1.py:39` vẫn dùng plan có `tool=1`. Loại cả fill/code phụ thuộc. |
| Model, cache, ngân sách | **CHƯA SỬA** | `strong/run_strong.py:17,27–35,42–47` vẫn model mặc định, SYS ghép vào user, local 900 token, cache theo ID, không kiểm cắt. Ghim model, khóa cache theo cấu hình và prompt, báo ngân sách thực. |

**Rủi ro sau sửa**

- **MAJOR — `verify/size_test.py:10`, `actions/loop.py` hàm `cached`**. Đổi `think` nhưng giữ tên cache và khóa `mx|p`. Nếu tái sử dụng cache cũ, bản sửa không có hiệu lực. Đổi phiên bản cache. Chưa thấy cache size trong thư mục hiện tại.
- **MINOR — `verify/ansq.py:3–4,16–19`**. Đáp án con được đo có thể chính nó là đáp án vàng. Không nên diễn giải tỷ lệ này thành củng cố một đáp án con đã biết là sai. Tách nhóm và báo số lượt không có `c`.
- Hai lỗi MINOR cũ tại `links.py:41`, `an_dev2.py:25` đã sửa. `an_sup1.py:10` cũng đã chặn tham chiếu chưa tồn tại.

## B. ORD-1

### 1. Sinh dữ liệu

**Đạt.** `strong/ord1.py:7–13` lấy mẫu không hoàn lại và dùng hai hoán vị, tạo ánh xạ duy nhất sách → tác giả → thành phố → sông. `rev` đảo ba đoạn dữ kiện, giữ nguyên đoạn đệm cuối.

Tôi chạy 200 ca ngẫu nhiên với `m ∈ {1,4,40,120}`, tự phân tích câu thành ba bảng độc lập và nối lại. **200/200 đúng gold, hai thứ tự cùng nội dung, REL đúng cả hai chiều khi nhận bảng sạch.**

### 2. REL và cách chấm

| Mức | File:dòng | Tái hiện → sửa tối thiểu |
|---|---|---|
| **MAJOR** | `ord1.py:42` | Bước đầu khớp chuỗi con với **câu kế hoạch `s`**, không trực tiếp với `q`. Ca ngẫu nhiên `The Glass Garden`, gold `River Brenow`. Thay bước đầu bằng `1\|Garden\|Greta Halwick` rồi giữ nguyên hai bảng sau, kết quả `River Narish`, sông của tác giả `The Amber Ledger`. → Khớp toàn bộ tên sách chuẩn hóa, kiểm chủ thể với câu hỏi gốc. |
| **MAJOR** | `ord1.py:37–42` | `1\|Glass\|` rồi `2\|\|River Foo` trả `River Foo`. Hai giá trị rỗng nối được với nhau. `Unknown` cũng có thể nối tương tự. → Loại khóa và giá trị thiếu trước khi lập bảng. |
| **MAJOR** | `ord1.py:42–43` | `#1` và `#2` dùng `any`, chỉ cần khớp một biến. Một bước có hai ứng viên nhưng chỉ một ứng viên nối tiếp được vẫn trả đáp án duy nhất. → Với bài này, bắt buộc mỗi bước sau có đúng một tham chiếu hợp lệ và một giá trị duy nhất. |
| **MAJOR** | `ord1.py:43,48` | Gold `River Halel`, dự đoán `['River Halel', 'River Narish']` vẫn `ok=1`. `Not River Halel` cũng qua. → Chấm khớp chính xác một tên sông chuẩn hóa, bác danh sách nhiều đáp án. |
| **MINOR** | `ord1.py:21,37–40,42` | `re.search` nhận cả `1 or 2`; bảng Markdown có dấu `\|` hai đầu bị bỏ. Gộp trùng theo giá trị thô nên `River Foo` và `river foo.` thành hai giá trị. `same` chỉ bỏ một tiền tố, không chuẩn hóa khoảng trắng. → Parse định dạng chặt, chuẩn hóa theo loại thực thể trước khi gộp. |

Trong 24 kết quả REL Claude hiện có, chưa thấy danh sách nhiều giá trị được tính đúng. Các phản ví dụ trên chứng minh lỗi mã, chưa chứng minh điểm REL hiện tại bị nâng.

### 3. Độ trung thành và công bằng

- **MAJOR — `CRITERIA_ORD1.md:4–5,9`, `ord1.py:4,25,35`**. Khung COA khớp [Bảng 9 bản gốc](https://arxiv.org/pdf/2406.02818#page=17), nhưng thêm giới hạn trong prompt và cắt cứng 300 từ. REL không bị cắt tương ứng. Log Claude có **147/192** lượt COA/KEEP vượt 400 token, **35/192** vượt 300 từ; REL có **12/48** vượt 400 token, tối đa 730. Không thể tuyên bố cùng trần 400 token. Thêm COA không giới hạn, báo số lượt cắt và so ngân sách thật.
- **MAJOR — `ord1.py:15–20,49–50`**. Cache đa luồng không khóa thao tác kiểm tra rồi gọi model. `ord1_claude_MR.jsonl` có **96 dòng, 72 khóa, 24 khóa lặp với đầu ra khác nhau**. Hai thứ tự có thể nhận kết quả map khác nhau dù prompt giống nhau. Dùng một Future cho mỗi khóa, chia sẻ kết quả giữa hai thứ tự và MR/MRK.
- **MAJOR về diễn giải — `ord1.py:31–43`, `CRITERIA_ORD1.md:6`**. Khi cache nhất quán, REL dùng cùng kế hoạch và cùng tập bảng ở hai chiều. Phép nối gần như bất biến theo thứ tự ngay từ thiết kế. Xuôi bằng ngược là kiểm tra tính chất thuật toán, chưa đủ chứng minh model tự giải quyết được phụ thuộc thứ tự.
- **MINOR — `ord1.py:11–13,24–26`**. Đoạn thứ tư chỉ có câu đệm, buộc COA/KEEP/KEEPX viết lại tóm tắt thêm một lần. REL chỉ thêm worker độc lập. Chạy đối chứng bỏ đoạn thứ tư để đo mất mát do lần viết lại này.

**MR/MRK.** `ord1.py:27–30`, `mr_prompts.json:2–3` dùng giao thức trích xuất, lý do, đáp án và độ tin cậy. Việc bỏ cả mảnh chứa `[NO INFORMATION]` phù hợp [pipeline V1](https://github.com/thunlp/LLMxMapReduce/blob/main/LLMxMapReduce_V1/pipeline.py#L27-L38). Cả 72 lượt map trong log đều chứa dấu này, giải thích MR 0/24. MRK giữ mảnh, đạt 12/24, đúng là đối chứng thăm dò sau khi xem kết quả. Chưa xác minh nguyên văn từng ký tự prompt V1 hoặc điều kiện bỏ collapse.

### 4. Worker thấy gì?

| Nhánh | Thông tin worker nhận |
|---|---|
| COA | Đoạn hiện tại, câu hỏi, tóm tắt trước |
| KEEP/KEEPX | Như COA, thêm chỉ thị giữ mọi dữ kiện có thể cần |
| REL | Đoạn hiện tại, **kế hoạch phân rã từ câu hỏi**, các biến đổi thành `[any]`, chỉ thị liệt kê mọi thực thể. Không nhận tóm tắt trước hoặc câu hỏi gốc riêng |
| MR/MRK | Đoạn hiện tại, câu hỏi gốc, ví dụ chấm độ tin cậy. Không nhận kế hoạch hoặc kết quả map trước |
| FULL | Toàn bộ bốn đoạn và câu hỏi |

Không thấy worker nào nhận gold trực tiếp. REL có lợi thế riêng từ kế hoạch, chỉ thị liệt kê và bảng nhớ ngoài. Muốn tách tác dụng của phép nối, nên thêm KEEPX và MRK nhận cùng kế hoạch với REL.

**Ưu tiên sửa:** chấm đáp án duy nhất, khóa phép nối REL, đồng bộ cache, rồi chạy lại đối chứng ngân sách. Tôi chỉ đọc và kiểm thử trong bộ nhớ, không ghi file dự án, không gọi model hay tác nhân khác.