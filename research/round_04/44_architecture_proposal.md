# Tài liệu 44 · Đề xuất cấp kiến trúc: đọc song song bằng quan hệ để ngỏ

> **Đã thay bằng [tài liệu 45](45_open_relations.md).** Giữ lại làm lịch sử. Dự đoán "CoA phụ thuộc thứ tự" trong bản này đã bị bác.

*26/12/2026. Hai bên thiết kế độc lập trước (Codex lượt 61), rồi gộp. Bản này là đề xuất, chưa phải kết quả. Số đo nằm ở mục 5.*

## 1. Kết luận ngắn
<!--KETLUAN-->

## 2. Phương pháp gốc
**Chain-of-Agents** (CoA, [NeurIPS 2024](https://arxiv.org/abs/2406.02818)). **Đối thủ cùng loại:** [LLM×MapReduce](https://aclanthology.org/2025.acl-long.1341) (ACL 2025, main, có mã).

Ý gốc của CoA: chia văn bản dài thành đoạn, mỗi worker đọc một đoạn rồi chuyền bản tóm tắt cho worker sau, để suy luận nối qua các đoạn.

```text
CoA (gốc)            c1 ─► W1 ─tóm tắt─► W2 ◄─ c2 ─tóm tắt─► W3 ◄─ c3 ─► Manager ─► đáp án
LLM×MapReduce        c1 ─► W1 ┐
(gốc)                c2 ─► W2 ┼─ {trích, lý lẽ, đáp án, điểm}; "NO INFORMATION" thì bỏ ─► Reduce ─► đáp án
                     c3 ─► W3 ┘
Đề xuất              câu hỏi ─► kế hoạch: r1(a,x) ∧ r2(x,y) ∧ r3(y,?)
                     c1 ─► W1 ┐  mỗi worker trả MỌI bộ (chủ thể, giá trị, nguồn)
                     c2 ─► W2 ┼─ khớp r1, r2 hay r3, biến để ngỏ ─► bảng T1,T2,T3 ─► phép nối ─► đáp án
                     c3 ─► W3 ┘                                         │
                              ▲────── đọc có gắn biến, chỉ khi cần ─────┘
```

## 3. Hạn chế do kiến trúc
Bài CoA (mục 3.1) viết: nếu các worker độc lập thì *"it is impossible to answer hop two while the answer of hop one is held by another worker"*. Vì vậy họ chọn đọc nối tiếp.

Câu đó ngầm giả định **thứ worker gửi đi là đáp án**. Từ giả định này sinh ra hai hệ quả:

- **Đọc nối tiếp** thì phải nén trước khi biết cái gì quan trọng.
- **Đọc độc lập** thì worker thấy dữ kiện chặng sau nhưng không nhận ra nó liên quan, nên trả "không có thông tin".

**Mệnh đề 1 (chặn dưới, không phụ thuộc model).** Có `m` dữ kiện cùng quan hệ `r2(x_i, y_i)` tới trước dữ kiện `r1(a, x_j)`. Mọi hệ đọc một lượt, chỉ chuyền bộ nhớ, và trả lời đúng với xác suất ≥ 2/3 với mọi `j` phải chuyền Ω(m) bit.
*Lý do:* đây là bài INDEX một chiều. Người thứ nhất giữ `m` bit `y_i ∈ {0,1}`, người thứ hai giữ chỉ số `j`. Model mạnh tới đâu cũng không thoát.
*Phạm vi:* chỉ nói về bộ nhớ khi dữ kiện tới ngược thứ tự và có cạnh tranh. Nếu `m` nhỏ, giữ hết là đủ, hạn chế này không cắn.

**Mệnh đề 2 (cách thoát).** Đặt `E(c)` là tập bộ `(quan hệ, chủ thể, giá trị, nguồn)` có trong đoạn `c`. Trạng thái `T(D) = ⋃ E(c)` có tính giao hoán và kết hợp. Suy ra: kết quả không phụ thuộc thứ tự đọc, các worker chạy song song, và nếu trích đủ thì phép nối trên `T` ra đúng đáp án dù mỗi chặng nằm ở một worker khác nhau.
Nói cách khác, điều CoA gọi là "không thể" sẽ làm được khi đổi *kiểu* thông điệp, không cần đổi model.

## 4. Thuật toán
Giá phải trả là số bộ `n_j` của quan hệ `r_j` có thể lớn ("sinh ra ở" có ở khắp nơi). Đây là chỗ cần một quyết định thật sự: **để ngỏ** (đọc một lần, lưu `n_j` bộ) hay **gắn biến** (chờ biết `x` rồi đọc lại `ρ_j` đoạn). Ý này trùng với đề xuất độc lập của Codex: giá trị của việc nhớ phụ thuộc vào việc có tìm lại được không.

```text
min_{S ⊆ {1..k}}  Σ_{j∈S} n̂_j·w  +  Σ_{j∉S} ρ̂_j·c_đọc      với  Σ_{j∈S} n̂_j ≤ B
```

`w` là token cho một bộ, `c_đọc` là token đọc một đoạn, `B` là ngân sách lưu, `n̂_j` ước lượng dần từ các đoạn đã đọc.

```text
ĐỌC-NỐI(q, D, B):
  r1..rk ← kế hoạch(q)                         # nguyên tử có biến, hằng lấy từ câu hỏi
  S ← mọi quan hệ;  T ← ∅
  với từng lô đoạn (song song):
      T ← T ∪ {(j,u,v,nguồn,p) : j ∈ S}
      cập nhật n̂; nếu Σ n̂_j·w vượt B: giải bài chọn S, bỏ bảng j ∉ S
  lặp:
      A ← phép nối trên T; điểm(phép gán) = Π p(bộ) · khớp_thực_thể
      nếu có phép gán đủ mọi quan hệ: trả đáp án có tổng điểm lớn nhất
      j ← quan hệ đầu tiên đã biết chủ thể mà không có bộ nào khớp
      đọc có gắn biến cho r_j(x̂, ?), thêm vào T; hết đoạn thì báo thiếu r_j
```

- **Đủ bằng chứng** = tồn tại phép nối đầy đủ. **Thiếu gì** = quan hệ rỗng. **Mâu thuẫn** = hai phép nối khác đáp án. Ba cơ chế từng làm rời (dừng, phát hiện thiếu, chọn truy vấn) nay đọc ra từ cùng một trạng thái.
- **Chi phí** với `N` đoạn, `k` chặng: CoA `N` bước nối tiếp. PARSER tới `k·N` lượt đọc. Đề xuất `N` lượt đọc song song (độ sâu 1) cộng phần đọc gắn biến.
- **Phần học được:** bộ trích quan hệ để ngỏ, LoRA 4B. MuSiQue train có sẵn câu hỏi con, đáp án và đoạn nguồn từng chặng, nên không cần model thầy.

## 5. Bằng chứng tới lúc này
<!--SOLIEU-->

## 6. Bảng so sánh các hướng
| Hướng | Gốc | Cấp | Hạn chế có thật? | Model mạnh thì sao | Rủi ro trùng | Quyết định |
|---|---|---|---|---|---|---|
| **Đọc-nối, quan hệ để ngỏ** | CoA, LLM×MapReduce | 4 | xem mục 5 | chặn dưới vẫn đúng khi `m` lớn | trung bình–cao | <!--QD--> |
| Bộ nhớ tính tới khả năng tìm lại (Codex 1) | Baleen, NeurIPS 2021 | 3–5 | chưa đo | còn | trung bình | gộp vào bước chọn `S` |
| Suy luận có tính cách chọn bằng chứng (Codex 2) | FLARE, IRCoT | 3 | đồng xuất hiện sai tăng 10%→19%, chưa thấy hại độ đúng | có thể mất | cao (CoRM-RAG, InfoGain-RAG) | HOLD |
| Giữ khối lượng "không có bằng chứng" trên cây | BeamAggR, ACL 2024 | 3 | chốt sai cầu nối hiếm trên câu 2 chặng | | cao; có thể trùng bản gốc nếu họ đếm phiếu Unknown | không làm riêng |
| Trích lại đoạn tới sớm | S2G-RAG, ACL 2026 | 3 | model mạnh giữ được 27/30 | gần như mất | cao (MemReread) | không làm riêng |
| Học giá trị phản thực của hành động | S2G-RAG | 3 | | | rất cao ([DynaKRAG](https://arxiv.org/abs/2607.06507)) | HOLD |

## 7. Bài gần nhất và phần còn lại của mình
| Bài | Đã có | Chưa thấy trong phần đã đọc |
|---|---|---|
| [SR-RAG](https://aclanthology.org/2026.findings-acl.1922.pdf), Findings ACL 2026 | truy vấn có biến, phép thế, kiểm chứng ký hiệu | đọc song song, chọn gắn hay để ngỏ |
| [HOLMES](https://arxiv.org/abs/2406.06027) | đồ thị trích theo câu hỏi | trạng thái phân tán, chi phí theo lượt đọc |
| [ORACLE](https://arxiv.org/abs/2508.01424) | câu hỏi thành logic bậc nhất | đọc tài liệu theo biến để ngỏ |
| [Chow-Liu cho CoA](https://arxiv.org/abs/2603.09835), preprint | chỉ ra CoA phụ thuộc thứ tự, chọn thứ tự tốt hơn | bỏ hẳn sự phụ thuộc |
| [EGAS](https://neurips.cc/virtual/2026/160062), NeurIPS 2026 | tập ẩn số, nhiều tác tử song song | mới đọc tóm tắt, **phải đọc toàn văn** |

"Biểu diễn bằng biến" **không** phải điểm mới. Phần có thể bảo vệ là: (a) chỉ ra và bác giả định của CoA kèm chặn dưới; (b) trạng thái giao hoán cho tác tử đọc; (c) thuật toán chọn gắn hay để ngỏ theo chi phí. Chưa đủ căn cứ nói "đầu tiên".

## 8. Bảy phép thử
| Phép thử | Trả lời |
|---|---|
| Bỏ hết heuristic | Còn kiểu thông điệp, phép nối, bài toán chọn `S` |
| Thay cơ chế gì | Tóm tắt nối tiếp → bảng quan hệ giao hoán |
| Bản đơn giản hơn | "Giữ mọi dữ kiện có thể khớp" (KEEP, KEEPX), và lưu hết rồi BM25 lại. **Đây là mối nguy lớn nhất** |
| Model mạnh hơn | Mệnh đề 1 không phụ thuộc model, nhưng chỉ cắn khi `m` lớn |
| Tổng quát | Hỏi đáp dài, kiểm chứng nhiều chặng, đọc mã nguồn, nhật ký |
| Nhân quả | Đảo thứ tự đoạn, giữ nguyên nội dung |
| Phản biện "gom heuristic" | Có chặn dưới, có tính bất biến kiểm được, có hàm chi phí |

## 9. Lập luận mạnh nhất chống lại
1. Trên văn bản tự nhiên `m` có thể nhỏ. Khi đó CoA giữ hết là đủ.
2. Câu hỏi so sánh, đếm, hay quan hệ mơ hồ không viết gọn thành phép nối. MuSiQue được *tạo ra* từ chuỗi quan hệ nên thiên vị cho hướng này.
3. Truy hồi có gắn biến (BM25 theo từng chặng) có thể vừa rẻ vừa đủ. Khi đó không cần đọc hết.
4. Bộ trích 4B có thể sót bộ. Một bộ sót là đứt phép nối.

## 10. Kế hoạch và điều kiện dừng
| Bước | Việc | Dừng nếu |
|---|---|---|
| 1 | ORD-1: đảo thứ tự × `m`, dữ liệu hư cấu | theo `CRITERIA_ORD1.md` |
| 2 | Đo `n_j` thật trên MuSiQue phát triển 16K và 112K | trung vị `n_j` < 5: hạn chế không có thật ngoài phòng thí nghiệm |
| 3 | So với CoA, LLM×MapReduce, BM25 từng chặng, KEEPX trên MuSiQue diag, cùng model 4B | không hơn bản tốt nhất ≥ 4 điểm ở cùng token, và không giảm ≥ 40% độ trễ |
| 4 | LoRA bộ trích trên MuSiQue train (RTX 5060 Ti) | độ phủ bộ vàng không tăng ≥ 10 điểm |
| 5 | Thêm bộ dữ liệu ngoài MuSiQue, khoá thiết kế, rồi mới tới xác nhận | |

Tập 397 câu MuSiQue vẫn đóng.
