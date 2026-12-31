## A. Hình thức hóa thuật toán

Tôi đã đọc mục 4–5. Đây là bài toán tìm kiếm Bayes tuần tự, có thể biểu diễn bằng POMDP với chính sách xấp xỉ cận thị.

Ký hiệu **[G]** giả định, **[T]** hệ quả toán học, **[H]** heuristic, **[D]** học từ dữ liệu.

| Thành phần | Đặc tả |
|---|---|
| Trạng thái quan sát | **[G]** Truy vấn \(q\), sổ \(S\), lịch sử đọc \(h\), ngân sách \(b\), các bảng xếp hạng hiện có. Bản nháp thiếu lịch sử hoặc tập đoạn đã đọc. |
| Biến ẩn | **[G]** Một vị trí \(L\in P\cup\{\varnothing\}\), thành phần hỗn hợp \(M\). Có thể thêm khả năng đọc \(G\). |
| Quan sát | **[G]** Unknown hoặc mảnh trích, vị trí, kết quả mở rộng nếu có. |
| Prior | **[D]** \(p_m(j)\) khớp theo hạng, \(w_m\) theo tín hiệu đầu vào. **[G]** Mỗi phân phối chuẩn hóa, \(p_\varnothing=\delta_\varnothing\). |
| Belief | **[T]** \(B(m,j)=w_mp_m(j)\), biên \(\pi(j)=\sum_m B(m,j)\). |
| Mô hình quan sát | **[G]** \(P(+\mid j,A)=d\,1_{j\in A}\), không dương giả. \(d\) cần ước lượng **[D]**. |
| Chuyển trạng thái | **[G]** \(L\) bất biến trong một mắt xích, trừ ngân sách, cập nhật lịch sử. Sang mắt xích mới cần kernel chuyển, bản nháp chưa có. |
| Cập nhật | **[T]** Bayes khi hụt như mục 5, nếu mẫu số dương. **[H]** Khởi tạo lại khi đổi truy vấn. |
| Hành động | **[G]** Đọc tập \(A\), mở rộng, dừng. **[H]** Chỉ xét đoạn mới. |
| Hàm chọn | **[T]** \(vd\pi(A)-\lambda c(A)\) là lợi ích ròng tức thời. **[H]** Top-k, so với lợi mở rộng ước lượng. |
| Mục tiêu | **[G]** Tối đa hóa kỳ vọng thành công cuối cùng trừ \(\lambda\) nhân tổng chi phí. Giá trị mắt xích \(v\) là **[H]** nếu chưa suy từ mục tiêu này. |
| Dừng | **[H]** Mọi lợi ròng tức thời không dương hoặc hết ngân sách. |
| Độ phức tạp | **[T]** \(O(Mn)\) thời gian và bộ nhớ cho belief dày, chọn top-k tuyến tính bằng selection. Chưa tính retrieval, mở rộng, LLM. |

Chuẩn tối ưu là Bellman, với \(R_{\rm stop}\) là giá trị kết thúc:

\[
V(s)=\max\{R_{\rm stop}(s),
\max_a[-\lambda c_a+\mathbb E_y V(T(s,a,y))]\}.
\]

Mục 4.1 đúng nếu \(c_D\) cùng đơn vị utility và chẩn đoán chỉ cung cấp thông tin. Chính xác hơn, giá trị thông tin trước phí dương khi không có hành động tối ưu chung gần chắc chắn (tập hành động hữu hạn). Mục 4.2–4.3 đúng dưới giả định đã ghi.

## B. Có cần biến \(M\)?

**Không, trong mô hình đọc hiện tại.** Đặt likelihood \(\ell_j=P(y\mid L=j,a,h)\), độc lập với \(M\) khi biết \(L\). Khi đó

\[
\pi'_j=\sum_m\frac{w_mp_m(j)\ell_j}{Z}
=\frac{\pi_j\ell_j}{\sum_i\pi_i\ell_i}.
\]

Quy nạp theo lịch sử cho cùng phân phối quan sát và quyết định nếu mọi hành động, phần thưởng, chuyển tiếp chỉ phụ thuộc biên. \(M\) hữu ích để xây prior, sau đó có thể bỏ.

**Ngoại lệ:** hai mô hình cùng \(\pi=(1/2,1/2)\), nhưng mở rộng tiết lộ chính xác \(L\) trong mô hình thứ nhất và trả nhiễu độc lập trong mô hình thứ hai. Với một lượt đọc còn lại, giá trị thông tin lần lượt là \(1/2\) và 0. Phí 0,2 khiến quyết định khác nhau. Cần mô hình dự báo kết quả mở rộng.

Bản nháp tương đương **Bayesian search với phát hiện không hoàn hảo** [theo trí nhớ, chưa kiểm nguồn]. Với đoạn mới, \(d\) chung, không mở rộng, thứ tự giữ nguyên vì mọi đoạn chưa đọc cùng được nhân \(1/Z\). Đây chính là xếp hạng hỗn hợp một lần rồi đọc tuần tự. \(w\) thay đổi nhưng không tạo thích nghi thứ tự.

## C. Cập nhật đúng

Công thức chung exact trên thế giới ẩn \(z\):

\[
B'(z)=B(z)P(y\mid z,h,a)/Z.
\]

1. **Bỏ sót phụ thuộc truy vấn.** Với âm, \(\ell_j=1-d(q,A,j,h)1_{j\in A}\). Exact nếu đó là xác suất có điều kiện đúng. Dùng recall trung bình là xấp xỉ.

2. **Dương giả.** Với báo cáo tập \(Y\), đặt \(r_i(z)=a\) nếu \(L=i,G=1\), ngược lại \(f\). Khi độc lập có điều kiện,
\[
\ell_z=\prod_{i\in Y}r_i(z)\prod_{i\in A\setminus Y}(1-r_i(z)).
\]
Nếu chỉ biết có dương, likelihood bằng \(1-\prod_{i\in A}(1-r_i)\). Không được mặc nhiên ghi nhận thành công.

3. **Đọc tương quan.** Giữ joint \(B(L,G)\), hoặc biến ẩn cho từng cấu hình prompt. Với \(k\) lần âm giống nhau, \(f=0,L=j\in A\), likelihood là \(1-g+g(1-a)^k\), khác \((1-ga)^k\). Reader hoàn toàn tất định theo cấu hình thì lần lặp sau có likelihood 1 trên posterior hiện tại, không thêm thông tin.

4. **Đổi nhu cầu.** 
\[
P(L_2=k\mid -)=\sum_jP(L_2=k\mid L_1=j,-)P(L_1=j\mid -).
\]
Nếu \(L_2\) độc lập với quan sát cũ thì giữ prior mới. Không tự động phạt đoạn từng hụt. Reader yếu dùng chung có thể truyền thông tin giữa hai lượt.

5. **Hai mắt xích phụ thuộc.** Giữ joint \(B(L_1,L_2,Q_2,G)\), nhân likelihood rồi lấy biên. Khi mắt xích đầu tiết lộ \(Q_2\), điều kiện hóa thêm trên nội dung đó. Exact thường cần ít nhất \(O(n^2)\) ô cho hai vị trí. Tách hai belief là xấp xỉ nếu còn phụ thuộc.

6. **\(Z=0\).** Posterior không xác định. Báo lỗi mô hình hoặc `None`. Thêm nhiễu là đổi mô hình.

7. **Mâu thuẫn.** Nếu \(Z>0\), Bayes vẫn exact. Nếu hai khẳng định loại trừ nhau đều được coi chắc chắn thì quay về trường hợp 6. Muốn phân xử cần mô hình độ tin cậy nguồn hoặc nhiều bằng chứng.

## D. Greedy

Một mục tiêu, đọc từng đoạn, phát hiện độc lập với xác suất cố định \(d_i\), giá \(c_i>0\), dừng khi trúng, tìm hết nếu hụt, không giới hạn ngân sách. Đổi chỗ hai lượt liên tiếp cho chênh lệch chi phí kỳ vọng

\[
C_{ij}-C_{ji}=c_i\pi_jd_j-c_j\pi_id_i.
\]

Vì vậy xếp giảm theo \(\pi_id_i/c_i\) tối ưu. Với ngân sách đúng \(k\) và giá bằng nhau, top-k cũng tối ưu cho xác suất trúng. Không suy ra tối ưu dừng tùy ý.

**Phản ví dụ tối thiểu** (giá đã nhân \(\lambda\), thưởng thành công 1):

- **(i) Bổ sung nhau, hai đoạn.** Cần cả A và B, mỗi đoạn giá 0,2. Lợi riêng bằng 0, greedy dừng. Đọc cả hai được 0,6.
- **(ii) Cầu nối, hai đoạn.** Ngân sách hai lượt, mỗi lượt giá 0,1. Đọc B ngay có xác suất thành công 0,4, hụt thì lặp vô ích. A chỉ tiết lộ truy vấn giúp B thành công chắc chắn. Greedy chọn B trước, giá trị tối đa 0,3. A→B được 0,8.
- **(iii) Dừng sai ngay cả khi không có bổ sung.** Hai vị trí đồng xác suất, \(d=1\), mỗi lượt giá 0,6. Lợi ròng đầu −0,1. Đọc đến khi trúng có giá trị \(1-1,5(0,6)=0,1\). Một đoạn chỉ đọc một lần không thể tạo phản ví dụ này.

## E. Mã tham chiếu

```python
from fractions import Fraction

def ref(prior, reads, g):
    zero, one = Fraction(0), Fraction(1)
    n = len(prior) - 1
    posterior = [zero] * (n + 1)
    readable = zero
    evidence = zero
    reads = list(reads)
    g = Fraction(g)

    for L, p in enumerate(prior):  # L == n represents absence
        for G in (0, 1):
            mass = Fraction(p) * (g if G else one - g)
            for A, a, f, Y in reads:
                a, f = Fraction(a), Fraction(f)
                for j in A:
                    r = a if G and L == j else f
                    mass *= r if j in Y else one - r
            posterior[L] += mass
            evidence += mass
            if G:
                readable += mass

    if not evidence:
        return None
    return ([p / evidence for p in posterior],
            readable / evidence,
            evidence)
```

## F. Phản chứng và phép thử rẻ nhất

**Phản chứng mạnh nhất:** thứ hạng biên bất biến khi hụt, còn lỗi reader có thể tập trung trên những câu vốn không đọc được. Khi đó thuật toán vừa không cải thiện lịch, vừa đánh giá quá cao lợi ích đọc tiếp. Một baseline xếp hạng tĩnh với quy tắc dừng học trực tiếp có thể thắng.

Phát lại log trên tập giữ riêng theo câu hỏi, không gọi LLM:

1. Khớp prior, \(d\), và mô hình có \(G\) trên train.
2. So RRF, hỗn hợp tĩnh, bản nháp, mô hình \(G\), và baseline dự báo trực tiếp xác suất thành công tiếp theo.
3. Giữ cùng kích thước lô. Dùng đầu ra thực để mô phỏng quan sát, vàng chỉ để chấm. Đo token tại cùng tỷ lệ tìm đúng, dương giả, hiệu chuẩn xác suất trúng sau \(k\) lần hụt.
4. Bootstrap ghép cặp theo câu. Nếu cận trên 95% của mức tiết kiệm dưới 20% so với baseline tốt nhất, bỏ theo ngưỡng bản nháp.

Log từng chunk chỉ cho replay exact khi truy vấn và cấu hình đọc khớp log. Không suy ra hiệu ứng ghép chunk hoặc truy vấn mới chưa chạy. Đoạn vàng cũng chưa bảo đảm trích dẫn đúng.

**Kết luận:** ưu tiên kiểm chứng mô hình reader và giá trị dừng. Chưa có lý do toán học để đầu tư cập nhật \(w_m\) trực tuyến trong mô hình hiện tại.

Các suy dẫn và phản ví dụ trên do tôi tự tính. Tôi chưa chạy mã, chưa kiểm nguồn ngoài hay dữ liệu log.