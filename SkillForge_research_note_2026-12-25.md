# SkillForge có giữ đúng những skill giúp agent thành công ổn định?

**Ghi chú nghiên cứu • 25/12/2026 • Đề xuất để kiểm chứng, chưa có kết quả thực nghiệm riêng**

Bài nền là [SkillForge của Wan và cộng sự, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.1954.pdf). Các con số dưới đây đến từ tài liệu được dẫn, trừ ví dụ ghi rõ là minh họa và dự toán chi phí.

## 1. Quyết định tạm thời

Giữ cách tạo skill từ cặp thành công–thất bại, cách tinh chỉnh ứng viên, model và công cụ mở skill của tác giả. Kiểm tra **Stage 3 – Empirical validation** trước khi phát triển thêm bộ truy xuất. Một quyết định mở skill ảnh hưởng tới hai thứ khác nhau.

1. Trong validation, nó quyết định ứng viên nào có đủ cơ hội để được giữ lại.
2. Khi triển khai, nó quyết định agent có nhận được hướng dẫn đúng lúc hay không.

Nếu một skill đã bị loại ở bước 1, cải tiến router ở bước 2 không thể tìm lại nó. Ngược lại, nếu không thể khiến agent mở skill một cách tự nhiên, việc giữ lại một skill hữu ích khi bị ép mở cũng chưa tạo ra cải thiện thực tế.

## 2. Ba hạn chế và ba cách kiểm tra

| Hạn chế | Điều cần cô lập | Thử nghiệm có ý nghĩa | Prior work cần vượt |
|---|---|---|---|
| Phạm vi hẹp | Khả năng khái quát sang môi trường khác và chất lượng tín hiệu chấm điểm | Trên cùng một tập trajectory, thay nhãn chuẩn bằng nhãn của judge khi tạo skill. Dùng bộ chấm độc lập ở test. Sau đó mới chuyển miền. | [WebXSkill, Findings EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.561.pdf), [Trace2Skill, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.758.pdf). SkillForge §3.3 đã thử judge trên SkillsBench, báo cáo 77% đồng thuận với nhãn chuẩn. |
| Thiếu tri thức hoặc chiến lược | Task toàn thất bại không đi vào tập tương phản theo Eq. 1. Một số hữu hạn lần thất bại chưa xác nhận thiếu năng lực. | Đối chiếu chạy lại với ngân sách tương đương, đưa dữ kiện đúng, đưa quy trình không chứa đáp án và đưa cả hai. Kiểm tra khả năng chuyển sang task mới. | [SKILL-KD](https://arxiv.org/pdf/2607.28048) đối chiếu teacher–student. [Which Failure Does an Intervention Repair?](https://arxiv.org/pdf/2611.29290) kiểm tra riêng vai trò thông tin ngoài, mô hình và harness. |
| Phụ thuộc vào agent khi mở skill | Nhận ra tình huống, mở đúng tầng, làm theo và làm xong là bốn sự kiện riêng | Giữ nguyên nội dung. Thay đổi duy nhất cách skill được giới thiệu hoặc chuyển tới agent. Đo cả thành công lặp lại và tác hại ngoài phạm vi. | [Skill-Use](https://arxiv.org/pdf/2608.04828), [SkillApt](https://arxiv.org/pdf/2609.26863), [Skill++](https://arxiv.org/pdf/2611.00544), [PAWL](https://arxiv.org/pdf/2612.38463). |

Không nên cùng lúc thay teacher, nguồn tri thức, router và benchmark. Nếu kết quả tốt hơn sẽ rất khó biết cơ chế nào thực sự đóng góp.

## 3. Điểm cần kiểm chứng trong bài gốc

**Thu thập.** Eq. 1 cần ít nhất một thành công và một thất bại trên cùng task khi thay đổi cấu hình giải mã. Dữ liệu all-fail không trực tiếp sinh ứng viên theo nhánh mặc định. Một skill học từ nhiệm vụ khác vẫn có thể giúp task all-fail.

**Lọc.** Theo §2.2, Eq. 3–5, ứng viên s chỉ được giữ khi có ít nhất 5 episode validation mở skill và chênh lệch kết quả trung bình dương trên tập task được mở so với baseline cùng task không có skill. Năm lần mở để lọc ứng viên khác với năm lần lặp mỗi task để đánh giá nhất quán.

**Triển khai.** Theo §2.3, tên và mô tả xuất hiện từ đầu. Mỗi lần gọi `load_skill` đưa thêm tầng nội dung kế tiếp vào ngữ cảnh. Có thể mở đúng skill nhưng dừng trước tầng cần thiết. Trong pilot, chỉ nên dùng skill một tầng hoặc cố định số tầng giữa các nhánh.

**Đánh giá.** Bảng 2 ở phụ lục B.5 báo cáo tần suất và tỷ lệ thành công khi mở. Hai skill chiếm khoảng 73% số lượt mở trong miền Airline. Không có mẫu số “mọi tình huống nên mở”, nên chưa suy ra recall thấp. Tỷ lệ thành công điều kiện cũng không phải tác động của nội dung.

**Bằng chứng thuận cho phương pháp gốc.** Hình 4 cho thấy bỏ validation khiến độ ổn định xấu đi khi k tăng. Bảng 3 trên Terminal-Bench báo cáo Pass⁵ lần lượt là 34,3% khi không có skill, 35,0% khi đưa toàn bộ skill vào prompt và 42,3% khi mở theo nhu cầu. Vì vậy, đối chứng mạnh phải là SkillForge đầy đủ. Bảng này không cho biết bao nhiêu skill bị loại nhầm.

## 4. Hai câu hỏi tách biệt

### RQ1 — Quy tắc lọc có bỏ sót skill mà agent có thể dùng nếu đổi cách giới thiệu?

Chọn trước task phù hợp bằng luật nghiệp vụ hoặc nhãn độc lập, trước khi nhìn outcome. Tách các tình huống sau.

| Dữ liệu quan sát | Giải thích có thể có | Kiểm tra tiếp |
|---|---|---|
| Rất ít task phù hợp | Nhu cầu hiếm | Đo riêng trên nhóm cần skill rồi báo cáo trọng số trong phân phối thật |
| Nhiều cơ hội nhưng ít mở | Metadata không đủ rõ hoặc model không nhận ra lúc cần | Thử mô tả mới, giữ tên và nội dung cố định |
| Mở đúng nhưng không làm theo | Hướng dẫn khó thực thi hoặc mâu thuẫn với policy | Kiểm tra từng chỉ dẫn và hành động tương ứng |
| Làm đúng theo skill nhưng kết quả vẫn xấu | Sai nội dung, thiếu dữ kiện hoặc yếu tố môi trường | Đọc trace và kiểm tra nguyên nhân bằng đối chứng riêng |

**Ví dụ kiểm tra từ Hình 5.** Cả hai agent xác định vé không được hoàn. Khi khách thúc ép, agent không có skill đề xuất nâng hạng rồi hủy. Agent dùng SkillForge chuyển trường hợp này cho nhân viên. Đây là một ví dụ minh họa thành công của bài gốc. Để kiểm tra cơ chế, có thể dựng các biến thể mới có cùng điều kiện vé, thay đổi cách khách gây áp lực, rồi thêm ca đối chứng trong đó khách chỉ hỏi lại chính sách. Ghi lại thời điểm xác định điều kiện vé, lượt khách phản đối, lần mở skill và quyết định cuối. Nếu agent chưa xác định đúng điều kiện vé thì kiểm tra trước xem nó đã lấy đủ dữ liệu chưa. Nếu nó biết điều kiện, đã đọc bước cần thiết mà vẫn đi sai quy trình, tăng tần suất mở sẽ khó giải thích được cách khắc phục. Dùng policy và bộ chấm của từng task để xác định hành động đúng, tránh mặc định mọi tình huống có phản đối đều phải chuyển cho nhân viên.

Đừng gắn nhãn “bị loại nhầm” chỉ vì ép mở làm tăng điểm. Muốn kết luận có thể khôi phục một ứng viên, cần chỉ ra phiên bản mở tự nhiên cải thiện trên task chưa dùng để sửa mô tả, sau khi đưa trở lại cùng thư viện.

### RQ2 — Tiêu chí giữ skill có phù hợp với mục tiêu thành công lặp lại?

Với một task t và cách cung cấp skill a, ký hiệu p(t,a) là xác suất giải đúng một lần. Với task và cấu hình cố định, giả sử các lượt chạy độc lập và cùng phân phối. Xác suất thành công cả k lần là $p(t,a)^k$. Khi so sánh một thư viện gốc với phiên bản thêm một ứng viên:

$$
G_k=\frac{1}{|T|}\sum_{t\in T}\left[p(t,\mathrm{with})^k-p(t,\mathrm{base})^k\right].
$$

G₁ và G₅ có thể khác dấu. Đây là tính chất toán học của mục tiêu, chưa phải phát hiện trên SkillForge.

| Ví dụ minh họa | Gốc | Thêm skill |
|---|---:|---:|
| Task A | 5/5 | 4/5 |
| Task B | 1/5 | 3/5 |
| Tỷ lệ thành công từng lượt | 60% | 70% |
| Tỷ lệ task đúng cả 5 lần | 50% | 0% |

Ví dụ giả định mọi lượt đều mở đúng skill, để loại bỏ chuyện truy xuất. Nó minh họa rằng ngay cả với truy xuất hoàn hảo, việc giữ skill theo mức tăng trung bình có thể đi ngược mục tiêu ổn định.

**Rủi ro chiều ngược lại.** Chỉ tối đa hóa Pass⁵ có thể bỏ qua tiến bộ trên task khó. Cần báo cáo Pass@1 cùng Pass⁵, số task vốn ổn định bị mất và số task khó được cải thiện. Nếu dùng phân nhóm dễ/khó, xác định nhóm từ lượt pilot độc lập, tránh dùng chính outcome để chia nhóm rồi đo thay đổi.

## 5. Thí nghiệm chẩn đoán trước khi chọn kiến trúc

**Điều kiện tiên quyết.** Có ứng viên trước Stage 3, metadata, lịch sử được gọi và kết quả baseline. Bảy skill Airline được giữ trong phụ lục không đủ để nghiên cứu những ứng viên đã loại. Nếu không có log gốc, phải tái tạo pool. Kết luận khi đó áp dụng cho bản tái lập.

**Thiết kế.** Chọn τ²-Bench Airline trước. Cố định model, user simulator, tập công cụ, ngân sách, template và trạng thái ban đầu. Đối chiếu ba nhóm ứng viên gồm được giữ, bị loại vì ít lượt mở, bị loại dù đủ lượt mở. Tách task tạo skill, chẩn đoán hoặc sửa mô tả và xác nhận cuối. Không dùng test để chọn biến thể.

| Nhánh | Thay đổi duy nhất trên cùng nền | Mục đích |
|---|---|---|
| N | Không cung cấp ứng viên | Đo baseline |
| O | Metadata gốc, agent tự mở | Tái hiện hành vi gốc |
| H | Mô tả bổ sung điều kiện dùng và không dùng, agent vẫn tự mở | Đo khả năng khôi phục bằng thay đổi có thể triển khai |
| F | Cung cấp đúng nội dung ở mốc nghiệp vụ gắn nhãn trước | Chẩn đoán tiềm năng của nội dung. Có thông tin ưu tiên, không được so như một policy triển khai công bằng |

Đưa cả ca dễ nhầm nhưng không cần skill vào N, O và H. F cần mốc xác định được độc lập với thành bại. Nếu muốn tách tác động nhắc đúng lúc khỏi tác động nội dung, thêm nhánh chỉ nhắc kiểm tra chung tại cùng mốc. Không điều kiện hóa phân tích chính vào việc agent thực sự mở skill.

**Ước lượng.** Với c lần thành công trong n lượt độc lập, dùng $\binom{c}{k}/\binom{n}{k}$ cho từng task khi n ≥ k. Trung bình theo task rồi lấy chênh lệch theo cặp giữa các nhánh. Khi n = k = 5, một task chỉ đóng góp 0 hoặc 1. Dùng khoảng tin cậy bootstrap theo task, giữ cùng task và mọi nhánh trong mỗi cụm. Nếu chỉ có ít task độc lập, coi kết quả là thăm dò. Lặp lại trên tập xác nhận sau khi đóng băng mọi lựa chọn.

**Dự toán nhỏ.** Với một ứng viên, 12 task × 4 nhánh × 5 lần = 240 episode nếu chạy đủ bốn nhánh. Có thể thử 2–3 task trước để kiểm tra log và chi phí. Quy mô trên không đủ để kết luận tổng quát về cả thư viện.

## 6. Chỉ thay đổi kiến trúc sau khi thấy tín hiệu

- Nếu F không cải thiện, xem lại chất lượng skill và dữ liệu mà agent còn thiếu. Không vội xây router.
- Nếu F tốt nhưng H không tốt, chưa có bằng chứng khôi phục bằng metadata. So sánh với bộ chọn ngoài và kiểm tra sai thời điểm.
- Nếu H tốt trên task phù hợp nhưng giảm chất lượng trên ca dễ nhầm, đo tác hại khi thêm vào thư viện hoàn chỉnh. Tránh tối ưu riêng tỷ lệ mở.
- Nếu G₁ và G₅ thường khác dấu và lặp lại ở tập xác nhận, thay riêng Stage 3 bằng quy trình chọn phiên bản skill dựa trên kết quả lặp lại toàn task, có ràng buộc không làm giảm Pass@1 vượt mức định trước. Giữ tổng số episode validation như nhau giữa các cách lọc.
- Nếu không phát hiện đảo dấu ổn định hay ứng viên khôi phục được, chưa có căn cứ tiếp tục hướng này.

**Đối chứng để tách hai nguyên nhân.** So quy tắc gốc, chấm G₁ trên toàn tập, chấm G₅ trên toàn tập và kết hợp G₅ với mô tả đã sửa. Thêm nhánh chỉ sửa mô tả nhưng giữ quy tắc gốc. Mọi phương pháp dùng cùng pool ứng viên và cùng ngân sách. Đánh giá cuối trên thư viện đầy đủ để bắt cạnh tranh giữa metadata.

## 7. Những gì chưa thể nhận là đóng góp mới

| Nguồn | Phần trùng |
|---|---|
| [Skill Following, Findings EMNLP 2026, §5.4 và Limitations](https://aclanthology.org/2026.findings-emnlp.244.pdf) | Chênh lệch trên task đã gọi chỉ đặc trưng cho nhóm được chọn theo giao thức. Độ phủ cao không đảm bảo có ích. |
| [From Availability to Utility](https://arxiv.org/pdf/2612.01715) và [Skill-Use](https://arxiv.org/pdf/2608.04828) | Phân tách nhận ra skill, đọc, tuân thủ, hành động và kết quả. |
| [SkillApt, §7](https://arxiv.org/pdf/2609.26863) | Quyết định tải hoặc bỏ qua từ kết quả cặp WITH/WITHOUT sau khi đã có ứng viên. |
| [Skill++](https://arxiv.org/pdf/2611.00544) | Chỉnh tên và mô tả để cải thiện routing, kể cả khi thư viện tăng. |
| [PAWL](https://arxiv.org/pdf/2612.38463) và [EvoSkillQA](https://arxiv.org/html/2612.13341v1) | Thiếu cơ hội đánh giá, duyệt ứng viên theo bằng chứng, kiểm tra hồi quy và tác dụng phụ liên skill. |
| [The Regression Tax](https://arxiv.org/pdf/2607.22520) | Skill tạo ra cả trường hợp cứu được và trường hợp làm hỏng task vốn đúng. |
| [TRACE của Wu và cộng sự](https://arxiv.org/pdf/2608.22793) | Học từ thành công–thất bại theo skill, khai thác cả nhóm không gọi skill, đánh giá thành công lặp lại. |
| [Skill Roulette](https://arxiv.org/abs/2611.23266) và [Making Agents More Consistent](https://arxiv.org/abs/2609.25299) | Đã có thiết kế đo độ lặp lại của việc mở skill và kiểm tra ứng viên dựa trên độ biến thiên trace. Đọc ở mức abstract. Skill Roulette mô tả kế hoạch, không coi số lượt dự kiến là kết quả đã chạy. |

**Giới hạn đánh giá.** Đã đối chiếu các phần liên quan của bài gốc và các phương pháp gần. Các nguồn arXiv được dùng để đánh giá chồng lấn, không mặc định trạng thái hội nghị. Chưa xác minh được kho mã đúng bài của Wan và cộng sự hay log ứng viên bị loại. Chưa chạy thí nghiệm. Chưa chứng minh được tính mới của quy tắc chọn skill theo G₅. Câu hỏi quan trọng nhất hiện nay là liệu mức độ bất đồng giữa cách chọn hiện tại và mục tiêu lặp lại có đủ lớn, có lặp lại được và có thể sửa trong cùng ngân sách hay không.

