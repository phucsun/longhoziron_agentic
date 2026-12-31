# Ước lượng lợi ích biên trước khi đọc chunk

**Kết luận:** Giữ PARSER làm môi trường thí nghiệm. E2 cho thấy lịch sử có tín hiệu dự đoán trùng lặp khá mạnh sau BM25, nhưng tín hiệu dự đoán **bằng chứng vàng mới** yếu hơn nhiều. Chưa đủ cơ sở chọn hướng D làm đóng góp chính. Tôi sẽ ưu tiên kiểm định khả năng dự đoán phần giá trị còn lại sau truy hồi đơn giản.

## 1. Phản biện công thức

Công thức nháp thiếu biến ứng viên \(c_i\), đối chứng khi bỏ qua nó, và giá trị của những hành động tiếp theo.

Có năm vấn đề.

- **Bổ sung lẫn nhau.** Nếu cần cả A và B để trả lời, \(U(A)=U(B)=0,\ U(A,B)=1\). Lợi ích biên của B tăng sau A, vi phạm tính dưới môđun.
- **Bridge.** A chỉ cung cấp tên thực thể để sinh truy vấn tìm B. Đánh giá bằng khả năng trả lời ngay sẽ bỏ A.
- **Ngân sách rời rạc.** Với ngân sách 10, hai lựa chọn (giá trị, chi phí) là (6,4), (13,10). Tham lam theo tỉ số chọn phương án đầu và mất 7 đơn vị giá trị.
- **Cache.** Đọc lạnh có thể tạo lợi ích cho nhiều truy vấn sau. Đọc nóng rẻ nhưng vẫn tốn sinh, truyền và xử lý bằng chứng. Chi phí phụ thuộc lịch sử và thứ tự.
- **Chất lượng truy vấn.** Mọi chunk đều có điểm thấp có thể do hỏi sai. Viết lại truy vấn cũng là một hành động cạnh tranh ngân sách.

**Đề xuất lý thuyết.** Đặt \(x=(q_0,q_t,s_t,E_t,H_t,K_t,B_t)\), với \(K_t\) là trạng thái cache. Đánh giá hành động đọc bằng

\[
Q(x,i)=\mathbb E_{o,C|x,i}
[V(T(x,i,o),B_t-C)].
\]

Lợi ích biên là \(Q(x,i)-V_{\neg i}(x)\), trong đó đối chứng được chọn hành động tốt nhất khác ở bước hiện tại, kể cả dừng hoặc hỏi lại. \(V\) tối ưu xác suất trả lời đúng dưới ngân sách. Không thể nhận dạng đầy đủ đại lượng này từ E2 phát lại. Mục 5 đưa ra xấp xỉ kiểm nghiệm được.

## 2. SCOUT

**Mức đọc:** toàn bộ bản địa phương arXiv:2605.04496v1, 25 trang, gồm phụ lục A–F. Bản PDF ghi ICML 2026, xác nhận độc lập venue chưa xác minh.

**Dữ kiện.** SCOUT giải bài toán hiểu tài liệu hàng triệu token khi bằng chứng cần thiết thưa. Mục 2.1–2.3 và Thuật toán 1–2 mô hình hóa việc tìm thông tin dưới quan sát từng phần.

- Tài liệu là file thô. `Glob/Scan/Grep` định vị bằng cấu trúc, từ khóa, regex và đoạn khớp. `Read` mở cửa sổ theo địa chỉ.
- Chính sách chọn hành động theo câu hỏi, lịch sử thao tác \(H_t\), tri thức đã xác lập \(E_t\). `Update` lưu phát biểu kèm vị trí nguồn. `View` xem lại. `Evaluate` gọi cùng backbone trên \((q,E_t)\) để xác định thiếu gì.
- Đáp án cuối chỉ dùng \((q,E_T)\). Dừng khi chẩn đoán đủ hoặc hết bước.
- Có khả năng tránh trùng qua lịch sử và tìm bridge qua chẩn đoán. Không thấy bộ ước lượng xác suất trích mới từng vùng, tính chi phí cache hay hoạch định giá trị tương lai tường minh. Phụ lục B.1 dùng thưởng đúng cuối kỳ, không phạt từng bước.

**Huấn luyện.** Bảng 1 dùng Claude-Sonnet-4.5 cho các agent. Phụ lục D.3 huấn luyện Qwen bằng SFT trên 1.200 trajectory Claude đúng, lọc hành vi, chọn ngắn nhất và khử trùng, hoặc DAPO với tám rollout, lọc nhóm có tỷ lệ thành công 25–75%.

| Bảng 1 | SCOUT | Gemini-3-Pro |
|---|---:|---:|
| LooGLE-v2 | 78,7% / 29,7K | 68,5% / 273,9K |
| ∞Bench | 85,6% / 21,4K | 83,9% / 259,1K |

D.1 cộng token mọi lượt. Bảng 12 ghi độ trễ 153,9 so với 57,2 giây. Bỏ \(E_t\) giảm 7,7 và 10,1 điểm (Bảng 2, 10). SCOUT thua Gemini ở Text ∞Bench, 63,9 so với 71,1%. Tác giả thừa nhận phải khám phá lại cho từng câu hỏi.

**Phản biện riêng.**

- Phương trình 5 là đích lý tưởng, chưa chứng minh hội tụ. Neo nguồn không bảo đảm phát biểu suy diễn đúng.
- Bảng 3 cho thấy DAPO thấp hơn SFT ở cả bốn cặp, trái hàm ý DAPO khuếch đại kết quả trong §3.5.
- D.3 suy ra khoảng 80M và 72M token SFT từ số mẫu × độ dài × hai epoch, chưa giải thích khớp mức 60M công bố.
- Bảng 11 thiếu BM25 thích nghi đơn giản. Phụ lục C chỉ lấy 500/1.000 mẫu, loại một số nhiệm vụ. D.2 cắt giữa đầu vào mô hình nguyên khối. Chưa cô lập được đóng góp của chính sách chọn vùng.

## 3. Năm tiền lệ gần

Mức đọc dưới đây là chọn lọc, không phải toàn văn.

| Phương pháp, mức đọc | Thông tin trước khi gọi reader | Khoảng trống |
|---|---|---|
| [MMR, SIGIR 1998](https://sigir.org/wp-content/uploads/2017/06/p209.pdf), công thức | Liên quan truy vấn và tương tự tối đa với mục đã chọn | Trùng văn bản chưa chắc trùng phản hồi |
| [Lin & Bilmes, ACL 2011](https://aclanthology.org/P11-1052/), mục tiêu | Độ phủ bão hòa, đa dạng, ngân sách độ dài | Giả định lợi ích giảm dần khó bao quát bridge |
| [BeamDR, NAACL 2021](https://aclanthology.org/2021.naacl-main.368/), abstract và phương pháp chọn lọc | Chuỗi bằng chứng trước, embedding, nhiều đường tìm | Thiếu lịch sử reader im lặng và cache |
| [IRCoT, ACL 2023](https://aclanthology.org/2023.acl-long.557/), abstract | Bước suy luận vừa sinh dẫn truy hồi tiếp | Chưa định giá gọi lại từng chunk |
| [Beam Retrieval, NAACL 2024](https://aclanthology.org/2024.naacl-long.96.pdf), abstract và kiến trúc | Encoder chấm ứng viên cùng câu hỏi và đường đã chọn | Phải mã hóa nhiều tổ hợp, thiếu giá đọc thực tế |

**Suy luận:** kết hợp trạng thái và độ mới đã có tiền lệ sâu. Khoảng trống đáng thử là dự báo hành vi của chính reader dưới chi phí phụ thuộc lịch sử.

## 4. Phân tích độc lập E2

**Dữ kiện:** cố định dòng 1–133, 508 truy vấn, 1.948 lượt gọi A. Dựng lại chunk từ context gốc, BM25 như P7. Trùng theo `cost.py` bằng quan hệ chứa nhau sau chuẩn hóa cùng chunk. Vàng mới là đoạn `gp` khớp `found` theo `paras`, chưa đến lead ở truy vấn trước.

Có 723 trích `raw`, 345 lặp, 576 trích qua `found`. Trong 419 lượt `found` chạm vàng, 233 mang đoạn vàng mới.

**Chỉ xét đồng hạng nhất BM25, từ truy vấn thứ hai:**

| Số lần trước có trích raw | Lượt | Có trích | Trùng | Vàng mới |
|---|---:|---:|---:|---:|
| 0 | 57 | 31 | 0 | 22 |
| 1 | 99 | 79 | 45 | 30 |
| ≥2 | 219 | 182 | 156 | 19 |

Trong nhóm luôn `Unknown`, sau một lần im lặng vẫn có 18/29 lượt mang vàng mới, sau ≥2 lần còn 4/28. Với chunk từng trích, Jaccard truy vấn hiện tại với truy vấn từng thành công ≥0,5 dự báo lặp 132/169, dưới ngưỡng là 69/149.

Kiểm tra ngoài mẫu năm fold theo dòng câu hỏi, bảng xác suất làm trơn phân cấp, đầu vào gốc gồm hạng, khoảng điểm BM25 và cờ lượt đầu. Log-loss thấp hơn tốt hơn.

| Đích | Gốc | + số lần trích | + số lần im | + Jaccard |
|---|---:|---:|---:|---:|
| Lặp | .346 | .256 | .250 | .241 |
| Vàng mới | .268 | .261 | .258 | .263 |
| Chạm vàng | .367 | .370 | .370 | .375 |

**Suy luận:** lịch sử dự báo lặp tốt hơn giá trị. Không nên loại cứng chunk từng im lặng. Chưa có CI, chưa kiểm soát đầy đủ độ khó và số vòng. Các truy vấn cùng lượt lead có thể chưa thấy phản hồi của nhau.

## 5. Một thuật toán đề xuất

**Giả thuyết:** học xác suất vàng mới \(p_i\) và xác suất mở bridge \(b_i\), dùng hai đầu logistic với BM25, lịch sử, độ mới truy vấn, thực thể còn thiếu và độ phủ bằng chứng. Nhãn bridge yếu là trích đưa vào thực thể mới được truy vấn tiếp và dẫn tới vàng mới.

\[
S_i=p_i+\gamma b_i-\lambda(B_t)\widehat C_i,
\qquad
\widehat C_i=C_{\rm prefill}(K_i)+C_{\rm decode}+C_{\rm lead}.
\]

```text
Khi còn ngân sách:
  Chấm lại các chunk đủ ngân sách
  Nếu max S > 0, đọc chunk tốt nhất
  Nếu không và còn thiếu bằng chứng, mở rộng truy vấn một lần
  Nếu vẫn không có ứng viên, dừng
  Cập nhật E, lịch sử, cache và ngân sách
```

Tăng λ khi ngân sách giảm. Với đặc trưng đã lập chỉ mục, mỗi quyết định \(O(nd)\), bộ nhớ lịch sử tóm tắt \(O(nd)\).

Kế thừa truy hồi đa bước và độ mới. Phần có thể mới là dự báo kết quả reader trước gọi kết hợp giá nóng/lạnh và bridge. Hỏng khi nhãn bridge gán sai công, thay reader hoặc bỏ bằng chứng khiến truy vấn đổi hướng.

**Bác bỏ rẻ nhất:** phát lại ngoài mẫu, chỉ cập nhật lịch sử từ chunk đã chọn. So với BM25 mở rộng bằng thực thể mới, bỏ truy vấn–chunk trùng, tăng k khi thiếu. Nếu không tăng phủ vàng mới cùng chi phí, bỏ mô hình học. Tôi đánh giá đối thủ này hoàn toàn có thể thắng.

## 6. P7 — giữ nguyên tiêu chí khóa

- Giữ 25%/98%, 50%/<95% kèm im lặng ≥70%, dưới 30 lượt vàng chưa kết luận. So bằng số chưa làm tròn.
- `rk/n<f` thực đọc \(\lceil fn\rceil\). Báo tỷ lệ thực, xử lý hòa điểm. `gate2.py` dùng từ truy vấn khác P7 và distractor ngẫu nhiên, không so trực tiếp.
- Bootstrap hiện chỉ lấy câu có trích vàng. Khai báo thêm bootstrap toàn bộ câu, số câu không chạm vàng, recall đoạn vàng duy nhất, lần đầu và đủ mọi hop.
- Tách im lặng, lỗi parse, trích thiếu và trích lặp. Kiểm tay ánh xạ đoạn. Báo số câu hoàn tất trước giới hạn giờ.
- Khai báo trước chi phí đọc lạnh, nóng, số chunk phân biệt và phân tầng theo vòng. `cost.py` chỉ ước lượng cache, chưa đo KV thực.

**Giới hạn quyết định:** P7 đo khả năng giữ lượt trích trên quỹ đạo cố định. Ngay cả khi đạt ngưỡng, chưa chứng minh giữ độ chính xác cuối hay giảm thời gian tương ứng. Cần kiểm chứng tương tác thật trước khi tuyên bố đóng góp.