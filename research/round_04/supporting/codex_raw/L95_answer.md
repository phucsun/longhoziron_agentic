# Phản biện độc lập L95

**Kết luận: đồng ý REFORMULATE, HOLD C, nhưng cần sửa các kết luận khoa học trước khi chốt báo cáo.** Phát hiện quan trọng nhất là trần phục hồi hiện được ước lượng bằng lấy mẫu, và thí nghiệm A/B/C trao cho C một khả năng quan sát đặc biệt mạnh.

Tôi đã đọc mục 19, đề xuất, hai bản độc lập, mã và kết quả được chỉ định. Chỉ chạy Python đọc, không sửa file, không gọi agent hay API trả phí.

## 1. `tran.py`, `tran_rong.py` và nguyên nhân thất bại

| Mức độ | Phát hiện, bằng chứng và cách tái hiện | Sửa tối thiểu |
|---|---|---|
| **Nghiêm trọng** | `tran.decide(P,v,n=200)` lấy 200 mẫu. `m==n` là nhất trí trong mẫu, `len(Z)` là số trạng thái đã gặp. Vì vậy 99,4%, 98,6%, 15/240, 32/240 và 40/240 chưa phải kết quả vét cạn. Một nhánh xác suất 0,001 bị bỏ sót với xác suất 81,9%. | Đổi thành ước lượng Monte Carlo và cận dưới số ca mơ hồ. Muốn tuyên bố chính xác phải kiểm toàn bộ support hoặc tìm phản chứng cho từng quyết định. |
| **Cao** | `tran_rong.post2` loại `lo>cap` nhưng vẫn gán trọng số `1/8/60/80` cho cấu trúc có cả hai. Tổng khối lượng cấu trúc này thấp hơn prior đều đã mô tả. | Chuẩn hóa trên các cặp hợp lệ, hoặc công bố prior thực tế là prior ban đầu điều kiện hóa trên tính hợp lệ. |
| **Cao** | Mục 1.2 lấy hiệu tổng lỗi làm phân rã nguyên nhân. Tôi cộng lại JSONL được 40 lỗi họ rộng nhất trí, 17 lỗi họ đúng nhất trí, 15 lỗi Bayes. `tran.txt` còn ghi Bayes phá 7 ô đúng. Không có bằng chứng các tập lỗi lồng nhau. | Đổi thành bảng chênh lệch lỗi ròng. Muốn quy nguyên nhân phải đối chiếu từng ô và đo cả sửa được lẫn phá thêm. |
| **Cao** | Mục 1.3 nói “chỉ đổi lớp” từ 45,7 lên 98,6. Thực tế còn đổi cách sinh giả thuyết, suy luận, prior, biểu diễn phụ thuộc và luật quyết định. | Chạy đối chứng giữ nguyên bộ suy luận và quyết định, chỉ thay lớp giả thuyết. |
| **Vừa** | `tra_bang` truyền `TOP` khi gặp đầu vào chưa thấy. Mức 23,8% là hiệu năng của phép tra bảng bảo thủ. Chưa chứng minh 76% không nhận dạng được, kể cả khi không biết dạng hàm. | Bỏ tuyên bố bất khả 76%, hoặc dựng cặp thế giới phân biệt cho từng ô. |

**Hậu nghiệm và rò rỉ.** Chưa thấy lỗi đáng kể trong trọng số `post()` của họ gốc khi đối chiếu `exec15.rules`. Việc gộp khoảng tham số phí và giá sàn có cơ sở. `truth(s)` được dùng để kiểm tra và `rt` để chấm, chưa thấy chúng đi vào quyết định của `decide`. Tuy nhiên oracle còn biết cấu trúc đầu vào, tính tách biệt từng đơn vị, hiệu ứng ghi, thứ tự thực thi và cơ chế replay. Cần khai rõ các đặc quyền này. `assert ins` cũng chưa chứng minh toàn bộ luật thật thuộc hậu nghiệm.

**Phản ví dụ mạnh nhất.** Giữ nguyên mọi luật, thêm một nhánh chỉ kích hoạt tại đầu vào phản thực chưa xuất hiện trong nhật ký. Hai thế giới cho cùng toàn bộ quan sát nhưng cần hai giá trị sửa khác nhau. Oracle loại một thế giới bằng chính từ vựng đã biết. Nếu thực thi trước đó bảo toàn được đầu vào này thì C có thể phân biệt chúng.

Nhân chứng 1106 trong bản Codex trước đặc biệt phù hợp, nhưng bản gốc đã ghi rõ nó thuộc lớp mở rộng. Không nên bỏ chi tiết đó.

**Kết luận được phép giữ:** trên họ sinh đã biết, cùng nhật ký cho phép phục hồi rất cao. Chưa đủ bằng chứng để kết luận thiếu lớp giả thuyết là nguyên nhân chính duy nhất, hoặc mất thông tin do thực thi là hiếm.

## 2. `abc.py` và mục 8.1

**Các số mục 8.1 khớp `abc.txt`**, kể cả 43,7%, 42,2%, 9,0%, 1.089 môi trường và các bảng chi phí sau làm tròn.

| Mức độ | Phát hiện và cách tái hiện | Sửa tối thiểu |
|---|---|---|
| **Nghiêm trọng** | `Hs` cho phép chừa cả ba đơn vị. `act()` vẫn quan sát toàn bộ `f(0,z)` rồi mới ghi toàn bộ. Tôi chạy lại ca 3 theo số đơn vị chừa 0–3, được **1,000 / 0,717 / 0,433 / 0,150**. Ca 5 được **1,000 / 0,668 / 0,335 / 0,003**. Hai kết quả nổi bật đều đến từ chừa hết. | Tách “trì hoãn toàn bộ để quan sát” khỏi triển khai từng phần. Báo cáo thêm `len(H)<n`. |
| **Cao** | Khi chừa hết, `dq=0` đã đúng với điều kiện chưa phát hiện lỗi, nhưng C vẫn nhận miễn phí về số truy vấn cả ba kết quả cũ. Khi không phát hiện kịp lại quan sát thêm kết quả mới. Mô hình ngầm cho bên ghi chạy hai lần. | Định nghĩa lịch sự kiện và quyền chạy lại. Tính cả quan sát tự nhiên bổ sung, thời gian và chi phí cơ hội. |
| **Cao** | `holdinfo=0` chỉ bỏ quan sát cũ của H. Khi phát hiện kịp, H cũng không cung cấp quan sát mới. Hai chính sách được tối ưu lại riêng. Hiệu 0,147 không xác định duy nhất phần lợi ích do giảm hư hại. | Giữ cùng H và lịch phát hiện khi che thông tin, sau đó báo cáo riêng hiệu ứng tái tối ưu. |
| **Cao** | `fin.bad` chỉ xét các đơn vị đảo được. Nếu tất cả bất khả đảo thì `R=[]` và `bad=0` tự động. Do đó “0% trạng thái không khớp cơ chế nào vì dùng Bayes” không được chứng minh. | Kiểm trạng thái cuối đầy đủ trên mọi đơn vị. Bayes theo từng ô nói chung không bảo đảm nhất quán chung. |
| **Vừa** | `dq` là xác suất phát hiện ngoại sinh, độc lập số đơn vị đã làm. `irr` là ô đã ghi không thể sửa, không mô hình hóa hậu quả lan truyền. | Giới hạn diễn giải vào mô hình này. Thêm đối chứng phát hiện phụ thuộc tiến độ và hậu quả ra ngoài. |
| **Vừa** | A/B bị cố định thực thi tức thời. C được lựa chọn lịch tối ưu. So sánh hợp lệ cho giá trị quyền quyết định, nhưng chưa chứng minh lợi ích của thuật toán C dưới cùng ngân sách. | Thêm B với lịch triển khai từng phần cố định độc lập mục tiêu phục hồi, cùng hạn hoàn thành và ngân sách. |

Ngoài ra, `C chỉ hỏi trước` và `C chỉ chừa lại` đều được hỏi sau lỗi. Nên đổi tên để diễn đạt quyền bổ sung so với B.

### T1–T6

| Mệnh đề | Đánh giá |
|---|---|
| T1 | Đúng theo định nghĩa, nếu chính sách chung chỉ sử dụng quan sát hợp lệ. |
| T2 | Đúng cho truy vấn thuần thông tin, không ảnh hưởng lựa chọn thực thi hay quyền can thiệp. Phép kiểm 1.089 môi trường chỉ kiểm biến thể hỏi trước. |
| T3 | **Quá mạnh.** C còn có thể giảm số truy vấn cần trả tiền nhờ lịch thực thi, dù truy vấn sau có cùng giá và mọi ô đảo được. |
| T4 | Đúng theo nhân chứng một lần chạy trong bản Codex. Cần tách khỏi mô hình hai lần chạy của `abc.py`. |
| T5 | Đúng về tính độc lập logic. |
| T6 | Đúng nếu phát biểu là không nhận dạng được chính xác trong trường hợp tổng quát. “Không thể ước lượng” quá rộng. |

**Phản chứng T3 ngay trong mã:** dùng `G0`, đổi `e=.001`, giữ `rho=(0,1,2)`, `cp=cs=.2`, `irr=()`. B tốn 0,06, C có thể chừa hết với giá 0,003. Không có truy vấn dễ hỏng, bất khả đảo hay giá hỏi sau cao hơn.

Nên dùng lại điều kiện mô phỏng chính sách trong mục 2.5 của bản Codex L94. Điều kiện đó chặt hơn T2–T3 hiện tại.

## 3. Đa số và H2

**H2 với 120 mẫu đã hoàn tất theo mã và kết quả lưu.** `dabo.py` lấy `Y[-120:]`, phù hợp thứ tự tạo mẫu trong `f9.py`. Kết quả là **+0,104 [0,000; 0,258]**, đạt ngưỡng cận trên ≤1. H6 còn 5 vi phạm. Tôi chưa chạy lại toàn bộ dữ liệu pickle.

Ba vấn đề cần sửa:

- **Cao — quy nguyên nhân cho prior.** Từ 153 nhóm, dữ liệu chứng minh tần suất phiếu có sức dự báo và đa số thắng trội 10–1 trên các nhóm bất đồng kết quả đúng. Bốc đều trên kết quả khác nhau đạt 33,1% là đối chứng hợp lệ. Tuy nhiên chưa tách được prior LLM, cách sinh biến thể, số biểu diễn tương đương và mức phù hợp với bộ sinh môi trường. Sửa bằng cách thay phân phối lấy mẫu trong cùng support, giữ nguyên dữ liệu và luật quyết định.
- **Cao — giải thích sai luật trội.** `an26.py` vẫn tối thiểu hóa `av`, có trọng số tần suất, sau khi áp ràng buộc không tệ hơn trạng thái hiện tại trong mọi thế giới mẫu. Vì vậy câu “trội bỏ qua xác suất” sai. Cần đếm trong 10 nhóm thua bao nhiêu lần đáp án đa số bị loại bởi ràng buộc.
- **Vừa — độc lập mẫu.** `f9.py` lấy ngẫu nhiên từ kho cơ chế có cả nhân chứng. 120 thế giới cuối không nhất thiết loại ảnh hưởng của nhân chứng. Các lần rút có thể độc lập có điều kiện trên kho chung. Nên nói chúng không phải 120 nguồn bằng chứng độc lập về luật thật.

Các số H1, H3, H4 trong cột 120 chưa được xác minh từ `dabo.txt`, vì file này chỉ in H2, H5, H6.

## 4. Bảng công trình gần nhất

Tôi kiểm tra trực tiếp một phần nguồn gốc. Có hai chỗ cần sửa rõ.

| Mức độ | Phát hiện | Sửa |
|---|---|---|
| **Cao** | [AUP](https://arxiv.org/pdf/1902.09725) phạt thay đổi **trị tuyệt đối** của giá trị mục tiêu phụ, khác với relative reachability chỉ phạt suy giảm. | Tách hai hàng và mô tả đúng baseline, chiều phạt. |
| **Cao** | [DART](https://arxiv.org/abs/2605.23311) kiểm tính hợp lệ ngữ nghĩa của rollback khi có cam kết downstream. Gộp với STRATUS thành “lùi về checkpoint hợp lệ” làm mất phần cơ chế gần bài toán nhất. | Tách DART, đối chiếu điều kiện admissibility với tập thế giới tương thích. |
| **Vừa** | [Decision Region Determination](https://arxiv.org/abs/1402.5886) đã trực tiếp tối ưu thu thập thông tin để xác định quyết định chung. | Không dùng câu tổng quát rằng prior work chỉ hỏi khả năng tới đích. |
| **Vừa** | [Hypothesis Search](https://arxiv.org/abs/2309.05660) tìm chương trình phù hợp ví dụ. “Chọn một chương trình đúng” ngụ ý bảo đảm quá mạnh. | Đổi thành chương trình nhất quán với ví dụ quan sát. |

Đã xác nhận phạm vi chung của [Safe Exploration](https://arxiv.org/abs/1205.4810), [Evidence-Guided Recovery](https://arxiv.org/abs/2610.41453), [GoEx](https://arxiv.org/abs/2404.06921) và [Leave no Trace](https://arxiv.org/abs/1711.06782). Chưa xác minh đầy đủ các giả định chi tiết của chúng, Reversibility-Aware RL, STRATUS, strong planning và DOI tương ứng. Chưa đủ căn cứ xác nhận thứ hạng “gần nhất”.

## 5. Mục 13 và khả năng bác bỏ

**Giữ quyết định tổng thể. Sửa cả hai phép phân xử.**

**Phép 1 — chưa bác bỏ được 9.1.** Một họ chứa mọi chương trình có thể đạt 12/12 nhưng không quyết định được gì. Ngược lại, một họ không chứa chính xác luật thật vẫn có thể phục hồi đúng mọi ô cần thiết.

Nên khóa ba tiêu chí đồng thời:

1. Tỉ lệ quyết định đúng trên phản thực chưa quan sát.
2. Tỉ lệ tự tin sửa sai và tỉ lệ từ chối.
3. Lợi ích so với mở rộng cơ học và Hypothesis Search cùng ngân sách.

12 cơ chế phù hợp thí nghiệm sàng lọc. Một lần sinh họ chưa kiểm tra được lợi ích của **vòng phản hồi** mà 9.1 đề xuất.

**Phép 2 — chưa bác bỏ được C.** “Rất thấp” và “gần hết” chưa có ngưỡng. Đếm nhiệm vụ cũng bỏ qua trường hợp hiếm nhưng tổn thất lớn. Cần khóa phân phối nhiệm vụ, chi phí, xác suất lỗi, quyền B, đối chứng triển khai từng phần và mức lợi ích ròng tối thiểu đáng nghiên cứu. Bác bỏ khi cận trên lợi ích ròng của C thấp hơn mức đó trong miền đã định.

## Core Methodological Contribution

**Chưa thấy đóng góp thuật toán mới được xác lập.** 9.1 hiện rất gần tổng hợp chương trình dựa trên tập giả thuyết, CEGIS và học chủ động theo quyết định. Điểm yếu sâu nhất là `V` có thể khác rỗng, nhất trí và cùng sai. Khi đó vòng lặp dừng chính xác tại nơi cần mở rộng họ luật nhất.

Tôi đề xuất thay cơ chế dừng bằng **tìm phản chứng ngoài họ hiện tại, trực tiếp nhắm vào quyết định sửa**. Với mỗi quyết định đã nhất trí trong \(F\), tìm cơ chế thuộc lớp rộng hơn vẫn khớp nhật ký nhưng đảo quyết định. Nếu tìm được, xác định truy vấn rẻ nhất phân biệt hai cơ chế và thời điểm cuối còn thực hiện được. Chỉ chuyển sang C khi B không giải quyết được với chi phí hợp lý.

Phép thử quyết định là so sánh với CEGIS thông thường cùng không gian mở rộng và ngân sách, trên các ca **nhất trí sai trong họ ban đầu**. Nếu không giảm được lỗi tự tin sai hoặc chi phí truy vấn, nên dừng hướng này.

**Ưu tiên trước mắt:** sửa tuyên bố về trần chính xác, chạy đối chứng cấm chừa cả ba đơn vị, rồi kiểm tra giả thuyết nhất trí sai. Ba việc này có khả năng thay đổi quyết định kiến trúc nhiều nhất.