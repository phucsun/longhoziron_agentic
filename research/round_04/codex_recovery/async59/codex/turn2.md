## 1. S′

**Chưa thấy lỗ hổng trong S′ ở mức choice circuit**, với giả định lựa chọn từng nút độc lập, C và C′ dùng cùng chỉ số phương án, và θ đã biết.

- Mọi giá trị trong nghiệm factual thật đều còn trong F: lan truyền tiến là bao trên; AC của `hid59.py:17–36` chỉ bỏ giá trị không có hỗ trợ trong quan hệ “có ít nhất một phương án”. Quan hệ này chứa phương án thực tế của nghiệm, nên AC an toàn. Việc no-choice kiểm tra trên tích `∏F` có thể **tăng** `k_c` vì tích chứa tổ hợp cha bất khả thi, nhưng không làm bỏ sót lựa chọn thật. Căn cứ: `THEORY59.md:18–20, 32–39`; mã `hid59.py:43–57`.
- AC hiện chỉ thu hẹp miền giá trị factual, không xóa chỉ số phương án khỏi C′. Sau khi cố định giá trị factual, `keep` lọc phương án factual rồi giữ đúng các phương án C′ có cùng chỉ số (`hid59.py:59–66`). Nếu AC được áp trực tiếp lên CSP ghép factual–phản thực mà xóa phương án chỉ vì đầu ra C′, khi đó có thể không an toàn; mã hiện tại không làm vậy.
- Nút ngoài `O ∪ Hc` tự do **đối với ràng buộc factual quan sát**. Nó vẫn có thể ảnh hưởng đầu ra C′; solver giữ mọi phương án của nó và tính các phụ thuộc đó. Việc nó là cha trong C′ không tự tạo ràng buộc factual mới.

## 2. H và E

**Rút gọn ở mức CC đúng.** Với F={id,NOT}, đặt e=0 thì mỗi clause quan sát 1 khả thi đúng khi clause có literal đúng; e=1 làm mọi clause khả thi. Do đó `e′=1` trên mọi thế giới khi và chỉ khi 3SAT UNSAT. Với F={id}, cặp `(e′,f′)=(0,1)` khả thi đúng khi monotone 3SAT khả thi (`THEORY58.md:74–84`). Các biến tự do đều ẩn, nằm trong Hc, có hai giá trị và có lựa chọn: `k_c=n+1` cho trường hợp một escape; `n+2` cho hai escape. Nếu mỗi clause được thay bằng selector nhị phân, cần tính thêm các selector ẩn vào k; với m=O(n), vẫn là O(n).

**Khoảng trống thật là phép nhúng bất đồng bộ.** CC dùng trực tiếp bốn phương án copy các biến clause (`THEORY58.md:81`; `hid58.py:66–72`). Một read unary với δ=1 chỉ phân biệt phiên bản trước/sau của **một biến nguồn**. Tài liệu nói “hai tầng copy” nhưng không đưa lịch, phiên bản hay bảng latch-read-before/after-write để chứng minh bốn lựa chọn đó được hiện thực hóa. `hid58.py` kiểm gadget CC, không kiểm lịch bất đồng bộ (`hid58.py:90–100`). `THEORY59.md:56` cũng thừa nhận phần nhúng chưa được kiểm.

**Sửa tối thiểu:** giới hạn kết luận H/E hiện tại cho CC; hoặc bổ sung gadget bất đồng bộ tường minh cho từng selector nhị phân, gồm lịch δ=1, phiên bản factual/phản thực, chỉ số phương án dùng chung, và đếm k sau khi thêm selector. Không nên coi kiểm tra CC là chứng minh nhúng.

Sparsification là bước phù hợp nếu nêu rõ phép đổi sang monotone 3SAT có kích thước tuyến tính/đa thức và giữ số biến O(n). Phần E cho F={id,NOT} rõ hơn; nhánh F={id} hiện chỉ khẳng định phép đổi ở `THEORY59.md:55`, nên cần dẫn hoặc trình bày phép đổi.

Một lỗi phát biểu ở `THEORY59.md:58`: điều kiện `F ⊆ M ∪ L` quá rộng. Phản ví dụ F={AND,XOR}: từng hàm thuộc hợp, nhưng họ không nằm hoàn toàn trong M hay L; AND và XOR cùng hằng có thể biểu diễn NAND, nên Định lý D cho độ khó coNP. Khi đó không thể kết luận `T_CC` đa thức như câu này hàm ý. **Sửa:** ghi riêng `F ⊆ M` hoặc `F ⊆ L`; các họ trộn cần dùng cận theo treewidth/độ khó tổng quát.

## 3. Định lý D

Không thấy phản ví dụ từ các biên được nêu:

- Hàm hằng, hàm không phụ thuộc đối số và phép chiếu đều nằm trong M và L; Karr/lo-hi vẫn áp dụng.
- “θ đã biết” là tiền đề tường minh (`THEORY58.md:30`). θ chưa biết không bác bỏ định lý này, nhưng không được suy rộng nguyên trạng: θ dùng chung tạo tương quan toàn cục, nên phải xét các gán θ khả thi cùng nhau. Mục `THEORY58.md:57–60` cũng để trường hợp này mở.
- Chỗ yếu khác là tính coNP-đầy đủ **trong mô hình bất đồng bộ cho mọi F ngoài M∪L**: chứng minh tự ghi cần kiểm nhúng gadget cho mọi F (`THEORY58.md:43–49`). Kết luận CC có cơ sở; kết luận async cần cùng loại chứng minh sự kiện cụ thể như ở mục 2.

## 4. Mã kiểm chứng

`brute` trong `hid58.py:14–20` độc lập với thuật toán separator về cách tính: nó vét cạn vector lựa chọn toàn cục, còn `sep` phân hoạch theo giá trị ẩn (`:22–43`). Nhưng nó **không độc lập về ngữ nghĩa cài đặt**: cả hai dùng chung `ev`/`val` và `run`. Vì vậy lỗi chung trong evaluator không bị oracle phát hiện.

Kiểm tra monotone của `hid58.py:86` chỉ so tính duy nhất. Phản ví dụ ở cấp harness: dự đoán `{1}`, oracle `{0}` thì hai tập đều có kích thước 1 và phép so sánh báo khớp. Đây là điểm mù của phép kiểm, chưa phải bằng chứng `sep` thực sự sai. `hid59.py:76,79` đã sửa bằng so sánh toàn tập cho mọi họ; kết quả ngẫu nhiên ở `THEORY59.md:41–44` đáng tin hơn, nhưng vẫn không kiểm gadget async. Có thể tái hiện test mới bằng `python research/round_04/codex_recovery/async59/hid59.py SEED 50`; tôi chỉ đọc mã, không chạy lệnh.

## 5. Tính mới và đánh giá reviewer

- Cutset/backdoor conditioning đã cung cấp khuôn “liệt kê trạng thái separator rồi giải các phần còn lại”. S′ thêm bước nhận diện nút ẩn có lựa chọn sau lan truyền/AC; đây là chuyên biệt hóa hữu ích, nhưng chưa phải cơ chế mới rõ ràng.
- Độ khó constant-propagation đã có tiền lệ Müller-Olm–Rüthing 2001 (`THEORY58.md:51–55`); Karr/độ chính xác affine kế thừa Müller-Olm–Seidl 2004 (`THEORY58.md:35–41`). CQA/certainty cũng đã có cấu trúc nghiệm và độ khó tương tự (`THEORY57.md:49–51, 156–160`). Các định vị này dựa trên tài liệu được giao; tôi không đọc thêm bài gốc.
- Phần có thể thành đóng góp là cầu nối chính xác từ lịch đọc bất đồng bộ tới CC và cận dưới theo `k_c` **trong lịch async thật**. Hiện mắt xích đó chưa được chứng minh; vì vậy reviewer A* nhiều khả năng yêu cầu sửa lớn hoặc bác bản hiện tại: phần thuật toán chủ yếu là cutset conditioning, còn kết quả phân loại kế thừa kỹ thuật đã biết. `k_c` chỉ đáng kể hơn một cách đặt tên nếu chứng minh được nó cho lợi ích thực nghiệm hoặc cấu trúc mà separator chuẩn không nắm bắt.

**Core methodological contribution:** hiện có một bổ đề phân hoạch theo nút ẩn bất định và một tham số hóa tiềm năng; chưa có bằng chứng cho đóng góp thuật toán mới độc lập.
rc 0
