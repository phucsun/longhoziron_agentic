# #0059 · 31/12/2026 · Log factual thiếu: tham số chặt và phép nhúng bất đồng bộ đã kiểm

Chỉ offline. Không dùng API trả phí, không chạm cluster, kernel, ledger, EXEC-27, runtime hay protocol đã khóa. Không commit.

- Lý thuyết: [THEORY59.md](../research/round_04/codex_recovery/async59/THEORY59.md), kế thừa [THEORY58.md](../research/round_04/codex_recovery/async58/THEORY58.md).
- Mã: `research/round_04/codex_recovery/async59/`, gồm `hid59.py`, `hsingle59.py`, `embed59.py` và `oracle59c.py` (oracle do Codex viết).

**Codex:** lượt 1 của #0058 được chạy lại thành công (giải độc lập); lượt 2 phản biện; lượt 3 viết oracle độc lập; lượt 4 kiểm lại phần thay đổi: xác nhận gadget, lập luận XOR và memo oracle đúng; chỉ ra biến đệm bị ghi lặp, thiếu ca literal lặp, F = {id} chỉ khó ở mức CC, k_c phải ghi là cận trên và thiếu nguồn monotone 3SAT. Đã sửa cả năm điểm và chạy lại.

## 1. Current method and remaining limitations

#0058 đưa ra Định lý D (log đầy đủ: M hoặc L dễ giải) và Định lý H/S (log thiếu: coNP-khó; liệt kê 2^k). Còn ba hạn chế:
- tham số k thô;
- H chỉ mới kiểm ở mức choice circuit;
- chưa có điều kiện cần cho L1.

## 2. Root-cause analysis

- **k thô** vì nó đếm cả nút ẩn chỉ là hàm của cha (không có lựa chọn) và cả giá trị mà quan sát phía sau đã loại.
- **H chưa nhúng được** vì gadget CC chọn "giữa nhiều cha", trong khi SPEC chỉ cho chọn giữa các phiên bản của *một* biến, và mỗi biến có một writer.

## 3. Proposed architectural improvement

- **Định lý S′:** chỉ liệt kê Z, tức các nút ẩn bị ràng buộc *có lựa chọn* sau AC.
- **Điều kiện chữ nhật** (Codex) là điều kiện cần và đủ cho L1.
- **Phép nhúng mới theo đúng SPEC:** lần đọc mơ hồ quanh slot ghi của latch u thấy {0, y_u}. Từ đó clause được mã hóa bằng OR/AND (họ M) hoặc chuỗi XOR (họ L).

## 4. Why the improvement should work

- Nút không có lựa chọn không tạo ra ràng buộc lên lựa chọn, nên khi cố định Z thì tích vẫn giữ.
- AC an toàn vì quan hệ "có ít nhất một phương án" chứa nghiệm thật. Codex lượt 2 đã kiểm lập luận này và chưa thấy lỗ hổng.

## 5. Mathematical formulation and algorithm

Phát biểu đầy đủ ở THEORY59, gồm mục 1–4 và 7.

```text
IDENTIFY_INCOMPLETE′(C, C′, obs):
  F ← AC(lan truyền tiến ∩ obs);  if ∃ F(h)=∅: return INCONSISTENT
  Hc ← tổ tiên ẩn của O;  Z ← {h ∈ Hc : |F(h)|>1, h có lựa chọn trên ∏F}
  for σ ∈ ∏_{h∈Z} F(h):
     tính Hc\Z theo thứ tự tô-pô;  cắt phương án trên O∪Hc
     out ∪= CC_SOLVE(C′ cắt)        # Karr nếu F⊆L; lo/hi nếu F⊆M; ve57 hoặc treewidth nếu khác
  return out
```

Kết quả:
- **S′:** O(2^{k_c}·(AC + T_CC)).
- **E:** dưới ETH, không có 2^{o(k_c)}·poly, ngay cả khi F ⊆ M hoặc F ⊆ L.
- **H siết:**
  - Mức CC, F = {id}: VERIFY một latch coNP-đầy đủ, chỉ cần một bit thoát (monotone 3SAT, Gold 1978; Garey–Johnson LO2).
  - Bất đồng bộ theo SPEC: coNP-đầy đủ với {copy, OR, AND} và với {copy, NOT, XOR}.
- **Bảng lớp độ phức tạp** (THEORY59 mục 4):
  - HAS-WORLD: NP-đầy đủ khi log thiếu.
  - "Nhất quán và duy nhất": DP-đầy đủ với bộ cổng đầy đủ chức năng (Codex). Với F = {id} chưa kiểm.

## 6. Experimental evidence

Kiểm đúng đắn, không phải xác nhận có protocol khóa trước:

| Phép thử | Quy mô | Sai |
|---|---|---|
| S′ và S′+AC so với vét cạn (log mâu thuẫn 10%, so toàn tập) | 280.712 instance / 1.826.718 nút; chạy lại so toàn tập 1.106.610 nút | 0 |
| Tổng k: #0058 → k_c → k_c+AC | 143.428 → 94.661 → 52.140 (36%) | — |
| H một thoát, F = {id}, CC | 12.000 instance, 1.221 UNSAT | 0 |
| G-M bất đồng bộ, oracle Codex | 600 instance, 100 UNSAT | 0 |
| G-L bất đồng bộ, oracle Codex | 600 instance, 100 UNSAT | 0 |
| Chạy lại G-M/G-L sau lượt 4 (đệm riêng, literal lặp) | 600 + 600 instance, 85 UNSAT mỗi bên | 0 |

**Giới hạn:** oracle bùng nổ theo số clause, nên chỉ kiểm được công thức nhỏ.

## 7. Comparison with previous versions

- Tham số k_c+AC nhỏ hơn k của #0058 khoảng 2,75 lần trên bộ sinh. Số nhánh liệt kê giảm khoảng 40%.
- H chuyển từ "đã kiểm trên CC" sang "đã kiểm trong ngữ nghĩa bất đồng bộ theo SPEC, bằng oracle độc lập".
- L1 có điều kiện cần và đủ.

## 8. What has been retained, modified and removed

- **Giữ:** D, S (là trường hợp riêng của S′), ve57.
- **Sửa:**
  - "F ⊆ M ∪ L" sửa thành "F ⊆ M hoặc F ⊆ L" (Codex chỉ ra phản ví dụ {AND, XOR}).
  - H rút về một bit thoát.
- **Bỏ:** tuyên bố "F = {id} khó trong mô hình bất đồng bộ". Khẳng định này chỉ đúng dưới ngữ nghĩa nhiều writer.

## 9. Remaining scientific challenges

1. Phần dương vẫn là cutset conditioning chuyên biệt hóa (Codex lượt 2). Cần một cơ chế mà separator chuẩn không có.
2. θ chưa biết.
3. Câu hỏi cấp hành động (COMMON-SAFE) có dễ hơn câu hỏi cấp trạng thái khi log thiếu không?
4. Chọn đọc log nào để giảm k_c, tức chính sách quan sát.
5. k_c trên workload thật.

## 10. Next concrete method-development iteration (#0060)

Hướng chọn: **nhận dạng cấp hành động và chính sách quan sát khi log thiếu.**
- Câu hỏi khoa học: khi trạng thái không nhận dạng được (k_c lớn), có thể chứng nhận một hành động phục hồi an toàn chung mà không cần liệt kê Z không?
- Giả thuyết cụ thể:
  - Nếu vị từ an toàn đơn điệu theo các latch phản thực và F ⊆ M, thì COMMON-SAFE chỉ cần kiểm thế giới cực trị. Nhưng thế giới cực trị khi log thiếu lại là bài toán NP (HAS-WORLD), nên cần kiểm hay bác giả thuyết này.
  - Chọn tập đọc log tối thiểu để biến hành động thành nhận dạng được: có thuộc dạng test cover hay hitting set, và có xấp xỉ được không?
- Song song: Track C, đọc cấu trúc k8s (env, ConfigMap, ResourceQuota, scheduler) để ước lượng k_c trong thực tế, chỉ đọc tài liệu và trace có sẵn.

## Core Methodological Contribution

- **Học được:**
  - Ranh giới dễ/khó của recovery phản thực bất đồng bộ là *log đầy đủ hay thiếu*, không phải họ hàm. Điều này đúng ngay trong ngữ nghĩa thật, kể cả với XOR-only.
  - Tham số đúng là số nút ẩn bị ràng buộc có lựa chọn (k_c). Cận trên 2^{k_c} khớp với cận dưới ETH **tới hằng số trong số mũ**, tức 2^{Θ(k_c)}. ETH không chứng minh cơ số 2 tối ưu (đính chính ở #0062).
- **Hạn chế kiến trúc nhắm tới:** bộ giải #0057 giả định log đầy đủ.
- **Cơ chế:** bộ giải hai tầng S′ (cấu trúc ẩn × clone).
- **Khác công trình gần nhất:**
  - Cutset conditioning và backdoor (Dechter; Williams–Gomes–Selman) là khuôn chung.
  - Karr / Müller-Olm–Seidl cho lõi affine; Müller-Olm–Rüthing 2001 và CQA cho độ khó.
  - Phần riêng: tham số k_c gắn với ngữ nghĩa đọc bất đồng bộ, cận ETH khớp, và phép nhúng bất đồng bộ đã kiểm.
- **Tự đánh giá:** giới hạn (B) đã chặt hơn và có kiểm bằng máy trong ngữ nghĩa thật. Phần thuật toán chưa bảo vệ được ở mức A*, vì đây là chuyên biệt hóa của kỹ thuật đã biết.

## Strategic review

- Track A và phần giới hạn của Track B đã đạt mức có thể viết.
- Rủi ro lớn nhất vẫn là thiếu một cơ chế thuật toán mới. #0060 chuyển sang câu hỏi cấp hành động: đây là chỗ bài toán recovery khác bài toán suy luận trạng thái thuần, và là chỗ có khả năng nhất cho một đóng góp riêng.
