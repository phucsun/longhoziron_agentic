# Phản biện độc lập D2’ — REVISE

**Đáng chạy pilot rẻ: Có, với điều kiện vượt qua phép thử loại sớm.**  
**Đủ làm paper ở thiết kế hiện tại: Chưa.**

Phát hiện quan trọng nhất là **CoEvolve**, một tiền lệ gần hơn đáng kể so với danh sách đã cung cấp. Tôi sẽ loại bỏ tuyên bố “lần đầu nối causal step attribution với skill transfer”.

## 1. Tiền lệ và khoảng trống nghiên cứu

Mức đọc “toàn văn” dưới đây nghĩa là đã kiểm tra các đoạn liên quan trong bản toàn văn, không hàm ý đã đọc hết mọi phụ lục.

| Công trình | Kết quả liên quan | Mức đọc |
|---|---|---|
| [CoEvolve — 2610.33539](https://arxiv.org/html/2610.33539v1) | Giữ prefix, loại một executor, chạy lại phần còn lại, xác định pivot segment nhạy với outcome, dùng tín hiệu này cập nhật skill và memory. Đánh giá ALFWorld/WebShop, tách task huấn luyện và đánh giá. **Tiền lệ gần nhất.** | Toàn văn |
| [SkillSandbox — 2610.10088](https://arxiv.org/html/2610.10088v1) | §5.1 xác nhận replay source năm lần, đối chiếu tác dụng từng skill trên held-out bằng chạy ghép cặp. Trên ALFWorld, khả năng phân biệt skill có ích/có hại rất thấp, thư viện được giữ lại dưới No Skill. | Toàn văn |
| [Self-Evolving Agents Can Repair Failures — 2610.22984](https://arxiv.org/html/2610.22984v1) | Figure 4 xác nhận kinh nghiệm kiểm chứng thủ công cải thiện recovery cả năm cấu hình nhưng held-out không vượt baseline ở 4/5. | Toàn văn |
| [Credit Without Ground Truth — 2608.19760](https://arxiv.org/html/2608.19760) | Xác nhận Spearman 0,330, Pearson 0,736 và 3/172 contrast loại zero. Con số cuối dùng khoảng đồng thời năm nhánh trong từng turn, không thể áp thẳng cho hai nhánh D2’. | Toàn văn |
| [Causal Agent Replay](https://arxiv.org/abs/2606.08275), [PCCC-RL](https://arxiv.org/abs/2606.05263) | Đã có can thiệp và chạy lại để quy trách nhiệm, kể cả so sánh hai action cùng prefix dưới policy cố định. | Abstract |
| [AttriMem](https://arxiv.org/abs/2607.21106) | Credit assignment mức nội dung trung gian cho quá trình xây dựng memory. | Abstract |

Bài gốc đúng theo mô tả là [SkillForge — EMNLP Main](https://aclanthology.org/2026.emnlp-main.1954.pdf) (toàn văn, kiểm tra ví dụ divergence).

**Khoảng trống còn lại:** Tôi chưa tìm thấy công trình trực tiếp đo quan hệ định lượng giữa *độ lớn causal contrast của một action* và *lợi ích held-out của từng lesson sinh từ action đó*, với replay độc lập và đối chứng ghép cặp. CoEvolve can thiệp executor và cập nhật nhiều thành phần cùng lúc. Đây là khoảng trống hẹp, chưa thể khẳng định độc quyền.

## 2. Chấm điểm

Thang 1–5, điểm cao là tốt cho bảy tiêu chí đầu. Ba tiêu chí cuối điểm cao nghĩa là chi phí/rủi ro cao.

| Tiêu chí | Điểm | Nhận định |
|---|---:|---|
| Originality | 3 | Còn mới ở estimand cụ thể |
| Significance | 4 | Có thể định hướng phân bổ ngân sách replay |
| Technical depth | 3 | Khó chủ yếu ở nhận dạng và thống kê |
| Soundness | 2 | Chưa tách được các nguyên nhân kết quả âm |
| Generalizability | 2 | Một môi trường, một policy |
| Feasibility | 3 | Pilot khả thi |
| Reproducibility | 4 | Có thể công bố prefix, seed và replay bank |
| Compute cost | 4 | Rollout lồng nhau |
| Incremental risk | 4 | Gần CoEvolve và SkillSandbox |
| Concurrent risk | 5 | Nhiều hướng giao nhau đã xuất hiện |

## 3. Lỗi thiết kế có thể đảo kết luận

1. **Đơn vị lựa chọn chưa rõ.** Hai trajectory có cùng prefix chỉ có một điểm phân kỳ đầu tiên. Muốn chọn H/R/L phải xây dựng nhiều cặp trajectory ứng viên trong cùng task nguồn. Báo cáo tỷ lệ task đủ ứng viên và tránh nhầm khác biệt độ khó task với hiệu ứng attribution.

2. **Winner’s curse và ranking nhiễu.** Bank B phải xác nhận trực tiếp \(E[\Delta_B(H)-\Delta_B(R)]>0\). Nếu không tách được hai nhóm, kết quả âm của transfer không có giá trị chẩn đoán attribution.

3. **Thiếu điều kiện áp dụng.** Điểm quyết định rất quan trọng nhưng hiếm tái diễn có thể tạo lesson vô dụng trung bình. Tách held-out cùng loại tình huống và held-out toàn cục, xác định tính áp dụng trước khi quan sát outcome.

4. **Sai đơn vị suy luận.** Nhiều lesson cùng nguồn và nhiều lesson dùng chung test task tạo phụ thuộc chéo. Bootstrap hai chiều theo source task và target task. Các lần sinh là mẫu lồng nhau. Bổ sung baseline rỗng thực sự bên cạnh Null.

5. **Ngưỡng bác bỏ sai diễn giải.** Cận trên 90% dưới +5pp chỉ loại hiệu ứng thực dụng ≥5pp, vẫn tương thích H1 dương. Không thể kết luận “attribution không phải nút cổ chai”. Cần kiểm tra thêm lesson có chuyển tải đúng quyết định và agent có thực hiện được hay không.

## 4. Chi phí và phép thử giết hướng

Ước lượng 1.920–3.840 episode chỉ bao gồm H/R. Thêm L, Null và baseline rỗng thành khoảng 4.800–9.600 nếu chạy cân bằng, chưa tính replay và nhiều lần sinh. Với 24 nguồn × 8 ứng viên × 2 nhánh × 8 continuation × 2 bank, riêng replay thêm **6.144 continuation**.

RTX 5060 Ti 16GB phù hợp pilot model 4B–8B lượng tử hóa. Chưa có benchmark throughput hay dữ liệu phương sai để xác nhận thời gian chạy và power mô phỏng đã nêu.

**Phép thử rẻ nhất trước replay:** Lấy 20–30 task nguồn, kiểm tra số divergence đủ ghép cặp. Chọn thủ công 10–12 quyết định có nguyên nhân rõ và khả năng tái diễn cao, sinh lesson bằng pipeline dự kiến. So với lesson ngẫu nhiên và baseline rỗng trên khoảng 5–8 task tương tự mỗi nguồn. Kiểm tra mù cả tính đúng, khả năng áp dụng và thay đổi hành động.

Nếu ngay cả lựa chọn thủ công thuận lợi cũng không tạo lesson khác biệt hoặc agent không thay đổi hành vi, **dừng pipeline này trước replay**. Đây là phép sàng lọc khả thi, chưa đủ bác bỏ giả thuyết khoa học.

**Kết luận:** Chỉ nâng lên INVESTIGATE khi chứng minh được lesson có thể tác động hành vi và replay độc lập phân biệt H/R. Nếu thiếu một trong hai, tôi khuyến nghị REJECT với ngân sách hiện có.