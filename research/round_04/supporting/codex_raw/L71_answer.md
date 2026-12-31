## 1. Thế nào là biểu diễn đủ?

**[Chắc chắn]** Chẩn đoán 46 cho thấy chỉ 3–5/12 câu chênh lệch có thể giải thích bằng khả năng suy luận từ bảng. Vì vậy, tối ưu độ đúng đáp án đơn thuần sẽ thưởng cả việc khôi phục thông tin đã mất bằng kiến thức ngoài.

**[Đề xuất hình thức]** Gọi \(F_q(D)\) là tập đáp án kèm các chứng cứ tối thiểu hợp lệ theo một ngữ nghĩa bằng chứng đã định trước. Với lớp câu hỏi \(Q\), định nghĩa:

\[
d\equiv_Q d'
\iff
\forall C,\forall q\in Q:
F_q(C\cup\{d\})=F_q(C\cup\{d'\}).
\]

\(C\) là mọi tập đoạn có thể ghép thêm. So sánh chứng cứ theo định danh sự kiện và vị trí nguồn tương ứng.

Biểu diễn \(\phi\) đủ khi

\[
\phi(d)=\phi(d')\Rightarrow d\equiv_Q d'.
\]

Biểu diễn tối thiểu về mặt phân biệt thông tin là lớp tương đương \([d]_Q\). Điều kiện **mọi ngữ cảnh ghép thêm** quan trọng nhất. Hai đoạn chưa trả lời được gì riêng lẻ vẫn có thể khác nhau khi nối.

**[Suy luận]** Với QA đa chặng có thời gian và yêu cầu dẫn chứng, mỗi cặp sau tạo phản ví dụ nếu bỏ trường tương ứng.

| Bỏ | Hai trường hợp trở nên không phân biệt được |
|---|---|
| Danh tính | Hai lần nhắc An cùng người hoặc hai người trùng tên |
| Mô tả | An bác sĩ hoặc An luật sư, đoạn sau chỉ gọi “vị bác sĩ” |
| Phủ định | A mua B hoặc A không mua B |
| Thời gian | A lãnh đạo B năm 1990 hoặc 2010 |
| Trạng thái chắc chắn | A đã mua B hoặc đang cân nhắc mua B |
| Nguồn | Hai báo xác nhận độc lập hoặc cùng chép một thông cáo |

Không có danh sách trường tối thiểu phổ quát. Nếu \(Q\) cho phép hỏi mọi chi tiết nguyên văn, khả năng nén mất thông tin có thể rất thấp.

**[Chắc chắn]** Phần lớn nền tảng đã có trong CSDL. [Partial evaluation](https://www.cs.albany.edu/~jhh/courses/readings/fan.vldb12.reachability.pdf) giữ phần tính toán còn phụ thuộc biến ngoài. [C-tables](https://www.cs.ox.ac.uk/dan.olteanu/tutorials/incomplete.pdf) giữ điều kiện cục bộ và toàn cục. [Provenance semirings](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf) ghi các cách kết hợp chứng cứ. [Certain answers](https://ijcai.org/proceedings/2015/609) xét đáp án qua các thế giới khả dĩ. [Genericity](https://iccl.inf.tu-dresden.de/w/images/7/7f/DBT2022-Lecture-02-overlay.pdf) đòi kết quả biến đổi tương ứng khi đổi tên định danh. Không nguyên lý nào tự giải quyết việc ánh xạ văn bản sang mệnh đề đúng.

## 2. Phân công mã và LLM

**[Suy luận]**

- **Mã** xử lý đồng nhất biến, ràng buộc kiểu, khoảng thời gian, lượng từ đã hình thức hóa, tính nhất quán và truy vết.
- **LLM** có thể nhận ra đồng tham chiếu, diễn đạt tương đương, vai nghĩa và phạm vi phủ định.
- **Giới hạn kiến trúc** cho LLM xem hai mẩu nguồn liên quan cùng một giả thuyết cục bộ. Che câu hỏi toàn cục, đáp án cuối và số ứng viên. LLM chỉ phân loại *được chứng minh / bị bác / chưa rõ*, kèm vị trí nguồn.

LLM vẫn có thể đoán tại chỗ. Kiến trúc này cô lập và đo được lỗi ấy. Nó chưa bảo đảm tính đúng ngữ nghĩa.

## 3. Đúng một cơ chế đề xuất

### Phân giải nhập nhằng theo ảnh hưởng lên chứng minh

**[Chưa xác minh]** Worker xuất các mệnh đề có neo nguồn, giữ những cách hiểu cạnh tranh bằng biến Boolean dùng chung. Ví dụ \(z\) biểu thị hai lần nhắc có cùng thực thể. Không quyết định sớm.

Với mỗi đáp án \(a\), xây công thức chứng minh:

\[
P_a(z)=\bigvee_{\pi\leadsto a}
\bigwedge_{e\in\pi}c_e(z).
\]

\(K\) chứa ràng buộc giữa các cách hiểu. Chỉ trả \(a\) khi \(K\) khả thỏa và \(K\land\neg P_a\) bất khả thỏa. Quan hệ thiếu bằng chứng không được tự sinh thành cạnh.

Điểm thuật toán là **chỉ tiêu ngân sách hiểu nghĩa cho nhập nhằng có thể thay đổi kết quả chứng minh**.

```text
Xây K và các P từ biểu diễn worker
Lặp trong ngân sách:
    Tìm hai thế giới hợp lệ cho kết quả khác nhau
    Nếu không có, dừng
    Chọn biến khác biệt ảnh hưởng nhiều P nhất
    Hỏi LLM về biến đó trên nguồn cục bộ
    Nếu có căn cứ, thêm ràng buộc vào K
    Nếu chưa rõ, đánh dấu đã hỏi
    Dừng nếu hết biến có thể hỏi
Trả đáp án chắc chắn cùng chứng minh, còn lại NONE
```

**Chi phí.** Với \(m\) biến, \(A\) ứng viên, ngân sách \(B\), tối đa \(B\) lượt LLM và khoảng \(O(BAm)\) phép kiểm SAT nếu chấm ảnh hưởng từng biến bằng kiểm tra thay đổi kết quả. Trường hợp xấu tăng theo hàm mũ. Độ trễ tuần tự là nhược điểm thực sự.

**Bài gần nhất tôi tìm được** là [Query Answering under Matching Dependencies for Data Cleaning](https://people.scs.carleton.ca/~bertossi/papers/DBPL32.pdf). Phần trùng là lấy đáp án ổn định qua nhiều cách phân giải thực thể. Phần có thể mới là dùng phản ví dụ của truy vấn để điều phối việc đọc lại bằng chứng ngôn ngữ. **Chưa xác minh tính mới.**

**Dự đoán bác bỏ được.** Cùng ngân sách, cơ chế phải thắng chọn biến ngẫu nhiên về số đáp án có chứng cứ trên mỗi lượt đọc lại. Đối chứng rẻ mạnh nhất là model đọc bảng thô, bắt buộc trích nguồn từng chặng và trả NONE khi thiếu. Giữ nguyên ngưỡng quyết định của tài liệu 46. Thêm kiểm thử đổi quan hệ hỏi nhưng giữ nguyên tên và ứng viên.

## 4. Giá trị thực tế

**[Suy luận]** Hữu ích khi đối chiếu hợp đồng qua nhiều phiên bản, tổng hợp nghiên cứu hoặc kiểm tra hồ sơ doanh nghiệp, nơi ghép nhầm thực thể hay thời điểm gây hậu quả và người đọc cần kiểm toán kết luận.

Tôi chọn [QASPER](https://aclanthology.org/2021.naacl-main.365/) vì câu hỏi do người đọc tiêu đề và tóm tắt đặt ra, có chú giải bằng chứng trong toàn bài. Hạn chế là một bài báo có thể ít nhập nhằng danh tính. Đánh giá toàn bộ tập trước khi phân tầng. Giữ MuSiQue để đo khả năng chuyển miền.

## 5. Có đáng theo?

**[Ước lượng chủ quan]** Xác suất thành method paper hội nghị hàng đầu khoảng **10–15%**. Lý thuyết nền đã trưởng thành, lợi ích thực nghiệm chưa rõ, chi phí có thể cao.

Tôi sẽ bỏ nếu đối chứng ghi nguồn đạt ngang bằng ở cùng ngân sách, hoặc nếu thay chiến lược chọn biến bằng ngẫu nhiên không làm giảm hiệu quả. Khi đó đóng góp còn lại chủ yếu là chẩn đoán độ trung thành với bằng chứng, chưa đủ cho một phương pháp mới.