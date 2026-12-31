## A. Ba bài toán khác nhau

**Định nghĩa đề xuất.** Gọi \(x\) là trạng thái hiện tại, \(Y\ne\varnothing\) là bao ngoài các trạng thái cuối khi bỏ ghi của agent, giữ thứ tự và input của các sự kiện khác. Cần quy định riêng ngữ nghĩa sự kiện bị mất tiền điều kiện.

**Nhận dạng.** Các ô có thể sửa với giá trị xác định là

\[
C=\{i:|\pi_iY|=1,\;x_i\ne v_i\},\qquad \pi_iY=\{v_i\}.
\]

**Cho phép.** Với \(S\subseteq C\), đặt \(z(S)=x[S\leftarrow v_S]\). Gọi \(I\) là họ bất biến, \(P\) là nghĩa vụ bảo toàn cập nhật hợp lệ của bên khác. Họ phương án an toàn là

\[
\mathcal F=\{S\subseteq C:\forall y\in Y,\;
\bigwedge_{J\in I}J(z(S))\land P(x,y,z(S))\}.
\]

Nếu nghĩa vụ phụ thuộc lịch sử, phải thay \(y\) bằng thế giới chứa cả lịch sử phản thực. Trạng thái cuối không đủ biểu diễn ý định.

**Thực thi.** Commit nguyên tử trên phiên bản đã chứng nhận, kiểm tra xung đột với ghi mới. Nếu không có giao dịch nguyên tử, phải chứng minh tồn tại đường thực thi an toàn qua các trạng thái trung gian. Hiệu ứng bên ngoài cần ngữ nghĩa hành động bù.

**Chứng minh.** Với \(\mathcal F\) hữu hạn, khác rỗng, tồn tại tập lớn nhất theo bao hàm khi và chỉ khi \(\bigcup\mathcal F\in\mathcal F\). Khi ấy nó duy nhất. Đóng dưới hợp là điều kiện đủ, không cần thiết. Chẳng hạn \(\{\varnothing,a,b,abc\}\) có phần tử lớn nhất nhưng thiếu \(ab\). Ràng buộc kéo theo giữa các quyết định sửa cho họ đóng dưới hợp. Với xung đột loại trừ, có thể chỉ có nhiều tập cực đại. Tối đa số ô là mục tiêu khác.

**Độ phức tạp.** Khi kiểm tra phương án đa thức, quyết định có phương án kích thước ít nhất \(k\) là NP-đầy đủ trong trường hợp tổng quát qua Independent Set, mã hóa mỗi cạnh thành cấm sửa đồng thời hai đầu. Với thế giới biểu diễn bằng mạch Boolean và nghĩa vụ phổ quát tùy ý, bài toán tổng quát là \(\Sigma_2^P\)-đầy đủ qua \(\exists S\forall y\).

**Phản ví dụ nhỏ.**

- **Ghép sai.** \(x=00,Y=\{11\},I:a=b\). Sửa riêng một ô cho giá trị đúng nhưng trạng thái sai. Ngay cả sửa cả hai tuần tự cũng có bước sai.
- **Chỉ nhận dạng một phần.** \(x=00,Y=\{11,12\},I:a=1\Rightarrow b>0\). Ô duy nhất xác định cần sửa là \(a\), nhưng sửa nó tạo \(10\).
- **Phụ thuộc lỗi.** Agent tăng tồn kho từ 0 lên 1, khách mua một món. Bỏ agent thì đơn không được chấp nhận. Giữ nguyên cam kết giao hàng và khôi phục đúng phản thực có thể mâu thuẫn.
- **Không có phục hồi chung đầy đủ.** Một bit, \(Y=\{0,1\}\). Không có giá trị chung. Nếu \(x\) hợp lệ và cho phép đứng yên thì luôn còn phương án rỗng.
- **Cần bù.** Tiền đã chuyển ra ngoài. Đặt lại số dư nội bộ không thu hồi tiền. Cần giao dịch hoàn trả với điều kiện và khả năng thất bại riêng.

## B. Biết nhất quán bằng cách nào?

**Chứng minh bất khả.** Gọi \(D\) là các trạng thái quan sát được, giả sử đều hợp lệ. Với trạng thái mới \(z\notin D\), hai bất biến \(I_1=\top\) và \(I_2=[s\ne z]\) cùng giải thích toàn bộ dữ liệu. Không thể chứng nhận \(z\) nếu không giới hạn lớp bất biến hoặc có thêm bằng chứng.

Nguồn khả dụng gồm schema và khóa ngoại công khai, hợp đồng API, bộ kiểm tra giao dịch, lịch sử bị từ chối với nguyên nhân xác định, hoặc giả định cấu trúc về lớp bất biến. Mẫu dương đơn thuần chỉ xác nhận những gì đã thấy.

Đồng ghi **không đủ** vì một giao dịch có thể cập nhật hai bộ đếm độc lập. Đồng ghi **không cần** vì hai giao dịch riêng có thể duy trì \(a\le b\), lần lượt tăng \(b\) rồi tăng \(a\).

**Đã đọc mã và kết quả có sẵn.** `mot_phan.py` dựng nhóm bằng luật thật trên cả hai lịch sử. 259/350 là số ca có nhóm bị sửa một phần, chưa phải số vi phạm bất biến. `mot_phan_dev.txt` còn ghi hai ô chứng nhận sai ngay. Tôi chưa chạy lại benchmark.

## C. Che khuất và giới hạn nhận dạng

**Định lý.** Cho lớp môi trường \(\mathcal M\), ánh xạ quan sát \(L\), đại lượng phản thực \(Q\). Tồn tại thuật toán luôn trả đúng \(Q\) từ nhật ký khi và chỉ khi \(Q\) hằng trên từng thớ \(L^{-1}(\ell)\).

Chứng minh chiều cần bằng hai môi trường không phân biệt được. Chiều đủ bằng lấy giá trị chung, với điều kiện tính được nếu đòi hỏi thuật toán hiệu dụng. Với trả lời từng phần, tập giá trị chắc chắn trên thớ là giới hạn trên chính xác của mọi phương pháp sound.

Ví dụ agent đặt \(a=1\) từ 0, bên khác ghi \(b=1\). Hai luật \(b:=a\) và \(b:=1\) trùng nhật ký, phản thực lần lượt là 0 và 1. Có thể mở rộng thành \(m\) bit độc lập với \(2^m\) phản thực.

Phát hiện được mơ hồ bằng hai mô hình tương thích cho kết quả khác nhau. Không thể phát hiện thiếu sót của chính lớp mô hình chỉ từ nhật ký nếu luật ngoài lớp cũng khớp nhật ký. TOP không sửa được việc loại luật thật trước đó.

Giả định tối thiểu là tính bất biến của đại lượng cần hỏi trên thớ. Một điều kiện đủ thực dụng là biết biến đầu vào đầy đủ của luật ổn định và mọi đầu vào phản thực cần thiết đều đã được quan sát. Không cần nhận dạng toàn bộ chương trình.

## D. Đối chiếu prior work

**Mức đọc trong lượt này:** abstract hoặc trích đoạn nguồn trực tuyến, chưa đọc trọn các bài. CPR được hiểu là Concolic Program Repair.

| Nguồn | Cơ chế đã có |
|---|---|
| [STRATUS](https://proceedings.neurips.cc/paper_files/paper/2025/hash/47a6e9e2c3019f13ad94a0f259fe4970-Abstract-Conference.html) | Điều phối phục hồi theo giao dịch. |
| [Consistent Query Answering](https://researchconnect.buffalo.edu/en/publications/consistent-query-answers-in-inconsistent-databases-2/), [database repairs](https://people.scs.carleton.ca/~bertossi/papers/bertossiGems.pdf) | Trả lời trên mọi repair, cực đại theo bao hàm, tối ưu lực lượng, đồ thị xung đột. |
| [Certain answers](https://www.pure.ed.ac.uk/ws/portalfiles/portal/23117001/Libkin_2015_Certain_Answers.pdf) | Giá trị chung trên các thế giới khả dĩ. |
| [Sagas](https://www.cs.princeton.edu/techreports/1987/070.pdf) | Giao dịch bù. |
| [Partial rollback](https://www.postgresql.org/docs/current/sql-savepoint.html), [selective undo](https://cs.union.edu/~fernandc/pub/tamodia06_LNCS.pdf) | Hoàn tác một phần và xử lý phụ thuộc. Nguồn đầu là tài liệu hệ thống. |
| [RETRO](https://pdos.lcs.mit.edu/publications/), [Ultraverse](https://arxiv.org/abs/2211.05327) | Đồ thị phụ thuộc, chạy lại chọn lọc, phân tích phản thực dựa trên thực thi hoặc mã. |
| [CPR](https://cpr-tool.github.io/), [VarFix](https://squareslab.github.io/materials/wong21varfix.pdf) | Khám phá không gian bản vá và input, thực thi chung nhiều biến thể. |

Chưa xác minh công trình tương đương toàn bộ. Các thành phần trên đã có tiền lệ trực tiếp.

## E. Core Methodological Contribution

**Hiện chưa bảo vệ được novelty thuật toán của F4.** Năng lực còn thiếu tôi chọn là **chứng nhận trạng thái ghép dưới bất biến chưa biết**, ngay cả khi nhận dạng phản thực đã hoàn hảo.

### Một cơ chế đề xuất

Giả định bất biến thật là hội các quan hệ tùy ý trên tối đa \(k\) ô. Đầu vào gồm \(x,Y,D,k\), trong đó \(D\) chỉ chứa trạng thái được tin cậy hợp lệ. Mỗi thế giới \(y\) cũng được giả định hợp lệ theo bất biến của thế giới đó.

Cho phép \(S\) khi

\[
\forall y\in Y,\;\forall U,\ |U|\le k:
\quad z(S)_U\in\pi_U(D\cup\{y\}).
\]

**Chứng minh.** Nếu điều kiện đúng, mọi quan hệ cục bộ tương thích bằng chứng đều chấp nhận hình chiếu tương ứng. Nếu sai, chọn chính \(\pi_U(D\cup\{y\})\) làm quan hệ cho phép, thu được bất biến tương thích bác bỏ phương án. Đây là tiêu chuẩn cần và đủ cho an toàn phổ quát trong lớp giả định.

Biên dịch mỗi mẫu chọn ô bị bác thành một mệnh đề cấm, rồi tối ưu MaxSAT. Với \(Y\) liệt kê, chi phí dựng thô \(O(n^k2^k|Y|(|D|+1)k)\), tối ưu tổng quát NP-khó.

Ý tưởng phép nối hình chiếu đã có trong [nghiên cứu mạng ràng buộc của Gottlob](https://www.cs.ox.ac.uk/files/4439/GottlobMinimalCP11.pdf). Điểm cần kiểm tra novelty là lượng hóa đồng thời thế giới phản thực và bất biến tương thích riêng từng thế giới.

**Đã chạy CPU nhỏ.** Với \(D=\{000,111,110,101,011\}\), phép đóng hình chiếu bậc hai nhận cả tám trạng thái, bậc ba chỉ nhận năm. Điều này cho thấy chọn sai \(k\) có thể phá bảo đảm.

**Phép bác bỏ tiếp theo.** Vét cạn hệ 4–6 bit có bất biến ẩn bậc hai, so với oracle biết bất biến, sửa từng ô, khóa đồng ghi và phép nối hình chiếu gộp mọi thế giới. Đo vi phạm và số ô sửa an toàn. Một vi phạm khi giả định đúng bác bỏ triển khai. Nếu không tăng phục hồi so với đối chứng bảo thủ trên các ca có cơ hội phân biệt, giá trị thực nghiệm của cơ chế chưa được chứng minh.